"""Met à jour « Notes préparatives/suivi_exigences.html » depuis la matrice vivante docs/exigences.md (D-LIV3).

La page garde les textes exacts des cahiers ; ce script ne réécrit que ce qui bouge :
- le statut, le détail et le test de chaque exigence (colonne « Statut » de la matrice) ;
- la liste « Déjà fusionné » (fusions de PR dans l'historique Git) ;
- ce qui est en cours, en attente d'une action extérieure, et l'ordre des étapes (docs/suivi.yaml) ;
- la date, le dépôt et le commit.

À lancer après chaque mise à jour de la matrice, dans la même PR :
    python outils/suivi_exigences.py
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[1]            # gca-agents/
MATRICE = RACINE / "docs" / "exigences.md"
SUIVI = RACINE / "docs" / "suivi.yaml"
PAGE = RACINE.parent / "Notes préparatives" / "suivi_exigences.html"
DEPOT = "wahiidd/hackathon-afi-gca"

MOTIF_DONNEES = re.compile(r"const D=(\{.*?\});\n", re.DOTALL)
MOTIF_LIGNE = re.compile(r"^\|\s*\**([DA]-[A-Z0-9-]+?)\**\s*\|(.*)\|\s*$")
MOTIF_FUSION = re.compile(r"Merge pull request #(\d+) from ([\w.-]+)/(\S+)")
LISTES = ("afifa_bf", "afifa_bnf", "afifa_ext", "afif_bf", "afif_rec", "afif_ext")


def statut_court(cellule: str) -> str:
    """La catégorie d'un statut de la matrice, lue au début de la cellule."""
    debut = cellule.strip().lower()
    for court, prefixes in (("hors démo", ("hors",)), ("en cours", ("en cours",)), ("à faire", ("à faire", "a faire")),
                            ("fait", ("fait",))):
        if debut.startswith(prefixes):
            return court
    return "à faire"


def lire_matrice(chemin: Path = MATRICE) -> dict[str, dict[str, str]]:
    """{identifiant: {statut, detail, test}} pour chaque ligne d'exigence de la matrice."""
    resultat: dict[str, dict[str, str]] = {}
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        m = MOTIF_LIGNE.match(ligne)
        if not m:
            continue
        cellules = [c.strip() for c in m.group(2).split(" | ")]
        if len(cellules) < 2:
            continue
        detail = cellules[-1]
        resultat.setdefault(m.group(1), {"statut": statut_court(detail), "detail": detail, "test": cellules[-2]})
    return resultat


def mettre_a_jour(donnees: dict, matrice: dict[str, dict[str, str]]) -> None:
    """Recopie statut, détail et test de la matrice dans les données de la page ; les textes des cahiers restent."""
    for cle in LISTES:
        for exigence in donnees.get(cle, []):
            ident = exigence.get("ref") or exigence.get("id")
            if ident in matrice:
                exigence.update(matrice[ident])
    for bloc in donnees.get("afif05", []):
        for item in bloc.get("items", []):
            if item.get("ref") in matrice:
                item["statut"] = matrice[item["ref"]]["statut"]


def lire_journal_git(depot: Path) -> str:
    """Les fusions de PR : « commit, sur la branche principale (1/0), sujet, titre de la PR », une par ligne."""
    def git(*args: str) -> str:
        sortie = subprocess.run(["git", *args], cwd=depot, capture_output=True, text=True, encoding="utf-8")
        return sortie.stdout if sortie.returncode == 0 else ""
    principale = set(git("log", "--first-parent", "--format=%H").split())
    lignes = []
    for brut in git("log", "--merges", "--reverse", "--format=%H%x1f%s%x1f%b%x1e").split("\x1e"):
        champs = brut.strip().split("\x1f")
        if len(champs) >= 2 and champs[0]:
            corps = champs[2].strip().splitlines()[0] if len(champs) > 2 and champs[2].strip() else champs[1]
            lignes.append("\t".join([champs[0][:7], "1" if champs[0] in principale else "0", champs[1], corps]))
    return "\n".join(lignes)


def lire_fusions(journal: str, branches: dict[str, dict]) -> list[list[str]]:
    """[étape, titre de la PR, référence] pour chaque PR des agents ou du dépôt unique, de la plus ancienne à la plus
    récente. Les fusions de l'ancien dépôt d'Aziz (avant le dépôt unique) ne sont pas reprises."""
    etape_de = {b.get("branche"): nom for nom, b in branches.items()}
    fusions = []
    for ligne in journal.splitlines():
        champs = ligne.split("\t")
        if len(champs) < 4:
            continue
        _, sur_main, sujet, titre = champs[:4]
        m = MOTIF_FUSION.search(sujet)
        if not m:
            continue
        numero, auteur, branche = m.groups()
        if sur_main == "1":
            reference = f"PR #{numero}"
        elif auteur == "wahiidd":
            reference = f"gca-agents#{numero} (ancien dépôt)"
        else:
            continue
        fusions.append([etape_de.get(branche, ""), titre, reference])
    return fusions


def lire_donnees(html: str) -> dict:
    m = MOTIF_DONNEES.search(html)
    if not m:
        raise ValueError("données « const D=… » introuvables dans la page")
    return json.loads(m.group(1))


def _en_tete(commit: str) -> str:
    return (f'<p class="sub">Équipe GCA · hackathon agentique de l\'AFI, 28 et 29 novembre 2026 · généré le '
            f'<span id="date"></span> par <code>gca-agents/outils/suivi_exigences.py</code>.<br>\n'
            f'Dépôt unique <code>{DEPOT}</code>, branche <code>main</code> au commit <code>{commit}</code> : agents dans '
            f'<code>gca-agents/</code>, plateforme de données dans <code>afi-data-platform/</code>. Les statuts '
            f'viennent de la matrice <code>gca-agents/docs/exigences.md</code>.</p>')


def generer(page: Path = PAGE, matrice: Path = MATRICE, sortie: Path | None = None, suivi: Path = SUIVI,
            journal_git: str | None = None, commit: str | None = None, maintenant: datetime | None = None) -> Path:
    depot = RACINE.parent
    html = page.read_text(encoding="utf-8")
    donnees = lire_donnees(html)
    mettre_a_jour(donnees, lire_matrice(matrice))

    if suivi.exists():
        reglages = yaml.safe_load(suivi.read_text(encoding="utf-8")) or {}
        donnees["branches"].update(reglages.get("branches_ajoutees") or {})
        for cle in ("encours", "ext", "ordre"):
            if cle in reglages:
                donnees[cle] = reglages[cle]

    journal = lire_journal_git(depot) if journal_git is None else journal_git
    fusions = lire_fusions(journal, donnees["branches"])
    connues = {f[2] for f in fusions}
    titres = {f[1] for f in fusions}
    # Entrées écrites à la main avant ce script : leurs « PR #n » sont celles de l'ancien dépôt gca-agents.
    # Une entrée dont le titre est déjà lu dans Git vient d'une génération précédente : on ne la reprend pas,
    # sinon chaque génération ajouterait une copie « ancien dépôt » des PR du dépôt unique.
    anciennes = [[f[0], f[1], re.sub(r"^PR #(\d+)$", r"gca-agents#\1 (ancien dépôt)", f[2])]
                 for f in donnees.get("fait", []) if f[1] not in titres]
    anciennes = [f for f in anciennes if f[2] not in connues and "(ancien dépôt)" in f[2]]
    donnees["fait"] = anciennes + fusions if fusions else donnees.get("fait", [])

    donnees["date"] = (maintenant or datetime.now()).strftime("%d/%m/%Y à %H:%M")
    if commit is None:
        sortie_git = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=depot, capture_output=True, text=True)
        commit = sortie_git.stdout.strip() or "inconnu"

    html = MOTIF_DONNEES.sub(lambda _: "const D=" + json.dumps(donnees, ensure_ascii=False) + ";\n", html, count=1)
    html = re.sub(r'<p class="sub">.*?</p>', lambda _: _en_tete(commit), html, count=1, flags=re.DOTALL)
    cible = sortie or page
    cible.write_text(html, encoding="utf-8")
    return cible


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--page", type=Path, default=PAGE)
    args = parser.parse_args(argv)
    print(f"écrit : {generer(page=args.page)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
