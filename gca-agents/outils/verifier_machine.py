"""Bilan du poste : dit ce qui manque pour faire tourner gca-agents, et comment le corriger.

Exigence : D-BNF11 (démarrage documenté). Il ne plante jamais : chaque problème devient une ligne
OK / AVERT / ERREUR, suivie d'une correction. Il ne lit que la machine et des adresses locales.

Lancer depuis la racine du dépôt :
    Mac :     .venv/bin/python outils/verifier_machine.py
    Windows : .venv\\Scripts\\python outils\\verifier_machine.py

Code de sortie : 1 s'il y a au moins une ERREUR, sinon 0.
"""
from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Literal

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:          # lancé comme script : rendre « commun » importable
    sys.path.insert(0, str(RACINE))

from commun.config import Config, ConfigInvalide, charger_config  # noqa: E402

DELAI_S = 2.0
Niveau = Literal["OK", "AVERT", "ERREUR"]


@dataclass
class Resultat:
    niveau: Niveau
    sujet: str
    detail: str
    correction: str | None = None


# ---------------------------------------------------------------- petites aides

def _lire_json(url: str, delai: float = DELAI_S):
    with urllib.request.urlopen(url, timeout=delai) as reponse:   # adresses locales seulement (config validée)
        return json.loads(reponse.read().decode("utf-8"))


def _commande(*args: str) -> str | None:
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=5, check=True).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


def memoire_totale_go() -> float | None:
    """Mémoire vive totale, sur Mac, Linux et Windows."""
    try:
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024**3
    except (AttributeError, ValueError, OSError):
        pass
    if sys.platform == "win32":
        import ctypes

        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

        etat = MEMORYSTATUSEX()
        etat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(etat)):
            return etat.ullTotalPhys / 1024**3
    return None


def nom_processeur() -> str:
    if sys.platform == "darwin":
        return _commande("sysctl", "-n", "machdep.cpu.brand_string") or platform.processor()
    if sys.platform.startswith("linux"):
        try:
            for ligne in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines():
                if ligne.startswith("model name"):
                    return ligne.split(":", 1)[1].strip()
        except OSError:
            pass
    return platform.processor() or "inconnu"


# ---------------------------------------------------------------- les contrôles

def verifier_python(version: tuple[int, ...] = tuple(sys.version_info[:3])) -> Resultat:
    texte = ".".join(str(n) for n in version)
    if version[:2] < (3, 12):
        return Resultat("ERREUR", "Python", f"{texte} : il faut Python 3.12",
                        "Installez Python 3.12, puis recréez le .venv avec lui (voir INSTALL.md)")
    if version[:2] > (3, 12):
        return Resultat("AVERT", "Python", f"{texte} : l'équipe travaille en 3.12 (CLAUDE.md)",
                        "Recréez le .venv avec Python 3.12 (Mac : python3.12 ; Windows : py -3.12)")
    return Resultat("OK", "Python", texte)


def verifier_systeme() -> Resultat:
    return Resultat("OK", "Système", f"{platform.system()} {platform.release()}, {platform.machine()}, {nom_processeur()}")


def verifier_memoire(go: float | None, principal: str = "LLM principal", secours: str = "LLM de secours") -> Resultat:
    """Conseil selon la décision Q3 : modèle de secours en local à partir de 16 Go ; sinon LLM factice et le Mac."""
    if go is None:
        return Resultat("AVERT", "Mémoire", "taille inconnue", "Vérifiez la mémoire dans les réglages du système")
    if go >= 24:
        return Resultat("OK", "Mémoire", f"{go:.0f} Go : assez pour {principal} en local (et pour servir l'équipe)")
    if go >= 16:
        return Resultat("OK", "Mémoire", f"{go:.0f} Go : {secours} en local ; {principal} via le Mac de l'équipe")
    return Resultat("AVERT", "Mémoire", f"{go:.0f} Go : pas de LLM en local ; tests avec le LLM factice",
                    "Pour les essais réels, mettez OLLAMA_URL vers le Mac de l'équipe dans .env (décision Q3)")


def verifier_disque(chemin: Path = RACINE) -> Resultat:
    libre = shutil.disk_usage(chemin).free / 1024**3
    if libre < 30:
        return Resultat("AVERT", "Disque", f"{libre:.0f} Go libres", "Les modèles et voix demandent environ 20 Go")
    return Resultat("OK", "Disque", f"{libre:.0f} Go libres")


def verifier_env(racine: Path = RACINE) -> Resultat:
    if (racine / ".env").is_file():
        return Resultat("OK", "Fichier .env", "présent")
    return Resultat("AVERT", "Fichier .env", "absent",
                    "Copiez .env.example en .env, puis remplissez les mots de passe (voir INSTALL.md)")


def verifier_config() -> tuple[Resultat, Config | None]:
    try:
        cfg = charger_config()
    except ConfigInvalide as e:
        return Resultat("ERREUR", "Configuration", str(e), "Corrigez le fichier indiqué dans config/"), None
    return Resultat("OK", "Configuration", f"config/ valide ({cfg.dossier})"), cfg


def _modele_present(demande: str, presents: set[str]) -> bool:
    if demande in presents or f"{demande}:latest" in presents:
        return True
    return ":" not in demande and any(p.split(":")[0] == demande for p in presents)


def verifier_ollama(url: str, modeles: list[str]) -> Resultat:
    try:
        presents = {m["name"] for m in _lire_json(f"{url.rstrip('/')}/api/tags").get("models", [])}
    except (OSError, ValueError, urllib.error.URLError) as e:
        return Resultat("AVERT", "Ollama", f"injoignable à {url} ({type(e).__name__})",
                        "Lancez Ollama (application ou « ollama serve »). Sur un PC de moins de 16 Go, "
                        "mettez OLLAMA_URL vers le Mac de l'équipe dans .env (décision Q3)")
    manquants = [m for m in modeles if not _modele_present(m, presents)]
    if manquants:
        return Resultat("AVERT", "Ollama", f"joignable à {url} ; modèles manquants : {', '.join(manquants)}",
                        " ; ".join(f"ollama pull {m}" for m in manquants))
    return Resultat("OK", "Ollama", f"joignable à {url} ; modèles présents : {', '.join(modeles)}")


def verifier_plateforme(url: str) -> list[Resultat]:
    base = url.rstrip("/")
    try:
        outils = _lire_json(f"{base}/tools")
    except (OSError, ValueError, urllib.error.URLError) as e:
        return [Resultat("AVERT", "Plateforme", f"injoignable à {base} ({type(e).__name__})",
                         "Dans afi-data-platform : docker compose up -d db scheduler "
                         "(voir son AGENTS.md, section 4)")]
    detail = ", ".join(f"{len(v)} outils {agent}" for agent, v in outils.items())
    resultats = [Resultat("OK", "Plateforme", f"joignable à {base} : {detail}")]
    try:
        echecs = _lire_json(f"{base}/checks?failed_only=true", delai=10)
    except (OSError, ValueError, urllib.error.URLError) as e:
        resultats.append(Resultat("AVERT", "Contrôles", f"/checks ne répond pas ({type(e).__name__})"))
        return resultats
    if echecs:
        resultats.append(Resultat(
            "AVERT", "Contrôles", f"{len(echecs)} contrôle(s) en échec : {', '.join(c['id'] for c in echecs)}",
            "Dans afi-data-platform : cli checks --failed ; une source jamais chargée se charge par cli run <id>"))
    else:
        resultats.append(Resultat("OK", "Contrôles", "tous les contrôles de la plateforme passent"))
    return resultats


def verifier_outils_voix() -> Resultat:
    manquants = [o for o in ("whisper-cli", "piper") if shutil.which(o) is None]
    if manquants:
        return Resultat("AVERT", "Voix", f"absents : {', '.join(manquants)} (nécessaires à partir de la branche B18)",
                        "Mac : brew install whisper-cpp ; Piper s'installera avec les dépendances [voix]")
    return Resultat("OK", "Voix", "whisper-cli et piper présents")


def verifier_tout() -> list[Resultat]:
    resultat_config, cfg = verifier_config()
    resultats = [verifier_python(), verifier_systeme()]
    if cfg:
        resultats.append(verifier_memoire(memoire_totale_go(), cfg.moteurs.llm.principal.modele,
                                          cfg.moteurs.llm.secours.modele))
    else:
        resultats.append(verifier_memoire(memoire_totale_go()))
    resultats += [verifier_disque(), verifier_env(), resultat_config]
    if cfg:
        llm = cfg.moteurs.llm
        modeles = [llm.principal.modele, llm.secours.modele]
        if cfg.moteurs.embeddings.fournisseur == "ollama":
            modeles.append(cfg.moteurs.embeddings.modele)
        resultats.append(verifier_ollama(llm.url, modeles))
        resultats += verifier_plateforme(cfg.services.plateforme.url)
    else:
        resultats.append(Resultat("AVERT", "Ollama", "non vérifié : la configuration est invalide"))
        resultats.append(Resultat("AVERT", "Plateforme", "non vérifiée : la configuration est invalide"))
    resultats.append(verifier_outils_voix())
    return resultats


def afficher(resultats: list[Resultat]) -> None:
    print(f"Bilan du poste pour gca-agents ({datetime.now():%d/%m/%Y %H:%M})\n")
    for r in resultats:
        print(f"  {r.niveau:<6}  {r.sujet:<14}  {r.detail}")
        if r.correction and r.niveau != "OK":
            print(f"  {'':<6}  {'':<14}  → {r.correction}")
    erreurs = sum(r.niveau == "ERREUR" for r in resultats)
    avertissements = sum(r.niveau == "AVERT" for r in resultats)
    print(f"\nBilan : {erreurs} erreur(s), {avertissements} avertissement(s).")


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")   # accents lisibles dans la console Windows
    except (AttributeError, ValueError):
        pass
    resultats = verifier_tout()
    afficher(resultats)
    return 1 if any(r.niveau == "ERREUR" for r in resultats) else 0


if __name__ == "__main__":
    sys.exit(main())
