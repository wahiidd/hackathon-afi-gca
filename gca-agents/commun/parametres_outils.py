"""Paramètres des outils de la plateforme, typés et validés AVANT tout appel.

Pourquoi :
- décision Q26 : le LLM choisit lui-même les outils ; ses arguments passent par ces modèles, et un argument faux
  est refusé avec un message qu'on peut lui renvoyer (sans jamais atteindre la plateforme) ;
- ces mêmes modèles donnent le schéma JSON de chaque outil, au format de l'appel d'outils d'Ollama ;
- la plateforme répond « 500 » à certains paramètres mal typés (ex. min_area_m2=abc) : on ne lui en envoie pas.

Les noms et valeurs suivent exactement pipelines/core/tools.py de afi-data-platform (27/11/2026).
Les descriptions sont en français : ce sont elles que lit le LLM.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

CodeZone = str
MOTIF_CODE_ZONE = r"^\d{5,7}$"            # ex. « 931208 » ; « 88888 » a 5 chiffres, « 9310021 » en a 7


class _Parametres(BaseModel):
    model_config = ConfigDict(extra="forbid")   # un paramètre inconnu est refusé ici, pas par la plateforme


# ---------------------------------------------------------------- Afifa

class SearchZones(_Parametres):
    """Zones industrielles qui correspondent au projet : lots libres, prix, aides, distance, activité permise."""
    governorate: str | None = Field(None, description="Gouvernorat, en français ou en arabe (ex. Sfax, صفاقس)")
    activity: str | None = Field(None, description="Activité du projet, en mots (ex. usine plastique, huilerie)")
    min_area_m2: int | None = Field(None, ge=0, description="Surface minimale du lot, en m²")
    regional_dev: bool | None = Field(None, description="Seulement les zones de développement régional")
    only_available: bool | None = Field(None, description="Seulement les zones qui ont des lots libres")
    near: str | None = Field(None, description="Ville ou lieu nommé, pour trier par distance (ex. Carthage, Radès, Sfax) ; pas un type de lieu comme « port »")
    limit: int | None = Field(None, ge=1, le=50, description="Nombre de zones au plus")


class ScoreInputs(_Parametres):
    """Évalue un projet (activité + lieu) : entrées du score expliqué et zones alternatives ; utiliser pour une implantation ou une compatibilité."""
    activity: str = Field(min_length=1, description="Activité exprimée par le visiteur")
    place: str | None = Field(None, min_length=1, description="Lieu visé, ex. Carthage ; exclusif de code_zone")
    code_zone: CodeZone | None = Field(None, pattern=MOTIF_CODE_ZONE, description="Zone visée, exclusive de place")
    limit: int = Field(50, ge=1, le=50, description="Candidates à comparer, 50 pour inclure le développement régional")

    @model_validator(mode="after")
    def _une_cible(self):
        if bool(self.place) == bool(self.code_zone):
            raise ValueError("donner exactement un lieu ou un code_zone")
        return self


class ZoneDetails(_Parametres):
    """Une zone en détail : chiffres, lots libres (sans propriétaire), commodités, services proches, règles."""
    code_zone: CodeZone = Field(pattern=MOTIF_CODE_ZONE, description="Code de la zone (ex. 931208)")


class ZoneRules(_Parametres):
    """Règles du cahier des charges de la zone (interdictions, délais, urbanisme), avec article et page."""
    code_zone: CodeZone = Field(pattern=MOTIF_CODE_ZONE, description="Code de la zone")
    activity: str | None = Field(None, description="Activité à contrôler : est-elle interdite dans cette zone ?")


class ExchangeRate(_Parametres):
    """Cours moyen de la BCT d'une devise en dinars ; conversion indicative, jamais un engagement de prix."""
    currency: str | None = Field(None, pattern=r"^[A-Z]{3}$", description="Code de la devise (EUR, USD…)")
    amount_tnd: float | None = Field(None, ge=0, description="Montant en dinars à convertir")
    kind: Literal["interbank_avg", "manual_change"] | None = Field(None, description="Type de cours")


# ---------------------------------------------------------------- Afifa et Afif

class JortWatch(_Parametres):
    """Textes récents du JORT repérés par la veille (titres et état d'extraction ; pas une recherche exhaustive)."""
    topic: Literal["procurement", "industrial_land", "investment", "regional_development", "industry"] | None = Field(
        None, description="Thème de veille")
    limit: int | None = Field(None, ge=1, le=100, description="Nombre de textes au plus")


# ---------------------------------------------------------------- Afif

class OnmpWatch(_Parametres):
    """Veille du portail ONMP/HAICOP (A-ANX1) : ce qui est apparu ou a changé depuis une date."""
    since: str | None = Field(None, pattern=r"^\d{4}-\d{2}-\d{2}$",
                              description="Depuis cette date, AAAA-MM-JJ (par défaut : il y a 7 jours)")
    kind: Literal["announcement", "tender", "award", "annual_plan_project", "legal_texts", "opinion",
                  "exclusion_list", "guide", "faq", "page"] | None = Field(None, description="Rubrique du portail")
    limit: int | None = Field(None, ge=1, le=100, description="Nombre de publications au plus")


class ProcedureForAmount(_Parametres):
    """Article 50 : quelle procédure pour cet achat, selon la catégorie et le montant (règle fixe)."""
    category: Literal["works", "it_studies_supplies", "supplies_other", "studies_other"] = Field(
        description="Catégorie : travaux, études ou fournitures informatiques, autres fournitures, autres études")
    amount_tnd: float = Field(ge=0, description="Montant estimé en dinars")
    tax: Literal["HT", "TTC"] | None = Field(None, description="Le montant est-il HT ou TTC ?")


class TenderDeadlines(_Parametres):
    """Échéances des appels d'offres suivis : J0, J60, J90, J120, alerte J120 − 45, évaluation."""
    ref: str | None = Field(None, description="Référence de l'appel d'offres (ex. 01/2025)")
    row_no: int | None = Field(None, ge=1, description="Numéro de ligne dans le tableau de suivi")
    code_zone: CodeZone | None = Field(None, pattern=MOTIF_CODE_ZONE, description="Zone concernée")
    status: Literal["published", "under_evaluation", "awarded_awaiting_contract", "unsuccessful",
                    "not_started"] | None = Field(None, description="Étape de l'appel d'offres")
    with_alerts: bool | None = Field(None, description="Joindre les alertes ouvertes")


class LatePenalty(_Parametres):
    """Pénalité de retard = taux journalier × montant HT × jours, plafonnée à 5 % du montant définitif HT (projet)."""
    amount_ht: float = Field(ge=0, description="Montant du marché HT, en dinars")
    final_amount_ht: float = Field(ge=0, description="Montant définitif HT, en dinars")
    daily_rate: float | str = Field(description="Taux journalier du marché : 0.001 ou « 1/1000 »")
    days_late: int = Field(ge=0, description="Jours de retard")


class TunepsNotices(_Parametres):
    """Avis publics de l'AFI sur TUNEPS (appels d'offres et consultations), sans nom d'agent."""
    kind: Literal["bid", "consultation"] | None = Field(None, description="Appel d'offres (bid) ou consultation")
    ref: str | None = Field(None, description="Référence de l'avis")
    limit: int | None = Field(None, ge=1, le=100, description="Nombre d'avis au plus")


class Deadline(_Parametres):
    """Échéance d'un délai (légal, interne ou de zone) depuis la date de son événement déclencheur, calcul détaillé."""
    rule_id: str = Field(pattern=r"^[a-z0-9][a-z0-9:\-]{2,80}$",
                         description="Identifiant de la règle, tiré de deadline_rules (ex. deadline-art104-file)")
    trigger_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$",
                              description="Date de l'événement déclencheur, AAAA-MM-JJ")
    unit_override: Literal["calendar", "working"] | None = Field(
        None, description="Autre lecture d'une règle contestée : jours calendaires ou ouvrables")


class DeadlineRules(_Parametres):
    """Les règles de délais connues : identifiant, durée, unité, événement déclencheur, article, statut."""
    scope: str | None = Field(None, pattern=r"^(procurement|land|zone:\d{5,7})$",
                              description="procurement (marchés), land (foncier) ou zone:<code_zone>")


PARAMETRES: dict[str, type[_Parametres]] = {
    "search_zones": SearchZones,
    "score_inputs": ScoreInputs,
    "zone_details": ZoneDetails,
    "zone_rules": ZoneRules,
    "exchange_rate": ExchangeRate,
    "jort_watch": JortWatch,
    "procedure_for_amount": ProcedureForAmount,
    "onmp_watch": OnmpWatch,              # PR-P3 (A-ANX1), Afif
    "tender_deadlines": TenderDeadlines,
    "late_penalty": LatePenalty,
    "tuneps_notices": TunepsNotices,
    "deadline": Deadline,                 # PR-P5 (A-ANX2), partagé par Afif et Afifa
    "deadline_rules": DeadlineRules,
}
