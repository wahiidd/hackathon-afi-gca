"""Daily scan of the drop folder data-platform/inbox/ (no file watcher needed).

  inbox/<code_zone>__<name>.pdf   new zone specification -> OCR (Tesseract fra+ara) -> zone_specs re-run
  inbox/*.sql                     new AFI dump            -> afi_dump re-run on it
  inbox/*.xlsx                    plan or tracker         -> annual_plan / tender_tracker re-run on it
Processed files move to inbox/processed/.
"""
import os
import shutil
import subprocess
import tempfile

import openpyxl
import pymupdf

from ..core.db import RESOURCES_DIR, ROOT, setting
from ..core.source import Source

INBOX = ROOT / "inbox"
WIN_TESS = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# TESSERACT in .env wins; else `tesseract` on the PATH (Mac: brew install tesseract tesseract-lang; Docker image);
# else the default Windows install folder.
TESS = setting("TESSERACT") or shutil.which("tesseract") or WIN_TESS


def tesseract_env():
    """Environment for the Tesseract process (also used by procurement_guides)."""
    env = dict(os.environ)
    user_dir = (os.path.join(os.environ["LOCALAPPDATA"], "tessdata")
                if os.name == "nt" and os.environ.get("LOCALAPPDATA") else None)
    # only when that folder exists: otherwise Tesseract keeps its own tessdata (installer's language packs)
    tessdata = setting("TESSDATA_PREFIX") or (user_dir if user_dir and os.path.isdir(user_dir) else None)
    if tessdata:                          # Windows: language files (ara, fra) in a user folder; elsewhere the default
        env["TESSDATA_PREFIX"] = tessdata
    return env


def ocr_pdf(pdf, out_txt):
    env = tesseract_env()
    doc = pymupdf.open(pdf)
    parts = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, pg in enumerate(doc):
            z = 2400 / max(pg.rect.width, pg.rect.height)
            png = os.path.join(tmp, f"p{i}.png")
            pg.get_pixmap(matrix=pymupdf.Matrix(z, z), colorspace=pymupdf.csGRAY).save(png)
            r = subprocess.run([TESS, png, "stdout", "-l", "fra+ara", "--psm", "3"], capture_output=True, env=env)
            parts.append(f"\n=== PAGE {i + 1} ===\n" + r.stdout.decode("utf-8", "replace"))
    out_txt.write_text("".join(parts), encoding="utf-8")


class Src(Source):
    category = "legal"

    def fetch(self):
        INBOX.mkdir(exist_ok=True)
        return [f for f in INBOX.iterdir() if f.is_file() and f.suffix.lower() in (".pdf", ".sql", ".xlsx")]

    def load(self, cur, files):
        from ..core.registry import get_source
        done = INBOX / "processed"
        done.mkdir(exist_ok=True)
        results, specs = [], False
        for f in files:
            ext = f.suffix.lower()
            if ext == ".pdf":
                if "__" not in f.name:
                    raise ValueError(f"{f.name}: zone-spec PDFs must be named <code_zone>__<name>.pdf")
                ocr_pdf(f, RESOURCES_DIR / "_ocr_raw" / (f.stem + ".txt"))
                dest = ROOT / "inbox" / "zone_specs"
                dest.mkdir(exist_ok=True)
                shutil.copy2(f, dest / f.name)
                specs = True
            elif ext == ".sql":
                src = get_source("afi_dump")
                src.conf["location"] = str(f)
                results.append(src.run(triggered_by="inbox"))
            elif ext == ".xlsx":
                names = [ws.title for ws in openpyxl.load_workbook(f, read_only=True).worksheets]
                sid = "annual_plan" if any("طلبات العروض" in n for n in names) else "tender_tracker"
                src = get_source(sid)
                src.conf["location"] = str(f)
                results.append(src.run(triggered_by="inbox"))
            shutil.move(str(f), done / f.name)
        if specs:
            results.append(get_source("zone_specs").run(triggered_by="inbox"))
        self.results = results
        return len(files), len(files)
