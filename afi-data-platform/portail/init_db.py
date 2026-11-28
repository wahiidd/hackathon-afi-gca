"""Prépare le portail (une fois) : schéma `portail`, rôle `portail_rw` limité à ce schéma, et portail/.env.

Usage :  .venv\\Scripts\\python init_db.py [chemin du .env de la plateforme]
Par défaut, le .env de la plateforme est le dossier parent (afi-data-platform/.env) ; il donne DATABASE_URL (afi_admin).
Le fichier portail/.env produit contient les secrets du portail : il n'est jamais commité.
- PORTAIL_SECRET : clé de chiffrement des données personnelles. La perdre rend les profils illisibles.
- PORTAIL_ADMIN_PASSWORD : mot de passe de l'espace agent (repris de gca-agents/.env s'il existe, sinon à saisir).
"""
import os
import secrets
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import psycopg
from cryptography.fernet import Fernet
from psycopg import sql

ICI = Path(__file__).parent


def lire_env(f: Path) -> dict:
    if not f.exists():
        return {}
    out = {}
    for ligne in f.read_text(encoding="utf-8").splitlines():
        if "=" in ligne and not ligne.lstrip().startswith("#"):
            k, v = ligne.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def main() -> None:
    plateforme = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(os.environ.get("PLATFORM_ENV", ICI.parent / ".env"))
    admin_url = lire_env(plateforme).get("DATABASE_URL")
    if not admin_url:
        sys.exit(f"DATABASE_URL introuvable dans {plateforme} : donnez le chemin du .env de la plateforme.")
    env_portail = ICI / ".env"
    actuel = lire_env(env_portail)
    mdp_role = actuel.get("PORTAIL_DB_PASSWORD") or secrets.token_urlsafe(24)
    secret = actuel.get("PORTAIL_SECRET") or Fernet.generate_key().decode()
    agents = ICI.parent.parent / "gca-main" / "gca-agents" / ".env"
    admin_pw = actuel.get("PORTAIL_ADMIN_PASSWORD") or os.environ.get("PORTAIL_ADMIN_PASSWORD") \
        or lire_env(Path(os.environ.get("GCA_AGENTS_ENV", agents))).get("AFIFA_ADMIN_PASSWORD", "")

    with psycopg.connect(admin_url, autocommit=True) as conn:
        existe = conn.execute("SELECT 1 FROM pg_roles WHERE rolname = 'portail_rw'").fetchone()
        ordre = "ALTER ROLE {} WITH LOGIN PASSWORD {}" if existe else "CREATE ROLE {} WITH LOGIN PASSWORD {}"
        conn.execute(sql.SQL(ordre).format(sql.Identifier("portail_rw"), sql.Literal(mdp_role)))
        conn.execute("CREATE SCHEMA IF NOT EXISTS portail AUTHORIZATION portail_rw")
        conn.execute(sql.SQL("GRANT CONNECT ON DATABASE {} TO portail_rw").format(sql.Identifier(urlsplit(admin_url).path.lstrip("/"))))
        conn.execute("REVOKE ALL ON SCHEMA portail FROM PUBLIC")

    u = urlsplit(admin_url)
    url = urlunsplit((u.scheme, f"portail_rw:{mdp_role}@{u.hostname}:{u.port or 5432}", u.path, u.query, ""))
    env_portail.write_text(
        "# Secrets du portail (générés par init_db.py) : ne jamais commiter.\n"
        f"PORTAIL_DATABASE_URL={url}\nPORTAIL_DB_PASSWORD={mdp_role}\nPORTAIL_SECRET={secret}\n"
        f"PORTAIL_ADMIN_PASSWORD={admin_pw}\n", encoding="utf-8")
    print("Portail prêt : schéma portail, rôle portail_rw, portail/.env écrit.")
    if not admin_pw:
        print("Attention : PORTAIL_ADMIN_PASSWORD est vide ; renseignez-le dans portail/.env.")


if __name__ == "__main__":
    main()
