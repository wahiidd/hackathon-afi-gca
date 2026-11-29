"""Site en HTTPS sur le réseau local, pour le micro sur tablette et téléphone (D-BNF9, D-BF7).

Un navigateur n'ouvre le micro qu'en HTTPS (ou sur « localhost ») : sur une tablette qui ouvre http://192.168.x.y:4200,
la dictée d'Afifa est refusée. Ce script :
1. crée une fois un certificat auto-signé (openssl) valable pour localhost, 127.0.0.1 et l'adresse locale du poste,
   dans afi-data-platform/.certs/ (ignoré par Git) ; il est refait si l'adresse locale change ;
2. lance le site en HTTPS sur le réseau local : https://<adresse du poste>:4443
Les services (plateforme, Afifa, voix, portail) restent sur 127.0.0.1 : le site les joint par son proxy.
Sur la tablette, le navigateur avertit une fois (certificat auto-signé) : « Continuer vers le site ».
Rien n'est installé et le trousseau du système n'est pas modifié (pas de mkcert).

    python scripts/https_local.py            # port 4443
    python scripts/https_local.py --port 4444
"""
from __future__ import annotations

import argparse
import ipaddress
import shutil
import socket
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
CERTS = RACINE / ".certs"


def adresse_locale() -> str | None:
    """L'adresse du poste sur le réseau local (celle qu'une tablette peut joindre), ou None hors réseau."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("192.168.0.1", 9))                 # aucun paquet n'est envoyé : on lit l'interface choisie
            ip = s.getsockname()[0]
        return ip if ipaddress.ip_address(ip).is_private and not ip.startswith("127.") else None
    except OSError:
        return None


def certificat(ip: str | None) -> tuple[Path, Path]:
    """Le certificat et sa clé ; refaits si l'adresse locale n'y figure pas."""
    CERTS.mkdir(exist_ok=True)
    cert, cle, marque = CERTS / "site.pem", CERTS / "site-key.pem", CERTS / "adresses.txt"
    noms = ["DNS:localhost", "IP:127.0.0.1"] + ([f"IP:{ip}"] if ip else [])
    if cert.exists() and cle.exists() and marque.exists() and marque.read_text() == ",".join(noms):
        return cert, cle
    if shutil.which("openssl") is None:
        sys.exit("openssl introuvable : sous Windows, il est fourni avec Git for Windows (C:\\Program Files\\Git\\usr\\bin).")
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "30", "-subj", "/CN=Carte AFI (local)",
                    "-keyout", str(cle), "-out", str(cert), "-addext", "subjectAltName=" + ",".join(noms)],
                   check=True, capture_output=True)
    marque.write_text(",".join(noms))
    return cert, cle


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--port", type=int, default=4443)
    a = p.parse_args()
    ip = adresse_locale()
    cert, cle = certificat(ip)
    print(f"Certificat : {cert}")
    print(f"Sur ce poste : https://localhost:{a.port}")
    print(f"Tablette, téléphone (même Wi-Fi) : https://{ip}:{a.port}" if ip else
          "Pas d'adresse sur un réseau local : branchez le poste au Wi-Fi pour une tablette.")
    npx = shutil.which("npx") or "npx"
    # une adresse IP est acceptée par le serveur de développement sans liste d'hôtes autorisés
    commande = [npx, "ng", "serve", "--ssl", "--ssl-cert", str(cert), "--ssl-key", str(cle), "--port", str(a.port),
                "--host", "0.0.0.0"]
    return subprocess.call(commande, cwd=RACINE)


if __name__ == "__main__":
    raise SystemExit(main())
