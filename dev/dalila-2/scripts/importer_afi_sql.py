"""Convertit le dump MariaDB afi.sql en base SQLite locale (data/afi.db).

Usage :  uv run scripts/importer_afi_sql.py chemin/vers/afi.sql

SQLite suffit pour le prototype : un seul fichier, rien à installer, identique sur Mac et Windows.
Les colonnes personnelles (LOT_PROMOTEUR, contrats…) sont importées mais ne sont JAMAIS lues
par l'API : voir backend/donnees.py.
"""
import re
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "data" / "afi.db"


def convertir_create(bloc: str) -> str:
    bloc = re.sub(r"\b(UNSIGNED|CHARACTER SET \w+|COLLATE \w+)\b", "", bloc)
    bloc = re.sub(r"COMMENT '[^']*'", "", bloc)
    bloc = re.sub(r"ON UPDATE current_timestamp\(\)", "", bloc)
    bloc = bloc.replace("current_timestamp()", "CURRENT_TIMESTAMP")
    return re.sub(r"enum\([^)]*\)", "text", bloc)


def importer(chemin_sql: Path) -> None:
    texte = chemin_sql.read_text(encoding="utf-8")
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    if SORTIE.exists():
        SORTIE.unlink()
    con = sqlite3.connect(SORTIE)
    for m in re.finditer(r"(CREATE TABLE `[^`]+` \(.*?\n\)) ENGINE[^;]*;", texte, re.S):
        con.execute(convertir_create(m.group(1)))
    erreurs = 0
    for m in re.finditer(r"(INSERT INTO `[^`]+` .*?VALUES\s*.*?\));\n", texte, re.S):
        requete = (m.group(1).replace("\\'", "''").replace('\\"', '"')
                   .replace("\\r", "\r").replace("\\n", "\n"))
        try:
            con.execute(requete)
        except sqlite3.Error as e:
            erreurs += 1
            print("Ligne ignorée :", str(e)[:80])
    con.commit()
    for (table,) in con.execute("select name from sqlite_master where type='table' order by 1"):
        n = con.execute(f"select count(*) from `{table}`").fetchone()[0]
        print(f"  {table:24s} {n:6d} lignes")
    print(f"Base écrite : {SORTIE} ({erreurs} erreur(s))")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage : uv run scripts/importer_afi_sql.py chemin/vers/afi.sql")
    importer(Path(sys.argv[1]))
