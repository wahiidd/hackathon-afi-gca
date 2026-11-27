"""Rejoue le jeu de test d'Afifa et écrit docs/mesures.md (D-LIV3, D-BNF2, D-BNF1 ; base de D-BNF17).

    python outils/mesurer.py                       # tout le jeu, modèles de config/moteurs.yaml
    python outils/mesurer.py --sortie /tmp/m.md --filtre fr

Pour chaque question (tests/jeu_test/afifa/*.yaml, format de architecture.md §10.1) : les chiffres passent-ils le
vérificateur, les bons outils et les bons critères arrivent-ils, sans critère inventé, les zones attendues sont-
elles là, le contact de l'AFI, la question au visiteur, la langue détectée, le temps. Seuils fixés avant la mesure
(décision Q32) : ≤ 10 % de rejets au premier essai, ≤ 3 % de replis sans IA après le nouvel essai, ≤ 1 faux rejet
sur 5 (les rejets sont listés pour être étiquetés à la main).
"""
from __future__ import annotations

import argparse
import platform
import subprocess
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from afifa.communication.contrat import CodeLangue, ReponseChat, RequeteChat  # noqa: E402
from commun.config import Config, charger_config  # noqa: E402
from commun.llm.garde_arguments import GROUPES_LIEUX, normaliser  # noqa: E402

JEU = RACINE / "tests" / "jeu_test" / "afifa"
SORTIE = RACINE / "docs" / "mesures.md"
OUTILS_DE_DONNEES = {"search_zones", "zone_details", "zone_rules", "exchange_rate"}
SEUILS = {"rejet_premier_essai": 0.10, "repli_apres_rejet": 0.03, "faux_rejets": 0.20, "temps_s": 35}


class Attendu(BaseModel):
    model_config = ConfigDict(extra="forbid")
    intention: str | None = None
    outils: list[str] = []
    criteres: dict[str, Any] = {}
    criteres_absents: list[str] = []
    zones: list[str] = []
    contact: bool | None = None
    question: bool | None = None


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    exigences: list[str]
    groupe: str | None = None
    langue: CodeLangue
    ecriture: str | None = None
    question: str
    attendu: Attendu

    def requete(self) -> RequeteChat:
        return RequeteChat(message=self.question)          # langue « auto » : la détection est mesurée aussi


def charger_jeu(dossier: Path = JEU) -> list[Question]:
    questions: list[Question] = []
    for fichier in sorted(Path(dossier).glob("*.yaml")):
        for brut in yaml.safe_load(fichier.read_text(encoding="utf-8")) or []:
            questions.append(Question.model_validate(brut))
    return questions


# ---------------------------------------------------------------- évaluer une réponse

def correspond(obtenu: Any, attendu: Any) -> bool:
    """Même valeur, aux accents, à la casse et à l'écriture des nombres près ; « بنزرت » et « Bizerte » sont le
    même gouvernorat (la plateforme résout les deux)."""
    try:
        return Decimal(str(obtenu)) == Decimal(str(attendu))
    except (InvalidOperation, ValueError):
        pass
    o, a = normaliser(str(obtenu)).strip(), normaliser(str(attendu)).strip()
    return o == a or any(o in variantes and a in variantes for variantes in GROUPES_LIEUX.values())


def criteres_trouves(appels: list[tuple[str, dict]], criteres: dict[str, Any]) -> list[str]:
    """Les critères attendus qui n'arrivent dans aucun appel."""
    return [f"{k}={v}" for k, v in criteres.items()
            if not any(k in args and correspond(args[k], v) for _, args in appels)]


def inventes(appels: list[tuple[str, dict]], absents: list[str]) -> list[str]:
    return sorted({k for _, args in appels for k in absents if args.get(k) is not None})


@dataclass
class Resultat:
    id: str
    langue: str
    source: str
    duree_ms: float
    chiffres_ok: bool
    langue_ok: bool
    rejet_premier_essai: bool
    repli_apres_rejet: bool
    echecs: list[str] = field(default_factory=list)
    motifs_rejet: list[str] = field(default_factory=list)
    message: str = ""

    @property
    def reussi(self) -> bool:
        return not self.echecs


def evaluer(q: Question, reponse: ReponseChat, tour) -> Resultat:
    config = charger_config(env={})
    contact = config.afifa.contact_afi.texte if config.afifa.contact_afi else None
    a, echecs = q.attendu, []
    appels = list(tour.appels)
    noms = [n for n, _ in appels]
    if not reponse.verification.ok:
        echecs.append("chiffres : " + "; ".join(reponse.verification.rejets[:2]))
    for outil in a.outils:
        if outil not in noms:
            echecs.append(f"outil {outil} non appelé")
    for manque in criteres_trouves(appels, a.criteres):
        echecs.append(f"critère {manque} absent des appels")
    for k in inventes(appels, a.criteres_absents):
        echecs.append(f"critère inventé : {k}")
    if a.zones and not any(f"[[ZONE:{z}:" in reponse.message for z in a.zones):
        echecs.append(f"aucune des zones attendues ({', '.join(a.zones)})")
    a_le_contact = bool(contact and contact in reponse.message)
    if a.contact and not a_le_contact:
        echecs.append("contact de l'AFI absent")
    corps = reponse.message.replace(contact, "").strip() if contact else reponse.message.strip()
    if a.question and not (corps.endswith(("?", "؟")) or "[[CHOIX:" in corps):
        echecs.append("question au visiteur attendue")
    intention = reponse.intention
    if intention in (None, "hors_domaine") and a_le_contact and not (set(noms) & OUTILS_DE_DONNEES):
        intention = "hors_domaine"
    if a.intention and intention != a.intention:
        echecs.append(f"intention {intention} au lieu de {a.intention}")
    if reponse.durees_ms.get("total", 0) > SEUILS["temps_s"] * 1000:
        echecs.append(f"temps {reponse.durees_ms['total'] / 1000:.1f} s > {SEUILS['temps_s']} s")
    return Resultat(id=q.id, langue=q.langue, source=reponse.source, duree_ms=reponse.durees_ms.get("total", 0),
                    chiffres_ok=reponse.verification.ok, langue_ok=reponse.langue.code == q.langue,
                    rejet_premier_essai=bool(tour.rejets), repli_apres_rejet=tour.repli_apres_rejet,
                    echecs=echecs, motifs_rejet=tour.rejets[0] if tour.rejets else [],
                    message=reponse.message[:300])


def mesurer(afifa, questions: list[Question], afficher: bool = False) -> list[Resultat]:
    resultats = []
    for q in questions:
        reponse, tour = afifa.repondre_et_tracer(q.requete())
        r = evaluer(q, reponse, tour)
        resultats.append(r)
        if afficher:
            print(f"{'OK ' if r.reussi else 'ÉCHEC'} {r.id:34} {r.source:11} {r.duree_ms / 1000:5.1f} s  "
                  f"{'; '.join(r.echecs)[:110]}", flush=True)
    return resultats


# ---------------------------------------------------------------- le rapport

def centile(valeurs: list[float], p: float) -> float:
    if not valeurs:
        return 0.0
    v = sorted(valeurs)
    return v[min(len(v) - 1, max(0, round(p / 100 * len(v) + 0.5) - 1))]


def _pct(n: int, total: int) -> str:
    return f"{100 * n / total:.0f} % ({n}/{total})" if total else "—"


def _commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RACINE, capture_output=True,
                              text=True, timeout=5).stdout.strip() or "inconnu"
    except (OSError, subprocess.SubprocessError):
        return "inconnu"


def rapport(resultats: list[Resultat], config: Config, titre: str = "Mesures d'Afifa") -> str:
    n = len(resultats)
    llm = config.moteurs.llm
    temps = [r.duree_ms / 1000 for r in resultats]
    rejets = sum(r.rejet_premier_essai for r in resultats)
    replis_rejet = sum(r.repli_apres_rejet for r in resultats)
    sources = {s: sum(r.source == s for r in resultats) for s in ("llm", "llm_secours", "sans_ia")}
    verdict = lambda ok: "✅" if ok else "❌"                                       # noqa: E731
    lignes = [
        f"# {titre}", "",
        f"- **Date** : {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        f"- **Machine** : {platform.platform()} ({platform.machine()})",
        f"- **Commit** : `{_commit()}`",
        f"- **Modèles** : principal `{llm.principal.modele}` (réflexion {'activée' if llm.principal.reflexion else 'coupée'}),"
        f" secours `{llm.secours.modele}` ; budget {llm.budget_s:g} s",
        f"- **Jeu de test** : {n} questions (`tests/jeu_test/afifa/`)", "",
        "## Synthèse", "",
        "| Mesure | Valeur | Cible | Verdict |", "|---|---|---|---|",
        f"| Questions réussies (tous les contrôles) | {_pct(sum(r.reussi for r in resultats), n)} | — | — |",
        f"| Exactitude des chiffres (vérificateur) | {_pct(sum(r.chiffres_ok for r in resultats), n)} | 100 % (D-BNF1) "
        f"| {verdict(all(r.chiffres_ok for r in resultats))} |",
        f"| Langue détectée | {_pct(sum(r.langue_ok for r in resultats), n)} | — (D-BF1, B10) | — |",
        f"| Temps de réponse p50 / p95 / max | {centile(temps, 50):.1f} s / {centile(temps, 95):.1f} s / "
        f"{max(temps, default=0):.1f} s | ≤ 35 s (D-BNF2) | {verdict(max(temps, default=0) <= SEUILS['temps_s'])} |",
        f"| Rejets au premier essai | {_pct(rejets, n)} | ≤ 10 % (Q32) | {verdict(rejets <= SEUILS['rejet_premier_essai'] * n)} |",
        f"| Repli sans IA après le nouvel essai | {_pct(replis_rejet, n)} | ≤ 3 % (Q32) | "
        f"{verdict(replis_rejet <= SEUILS['repli_apres_rejet'] * n)} |",
        f"| Faux rejets | à étiqueter à la main ({rejets} rejet(s) listé(s) plus bas) | ≤ 1 sur 5 (Q32) | — |",
        f"| Origine des réponses | llm {sources['llm']}, llm_secours {sources['llm_secours']}, "
        f"sans_ia {sources['sans_ia']} | 0 erreur brute (D-BNF4) | — |", "",
        "## Par langue", "", "| Langue | Questions | Réussies | Langue détectée | p50 |", "|---|---|---|---|---|",
    ]
    for code in sorted({r.langue for r in resultats}):
        groupe = [r for r in resultats if r.langue == code]
        lignes.append(f"| {code} | {len(groupe)} | {sum(r.reussi for r in groupe)} | "
                      f"{sum(r.langue_ok for r in groupe)} | {centile([r.duree_ms / 1000 for r in groupe], 50):.1f} s |")
    lignes += ["", "## Détail par question", "", "| Question | Langue | Source | Temps | Résultat |",
               "|---|---|---|---|---|"]
    for r in resultats:
        etat = "réussie" if r.reussi else "; ".join(r.echecs).replace("|", "/")
        lignes.append(f"| `{r.id}` | {r.langue} | {r.source} | {r.duree_ms / 1000:.1f} s | {etat} |")
    lignes += ["", "## Rejets au premier essai, à étiqueter (juste ou faux rejet ?)", ""]
    rejetes = [r for r in resultats if r.rejet_premier_essai]
    lignes += [f"- `{r.id}` : {'; '.join(r.motifs_rejet)[:300]} — **étiquette : ?**" for r in rejetes] or ["Aucun."]
    return "\n".join(lignes) + "\n"


def ecrire(resultats: list[Resultat], config: Config, chemin: Path = SORTIE) -> Path:
    Path(chemin).write_text(rapport(resultats, config), encoding="utf-8")
    return Path(chemin)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sortie", type=Path, default=SORTIE)
    parser.add_argument("--filtre", default="", help="seulement les questions dont l'identifiant contient ce texte")
    args = parser.parse_args(argv)
    from afifa.graphe.pipeline import Afifa
    config = charger_config()
    afifa = Afifa.depuis_config(config)
    t0 = time.monotonic()
    afifa.passerelle.prechauffer()
    print(f"préchargement : {time.monotonic() - t0:.1f} s")
    questions = [q for q in charger_jeu() if args.filtre in q.id]
    chemin = ecrire(mesurer(afifa, questions, afficher=True), config, args.sortie)
    print(f"écrit : {chemin}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
