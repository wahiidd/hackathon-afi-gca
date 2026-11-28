"""Journal d'audit d'Afif (B38, A-SEC, A-REC « test d'audit » : « toute réponse, source consultée, échéance calculée,
correction et validation humaine doit être horodatée et conservée »).

    journal = JournalAudit(Path("var/afif/audit.db"))
    journal.ecrire_reponse(tour, reponse, profil="agent_marches")      # appelé par Afif._reponse, pour CHAQUE réponse
    journal.lire(limite=20)                                             # GET /afif/journal

Décision Q82 :
- un fichier SQLite local (`var/afif/audit.db`, hors de Git), **en ajout seul** : deux déclencheurs SQL refusent
  toute modification et toute suppression ; une correction ou un signalement est une NOUVELLE ligne ;
- chaque ligne : horodatage UTC, `log_id` de la réponse, profil (agent des marchés, Direction Générale, ou
  « non_identifie »), langue, question ANONYMISÉE (commun/anonymiser.py : courriel, téléphone, CIN, nom présenté),
  chemin suivi (garde, aiguillage, chemin typé, LLM), outils appelés avec leurs paramètres et leurs sources datées,
  citations, type de réponse, texte de la réponse, éléments « PROJET À VALIDER », action bloquée, vérification ;
- chaque échéance calculée garde la règle, le déclencheur, la date de situation, l'échéance et la VERSION de la règle
  utilisée (A-ANX2) : un recalcul est une nouvelle ligne, jamais une mise à jour ; `lire(regle=…)` rend l'historique ;
- aucune donnée personnelle au-delà du profil ; rien n'est envoyé hors de la machine ;
- une panne du journal ne bloque jamais la réponse (elle est consignée dans le journal Python).
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from contextvars import ContextVar
from datetime import date, datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel

from commun.anonymiser import anonymiser

if TYPE_CHECKING:
    from afif.communication.contrat import ReponseAfif
    from afif.graphe.pipeline import Tour
    from commun.contrats import EnveloppeOutil

FICHIER_PAR_DEFAUT = Path(__file__).resolve().parents[1] / "var" / "afif" / "audit.db"
PROFIL_INCONNU = "non_identifie"
# Profil de la requête HTTP en cours (en-tête X-Afif-Profil), posé par le middleware de l'API d'Afif
profil_courant: ContextVar[str] = ContextVar("profil_afif", default=PROFIL_INCONNU)
MARQUES_PROJET = ("PROJET À VALIDER", "مشروع للمصادقة")
OUTILS_ECHEANCE = ("deadline", "deadline_referentiel")

SCHEMA = """
CREATE TABLE IF NOT EXISTS evenements (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    horodatage       TEXT NOT NULL,
    sorte            TEXT NOT NULL CHECK (sorte IN ('reponse', 'signalement')),
    log_id           TEXT NOT NULL,
    profil           TEXT NOT NULL,
    session_id       TEXT,
    langue           TEXT,
    question         TEXT,
    route            TEXT,
    type_demande     TEXT,
    source           TEXT,
    outils           TEXT NOT NULL DEFAULT '[]',
    citations        TEXT NOT NULL DEFAULT '[]',
    reponse          TEXT,
    projet_a_valider INTEGER,
    elements_projet  TEXT NOT NULL DEFAULT '[]',
    action_reservee  TEXT,
    verification     TEXT,
    durees_ms        TEXT,
    motif            TEXT
);
CREATE INDEX IF NOT EXISTS evenements_log_id ON evenements (log_id);
CREATE TRIGGER IF NOT EXISTS evenements_sans_modification BEFORE UPDATE ON evenements
BEGIN SELECT RAISE(ABORT, 'journal d''audit en ajout seul : aucune modification'); END;
CREATE TRIGGER IF NOT EXISTS evenements_sans_suppression BEFORE DELETE ON evenements
BEGIN SELECT RAISE(ABORT, 'journal d''audit en ajout seul : aucune suppression'); END;
"""
JSON_COLONNES = {"outils", "citations", "elements_projet", "verification", "durees_ms"}


class LigneAudit(BaseModel):
    id: int
    horodatage: datetime
    sorte: str
    log_id: str
    profil: str
    session_id: str | None = None
    langue: str | None = None
    question: str | None = None
    route: str | None = None
    type_demande: str | None = None
    source: str | None = None
    outils: list[dict[str, Any]] = []
    citations: list[dict[str, Any]] = []
    reponse: str | None = None
    projet_a_valider: bool | None = None
    elements_projet: list[str] = []
    action_reservee: str | None = None
    verification: dict[str, Any] | None = None
    durees_ms: dict[str, float] | None = None
    motif: str | None = None


def _json(valeur: Any) -> str:
    return json.dumps(valeur, ensure_ascii=False, default=str)


def elements_projet(texte: str) -> list[str]:
    """Les lignes de la réponse marquées « PROJET À VALIDER » (en français ou en arabe)."""
    return [ligne.strip(" -•") for ligne in texte.splitlines() if any(m in ligne for m in MARQUES_PROJET)]


def calcul_echeance(enveloppe: EnveloppeOutil, a_la_date: date | None) -> dict[str, Any]:
    """Ce que le journal garde d'une échéance (A-ANX2) : le calcul et la version de la règle qui l'a donné.

    L'empreinte résume le texte de la règle (résumé, article, document, durée, unité, sens, statut, bornes) : elle
    change dès que la règle change, dans le référentiel YAML comme dans la plateforme."""
    d = enveloppe.data or {}
    regle = d.get("rule") or {}
    bornes = d.get("rule_version") or {}                      # référentiel YAML seulement
    version = {"duree": d.get("duration"), "unite": d.get("rule_unit") or d.get("unit"), "sens": d.get("direction"),
               "statut": d.get("status"), "article": regle.get("article"), "document": regle.get("document"),
               "date_document": regle.get("document_date"), "valide_du": bornes.get("valide_du"),
               "valide_au": bornes.get("valide_au")}
    texte = _json([version, regle.get("summary"), regle.get("params")])
    version["empreinte"] = hashlib.sha256(texte.encode("utf-8")).hexdigest()[:12]
    return {"regle": d.get("rule_id"), "declencheur": d.get("trigger_date"), "unite_calculee": d.get("unit"),
            "echeance": d.get("due_date"), "a_la_date": a_la_date.isoformat() if a_la_date else None,
            "version": version}


class JournalAudit:
    def __init__(self, fichier: Path = FICHIER_PAR_DEFAUT):
        self.fichier = Path(fichier)
        self.fichier.parent.mkdir(parents=True, exist_ok=True)
        with self._connexion() as c:
            c.executescript(SCHEMA)

    def _connexion(self) -> sqlite3.Connection:
        connexion = sqlite3.connect(self.fichier, timeout=5)
        connexion.row_factory = sqlite3.Row
        return connexion

    def _ajouter(self, **valeurs: Any) -> int:
        valeurs.setdefault("horodatage", datetime.now(timezone.utc).isoformat())
        cles = ", ".join(valeurs)
        with self._connexion() as c:
            curseur = c.execute(f"INSERT INTO evenements ({cles}) VALUES ({', '.join('?' * len(valeurs))})",
                                [(_json(v) if k in JSON_COLONNES else v) for k, v in valeurs.items()])
            return int(curseur.lastrowid)

    def ecrire_reponse(self, tour: Tour, reponse: ReponseAfif, profil: str) -> int:
        outils = [{"outil": e.tool, "params": e.params, "appel_id": e.appel_id,
                   "sources": [{"source_id": s.source_id, "date": s.data_as_of or s.last_success, "etat": s.state}
                               for s in e.sources], "notes": e.notes,
                   **({"calcul": calcul_echeance(e, tour.a_la_date)} if e.tool in OUTILS_ECHEANCE else {})}
                  for e in tour.enveloppes]
        echecs = [n for n in tour.outils_appeles if n not in {e.tool for e in tour.enveloppes}]
        if echecs:
            outils.append({"outil": "appels_sans_resultat", "noms": echecs})
        return self._ajouter(
            sorte="reponse", log_id=reponse.log_id, profil=profil, session_id=tour.requete.session_id,
            langue=reponse.langue, question=anonymiser(tour.requete.message), route=tour.route,
            type_demande=reponse.type_demande, source=reponse.source, outils=outils,
            citations=[c.model_dump(mode="json") for c in reponse.citations], reponse=reponse.message,
            projet_a_valider=int(reponse.projet_a_valider), elements_projet=elements_projet(reponse.message),
            action_reservee=reponse.action_reservee, verification=reponse.verification.model_dump(),
            durees_ms=reponse.durees_ms)

    def signaler(self, log_id: str, motif: str, profil: str) -> int | None:
        """« Signaler une réponse erronée » (A-SEC) : une ligne de plus, la réponse d'origine reste intacte."""
        if not self.lire(log_id=log_id, limite=1):
            return None
        return self._ajouter(sorte="signalement", log_id=log_id, profil=profil, motif=anonymiser(motif))

    def lire(self, *, limite: int = 50, log_id: str | None = None, profil: str | None = None,
             type_demande: str | None = None, sorte: str | None = None, regle: str | None = None
             ) -> list[LigneAudit]:
        filtres, valeurs = [], []
        for colonne, valeur in (("log_id", log_id), ("profil", profil), ("type_demande", type_demande),
                                ("sorte", sorte)):
            if valeur is not None:
                filtres.append(f"{colonne} = ?")
                valeurs.append(valeur)
        if regle is not None:                      # A-ANX2 : l'historique des calculs d'une règle (anciennes lignes comprises)
            filtres.append("EXISTS (SELECT 1 FROM json_each(evenements.outils) AS o WHERE "
                           f"json_extract(o.value, '$.outil') IN ({', '.join('?' * len(OUTILS_ECHEANCE))}) "
                           "AND json_extract(o.value, '$.params.rule_id') = ?)")
            valeurs += [*OUTILS_ECHEANCE, regle]
        where = f"WHERE {' AND '.join(filtres)}" if filtres else ""
        with self._connexion() as c:
            lignes = c.execute(f"SELECT * FROM evenements {where} ORDER BY id DESC LIMIT ?",
                               [*valeurs, limite]).fetchall()
        return [LigneAudit.model_validate({k: (json.loads(r[k]) if k in JSON_COLONNES and r[k] else r[k])
                                           for k in r.keys()}) for r in lignes]
