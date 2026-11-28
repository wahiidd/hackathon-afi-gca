"""Le catalogue des 8 services de l'AFI (D-BF23, décision Q58) : donnees/afifa/services_afi.yaml, chargé et validé.

Une fiche devient une EnveloppeOutil « service_afi » : un outil interne, sans réseau, dont la source est la fiche
kb_qa de la base de connaissances de l'AFI et sa date de mise à jour. Les chiffres entrent ainsi par la même porte
que ceux des outils de la plateforme (TableFaits, étiquettes {F…}, vérificateur), comme le veut la règle 1.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, model_validator

from commun.contrats import EnveloppeOutil, SourceOutil

FICHIER = Path(__file__).resolve().parents[2] / "donnees" / "afifa" / "services_afi.yaml"
OUTIL = "service_afi"


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Chiffre(_Strict):
    valeur: int | float
    unite: str
    libelle: str
    fiche: int                                   # la fiche kb_qa où ce chiffre est écrit (test de dérive)


class Service(_Strict):
    code: str
    fiches: list[int]
    chiffres: dict[str, Chiffre] = {}
    nom: dict[str, str]
    choix: dict[str, str]                        # le bouton qui mène à ce service (fr, en, ar, de, tr, arabizi)
    mots: dict[str, list[str]]                   # les mots qui nomment ce service, dans les 8 langues
    conditions: dict[str, list[str]]
    pieces: dict[str, list[str]]
    frais: dict[str, str]
    depot: dict[str, str]


class Besoin(_Strict):
    services: list[str]
    question: dict[str, str]
    mots: dict[str, list[str]] = {}
    banque: dict[str, list[str]] = {}
    pret: dict[str, list[str]] = {}


class SourceFiches(_Strict):
    table: str
    source_id: str
    url: str
    mise_a_jour: date
    relu_le: date


class Catalogue(_Strict):
    source: SourceFiches
    services: list[Service]
    besoins: dict[str, Besoin]
    demarche: dict[str, list[str]]
    document: dict[str, list[str]]
    obtenir: dict[str, list[str]]
    exclus: dict[str, list[str]]
    textes: dict[str, Any]

    @model_validator(mode="after")
    def _services_connus(self) -> Catalogue:
        codes = {s.code for s in self.services}
        for nom, besoin in self.besoins.items():
            inconnus = set(besoin.services) - codes
            if inconnus:
                raise ValueError(f"besoin {nom} : services inconnus {inconnus}")
        return self

    def service(self, code: str) -> Service:
        return next(s for s in self.services if s.code == code)


@lru_cache(maxsize=4)
def charger_catalogue(chemin: Path = FICHIER) -> Catalogue:
    return Catalogue.model_validate(yaml.safe_load(chemin.read_text(encoding="utf-8")))


def citation(service: Service, catalogue: Catalogue) -> str:
    fiches = ", ".join(str(n) for n in service.fiches)
    return (f"Base de connaissances de l'AFI, fiche{'s' if len(service.fiches) > 1 else ''} kb_qa n° {fiches} "
            f"(site officiel de l'AFI, rubrique « Nos services »), mise à jour le "
            f"{catalogue.source.mise_a_jour:%d/%m/%Y}")


def enveloppe(service: Service, catalogue: Catalogue) -> EnveloppeOutil:
    """La fiche comme résultat d'outil : ses chiffres, ses numéros de fiche et sa source datée."""
    maj = datetime.combine(catalogue.source.mise_a_jour, datetime.min.time(), tzinfo=timezone.utc)
    return EnveloppeOutil(
        tool=OUTIL, params={"service": service.code},
        data={"service": service.code, "fiches": list(service.fiches),
              "chiffres": {nom: c.model_dump() for nom, c in service.chiffres.items()}},
        sources=[SourceOutil(source_id=f"{catalogue.source.source_id}:kb_qa:{'-'.join(map(str, service.fiches))}",
                             data_as_of=maj, last_success=maj, state="ok")])
