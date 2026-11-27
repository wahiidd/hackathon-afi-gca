"""Contrats de données communs à Afifa et Afif (docs/architecture.md §4.3).

Exigences servies :
- D-BNF1 : un chiffre n'entre dans une réponse que par une EnveloppeOutil (résultat d'un outil de la plateforme),
  avec ses sources datées ; le vérificateur (branche B03) en tire des Fait ;
- A-BF02 et règle 2 de CLAUDE.md : chaque fait est cité avec sa source et sa date ; un passage non vérifié
  porte la mention « à vérifier sur l'original ».

Les champs en anglais viennent tels quels de la plateforme ; les champs en français sont les nôtres.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

MENTION_A_VERIFIER = "à vérifier sur l'original"


class _DeLaPlateforme(BaseModel):
    """Un objet reçu de la plateforme : un champ ajouté plus tard par la plateforme est ignoré, pas une erreur."""
    model_config = ConfigDict(extra="ignore")


# ---------------------------------------------------------------- résultats d'outils (/tools/<nom>)

class SourceOutil(_DeLaPlateforme):
    """D'où vient un résultat d'outil, et quand cette source a été rafraîchie."""
    source_id: str = Field(min_length=1)
    last_success: datetime | None = None
    data_as_of: datetime | None = None
    state: str


class EnveloppeOutil(_DeLaPlateforme):
    """Le résultat d'un outil : la seule porte d'entrée des chiffres dans une réponse (D-BNF1)."""
    tool: str
    data: Any
    sources: list[SourceOutil] = Field(min_length=1)      # un résultat sans source ne peut pas être cité
    notes: list[str] = []                                 # à transmettre à l'utilisateur (règle 2)
    # Ajoutés par notre client :
    params: dict[str, Any] = {}
    appel_id: str = ""
    recu_le: datetime | None = None


# ---------------------------------------------------------------- passages à citer (/search)

class Passage(_DeLaPlateforme):
    """Un passage de texte à expliquer et à citer. Il ne donne jamais un chiffre : si `tool` est renseigné,
    les chiffres viennent de cet outil (AGENTS.md §5)."""
    id: int
    doc_kind: str
    doc_ref: str | None = None
    category: str | None = None
    lang: str | None = None
    text: str
    title: str | None = None
    citation: str
    url: str | None = None
    as_of: datetime | None = None
    verified: bool | None = None
    code_zone: str | None = None
    page: int | str | None = None
    tool: str | None = None
    # A-BF02, A-BF17 (Q15) : version du texte juridique cité, telle que la plateforme la donne ; None = inconnue.
    # Jamais `stored_revision` (numéro de notre copie, pas une version du texte), volontairement non repris ici.
    legal_version: str | None = None
    in_force_from: str | None = None

    @property
    def a_verifier(self) -> bool:
        return self.verified is not True


class Citation(BaseModel):
    """Une source citée dans une réponse : texte de la citation, lien, date et état de vérification."""
    citation: str
    url: str | None = None
    date: datetime | None = None
    # True : vérifié ; False : à vérifier sur l'original ; None : la source ne se prononce pas
    # (cas d'un résultat d'outil : c'est le champ `verified` de ses données qui le dit, lu par le vérificateur, B03).
    verifie: bool | None = None
    origine: str                                          # « passage:<id> » ou « outil:<nom>:<source_id> »
    source_a_jour: bool = True                            # False : la source est en panne ou périmée (/freshness)
    rang: int | None = None                               # Afif (A-BF03) : rang de la source (legal.texts.rank)
    article: str | None = None                            # A-BF02 : article cité
    version: str | None = None                            # A-BF02 : version du texte applicable

    def mention(self) -> str | None:
        """« à vérifier sur l'original » si la source est marquée non vérifiée, sinon rien."""
        return MENTION_A_VERIFIER if self.verifie is False else None

    @classmethod
    def depuis_passage(cls, passage: Passage) -> Citation:
        # Un passage sans état de vérification est traité comme non vérifié.
        return cls(citation=passage.citation, url=passage.url, date=passage.as_of,
                   verifie=passage.verified is True, origine=f"passage:{passage.id}")

    @classmethod
    def depuis_source_outil(cls, source: SourceOutil, outil: str) -> Citation:
        return cls(citation=f"{source.source_id} (outil {outil})", date=source.data_as_of or source.last_success,
                   verifie=None, origine=f"outil:{outil}:{source.source_id}", source_a_jour=source.state == "ok")


# ---------------------------------------------------------------- un chiffre prêt à citer (rempli par B03)

class Fait(BaseModel):
    """Un chiffre tiré d'une EnveloppeOutil, avec le chemin qui permet de le retrouver (D-BNF1)."""
    id: str                                               # « F1 », « F2 »…
    valeur: int | float | str
    unite: str | None = None
    libelle: str
    appel_id: str
    chemin: str                                           # où dans `data`, ex. « zones[0].price_m2 »
    source_id: str
    date: datetime | None = None
    verifie: bool | None = None
    entite: str | None = None                             # « zone:931208 », « lot:5135 », ou None (fait libre, Q30)


# ---------------------------------------------------------------- une réponse d'agent et son contrôle (B03)

class ReponseAgent(BaseModel):
    """Ce qu'un agent s'apprête à envoyer : texte final (étiquettes déjà remplies), faits, citations, notes."""
    texte: str
    faits: list[Fait] = []
    citations: list[Citation] = []
    notes: list[str] = []                                 # notes des outils, transmises à l'utilisateur
    source: str = "llm"                                   # llm | llm_secours | sans_ia | base_connaissances


class Verification(BaseModel):
    """Le verdict du vérificateur : la réponse ne sort que si ok est vrai (D-BNF1)."""
    ok: bool
    chiffres_controles: int = 0
    chiffres_rejetes: list[str] = []
    balises_rejetees: list[str] = []
    ecriture_ok: bool = True
    motifs: list[str] = []


# ---------------------------------------------------------------- état des sources et contrôles

class EtatSource(_DeLaPlateforme):
    """Une ligne de /freshness : quand une source a été lue, et dans quel état elle est."""
    source_id: str
    category: str | None = None
    kind: str | None = None
    trigger: str | None = None
    enabled: bool = True
    agents: list[str] = []
    last_success: datetime | None = None
    data_as_of: datetime | None = None
    last_failure: datetime | None = None
    last_error: str | None = None
    stale_after: float | None = None
    state: str

    @property
    def jamais_chargee(self) -> bool:
        return self.last_success is None

    @property
    def a_signaler(self) -> bool:
        """Vrai si la source n'est pas à jour : la réponse doit le dire (date ancienne, source en panne)."""
        return self.state != "ok"


class Controle(_DeLaPlateforme):
    """Une ligne de /checks : un contrôle des données, sa valeur attendue et le résultat."""
    id: str
    category: str | None = None
    severity: str | None = None
    description: str | None = None
    actual: Any = None
    op: str | None = None
    expected: Any = None
    ok: bool
