"""D-BF15 : l'état de chaque source pour l'agent de l'AFI : dernière lecture, échec, relance.

Critère du cahier [01] : « une URL en panne est visible et sa relance fonctionne ». Les sources (sites officiels,
PDF, base de l'AFI) sont lues par la plateforme d'Aziz ; Afifa ne lit aucune URL elle-même (décision Q10). Ce module
met en forme `/freshness`, `/jobs` et `/checks` de la plateforme, et la relance passe par `POST /run/<source>`.
Une erreur de lecture est montrée sur sa première ligne seulement (pas la pile d'appels).
"""
from __future__ import annotations

import re
import threading
from collections.abc import Callable
from datetime import datetime, timezone, timedelta
from typing import Literal

from pydantic import BaseModel

from commun.contrats import Controle, EtatSource

Etat = Literal["a_jour", "echec_derniere_lecture", "perimee", "jamais_lue", "desactivee"]
LIBELLES: dict[str, str] = {
    "a_jour": "à jour",
    "echec_derniere_lecture": "dernière lecture en échec (la version précédente reste utilisée)",
    "perimee": "périmée (pas relue à temps)",
    "jamais_lue": "jamais lue",
    "desactivee": "désactivée",
}
ORDRE = ["echec_derniere_lecture", "perimee", "jamais_lue", "desactivee", "a_jour"]   # le plus urgent d'abord


class Relance(BaseModel):
    """Une relance demandée depuis le back-office : la plateforme relit la source en arrière-plan (cela peut
    prendre plusieurs minutes quand un site ne répond pas : 28/11, afi_map > 120 s)."""
    demandee_le: datetime
    statut: Literal["en_cours", "terminee", "echec"]
    terminee_le: datetime | None = None
    message: str | None = None


class Source(BaseModel):
    id: str
    categorie: str | None
    etat: Etat
    etat_libelle: str
    derniere_lecture: datetime | None
    donnees_du: datetime | None
    dernier_echec: datetime | None
    erreur: str | None                 # première ligne du dernier message d'erreur
    prochaine_lecture: str | None      # planification de la plateforme (/jobs)
    declencheur: str | None            # ex. « cron: 0 3 * * mon », « event »
    agents: list[str]
    relancable: bool
    relance: Relance | None = None     # la dernière relance demandée depuis le back-office


class ControleDonnees(BaseModel):
    id: str
    description: str | None
    gravite: str | None
    attendu: object | None
    constate: object | None


class TableauSources(BaseModel):
    genere_le: datetime
    resume: dict[str, int]             # état → nombre de sources
    sources: list[Source]
    controles_en_echec: list[ControleDonnees]


class ResultatRelance(BaseModel):
    source: str
    relance: Relance
    message: str


def etat(e: EtatSource) -> Etat:
    texte = (e.state or "").lower()
    if not e.enabled:
        return "desactivee"
    if e.last_success is None:
        return "jamais_lue"
    if "fail" in texte or (e.last_failure is not None and e.last_failure > e.last_success):
        return "echec_derniere_lecture"
    if "stale" in texte or "perim" in texte:
        return "perimee"
    return "a_jour"


def _premiere_ligne(erreur: str | None) -> str | None:
    if not erreur:
        return None
    ligne = erreur.strip().splitlines()[0]
    return ligne if len(ligne) <= 240 else ligne[:237] + "…"


def source(e: EtatSource, taches: dict[str, str], relances: dict[str, Relance] | None = None) -> Source:
    x = etat(e)
    return Source(id=e.source_id, categorie=e.category, etat=x, etat_libelle=LIBELLES[x],
                  derniere_lecture=e.last_success, donnees_du=e.data_as_of, dernier_echec=e.last_failure,
                  erreur=_premiere_ligne(e.last_error), prochaine_lecture=taches.get(e.source_id),
                  declencheur=e.trigger, agents=list(e.agents), relancable=e.enabled,
                  relance=rapprocher((relances or {}).get(e.source_id), e))


ATTENTE_MAX = timedelta(minutes=15)


def rapprocher(r: Relance | None, e: EtatSource, maintenant: datetime | None = None) -> Relance | None:
    """La relance telle que la plateforme l'a vraiment vécue. L'appel `POST /run/<source>` attend 120 s au plus :
    une source longue (site lent, PDF) dépassait ce délai et l'espace agent affichait « échec : ReadTimeout » alors
    que la plateforme finissait la lecture avec succès (essai de Wahid du 29/11, afi_auctions). On se fie donc à
    /freshness : une lecture réussie ou un échec daté après la demande l'emportent ; sinon la relance reste en cours
    (l'espace agent relit l'état toutes les 5 s), au plus ATTENTE_MAX."""
    if r is None or r.statut == "terminee":
        return r
    if r.statut == "echec" and not re.search(r"timeout|timed out", r.message or "", re.IGNORECASE):
        return r                                                           # un vrai refus de la plateforme
    def apres(d: datetime | None) -> bool:
        return d is not None and (d if d.tzinfo else d.replace(tzinfo=timezone.utc)) >= r.demandee_le
    if apres(e.last_success):
        return Relance(demandee_le=r.demandee_le, statut="terminee", terminee_le=e.last_success,
                       message="lecture réussie")
    if apres(e.last_failure):
        return Relance(demandee_le=r.demandee_le, statut="echec", terminee_le=e.last_failure,
                       message=_premiere_ligne(e.last_error) or "échec de la lecture")
    if (maintenant or datetime.now(timezone.utc)) - r.demandee_le > ATTENTE_MAX:
        return Relance(demandee_le=r.demandee_le, statut="echec", terminee_le=r.terminee_le,
                       message="la plateforme n'a pas terminé la lecture en 15 minutes")
    return Relance(demandee_le=r.demandee_le, statut="en_cours",
                   message="la plateforme lit encore la source (lecture longue)")


def tableau(etats: list[EtatSource], taches: dict[str, str], controles: list[Controle],
            agent: str | None = "afifa", relances: dict[str, Relance] | None = None) -> TableauSources:
    """Les sources (celles de l'agent, ou toutes si agent=None), les plus urgentes d'abord, et les contrôles
    de données en échec."""
    choisies = [e for e in etats if agent is None or not e.agents or agent in e.agents]
    sources = sorted((source(e, taches, relances) for e in choisies), key=lambda s: (ORDRE.index(s.etat), s.id))
    resume = {x: sum(s.etat == x for s in sources) for x in ORDRE}
    echecs = [ControleDonnees(id=c.id, description=getattr(c, "description", None),
                              gravite=getattr(c, "severity", None), attendu=getattr(c, "expected", None),
                              constate=getattr(c, "actual", None)) for c in controles if not c.ok]
    return TableauSources(genere_le=datetime.now(timezone.utc), resume=resume, sources=sources,
                          controles_en_echec=echecs)


class SuiviRelances:
    """Les relances demandées, exécutées chacune dans un fil à part ; une seule à la fois par source."""
    def __init__(self):
        self._relances: dict[str, Relance] = {}
        self._verrou = threading.Lock()

    def etat(self) -> dict[str, Relance]:
        with self._verrou:
            return dict(self._relances)

    def demander(self, source_id: str, relancer: Callable[[str], dict], attendre: bool = False) -> Relance:
        with self._verrou:
            deja = self._relances.get(source_id)
            if deja is not None and deja.statut == "en_cours":
                return deja
            r = Relance(demandee_le=datetime.now(timezone.utc), statut="en_cours")
            self._relances[source_id] = r

        def executer():
            try:
                reponse = relancer(source_id)
                fin = Relance(demandee_le=r.demandee_le, statut="terminee", terminee_le=datetime.now(timezone.utc),
                              message=_premiere_ligne(str(reponse.get("status") or reponse.get("error") or "terminée")))
            except Exception as e:                                         # noqa: BLE001 - montré à l'agent de l'AFI
                fin = Relance(demandee_le=r.demandee_le, statut="echec", terminee_le=datetime.now(timezone.utc),
                              message=_premiere_ligne(f"{type(e).__name__}: {e}"))
            with self._verrou:
                self._relances[source_id] = fin
        fil = threading.Thread(target=executer, daemon=True, name=f"relance-{source_id}")
        fil.start()
        if attendre:
            fil.join()
        return r
