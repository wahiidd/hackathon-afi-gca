"""B15 : aides, délais et relais vers un conseiller (D-PRD5, D-PRD7). Décision Q73.

    reponse = repondre(afifa, tour, debut)      # None : rien à voir avec les aides ou un conseiller

Comme les services de l'AFI (B14, Q58), tout est écrit par le code, sans LLM : la réponse est la même à chaque
fois, marche LLM coupé et ne charge pas Ollama (partagé). Les chiffres viennent des outils (deadline_rules,
deadline, zone_rules, zone_details, search_zones) et passent les contrôles habituels (controler_gabarit,
affirmations_sans_verdict, verifier). Si le texte était refusé, ou la plateforme en panne, on rend None et Afifa
répond comme avant : jamais de chiffre non contrôlé.
"""
from __future__ import annotations

import dataclasses
import logging

from afifa.communication.contrat import ReponseChat, VerificationReponse
from afifa.demarches.lecture import Lecture, lire
from afifa.demarches.reponse import collecter, gabarit
from afifa.demarches.textes import bouton_conseiller, langue_contenu, reponse_conseiller
from commun.contrats import ReponseAgent
from commun.plateforme import PlateformeIndisponible
from commun.verificateur import controler_gabarit, remplir, verifier
from commun.verificateur.affirmations import affirmations_sans_verdict

__all__ = ["lire", "repondre"]
journal = logging.getLogger("afifa.demarches")


def repondre(afifa, tour, debut: float) -> ReponseChat | None:
    """Appelé par Afifa au début du tour, après les services de l'AFI (B14)."""
    lecture = lire(tour.requete.message, tour.requete.history)
    if lecture is None:
        return None
    if lecture.sorte == "conseiller":
        return _conseiller(afifa, tour, debut)
    try:
        return _aides(afifa, tour, debut, lecture)
    except PlateformeIndisponible:
        journal.warning("B15 : plateforme indisponible, Afifa répond comme avant")
        return None


def _conseiller(afifa, tour, debut: float) -> ReponseChat | None:
    """D-PRD7 : le contact officiel de l'AFI et sa source (config/afifa.yaml, Q14), ajoutés par _reponse."""
    contact = afifa.config.afifa.contact_afi
    if contact is None:
        return None
    texte = reponse_conseiller(tour.langue.code, tour.langue.ecriture)
    tour.orienter = True
    reponse = afifa._reponse(tour, debut, texte, "base_connaissances", VerificationReponse(ok=True))
    return reponse.model_copy(update={"intention": "relais_conseiller", "action": {
        "conseiller": {"texte": contact.texte, "source": contact.source, "url": contact.url}}})


def _controle(afifa, gabarit_: str, tour) -> list[str]:
    """Les contrôles d'une réponse du LLM, dans la langue du contenu (fr, en ou ar)."""
    langue = langue_contenu(tour.langue.code, tour.langue.ecriture)
    motifs = affirmations_sans_verdict(gabarit_, tour.enveloppes, tour.table) + controler_gabarit(
        gabarit_, tour.table, message_visiteur=tour.requete.message, langue=langue)
    if motifs:
        return motifs
    v = _verifier(remplir(gabarit_, tour.table, langue), tour)
    return v.motifs + v.balises_rejetees


def _verifier(texte: str, tour):
    langue = langue_contenu(tour.langue.code, tour.langue.ecriture)
    return verifier(ReponseAgent(texte=texte, faits=tour.table.faits, notes=tour.notes_visiteur(),
                                 source="base_connaissances"),
                    enveloppes=tour.enveloppes, message_visiteur=tour.requete.message, langue=langue,
                    ecriture="arabe" if langue == "ar" else None)


def _aides(afifa, tour, debut: float, lecture: Lecture) -> ReponseChat | None:
    code, ecriture = tour.langue.code, tour.langue.ecriture
    c, details, activite, foncier, echeance = collecter(afifa.plateforme, afifa.vocabulaire, tour.requete.message,
                                                        tour.requete.history, lecture)
    g = gabarit(c, details, activite, foncier, echeance, lecture, code, ecriture)
    essai = dataclasses.replace(tour, table=c.table, enveloppes=list(c.enveloppes), appels=list(c.appels),
                                outils_appeles=[n for n, _ in c.appels],
                                choix=[bouton_conseiller(code, ecriture)])
    essai.durees["outils"] += c.duree_ms
    motifs = _controle(afifa, g, essai)
    if motifs:                                     # ne devrait pas arriver (tests) : Afifa répond comme avant
        journal.warning("B15 : réponse refusée par les contrôles : %s", motifs)
        return None
    langue = langue_contenu(code, ecriture)
    texte = remplir(g, essai.table, langue).strip()
    v = _verifier(texte, essai)
    texte += "\n" + " ".join(f"[[CHOIX:{b}]]" for b in essai.choix)
    if activite:
        essai.criteres = {**essai.criteres, "activite": activite}
    for champ in dataclasses.fields(essai):        # le tour garde la trace (outils/mesurer.py)
        setattr(tour, champ.name, getattr(essai, champ.name))
    reponse = afifa._reponse(tour, debut, texte, "base_connaissances", VerificationReponse(
        ok=v.ok, chiffres_controles=v.chiffres_controles, rejets=v.motifs + v.balises_rejetees), gabarit=g)
    return reponse.model_copy(update={"intention": "aides" if lecture.aides else "procedure"})
