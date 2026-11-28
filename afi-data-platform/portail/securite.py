"""Sécurité du portail : mots de passe hachés (scrypt), données personnelles chiffrées, valeurs masquées pour l'admin.

Rien ici ne touche la base : ces fonctions sont testées seules (tests/test_securite.py).
"""
import hashlib
import hmac
import json
import re
import secrets

from cryptography.fernet import Fernet

# scrypt (bibliothèque standard) : coûteux à calculer, sel aléatoire par compte. Le mot de passe n'est jamais stocké.
N, R, P, LONGUEUR = 2 ** 14, 8, 1, 32


def hacher_mot_de_passe(mot_de_passe: str) -> str:
    sel = secrets.token_bytes(16)
    h = hashlib.scrypt(mot_de_passe.encode(), salt=sel, n=N, r=R, p=P, dklen=LONGUEUR)
    return f"scrypt${N}${R}${P}${sel.hex()}${h.hex()}"


def verifier_mot_de_passe(mot_de_passe: str, stocke: str) -> bool:
    try:
        algo, n, r, p, sel, h = stocke.split("$")
        if algo != "scrypt":
            return False
        calc = hashlib.scrypt(mot_de_passe.encode(), salt=bytes.fromhex(sel), n=int(n), r=int(r), p=int(p), dklen=len(h) // 2)
        return hmac.compare_digest(calc.hex(), h)
    except (ValueError, TypeError):
        return False


def mot_de_passe_valide(mot_de_passe: str) -> str | None:
    """Règle simple : 8 caractères au moins, avec une lettre et un chiffre. Renvoie le message d'erreur, ou None."""
    if len(mot_de_passe) < 8 or not re.search(r"[A-Za-zÀ-ÿ]", mot_de_passe) or not re.search(r"\d", mot_de_passe):
        return "Le mot de passe doit contenir au moins 8 caractères, dont une lettre et un chiffre."
    return None


class Coffre:
    """Chiffre les données personnelles (Fernet : AES-128-CBC + HMAC-SHA256) et calcule l'empreinte de l'e-mail."""

    def __init__(self, secret: str):
        self.fernet = Fernet(secret.encode())
        self.cle_email = hashlib.sha256(b"portail-email|" + secret.encode()).digest()

    def chiffrer(self, donnees: dict) -> bytes:
        return self.fernet.encrypt(json.dumps(donnees, ensure_ascii=False).encode())

    def dechiffrer(self, blob: bytes) -> dict:
        return json.loads(self.fernet.decrypt(bytes(blob)).decode())

    def empreinte_email(self, email: str) -> str:
        """Retrouver un compte par e-mail sans stocker l'e-mail en clair."""
        return hmac.new(self.cle_email, normaliser_email(email).encode(), hashlib.sha256).hexdigest()


def normaliser_email(email: str) -> str:
    return email.strip().lower()


def email_valide(email: str) -> bool:
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normaliser_email(email)))


def masquer_email(email: str) -> str:
    local, _, domaine = normaliser_email(email).partition("@")
    return f"{local[:1]}•••@{domaine}" if domaine else "•••"


def initiales(*noms: str) -> str:
    return " ".join(f"{n.strip()[0].upper()}." for n in noms if n and n.strip()) or "—"


def masquer_telephone(tel: str) -> str:
    chiffres = re.sub(r"\D", "", tel or "")
    return f"•• ••• •{chiffres[-2:]}" if len(chiffres) >= 4 else "—"


def nouveau_jeton() -> tuple[str, str]:
    """Jeton de session remis au navigateur, et son empreinte (seule l'empreinte est stockée)."""
    jeton = secrets.token_urlsafe(32)
    return jeton, hashlib.sha256(jeton.encode()).hexdigest()


def empreinte_jeton(jeton: str) -> str:
    return hashlib.sha256(jeton.encode()).hexdigest()
