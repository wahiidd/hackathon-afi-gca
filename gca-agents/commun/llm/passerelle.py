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

Décision Q29 :
- `generer(..., valider=f)` : si `f(texte)` rend des raisons de rejet, UN nouvel essai reçoit ces raisons ; au
  second rejet, réponse sans IA, sans passer par le modèle de secours (il ferait la même erreur, plus lentement) ;
- `echeance` : une seule échéance pour tout le tour (choix des outils, rédaction), jamais au-delà de llm.budget_s ;
- `prechauffer()` charge le modèle principal au démarrage.

Fonctions :
    passerelle.generer(tache, messages, schema=None, langue="fr", repli=None, valider=None, essais=2,
                       echeance=None) -> SortieLLM
    passerelle.choisir_outils(tache, messages, outils, langue="fr", echeance=None, vocabulaire=None)
        -> DecisionOutils
    passerelle.fin_du_tour(echeance=None) -> float
    passerelle.prechauffer() -> bool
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
from commun.vocabulaire import Vocabulaire

DELAI_MIN_S = 1.0          # en dessous, un essai n'a aucune chance d'aboutir : on passe au niveau suivant
BLOC_REFLEXION = re.compile(r"<think>.*?</think>", re.DOTALL)
CORRECTION_JSON = ("Ta réponse précédente n'était pas un JSON valide pour le schéma demandé. "
                   "Réponds uniquement par ce JSON, sans aucun autre texte.")
CORRECTION_CONTROLE = ("Contrôle automatique : ta réponse précédente a été refusée pour ces raisons :\n{motifs}\n"
                       "Ne recopie pas ta réponse précédente : écris une réponse nouvelle, formulée autrement, plus "
                       "courte, avec une ligne par zone qui commence par sa balise {{Z…}}. N'écris aucun chiffre en "
                       "clair : seulement les étiquettes {{F…}} des faits, sur la ligne de la balise de leur zone.")


APPEL_EN_TEXTE = re.compile(r"^\W*_*([A-Za-z_]+?)_*\s*\(?\s*(\{.*\})\s*\)?\s*$", re.DOTALL)


def appel_ecrit_en_texte(texte: str | None, noms: list[str], noms_seuls: tuple[str, ...] = ("orienter_vers_afi",)
                         ) -> AppelOutil | None:
    """Un appel d'outil que le modèle a recopié comme texte (« _orienter_vers_afi_{"motif": …} », étude du 27/11,
    J02 et J08) ; None si le texte n'est pas un appel d'un de ces outils."""
    m = APPEL_EN_TEXTE.match(texte or "")
    if not m:                                       # le nom seul en tête (« _orienter_vers_afi_ Je ne peux… »)
        seul = re.match(r"^\W*_*([A-Za-z_]+?)_*(?:\s|$)", texte or "")
        nom = seul and next((n for n in noms if n in noms_seuls and n.lower() == seul.group(1).lower()), None)
        return AppelOutil(nom=nom, arguments={}) if nom else None
    if m.group(1).lower() not in {n.lower() for n in noms}:
        return None
    try:
        arguments = json.loads(m.group(2))
    except ValueError:
        return None
    nom = next(n for n in noms if n.lower() == m.group(1).lower())
    return AppelOutil(nom=nom, arguments=arguments) if isinstance(arguments, dict) else None


class SortieInvalide(Exception):
    """Le modèle a répondu, mais sa réponse est inutilisable (vide, JSON faux, trace de réflexion ouverte)."""


class Rejet(SortieInvalide):
    """La réponse est lisible, mais le contrôle de l'agent la refuse (chiffre inventé, fait mal rattaché…)."""

    def __init__(self, texte: str, motifs: list[str]):
        super().__init__("; ".join(motifs))
        self.texte, self.motifs = texte, motifs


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

    def fin_du_tour(self, echeance: float | None = None) -> float:
        """L'heure (horloge monotone) à laquelle tout appel au LLM doit être fini : l'échéance du tour, jamais
        plus tard que llm.budget_s à partir de maintenant."""
        fin = self._horloge() + self.moteurs.llm.budget_s
        return fin if echeance is None else min(fin, echeance)

    def prechauffer(self) -> bool:
        """Charge le modèle principal en mémoire (décision Q29). Ne lève jamais d'erreur."""
        try:
            self._niveaux[0][1].charger()
            return True
        except LLMIndisponible:
            return False

    def _cascade(self, messages: list[dict], traiter: Callable[[dict], Any], tentatives: int,
                 format: dict | None = None, tools: list[dict] | None = None, echeance: float | None = None,
                 rejets: list[list[str]] | None = None, reessai: bool = False
                 ) -> tuple[Source, str | None, Any, list[Essai], float]:
        """Essaie chaque niveau avant l'échéance. Rend (source, modèle, résultat, essais, durée en ms).
        Un Rejet (refus par le contrôle) compte dans `rejets` : au-delà de `tentatives` rejets, on s'arrête,
        sans passer au niveau suivant."""
        debut = self._horloge()
        fin = self.fin_du_tour(echeance)
        essais: list[Essai] = []
        rejets = [] if rejets is None else rejets
        for source, client in self._niveaux:
            modele = client.reglages.modele
            conversation = list(messages)
            chaud = reessai                                 # Q41 : nouvel essai, température plus haute
            for _ in range(tentatives):
                delai = min(client.reglages.delai_s, fin - self._horloge())
                if delai < DELAI_MIN_S:
                    essais.append(Essai(modele=modele, ok=False, erreur="budget de temps épuisé"))
                    break
                t0 = self._horloge()
                try:
                    temperature = client.reglages.temperature_reessai if chaud else None
                    reponse = client.chat(conversation, delai, format=format, tools=tools, temperature=temperature)
                except LLMIndisponible as e:
                    essais.append(Essai(modele=modele, ok=False, erreur=str(e), duree_ms=self._ms(t0)))
                    break                                   # une panne : inutile d'insister, niveau suivant
                try:
                    if reponse.get("done_reason") == "length":
                        raise SortieInvalide(f"réponse coupée au plafond de {client.reglages.max_jetons} jetons")
                    resultat = traiter(reponse["message"])
                except Rejet as e:
                    essais.append(Essai(modele=modele, ok=False, erreur=f"rejet : {e}", duree_ms=self._ms(t0),
                                        jetons=reponse.get("eval_count")))
                    rejets.append(e.motifs)
                    chaud = True
                    if len(rejets) >= tentatives:
                        return "sans_ia", None, None, essais, self._ms(debut)
                    motifs = "\n".join(f"- {m}" for m in e.motifs)
                    conversation = conversation + [{"role": "assistant", "content": e.texte},
                                                   {"role": "user", "content": CORRECTION_CONTROLE.format(
                                                       motifs=motifs)}]
                    continue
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
                langue: str | None = "fr", repli: Callable[[], str] | None = None,
                valider: Callable[[str], list[str]] | None = None, essais: int = 2,
                echeance: float | None = None, reessai: bool = False) -> SortieLLM:
        """Un texte (ou un objet `schema` validé) ; sans LLM, le texte de `repli()` ou un message poli.
        `valider(texte)` rend les raisons de refus (liste vide : accepté) ; `essais` rédactions au plus (Q29)."""
        def traiter(message: dict) -> tuple[str, Any]:
            texte = nettoyer_reflexion(message.get("content") or "")
            if not texte:
                raise SortieInvalide("réponse vide")
            if valider is not None and (motifs := valider(texte)):
                raise Rejet(texte, motifs)
            if schema is None:
                return texte, None
            try:
                return texte, schema.model_validate_json(texte)
            except ValidationError as e:
                raise SortieInvalide(f"JSON non conforme au schéma ({e.error_count()} erreur(s))") from None

        rejets: list[list[str]] = []
        source, modele, resultat, faits_essais, duree = self._cascade(
            messages, traiter, tentatives=essais if valider else (2 if schema else 1),
            format=schema.model_json_schema() if schema else None, echeance=echeance, rejets=rejets,
            reessai=reessai)
        if resultat is not None:
            texte, objet = resultat
            return SortieLLM(tache=tache, source=source, texte=texte, objet=objet, modele=modele,
                             essais=faits_essais, duree_ms=duree, rejets=rejets)
        return SortieLLM(tache=tache, source="sans_ia", texte=self._texte_sans_ia(repli, langue),
                         essais=faits_essais, duree_ms=duree, rejets=rejets)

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
                       langue: str | None = "fr", echeance: float | None = None,
                       vocabulaire: Vocabulaire | None = None) -> DecisionOutils:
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

        source, modele, resultat, essais, duree = self._cascade(messages, traiter, tentatives=1,
                                                                tools=outils or None, echeance=echeance)
        if resultat is None:
            return DecisionOutils(tache=tache, source="sans_ia", essais=essais, duree_ms=duree)
        appels, rejets, texte = resultat
        precisions: list[str] = []
        appels, notes = garder_appels(appels, messages, langue, vocabulaire=vocabulaire,
                                      precisions=precisions)              # D-BF10, D-BF6 : aucun critère inventé
        return DecisionOutils(tache=tache, source=source, appels=appels, rejets=rejets, notes=notes,
                              precisions=precisions, texte=texte, modele=modele, essais=essais, duree_ms=duree)


