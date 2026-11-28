"""Appeler un outil de la plateforme depuis le code (chemins par règles, sans LLM : la veille, B37).

À la différence de `Afif._executer` (réservé aux outils que le LLM peut choisir, `OUTILS_AFIF`), ces appels sont
décidés par le code : `deadline`, `onmp_watch`, `jort_watch`… Le résultat entre dans le tour comme tout résultat
d'outil : son enveloppe (sources datées, notes) et ses faits {Fn} (D-BNF1, A-BF02).
"""
from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from commun.contrats import EnveloppeOutil, Fait
from commun.plateforme import ErreurPlateforme, PlateformeIndisponible

if TYPE_CHECKING:
    from afif.graphe.pipeline import Afif, Tour

journal = logging.getLogger("afif")


def appeler(afif: Afif, tour: Tour, nom: str, **params: Any) -> EnveloppeOutil | None:
    """L'enveloppe de l'outil, ajoutée au tour avec ses faits ; None si la plateforme ou l'outil échoue."""
    tour.outils_appeles.append(nom)
    t0 = afif._horloge()
    try:
        enveloppe = afif.plateforme.outil(nom, **params)
    except PlateformeIndisponible as e:
        tour.panne_plateforme = True
        journal.warning("plateforme indisponible pour %s : %s", nom, e)
        return None
    except ErreurPlateforme as e:
        journal.warning("outil %s en erreur : %s", nom, e)
        return None
    finally:
        tour.durees["outils"] += (afif._horloge() - t0) * 1000
    tour.enveloppes.append(enveloppe)
    tour.table.depuis_enveloppe(enveloppe)
    return enveloppe


def faits_de(tour: Tour, enveloppe: EnveloppeOutil) -> list[Fait]:
    return [f for f in tour.table.faits if f.appel_id == enveloppe.appel_id]


def etiquette(tour: Tour, enveloppe: EnveloppeOutil, chemin: str) -> str | None:
    """L'étiquette {Fn} du fait de cette enveloppe à ce chemin (ex. « due_date »), ou None."""
    return next((f"{{{f.id}}}" for f in faits_de(tour, enveloppe) if f.chemin == chemin), None)
