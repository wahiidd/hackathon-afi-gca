"""Suivi d'exécution sur DONNÉES FICTIVES (B39) : décomptes et paiements (A-BF12, art. 101 à 103), avenants et avis
préalables (A-BF13), réceptions et règlement définitif (A-BF15, art. 104).

Les données d'exécution sont fictives (donnees/afif/demo/execution_fictive.yaml, décision Q50) ; elles passent par une
enveloppe d'outil local `execution_fictive`, dont la source dit « données fictives ». Les échéances, elles, viennent
toujours de l'outil `deadline` de la plateforme, calculées depuis les dates fictives. Rien n'est décidé ni payé :
chaque contrôle est un « projet à valider ».
"""
from __future__ import annotations

from collections.abc import Callable
from datetime import date, datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel

from afif.delais.redaction import situation
from commun.contrats import EnveloppeOutil, SourceOutil

FICHIER = Path(__file__).resolve().parents[2] / "donnees" / "afif" / "demo" / "execution_fictive.yaml"
SOURCE_FICTIVE = "donnees_fictives_gca"
NOTE_FICTIVE = ("DONNÉES FICTIVES de démonstration : références, montants et dates de ce marché sont inventés ; "
                "seules les échéances viennent de la plateforme (outil deadline)")
Etat = Literal["fait_dans_les_delais", "fait_en_retard", "a_venir", "rappel", "echeance", "depassee",
               "declencheur_non_saisi"]
ALERTES = {"rappel", "echeance", "depassee", "fait_en_retard"}


class Controle(BaseModel):
    """Un délai réglementaire suivi sur le marché : déclencheur, échéance (outil deadline), réalisation, état."""
    code: str
    libelle: str
    regle: str
    declencheur: str | None                 # chemin dans les données fictives
    realise: str | None                     # chemin de la date de réalisation, s'il y en a une
    echeance: date | None = None
    etat: Etat = "declencheur_non_saisi"
    appel: str | None = None                # appel_id de l'enveloppe deadline
    projet_a_valider: bool = True


class AlerteAvenant(BaseModel):
    numero: int
    chemin: str                             # « avenants[0] »
    niveau: Literal["alerte", "depassement", "ok"]
    libelle: str
    projet_a_valider: bool = True


@lru_cache(maxsize=1)
def charger(fichier: Path = FICHIER) -> dict:
    donnees = yaml.safe_load(fichier.read_text(encoding="utf-8"))
    if donnees.get("fictif") is not True:                  # garde-fou : jamais de données réelles ici
        raise ValueError(f"{fichier} doit porter « fictif: true »")
    return donnees


def references() -> list[str]:
    return [m["ref"] for m in charger()["marches"]]


def enveloppe(ref: str) -> EnveloppeOutil | None:
    """Le marché fictif, présenté comme un résultat d'outil (source « données fictives ») pour la table des faits."""
    donnees = charger()
    marche = next((m for m in donnees["marches"] if m["ref"].lower() == ref.lower()), None)
    if marche is None:
        return None
    quand = datetime.fromisoformat(donnees["date_donnees"]).replace(tzinfo=timezone.utc)
    return EnveloppeOutil(tool="execution_fictive", data={**marche, "fictif": True}, params={"ref": marche["ref"]},
                          sources=[SourceOutil(source_id=SOURCE_FICTIVE, data_as_of=quand, last_success=quand,
                                               state="fictif")],
                          notes=[NOTE_FICTIVE], appel_id=f"fictif-{marche['ref']}")


def _valeur(marche: dict, chemin: str | None):
    if not chemin:
        return None
    valeur: object = marche
    for morceau in (chemin or "").replace("]", "").replace("[", ".").split("."):
        if not morceau:
            continue
        valeur = valeur[int(morceau)] if morceau.isdigit() else (valeur or {}).get(morceau)
        if valeur is None:
            return None
    return date.fromisoformat(valeur) if isinstance(valeur, str) else valeur


def controles(marche: dict) -> list[Controle]:
    """Les délais à suivre sur ce marché : décomptes (art. 101, 103) et règlement définitif (art. 104)."""
    sortie: list[Controle] = []
    travaux = marche.get("nature") == "travaux"
    for i, d in enumerate(marche.get("decomptes") or []):
        p = f"decomptes[{i}]"
        sortie += [
            Controle(code=f"{p}.constatation", libelle="Constatation des travaux (décompte provisoire)" if travaux
                     else "Constatation des fournitures ou services", regle="deadline-art101-works" if travaux
                     else "deadline-art101-supply", declencheur=f"{p}.depose_le" if travaux else f"{p}.livre_le",
                     realise=f"{p}.constate_le"),
            Controle(code=f"{p}.mandatement", libelle="Mandatement (ordre de paiement)", regle="deadline-art103-order",
                     declencheur=f"{p}.constate_le", realise=f"{p}.ordre_paiement_emis_le"),
            Controle(code=f"{p}.paiement", libelle="Paiement par le comptable", regle="deadline-art103-pay",
                     declencheur=f"{p}.ordre_paiement_recu_le", realise=f"{p}.paye_le"),
        ]
    sortie += [
        Controle(code="reglement.soumission", libelle="Soumission du règlement définitif à la commission de contrôle",
                 regle="deadline-art104-file", declencheur="receptions.definitive_le",
                 realise="reglement_definitif.dossier_soumis_le"),
        Controle(code="reglement.examen", libelle="Examen du règlement définitif par la commission",
                 regle="deadline-art104-exam", declencheur="reglement_definitif.dossier_complet_recu_le",
                 realise=None),
    ]
    return sortie


def evaluer(marche: dict, a_la_date: date, rappel_jours: int,
            deadline: Callable[[str, date], EnveloppeOutil | None]) -> list[Controle]:
    """Chaque contrôle avec son échéance (outil deadline) et son état à la date de consultation."""
    sortie = []
    for c in controles(marche):
        declencheur = _valeur(marche, c.declencheur)
        if declencheur is None:
            sortie.append(c)
            continue
        env = deadline(c.regle, declencheur)
        if env is None or not env.data.get("due_date"):
            sortie.append(c)
            continue
        echeance = date.fromisoformat(env.data["due_date"])
        realise = _valeur(marche, c.realise)
        if realise is not None:
            etat: Etat = "fait_dans_les_delais" if realise <= echeance else "fait_en_retard"
        else:
            etat = situation(echeance, a_la_date, rappel_jours)
        sortie.append(c.model_copy(update={"echeance": echeance, "etat": etat, "appel": env.appel_id}))
    return sortie


def avenants(marche: dict, a_la_date: date) -> list[AlerteAvenant]:
    """A-BF13 : un avenant qui demande un avis ou une approbation préalable n'est pas mis en œuvre sans lui."""
    sortie = []
    for i, a in enumerate(marche.get("avenants") or []):
        if not a.get("avis_prealable_requis"):
            continue
        obtenu = _valeur(marche, f"avenants[{i}].avis_obtenu_le")
        prevue = _valeur(marche, f"avenants[{i}].mise_en_oeuvre_prevue_le")
        if obtenu is not None and (prevue is None or obtenu <= prevue):
            sortie.append(AlerteAvenant(numero=a["numero"], chemin=f"avenants[{i}]", niveau="ok",
                                        libelle="avis préalable obtenu avant la mise en œuvre"))
        elif prevue is not None and prevue <= a_la_date:
            sortie.append(AlerteAvenant(numero=a["numero"], chemin=f"avenants[{i}]", niveau="depassement",
                                        libelle="mise en œuvre prévue atteinte SANS l'avis préalable requis : "
                                                "à arrêter ou à régulariser par la personne habilitée"))
        else:
            sortie.append(AlerteAvenant(numero=a["numero"], chemin=f"avenants[{i}]", niveau="alerte",
                                        libelle="avis préalable requis et non obtenu : ne pas mettre en œuvre "
                                                "avant l'avis"))
    return sortie
