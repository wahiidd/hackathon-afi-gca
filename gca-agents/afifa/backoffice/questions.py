"""D-BF12 (et D-UC15 côté données) : la liste, pour l'AFI, des questions mal comprises, d'abord en dialecte.

Critère du cahier [01] (BF12) : « liste exploitable pour enrichir la base de connaissances ». Sources, toutes déjà
anonymisées (D-BNF16) et locales (var/, hors de Git) :
- le journal de l'apprentissage (B19) : questions sans outil de données, en repli, ou avec un mot inconnu ;
- le journal des besoins hors liste (B14) : services que l'AFI ne propose pas.
Les questions qui se ressemblent (même langue, ressemblance ≥ 0,8) sont regroupées ; chaque groupe dit sa langue,
ses motifs, sa fréquence, ses dates, des exemples, et ce que l'apprentissage en a fait (publié, rejeté et pourquoi).
"""
from __future__ import annotations

import csv
import difflib
import io
import json
import re
from collections.abc import Iterable
from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel

from afifa.apprentissage.journal import Question
from afifa.apprentissage.registre import Registre

DIALECTES = ("tn", "dz", "ly")
MOTIFS = {"aucun_outil": "non comprise (aucune donnée cherchée)", "mot_inconnu": "mot inconnu proche d'un nom",
          "sans_ia": "réponse de secours", "refus": "réponse refusée par le contrôle",
          "service_hors_liste": "service que l'AFI ne propose pas"}
SEUIL_RESSEMBLANCE = 0.8


class Appris(BaseModel):
    id: str
    terme: str
    cible: str
    statut: str                    # publie, rejete, annule
    raison: str | None             # contrôles échoués d'un rejet


class Groupe(BaseModel):
    question: str                  # la question type (la plus fréquente du groupe)
    langue: str
    dialecte: bool
    motifs: list[str]
    motifs_libelles: list[str]
    nombre: int
    conversations: int
    premiere: datetime
    derniere: datetime
    exemples: list[str]
    apprentissage: list[Appris]


class ListeQuestions(BaseModel):
    genere_le: datetime
    total: int
    groupes_total: int
    par_langue: dict[str, int]
    groupes: list[Groupe]


class _Entree(BaseModel):
    date: datetime
    session: str | None
    langue: str
    question: str
    motifs: list[str]


def _forme(q: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", q.lower()).split())


def lire_besoins(chemin: Path) -> list[dict]:
    if not Path(chemin).exists():
        return []
    return [json.loads(l) for l in Path(chemin).read_text(encoding="utf-8").splitlines() if l.strip()]


def voulue_sans_donnees(q: Question) -> bool:
    """Une salutation, un merci, un au revoir ou une tentative d'injection : Afifa a répondu exprès sans chercher de
    données ; ce n'est pas une question mal comprise (essai de Wahid du 29/11 : « Ahla bik », « ya3tik essa7a »
    remplissaient la liste). Les questions hors sujet restent listées : elles peuvent révéler un besoin."""
    if set(q.signaux) != {"aucun_outil"}:
        return False
    from afifa.traitement import accueil, perimetre
    return accueil.lire(q.question) is not None or perimetre.injection(q.question)


def _entrees(questions: Iterable[Question], besoins: Iterable[dict]) -> list[_Entree]:
    e = [_Entree(date=q.date, session=q.session, langue=q.langue, question=q.question, motifs=list(q.signaux))
         for q in questions if not voulue_sans_donnees(q)]
    for b in besoins:
        date = datetime.strptime(b["date"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc) \
            if re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\dZ", b.get("date", "")) else datetime.fromisoformat(b["date"])
        e.append(_Entree(date=date, session=None, langue=b.get("langue", "fr"), question=b.get("question", ""),
                         motifs=[b.get("motif") or "service_hors_liste"]))
    return [x for x in e if x.question.strip()]


def lister(questions: Iterable[Question], besoins: Iterable[dict], registre: Registre | None = None,
           langue: str | None = None, dialectes_seulement: bool = False, depuis: datetime | None = None,
           limite: int = 200) -> ListeQuestions:
    entrees = [x for x in _entrees(questions, besoins)
               if (langue is None or x.langue == langue) and (not dialectes_seulement or x.langue in DIALECTES)
               and (depuis is None or x.date >= depuis)]
    groupes: list[list[_Entree]] = []
    for x in sorted(entrees, key=lambda x: x.date):
        f = _forme(x.question)
        cible = next((g for g in groupes if g[0].langue == x.langue and difflib.SequenceMatcher(
            None, f, _forme(g[0].question)).ratio() >= SEUIL_RESSEMBLANCE), None)
        if cible is None:
            groupes.append([x])
        else:
            cible.append(x)
    ajouts = registre.ajouts if registre is not None else []
    sortie = []
    for g in groupes:
        textes = [x.question for x in g]
        type_ = max(set(textes), key=textes.count)
        motifs = sorted({m for x in g for m in x.motifs})
        appris = [Appris(id=a.id, terme=a.terme, cible=a.cible.nom, statut=a.statut,
                         raison=", ".join(c.nom for c in a.controles if not c.ok) or None)
                  for a in ajouts if any(a.terme in _forme(t) for t in textes)]
        sortie.append(Groupe(
            question=type_, langue=g[0].langue, dialecte=g[0].langue in DIALECTES, motifs=motifs,
            motifs_libelles=[MOTIFS.get(m, m) for m in motifs], nombre=len(g),
            conversations=len({x.session for x in g if x.session and x.session != "inconnue"}),
            premiere=min(x.date for x in g), derniere=max(x.date for x in g),
            exemples=list(dict.fromkeys(textes))[:3], apprentissage=appris))
    # les dialectes d'abord (c'est l'objet de BF12), puis les plus fréquentes, puis les plus récentes
    sortie.sort(key=lambda g: (not g.dialecte, -g.nombre, -g.derniere.timestamp()))
    par_langue: dict[str, int] = {}
    for x in entrees:
        par_langue[x.langue] = par_langue.get(x.langue, 0) + 1
    return ListeQuestions(genere_le=datetime.now(timezone.utc), total=len(entrees), groupes_total=len(sortie),
                          par_langue=dict(sorted(par_langue.items(), key=lambda kv: -kv[1])), groupes=sortie[:limite])


def en_csv(liste: ListeQuestions) -> str:
    """L'export « exploitable » pour l'AFI (tableur) : une ligne par groupe."""
    tampon = io.StringIO()
    w = csv.writer(tampon, delimiter=";")
    w.writerow(["question", "langue", "dialecte", "motifs", "nombre", "conversations", "premiere", "derniere",
                "exemples", "apprentissage"])
    for g in liste.groupes:
        w.writerow([g.question, g.langue, "oui" if g.dialecte else "non", " / ".join(g.motifs_libelles), g.nombre,
                    g.conversations, g.premiere.date().isoformat(), g.derniere.date().isoformat(),
                    " | ".join(g.exemples), " ; ".join(f"{a.terme} → {a.cible} ({a.statut})" for a in g.apprentissage)])
    return tampon.getvalue()
