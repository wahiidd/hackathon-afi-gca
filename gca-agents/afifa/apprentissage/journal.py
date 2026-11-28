"""D-BF18 : repérer les questions mal comprises. D-BNF16 : anonymisées avant d'être gardées.

À la fin de chaque tour, Afifa note la question si elle a été mal comprise : aucun outil de données appelé (ni
service de l'AFI), ou réponse de repli sans IA. On garde la question anonymisée, sa langue, les signaux et une
empreinte de la conversation (jamais l'identifiant lui-même) : un ajout exige plusieurs conversations distinctes
(D-BNF18). Sans identifiant de conversation, la question compte pour une conversation « inconnue », qui ne suffit
jamais à elle seule. Le journal est dans var/ (ignoré par Git).
"""
from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel

from commun.anonymiser import anonymiser

RACINE = Path(__file__).resolve().parents[2]
DOSSIER = RACINE / "var" / "apprentissage"
QUESTIONS = DOSSIER / "questions.jsonl"
INTERNES = {"orienter_vers_afi", "poser_question_a_choix"}
SESSION_INCONNUE = "inconnue"


class Question(BaseModel):
    date: datetime
    session: str                 # empreinte de la conversation (12 caractères), ou « inconnue »
    langue: str
    question: str                # anonymisée
    signaux: list[str]


def empreinte(session_id: str | None) -> str:
    return hashlib.sha256(session_id.encode("utf-8")).hexdigest()[:12] if session_id else SESSION_INCONNUE


def signaux(message: str, appels: list, source: str, rejets: list, mots_inconnus: bool = False) -> list[str]:
    """Les raisons de croire que la question a été mal comprise ; vide si elle a été comprise.

    mots_inconnus : un mot absent du vocabulaire ressemble à un nom connu (« jkendouba ») ; la question peut être
    comprise en partie (la surface) et pourtant perdre son lieu (vraies questions du 28/11)."""
    s = ["mot_inconnu"] if mots_inconnus else []
    if len(re.findall(r"[^\W\d_]+", message)) < 2:              # « Bonjour », « AFI », « oui » : rien à apprendre
        return s
    if source != "base_connaissances" and not [n for n, _ in appels if n not in INTERNES]:
        s.append("aucun_outil")
    if source == "sans_ia":
        s.append("sans_ia")
    if s and rejets:
        s.append("refus")
    return s


def noter(message: str, session_id: str | None, langue: str, appels: list, source: str, rejets: list,
          connus: set[str] | None, chemin: Path = QUESTIONS, mots_inconnus: bool = False) -> Question | None:
    if not (sig := signaux(message, appels, source, rejets, mots_inconnus)):
        return None
    q = Question(date=datetime.now(timezone.utc), session=empreinte(session_id), langue=langue,
                 question=anonymiser(message, connus), signaux=sig)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("a", encoding="utf-8") as f:
        f.write(q.model_dump_json() + "\n")
    return q


def lire(chemin: Path = QUESTIONS) -> list[Question]:
    if not Path(chemin).exists():
        return []
    return [Question.model_validate_json(l) for l in Path(chemin).read_text(encoding="utf-8").splitlines() if l.strip()]
