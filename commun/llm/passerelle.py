"""Passerelle vers le LLM local, avec repli en cascade (docs/architecture.md §4.2).

Exigences servies :
- D-BNF4 : modèle principal, puis modèle de secours, puis réponse sans IA ; jamais d'exception, jamais de
  message d'erreur brut ; le tout dans un budget de temps (llm.budget_s, sous les 35 s de D-BNF2) ;
- D-BNF10 : modèles et réglages lus dans config/moteurs.yaml ; aucun nom de modèle ici ;
- D-BNF9 : seulement des adresses locales (vérifiées par la configuration et par ClientOllama) ;
- Q26 : choisir_outils() laisse le LLM choisir ses outils (appel d'outils d'Ollama) ;
- R16 : les traces de réflexion (<think>) sont retirées ; une trace non fermée rend la sortie invalide ;
- D-BF10, D-BF6 : les critères qu'un appel d'outil ajoute sans que le visiteur les ait dits sont retirés
  (garde_arguments.py) et signalés dans DecisionOutils.notes.

Deux fonctions :
    passerelle.generer(tache, messages, schema=None, langue="fr", repli=None) -> SortieLLM
    passerelle.choisir_outils(tache, messages, outils, langue="fr") -> DecisionOutils
"""
from __future__ import annotations

import json
import re
import time
from collections.abc import Callable
from typing import Any

import httpx
from pydantic import BaseModel, ValidationError

from commun.config import Moteurs, charger_config
from commun.llm.garde_arguments import garder_appels
from commun.llm.modeles import AppelOutil, DecisionOutils, Essai, Source, SortieLLM
from commun.llm.ollama import ClientOllama, LLMIndisponible
from commun.llm.sans_ia import message_indisponible

DELAI_MIN_S = 1.0          # en dessous, un essai n'a aucune chance d'aboutir : on passe au niveau suivant
BLOC_REFLEXION = re.compile(r"<think>.*?</think>", re.DOTALL)
CORRECTION_JSON = ("Ta réponse précédente n'était pas un JSON valide pour le schéma demandé. "
                   "Réponds uniquement par ce JSON, sans aucun autre texte.")


class SortieInvalide(Exception):
    """Le modèle a répondu, mais sa réponse est inutilisable (vide, JSON faux, trace de réflexion ouverte)."""


def nettoyer_reflexion(texte: str) -> str:
    """Retire les blocs <think>…</think> ; refuse une trace de réflexion restée ouverte."""
    propre = BLOC_REFLEXION.sub("", texte)
    if "<think" in propre or "</think>" in propre:
        raise SortieInvalide("trace de réflexion non fermée")
    return propre.strip()


class Passerelle:
    def __init__(self, moteurs: Moteurs | None = None, transport: httpx.BaseTransport | None = None,
                 horloge: Callable[[], float] = time.monotonic):
        self.moteurs = moteurs or charger_config().moteurs
        self._horloge = horloge
        llm = self.moteurs.llm
        http = httpx.Client(transport=transport)
        self._niveaux: list[tuple[Source, ClientOllama]] = [
            ("llm", ClientOllama(llm.url, llm.principal, llm.keep_alive, http=http)),
            ("llm_secours", ClientOllama(llm.url, llm.secours, llm.keep_alive, http=http)),
        ]

    # -------------------------------------------------- la cascade

    def _cascade(self, messages: list[dict], traiter: Callable[[dict], Any], tentatives: int,
                 format: dict | None = None, tools: list[dict] | None = None
                 ) -> tuple[Source, str | None, Any, list[Essai], float]:
        """Essaie chaque niveau dans le budget. Rend (source, modèle, résultat, essais, durée en ms)."""
        debut = self._horloge()
        fin = debut + self.moteurs.llm.budget_s
        essais: list[Essai] = []
        for source, client in self._niveaux:
            modele = client.reglages.modele
            conversation = list(messages)
            for _ in range(tentatives):
                delai = min(client.reglages.delai_s, fin - self._horloge())
                if delai < DELAI_MIN_S:
                    essais.append(Essai(modele=modele, ok=False, erreur="budget de temps épuisé"))
                    break
                t0 = self._horloge()
                try:
                    reponse = client.chat(conversation, delai, format=format, tools=tools)
                except LLMIndisponible as e:
                    essais.append(Essai(modele=modele, ok=False, erreur=str(e), duree_ms=self._ms(t0)))
                    break                                   # une panne : inutile d'insister, niveau suivant
                try:
                    resultat = traiter(reponse["message"])
                except SortieInvalide as e:
                    essais.append(Essai(modele=modele, ok=False, erreur=f"sortie invalide : {e}",
                                        duree_ms=self._ms(t0), jetons=reponse.get("eval_count")))
                    conversation = conversation + [{"role": "user", "content": CORRECTION_JSON}]
                    continue                                # sortie inutilisable : on redemande (si permis)
                essais.append(Essai(modele=modele, ok=True, duree_ms=self._ms(t0), jetons=reponse.get("eval_count")))
                return source, modele, resultat, essais, self._ms(debut)
            if fin - self._horloge() < DELAI_MIN_S:
                break
        return "sans_ia", None, None, essais, self._ms(debut)

    def _ms(self, depuis: float) -> float:
        return round((self._horloge() - depuis) * 1000, 1)

    # -------------------------------------------------- rédaction et sorties structurées

    def generer(self, tache: str, messages: list[dict], schema: type[BaseModel] | None = None,
                langue: str | None = "fr", repli: Callable[[], str] | None = None) -> SortieLLM:
        """Un texte (ou un objet `schema` validé) ; sans LLM, le texte de `repli()` ou un message poli."""
        def traiter(message: dict) -> tuple[str, Any]:
            texte = nettoyer_reflexion(message.get("content") or "")
            if not texte:
                raise SortieInvalide("réponse vide")
            if schema is None:
                return texte, None
            try:
                return texte, schema.model_validate_json(texte)
            except ValidationError as e:
                raise SortieInvalide(f"JSON non conforme au schéma ({e.error_count()} erreur(s))") from None

        source, modele, resultat, essais, duree = self._cascade(
            messages, traiter, tentatives=2 if schema else 1,
            format=schema.model_json_schema() if schema else None)
        if resultat is not None:
            texte, objet = resultat
            return SortieLLM(tache=tache, source=source, texte=texte, objet=objet, modele=modele,
                             essais=essais, duree_ms=duree)
        return SortieLLM(tache=tache, source="sans_ia", texte=self._texte_sans_ia(repli, langue),
                         essais=essais, duree_ms=duree)

    @staticmethod
    def _texte_sans_ia(repli: Callable[[], str] | None, langue: str | None) -> str:
        if repli is not None:
            try:
                texte = repli()
                if texte:
                    return texte
            except Exception:  # noqa: BLE001 - le repli ne doit jamais faire remonter une erreur au visiteur
                pass
        return message_indisponible(langue)

    # -------------------------------------------------- choix des outils (Q26)

    def choisir_outils(self, tache: str, messages: list[dict], outils: list[dict],
                       langue: str | None = "fr") -> DecisionOutils:
        """Le LLM choisit parmi `outils` (schémas au format Ollama). Ses arguments passent par la garde : seul ce
        que le visiteur a dit (messages « user ») peut devenir un critère. Sans LLM : source "sans_ia", aucun
        appel, et le graphe applique son plan par règles."""
        proposes = {o["function"]["name"] for o in outils}

        def traiter(message: dict) -> tuple[list[AppelOutil], list[str], str | None]:
            appels, rejets = [], []
            for appel in message.get("tool_calls") or []:
                fonction = appel.get("function", {})
                nom, arguments = fonction.get("name"), fonction.get("arguments", {})
                if nom not in proposes:
                    rejets.append(f"outil non proposé : {nom}")
                    continue
                if isinstance(arguments, str):
                    try:
                        arguments = json.loads(arguments)
                    except ValueError:
                        rejets.append(f"arguments illisibles pour {nom}")
                        continue
                if not isinstance(arguments, dict):
                    rejets.append(f"arguments illisibles pour {nom}")
                    continue
                appels.append(AppelOutil(nom=nom, arguments=arguments))
            texte = nettoyer_reflexion(message.get("content") or "") or None
            if not appels and not texte and not rejets:
                raise SortieInvalide("ni outil ni texte")
            return appels, rejets, texte

        source, modele, resultat, essais, duree = self._cascade(messages, traiter, tentatives=1, tools=outils)
        if resultat is None:
            return DecisionOutils(tache=tache, source="sans_ia", essais=essais, duree_ms=duree)
        appels, rejets, texte = resultat
        appels, notes = garder_appels(appels, messages, langue)     # D-BF10, D-BF6 : aucun critère inventé
        return DecisionOutils(tache=tache, source=source, appels=appels, rejets=rejets, notes=notes, texte=texte,
                              modele=modele, essais=essais, duree_ms=duree)


