"""Les données de l'AFI dont l'ontologie part (D-BF16) : lues dans la base avec le rôle en lecture seule afifa_ro.

Le cahier [01] (IV.5) : « l'ontologie part des données déjà présentes dans l'application ; les prix, statuts et
disponibilités restent lus dans la base de l'AFI : le graphe garde seulement le lien vers le lot ». On ne lit donc
ici que des identifiants, des noms et des liens : aucun prix, aucune surface, aucun statut, aucun propriétaire.

    instantane = Instantane.depuis_base()                 # la base de la plateforme (afifa_ro)
    instantane = Instantane.depuis_fichier(chemin)        # un instantané enregistré (tests, CI sans base)
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel

from commun.config import Config, charger_config

REQUETES = {
    "zones": "SELECT code_zone::text, name_fr, name_ar, gouv_id, coalesce(regional_dev, false), "
             "coalesce(has_zone_spec, false) FROM territory.public_zones ORDER BY code_zone",
    "gouvernorats": "SELECT DISTINCT gouv_id, governorate_fr, governorate_ar, governorate_en "
                    "FROM territory.zone_governorates WHERE gouv_id IS NOT NULL ORDER BY gouv_id",
    "lieux": "SELECT name_fr, name_ar, name_en, kind, afi_gouv_id FROM territory.places ORDER BY kind, name_fr",
    "activites": "SELECT code, name_fr, name_ar, name_en, sector, ban_category FROM territory.activities ORDER BY code",
    "libelles": "SELECT kind, key, lang, text FROM territory.labels WHERE kind IN "
                "('activity', 'aid', 'ban_category', 'place', 'procedure_step', 'zone') ORDER BY kind, key, lang, text",
    "synonymes": "SELECT DISTINCT concept_kind, concept_key, lang, term FROM knowledge.synonyms "
                 "WHERE concept_kind IN ('activity', 'place') ORDER BY 1, 2, 3, 4",
    "commodites": "SELECT DISTINCT code_zone::text, com_id FROM territory.amenities WHERE com_id IS NOT NULL "
                  "AND coalesce(nullif(trim(label_fr), ''), nullif(trim(value_text), '')) IS NOT NULL ORDER BY 1, 2",
    # B20 : distance à l'aéroport, au port, à la gare, à l'autoroute (« 35 km ») : sert à décider « proche » ;
    # la distance n'entre pas dans le graphe
    "distances": "SELECT code_zone::text, com_id, value_text FROM territory.amenities WHERE com_id IN (1, 2, 3, 4) "
                 "AND value_text ~ '[0-9]' ORDER BY 1, 2",
    "services_proches": "SELECT DISTINCT code_zone::text, category FROM territory.services ORDER BY 1, 2",
    "lots": "SELECT lot_id, code_zone::text, lot_num, nullif(trim(project_sector), '') FROM territory.public_lots "
            "ORDER BY lot_id",
}


def kilometres(texte: str | None) -> float | None:
    """« 35 km » → 35.0 ; « 1,5 km » → 1.5 ; autre chose (« 4 bar ») → None."""
    import re
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*km", texte or "", re.IGNORECASE)
    return float(m.group(1).replace(",", ".")) if m else None


class ZoneI(BaseModel):
    code: str
    nom_fr: str | None
    nom_ar: str | None
    gouv_id: int | None
    developpement_regional: bool
    cahier_de_zone: bool


class GouvernoratI(BaseModel):
    id: int
    fr: str
    ar: str
    en: str


class LieuI(BaseModel):
    fr: str
    ar: str | None
    en: str | None
    sorte: str                  # « governorate » ou « town »
    gouv_id: int | None


class ActiviteI(BaseModel):
    code: str
    fr: str
    ar: str | None
    en: str | None
    secteur: str | None
    categorie: str | None       # catégorie d'interdiction des cahiers de zone


class Libelle(BaseModel):
    sorte: str
    cle: str
    langue: str                 # fr, ar, en, arabizi (étiquette de la plateforme)
    texte: str


class LotI(BaseModel):
    id: int
    zone: str
    numero: str | None
    secteur_projet: str | None  # le secteur seulement (règle 4) ; jamais l'occupant


class Instantane(BaseModel):
    lu_le: datetime
    origine: str                # « base afi (afifa_ro) » ou le chemin du fichier
    zones: list[ZoneI]
    gouvernorats: list[GouvernoratI]
    lieux: list[LieuI]
    activites: list[ActiviteI]
    libelles: list[Libelle]
    synonymes: list[Libelle]
    commodites: list[tuple[str, int]]          # (zone, catégorie de commodité)
    distances: list[tuple[str, int, float]] = []   # B20 : (zone, catégorie, km) ; seulement pour décider « proche »
    services_proches: list[tuple[str, str]]    # (zone, catégorie OSM)
    lots: list[LotI]

    @classmethod
    def depuis_fichier(cls, chemin: Path) -> Instantane:
        return cls.model_validate_json(Path(chemin).read_text(encoding="utf-8"))

    def enregistrer(self, chemin: Path) -> None:
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_text(self.model_dump_json(indent=1), encoding="utf-8")

    @classmethod
    def depuis_base(cls, config: Config | None = None, delai_s: int = 10) -> Instantane:
        import psycopg
        config = config or charger_config()
        base, secret = config.services.base, config.secrets.afifa_ro_password
        if secret is None:
            raise RuntimeError("mot de passe afifa_ro absent (.env)")
        with psycopg.connect(host=base.hote, port=base.port, dbname=base.nom, user="afifa_ro",
                             password=secret.get_secret_value(), connect_timeout=delai_s) as c:
            r = {nom: c.execute(sql).fetchall() for nom, sql in REQUETES.items()}
        return cls(
            lu_le=datetime.now(timezone.utc), origine="base afi (afifa_ro)",
            zones=[ZoneI(code=z[0], nom_fr=z[1], nom_ar=z[2], gouv_id=z[3], developpement_regional=z[4],
                         cahier_de_zone=z[5]) for z in r["zones"]],
            gouvernorats=[GouvernoratI(id=g[0], fr=g[1], ar=g[2], en=g[3]) for g in r["gouvernorats"]],
            lieux=[LieuI(fr=p[0], ar=p[1], en=p[2], sorte=p[3], gouv_id=p[4]) for p in r["lieux"]],
            activites=[ActiviteI(code=a[0], fr=a[1], ar=a[2], en=a[3], secteur=a[4], categorie=a[5])
                       for a in r["activites"]],
            libelles=[Libelle(sorte=l[0], cle=l[1], langue=l[2], texte=l[3]) for l in r["libelles"]],
            synonymes=[Libelle(sorte=s[0], cle=s[1], langue=s[2], texte=s[3]) for s in r["synonymes"]],
            commodites=[(c_[0], c_[1]) for c_ in r["commodites"]],
            distances=[(d[0], d[1], km) for d in r["distances"] if (km := kilometres(d[2])) is not None],
            services_proches=[(s[0], s[1]) for s in r["services_proches"]],
            lots=[LotI(id=l[0], zone=l[1], numero=l[2], secteur_projet=l[3]) for l in r["lots"]])
