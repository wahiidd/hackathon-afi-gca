"""B14 : les services de l'AFI (D-BF22 guider, D-BF23 fiches, D-BF24 hors liste). Décision Q58.

    resultat = traiter(message, historique, langue, criteres_zone)   # None : le reste d'Afifa répond

Tout est écrit par le code, sans LLM : la réponse est immédiate, identique à chaque fois, et marche même LLM coupé.
Les chiffres des fiches deviennent des faits étiquetés (source : fiche kb_qa, date) et le texte passe le
vérificateur ; s'il était refusé, on rend None et Afifa répond comme avant (jamais de chiffre non contrôlé).
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path

from afifa.services.besoins import JOURNAL, noter_besoin
from afifa.services.fiches import Catalogue, charger_catalogue, citation, enveloppe
from afifa.services.guide import Orientation, orienter
from afifa.services.reponse import gabarit_fiche, hors_liste, langue_contenu, question
from commun.contrats import EnveloppeOutil, ReponseAgent, Verification
from commun.verificateur import TableFaits, remplir, verifier

__all__ = ["ResultatService", "charger_catalogue", "orienter", "traiter", "JOURNAL"]
journal = logging.getLogger("afifa.services")


@dataclass
class ResultatService:
    texte: str                                   # étiquettes remplies, boutons [[CHOIX:…]] compris
    gabarit: str
    intention: str                               # « service_afi » ou « service_hors_liste »
    verification: Verification
    table: TableFaits = field(default_factory=TableFaits)
    enveloppes: list[EnveloppeOutil] = field(default_factory=list)
    choix: list[str] = field(default_factory=list)
    orienter: bool = False                       # le code ajoute le contact de l'AFI
    citations: list[tuple[str, str]] = field(default_factory=list)   # (citation, url) des fiches


def traiter(message: str, historique: list, code: str, ecriture: str, criteres_zone: bool,
            journal_besoins: Path = JOURNAL, catalogue: Catalogue | None = None) -> ResultatService | None:
    catalogue = catalogue or charger_catalogue()
    orientation: Orientation | None = orienter(message, historique, criteres_zone, catalogue)
    if orientation is None:
        return None
    table, enveloppes, choix, citations = TableFaits(), [], [], []
    if orientation.sorte == "service":
        service = catalogue.service(orientation.service)
        env = enveloppe(service, catalogue)
        enveloppes.append(env)
        gabarit = gabarit_fiche(service, catalogue, env, table, code, ecriture)
        citations.append((citation(service, catalogue), catalogue.source.url))
    elif orientation.sorte == "question":
        gabarit, choix = question(orientation.services, orientation.besoin, catalogue, code, ecriture)
    else:
        gabarit = hors_liste(catalogue, code, ecriture)
        noter_besoin(orientation.question_initiale or message, code, "service_hors_liste", journal_besoins)

    # une fiche est écrite en fr, en ou ar : ses nombres se lisent dans cette langue (« on » n'est pas 10 en anglais)
    langue = langue_contenu(code, ecriture) if enveloppes else code
    texte = remplir(gabarit, table, langue)
    v = verifier(ReponseAgent(texte=texte, faits=table.faits, source="base_connaissances"), enveloppes=enveloppes,
                 message_visiteur=message, langue=langue, ecriture="arabe" if ecriture == "arabe" else None)
    if not v.ok:                                  # ne devrait pas arriver (tests) : Afifa répond comme avant
        journal.warning("réponse de service refusée par le vérificateur : %s", v.motifs + v.balises_rejetees)
        return None
    if choix:
        texte += "\n" + " ".join(f"[[CHOIX:{c}]]" for c in choix)
    return ResultatService(texte=texte, gabarit=gabarit, verification=v, table=table, enveloppes=enveloppes,
                           choix=choix, orienter=orientation.sorte == "hors_liste", citations=citations,
                           intention="service_hors_liste" if orientation.sorte == "hors_liste" else "service_afi")


def service_de_la_reponse(texte: str, catalogue: Catalogue | None = None) -> str | None:
    """D-GR2 : le service dont la fiche est dans une réponse précédente d'Afifa (par son titre), ou None."""
    catalogue = catalogue or charger_catalogue()
    for s in catalogue.services:
        if any(nom and nom in texte for nom in s.nom.values()):
            return s.code
    return None


def tableau_du_service(code_service: str, message: str, code: str, ecriture: str,
                       colonnes: tuple[str, str], catalogue: Catalogue | None = None) -> ResultatService | None:
    """D-GR2 : la fiche d'un service en tableau, chiffres étiquetés puis vérifiés (comme `traiter`)."""
    from afifa.services.reponse import gabarit_tableau_fiche
    catalogue = catalogue or charger_catalogue()
    service = catalogue.service(code_service)
    table, env = TableFaits(), enveloppe(service, catalogue)
    gabarit, _ = gabarit_tableau_fiche(service, catalogue, env, table, code, ecriture, colonnes)
    langue = langue_contenu(code, ecriture)
    texte = remplir(gabarit, table, langue)
    v = verifier(ReponseAgent(texte=texte, faits=table.faits, source="base_connaissances"), enveloppes=[env],
                 message_visiteur=message, langue=langue, ecriture="arabe" if ecriture == "arabe" else None)
    if not v.ok:
        journal.warning("tableau de service refusé par le vérificateur : %s", v.motifs + v.balises_rejetees)
        return None
    return ResultatService(texte=texte, gabarit=gabarit, verification=v, table=table, enveloppes=[env],
                           intention="service_afi", citations=[(citation(service, catalogue), catalogue.source.url)])
