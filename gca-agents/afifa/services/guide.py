"""D-BF22, D-BF24 : reconnaître le service dont le visiteur a besoin, même sans son nom ; sinon le dire hors liste.

Lu par le code, sans LLM (décision Q58), avec les mots de donnees/afifa/services_afi.yaml dans les 8 langues :
1. le message est le libellé d'un bouton de service (le front renvoie le bouton cliqué) → ce service ;
2. « Autre besoin » juste après une de nos questions → hors liste ;
3. le message nomme un service (« hypothèque », « copie conforme ») → ce service ; plusieurs → une question ;
4. un besoin sans nom de service (« la banque me demande un papier ») → UNE question à choix ;
5. une demande de document qu'aucun service ne couvre (« attestation de non-faillite ») → hors liste.
Prudence (le moins d'impact sur le reste) : un besoin flou ou une demande hors liste n'est jamais pris quand le
message donne un critère de recherche (lieu, surface, activité) : la recherche de zones habituelle répond.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Literal

from afifa.services.fiches import Catalogue, charger_catalogue
from commun.llm.garde_arguments import _dans, normaliser

CHOIX = re.compile(r"\[\[CHOIX:([^\]]+)\]\]")


@dataclass
class Orientation:
    sorte: Literal["service", "question", "hors_liste"]
    service: str | None = None                       # sorte « service »
    services: list[str] = field(default_factory=list)  # sorte « question » : les boutons
    besoin: str | None = None                        # sorte « question » : le besoin reconnu (texte de la question)
    question_initiale: str | None = None             # sorte « hors_liste » après « Autre besoin »


def _un_des(mots: dict[str, list[str]], texte: str) -> list[str]:
    """Les mots (de toutes les langues) présents dans le texte normalisé."""
    return [m for liste in mots.values() for m in liste if _dans(normaliser(m).strip(), texte)]


def _libelles(catalogue: Catalogue) -> dict[str, str]:
    """Libellé normalisé de chaque bouton → code du service."""
    return {normaliser(l).strip(): s.code for s in catalogue.services for l in s.choix.values()}


def _derniere_reponse(historique: list) -> str:
    return next((m.content for m in reversed(historique) if m.role == "assistant"), "")


def _derniere_question(historique: list) -> str | None:
    return next((m.content for m in reversed(historique) if m.role == "user"), None)


def orienter(message: str, historique: list, criteres_zone: bool,
             catalogue: Catalogue | None = None) -> Orientation | None:
    """Ce que le code fait de ce message, ou None : le reste d'Afifa répond, comme avant."""
    catalogue = catalogue or charger_catalogue()
    texte = re.sub(r"\s+", " ", normaliser(message.replace("’", "'")))      # « demande  d’acquisition »
    propre = texte.strip(" ?!.؟")

    # 1. et 2. : un bouton cliqué
    libelles = _libelles(catalogue)
    if propre in libelles:
        return Orientation("service", service=libelles[propre])
    autres = {normaliser(l).strip() for l in catalogue.textes["autre"].values()}
    boutons = {normaliser(b).strip() for b in CHOIX.findall(_derniere_reponse(historique))}
    if propre in autres and boutons & set(libelles):
        return Orientation("hors_liste", question_initiale=_derniere_question(historique))

    # 3. : un service nommé ; un mot inclus dans un mot plus long d'un autre service ne compte pas
    #    (« mortgage » dans « mortgage release » : c'est la mainlevée)
    trouves = [(s.code, normaliser(m).strip()) for s in catalogue.services for m in _un_des(s.mots, texte)]
    trouves = [(c, m) for c, m in trouves if not any(m != m2 and m in m2 and c != c2 for c2, m2 in trouves)]
    nommes = list(dict.fromkeys(c for c, _ in trouves))
    if len(nommes) == 1:
        return Orientation("service", service=nommes[0])
    if nommes:
        return Orientation("question", services=nommes[:4])

    if criteres_zone or _un_des(catalogue.exclus, texte):
        return None

    # 4. : un besoin sans nom de service
    besoins = catalogue.besoins
    document = bool(_un_des(catalogue.document, texte))
    reconnus: list[str] = []
    if _un_des(besoins["pret"].banque, texte) or (_un_des(besoins["pret"].pret, texte) and document):
        reconnus.append("pret")
    if _un_des(besoins["contrat"].mots, texte):
        reconnus.append("contrat")
    if _un_des(besoins["achat"].mots, texte) and _un_des(catalogue.demarche, texte):
        reconnus.append("achat")
    if reconnus:
        services = list(dict.fromkeys(c for b in reconnus for c in besoins[b].services))
        return Orientation("question", services=services[:4], besoin=reconnus[0] if len(reconnus) == 1 else None)

    # 5. : une demande de document hors des 8 services
    if document and _un_des(catalogue.obtenir, texte):
        return Orientation("hors_liste")
    return None
