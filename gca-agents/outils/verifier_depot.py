"""Vérifie qu'aucune clé, aucun mot de passe et aucun fichier interdit n'entre dans Git.

Exigences : D-BNF9 (« aucune clé dans le dépôt ») et règle 8 de CLAUDE.md (pas de .env, afi.sql, PDF, xlsx,
docx, base de données ni audio dans Git).

Dans un dépôt Git, on vérifie ce que Git suivrait : les fichiers suivis et les nouveaux fichiers non ignorés.
Ailleurs, on parcourt le dossier.

À lancer avant chaque commit :
    python outils/verifier_depot.py
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

EXTENSIONS_INTERDITES = {
    ".sql", ".dump", ".pdf", ".xlsx", ".xlsm", ".xls", ".docx", ".doc", ".pptx",   # données brutes de l'AFI
    ".db", ".sqlite", ".sqlite3",                                                  # bases de données
    ".wav", ".mp3", ".webm", ".ogg", ".m4a", ".flac",                              # audio (D-BNF8)
    ".gguf", ".onnx", ".safetensors", ".pmtiles",                                  # modèles, fonds de carte
    ".pem", ".key", ".p12", ".pfx",                                                # clés et certificats
}
MODELE_ENV = ".env.example"
DOSSIERS_IGNORES = {".git", ".venv", "venv", "var", "__pycache__", ".pytest_cache", "node_modules"}
TAILLE_MAX_LUE = 2_000_000          # au-delà, on ne lit pas le contenu (le nom est quand même contrôlé)

# Formes connues de clés d'API et de clés privées.
MOTIFS_CLES = [
    ("clé de type OpenAI ou Anthropic", re.compile(r"sk-[A-Za-z0-9_-]{20,}")),
    ("clé Google", re.compile(r"AIza[0-9A-Za-z_-]{35}")),
    ("jeton GitHub", re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}")),
    ("clé AWS", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("jeton Slack", re.compile(r"xox[abprs]-[A-Za-z0-9-]{10,}")),
    ("clé privée", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]
# Mot de passe écrit dans une adresse (utilisateur, deux-points, mot de passe, arobase, hôte)
MOTIF_URL = re.compile(r"[a-z][a-z0-9+.-]*://[^/\s:@'\"]+:([^@\s/'\"]+)@")
# Valeur affectée à un nom qui évoque un secret (password, mot_de_passe, token, api_key…)
NOMS_SECRETS = r"[\w-]*(?:password|passwd|pwd|mot_de_passe|secret|token|api[_-]?key)[\w-]*"
MOTIF_AFFECTATION_GUILLEMETS = re.compile(rf"(?i)\b{NOMS_SECRETS}\s*[:=]\s*([\"'])([^\"'\s]+)\1")
MOTIF_AFFECTATION_LIBRE = re.compile(rf"(?i)\b{NOMS_SECRETS}\s*[:=]\s*([\"']?)([^\s\"'#]+)\1")
# Fichiers de réglage où une valeur sans guillemets est courante
SUFFIXES_REGLAGES = {".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf", ".env"}


@dataclass(frozen=True)
class Probleme:
    chemin: Path
    motif: str
    ligne: int | None = None

    def __str__(self) -> str:
        ou = f"{self.chemin}:{self.ligne}" if self.ligne else str(self.chemin)
        return f"{ou} : {self.motif}"


def valeur_factice(valeur: str) -> bool:
    """Vrai pour une valeur d'exemple : vide, « change-me… », « <à remplir> », « ${VARIABLE} », « *** »."""
    v = valeur.strip().strip("\"'").lower()
    return (not v or v.startswith("change-me") or v.startswith("<") or v.startswith("${")
            or set(v) <= {"*", "x", "."} or v in {"none", "null"})


def _dans_un_depot(racine: Path) -> bool:
    if not shutil.which("git"):
        return False
    sortie = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=racine, capture_output=True)
    return sortie.returncode == 0 and sortie.stdout.strip() == b"true"


def fichiers_a_verifier(racine: Path) -> list[Path]:
    """Les fichiers que Git suivrait (dans un dépôt), sinon tous les fichiers du dossier.

    Le dossier peut être un sous-dossier du dépôt (dépôt unique du 27/11/2026 : le .git est à la racine,
    au-dessus de gca-agents/) : on demande donc à Git, au lieu de chercher un .git dans le dossier."""
    if _dans_un_depot(racine):
        sortie = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                                cwd=racine, capture_output=True, check=True)
        noms = [n for n in sortie.stdout.decode("utf-8").split("\0") if n]
        return [racine / n for n in noms if (racine / n).is_file()]
    return [p for p in racine.rglob("*")
            if p.is_file() and not DOSSIERS_IGNORES.intersection(p.relative_to(racine).parts)]


def _fichier_env(chemin: Path) -> bool:
    return chemin.name == ".env" or chemin.name.startswith(".env.")


def verifier_fichier(chemin: Path) -> list[Probleme]:
    problemes: list[Probleme] = []
    if _fichier_env(chemin) and chemin.name != MODELE_ENV:
        problemes.append(Probleme(chemin, "fichier .env : il contient des secrets et ne doit jamais aller dans Git"))
    if chemin.suffix.lower() in EXTENSIONS_INTERDITES:
        problemes.append(Probleme(chemin, f"fichier {chemin.suffix} interdit dans Git (règle 8 de CLAUDE.md)"))
    if problemes or chemin.stat().st_size > TAILLE_MAX_LUE:
        return problemes

    reglage = _fichier_env(chemin) or chemin.suffix.lower() in SUFFIXES_REGLAGES
    affectation = MOTIF_AFFECTATION_LIBRE if reglage else MOTIF_AFFECTATION_GUILLEMETS
    texte = chemin.read_bytes().decode("utf-8", errors="ignore")
    for numero, ligne in enumerate(texte.splitlines(), start=1):
        for nom, motif in MOTIFS_CLES:
            if motif.search(ligne):
                problemes.append(Probleme(chemin, nom, numero))
        for m in MOTIF_URL.finditer(ligne):
            if not valeur_factice(m.group(1)):
                problemes.append(Probleme(chemin, "mot de passe écrit dans une adresse", numero))
        for m in affectation.finditer(ligne):
            if not valeur_factice(m.group(2)):
                problemes.append(Probleme(chemin, "mot de passe ou jeton écrit en clair", numero))
    return problemes


def verifier_depot(racine: Path) -> list[Probleme]:
    """Tous les problèmes du dépôt ; une liste vide veut dire « rien à signaler »."""
    racine = Path(racine)
    return [p for f in fichiers_a_verifier(racine) for p in verifier_fichier(f)]


def main() -> int:
    racine = Path(__file__).resolve().parents[1]
    problemes = verifier_depot(racine)
    for p in problemes:
        print(f"ERREUR {p}")
    print(f"{len(problemes)} problème(s) trouvé(s)." if problemes else "Aucune clé ni fichier interdit : OK.")
    return 1 if problemes else 0


if __name__ == "__main__":
    sys.exit(main())
