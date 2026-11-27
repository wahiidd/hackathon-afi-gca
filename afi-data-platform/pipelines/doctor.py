"""`cli doctor`: check that a machine can build the data pool, before anything runs.

Checks, each with the fix to apply:
  - .env exists (copied from .env.example)
  - AFI_SOURCE_DIR (default ../Agentic hackathon, next to the repo) holds every file sources.yaml expects
  - RESOURCES_DIR (default resources/, in the repo) holds the OCR text of each zone-spec PDF (_ocr_raw/<pdf name>.txt)
    and the spec documents fr/05_*.md and fr/06_*.md
  - Docker answers, and the database accepts connections
Returns the number of errors (warnings don't count). `run-static` runs it first and stops on any error.
"""
import os
import re
import shutil
import subprocess
import sys

import importlib.util

from .core.db import AFI_SOURCE_DIR, RESOURCES_DIR, ROOT, connect, setting

# import name -> requirements.txt name. doctor runs with only the standard library, so it can report these.
PACKAGES = {"psycopg": "psycopg", "apscheduler": "APScheduler", "bs4": "beautifulsoup4", "fastapi": "fastapi",
            "uvicorn": "uvicorn", "openpyxl": "openpyxl", "docx": "python-docx", "pymupdf": "pymupdf",
            "yaml": "PyYAML", "requests": "requests", "shapely": "shapely", "pytest": "pytest"}
PIP_FIX = ("Windows: .venv\\Scripts\\pip install -r requirements.txt | "
           "Mac/Linux: .venv/bin/pip install -r requirements.txt (create the .venv first, Python 3.12)")

SPEC_DOCS = ["05_marches_cahier_des_besoins_fonctionnels.md", "06_marches_cahier_des_charges_assistant_ia.md"]


def _static_locations():
    """sources.yaml entries ({id: {kind, location}}); read without PyYAML if it isn't installed yet."""
    try:
        from .core.registry import load_conf
        return load_conf()
    except ImportError:
        conf, kind, cur = {}, None, None
        for line in (ROOT / "sources.yaml").read_text(encoding="utf-8").splitlines():
            if m := re.match(r"^(\w+):\s*$", line):              # group: static / live / event ...
                kind, cur = m.group(1), None
            elif m := re.match(r"^  ([\w-]+):\s*$", line):       # one source
                cur = conf.setdefault(m.group(1), {"kind": kind, "location": None})
            elif cur is not None and (m := re.match(r'^\s{4}location:\s*"?([^"#]*?)"?\s*(#.*)?$', line)):
                cur["location"] = m.group(1).strip()
        return conf


def _line(level, what, fix=None):
    print(f"{level:5} {what}")
    if fix and level != "ok":
        print(f"      fix: {fix}")


def doctor():
    errors = 0
    for stream in (sys.stdout, sys.stderr):        # Arabic file names on a Windows console (cp1252)
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")

    def ok(what):
        _line("ok", what)

    def err(what, fix):
        nonlocal errors
        errors += 1
        _line("ERROR", what, fix)

    def warn(what, fix):
        _line("warn", what, fix)

    print(f"repo:      {ROOT}")
    print(f"AFI data:  {AFI_SOURCE_DIR}")
    print(f"resources: {RESOURCES_DIR}\n")

    # 1. .env
    if (ROOT / ".env").exists():
        ok(".env present")
    else:
        err(".env missing", "copy .env.example to .env (Windows: copy .env.example .env | Mac/Linux: cp .env.example .env)")

    # 1b. Python packages (checked without importing them)
    missing_pkgs = [pip for mod, pip in PACKAGES.items() if importlib.util.find_spec(mod) is None]
    if missing_pkgs:
        err(f"Python packages missing: {', '.join(missing_pkgs)}", PIP_FIX)
    else:
        ok("Python packages installed")

    # 2. AFI's files, as listed in sources.yaml (static sources that read a file or folder)
    layout_fix = ("put the repo NEXT TO AFI's Drive export, e.g. <folder>/Agentic hackathon, <folder>/resources, "
                  "<folder>/data-platform; or set AFI_SOURCE_DIR in .env to the export's full path")
    pdfs = []
    if not AFI_SOURCE_DIR.is_dir():
        err(f"AFI data folder not found: {AFI_SOURCE_DIR}", layout_fix)
    else:
        for sid, c in _static_locations().items():
            loc = c.get("location") or ""
            if c["kind"] != "static" or not loc or loc.startswith(("seed", "http", "knowledge")):
                continue
            p = AFI_SOURCE_DIR / loc
            if p.exists():
                ok(f"{sid}: {loc}")
                if p.is_dir():
                    pdfs = sorted(p.glob("*.pdf"))
            else:
                err(f"{sid}: missing {loc}", "the file names must match sources.yaml exactly (re-download the "
                                             "Drive export without renaming)")
        if pdfs:
            ok(f"{len(pdfs)} zone-spec PDFs")

    # 3. OCR cache: one text per zone-spec PDF (made once with Tesseract; checked by hand for the demo zones)
    ocr = RESOURCES_DIR / "_ocr_raw"
    if not ocr.is_dir():
        err(f"OCR cache not found: {ocr}", "resources/ is in the repo now: `git pull`, and set RESOURCES_DIR=resources "
                                           "in .env (old value: ../resources). Don't redo the OCR: the manual "
                                           "checks in seed/zone_specs.yaml refer to this text.")
    elif pdfs:
        missing = [p.name for p in pdfs if not (ocr / (p.stem + ".txt")).exists()]
        if missing:
            err(f"OCR text missing for {len(missing)} of {len(pdfs)} zone specs (e.g. {missing[0]})",
                "`git pull` (resources/_ocr_raw is in the repo); zone_specs would stop without them")
        else:
            ok(f"OCR text for all {len(pdfs)} zone specs")
    else:
        ok(f"OCR cache: {len(list(ocr.glob('*.txt')))} texts")

    # 4. spec documents (Afif's procurement specs, cited by seed/legal.yaml)
    for name in SPEC_DOCS:
        if (RESOURCES_DIR / "fr" / name).exists():
            ok(f"resources/fr/{name}")
        else:
            warn(f"resources/fr/{name} missing: Afif loses these passages in search",
                 "`git pull` (resources/fr is in the repo) and check RESOURCES_DIR in .env")

    # 5. Docker and the database
    if shutil.which("docker"):
        r = subprocess.run(["docker", "info"], capture_output=True, text=True)
        if r.returncode == 0:
            ok("Docker is running")
        else:
            err("Docker is installed but not running", "start Docker Desktop")
    else:
        err("Docker not found", "install Docker Desktop")
    if "psycopg" in missing_pkgs:
        warn("database check skipped: psycopg is not installed", PIP_FIX)
    else:
        try:
            with connect() as conn, conn.cursor() as cur:
                cur.execute("SELECT 1")
            ok(f"database reachable ({(setting('DATABASE_URL') or '').split('@')[-1]})")
        except Exception as e:  # noqa: BLE001 - any connection failure is reported, not raised
            err(f"database not reachable: {type(e).__name__}",
                "docker compose up -d db (and check DATABASE_URL in .env)")

    # 6. OCR engine: only needed to read a NEW zone-spec PDF dropped in inbox/
    # same order as pipelines/sources/inbox_scan.py (not imported: it needs pymupdf)
    tess = setting("TESSERACT") or shutil.which("tesseract") or r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if shutil.which(tess) or os.path.exists(tess):
        ok("Tesseract found (OCR of new PDFs)")
    else:
        warn("Tesseract not found on this machine", "only needed for new PDFs in inbox/; the scheduler container "
                                                    "has it. Mac: brew install tesseract tesseract-lang")

    print(f"\n{errors} error(s)" + ("" if errors else ": ready, run `run-static`"))
    return errors
