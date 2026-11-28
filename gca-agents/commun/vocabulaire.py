"""Le vocabulaire de la plateforme : chaque activité et ses libellés en fr, ar, en et arabizi ; chaque zone et ses noms.

Sert à la garde des arguments (décision Q31) : quand le LLM écrit une activité dans une autre langue que le
visiteur (« usine plastique » pour « مصنع بلاستيك »), on vérifie que le visiteur a bien écrit un libellé de la
même activité. Lu dans territory.activities et territory.labels avec le rôle en lecture seule afifa_ro
(AGENTS.md §5) ; ce rôle ne voit ni les propriétaires ni les contrats.

Les noms des zones (territory.public_zones, décision Q41) servent au même endroit : un nom de zone écrit comme
gouvernorat (« Menzel Chekir ») devient le détail de cette zone.

    vocabulaire = charger_vocabulaire()                   # depuis la base
    vocabulaire = Vocabulaire.depuis_fichier(chemin)      # depuis un instantané (tests)
"""
from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel

from commun.config import Config, charger_config


class Activite(BaseModel):
    code: str
    libelles: list[str]                       # tous les libellés, toutes langues (name_fr, name_ar, labels…)
    # B17 : synonymes venus de l'ontologie (de, tr, formes courantes) que la plateforme ne connaît pas ; on les
    # comprend, mais on envoie à la plateforme son libellé à elle (canonique : le nom français de l'activité)
    synonymes: list[str] = []
    canonique: str | None = None


class Zone(BaseModel):
    code: str
    noms: list[str]                           # nom français et nom arabe de la zone


class Lieu(BaseModel):
    cle: str
    noms: list[str]                           # le même lieu en fr, ar, en (territory.labels, kind = place)
    synonymes: list[str] = []                 # B17 : noms venus de l'ontologie (Karthago, Kartaca…) ; on envoie `cle`


class Vocabulaire(BaseModel):
    activites: list[Activite] = []
    zones: list[Zone] = []
    lieux: list[Lieu] = []

    def zone_nommee(self, valeur: str) -> str | None:
        """Le code de la zone dont un nom est exactement `valeur` (casse, accents et espaces ignorés)."""
        from commun.llm.garde_arguments import normaliser
        def forme(texte: str) -> str:
            return " ".join(normaliser(texte).split())
        v = forme(valeur)
        return next((z.code for z in self.zones if any(forme(n) == v for n in z.noms)), None) if v else None

    def activite_pour_la_plateforme(self, valeur: str) -> str:
        """B17 : `valeur` si la plateforme la connaît ; sinon le libellé canonique de l'activité dont `valeur` est un
        synonyme venu de l'ontologie (« Ölmühle » → « huilerie »). La plateforme renvoie 0 zone, sans note, pour une
        activité qu'elle ne connaît pas (campagne du 28/11)."""
        from commun.llm.garde_arguments import _dans, normaliser
        v = normaliser(valeur).strip()
        if not v or any(_dans(normaliser(l).strip(), v) or _dans(v, normaliser(l).strip())
                        for a in self.activites for l in a.libelles if normaliser(l).strip()):
            return valeur
        trouves = [(len(normaliser(t)), a) for a in self.activites if a.canonique for t in a.synonymes
                   if normaliser(t).strip() and (_dans(normaliser(t).strip(), v) or _dans(v, normaliser(t).strip()))]
        return max(trouves, key=lambda x: x[0])[1].canonique if trouves else valeur

    def lieu_pour_la_plateforme(self, valeur: str) -> str:
        """B17 : la clé du lieu (« Carthage ») quand `valeur` est un de ses noms venus de l'ontologie (« Karthago »)."""
        from commun.llm.garde_arguments import normaliser
        v = " ".join(normaliser(valeur).split())
        return next((l.cle for l in self.lieux if any(" ".join(normaliser(n).split()) == v for n in l.synonymes)),
                    valeur)

    @classmethod
    def depuis_fichier(cls, chemin: Path) -> Vocabulaire:
        return cls.model_validate_json(Path(chemin).read_text(encoding="utf-8"))


REQUETE = """
SELECT a.code, array_remove(array_agg(DISTINCT l.text) || ARRAY[a.name_fr, a.name_ar, a.name_en], NULL)
FROM territory.activities a LEFT JOIN territory.labels l ON l.kind = 'activity' AND l.key = a.code
GROUP BY a.code, a.name_fr, a.name_ar, a.name_en ORDER BY a.code
"""
REQUETE_LIEUX = """
SELECT key, array_agg(DISTINCT text) FROM territory.labels WHERE kind = 'place' GROUP BY key ORDER BY key
"""
REQUETE_ZONES = """
SELECT code_zone::text, array_remove(ARRAY[name_fr, name_ar], NULL) FROM territory.public_zones ORDER BY code_zone
"""


def charger_vocabulaire(config: Config | None = None, delai_s: int = 5) -> Vocabulaire:
    """Lit le vocabulaire dans la base de la plateforme. Lève une exception si la base est injoignable."""
    import psycopg

    config = config or charger_config()
    base, secret = config.services.base, config.secrets.afifa_ro_password
    if secret is None:
        raise RuntimeError("AFIFA_RO_PASSWORD manque dans .env (voir .env.example)")
    with psycopg.connect(host=base.hote, port=base.port, dbname=base.nom, user="afifa_ro",
                         password=secret.get_secret_value(), connect_timeout=delai_s) as connexion:
        lignes = connexion.execute(REQUETE).fetchall()
        zones = connexion.execute(REQUETE_ZONES).fetchall()
        lieux = connexion.execute(REQUETE_LIEUX).fetchall()
    return Vocabulaire(activites=[Activite(code=code, libelles=sorted(set(libelles))) for code, libelles in lignes],
                       zones=[Zone(code=code, noms=[n.strip() for n in noms if n and n.strip()]) for code, noms in zones],
                       lieux=[Lieu(cle=cle, noms=sorted({n.strip() for n in noms if n and n.strip()})) for cle, noms in lieux])
