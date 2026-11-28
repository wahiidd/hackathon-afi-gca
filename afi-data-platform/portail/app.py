"""Portail investisseur de la carte AFI+ : comptes et demandes d'acquisition (local, http://127.0.0.1:8840).

- Base : la même PostgreSQL que la plateforme de données, schéma `portail`, rôle `portail_rw` limité à ce schéma
  (créés par init_db.py).
- Comptes : mot de passe haché (scrypt), e-mail retrouvé par empreinte HMAC, profil (nom, téléphone, CIN…) chiffré.
- Demandes : identité du demandeur chiffrée ; le dossier (projet, financement, noms des pièces) en clair.
- Espace agent : Bearer = PORTAIL_ADMIN_PASSWORD. Il ne voit que des valeurs masquées (initiales, e•••@domaine).

Lancer : .venv\\Scripts\\python app.py   (le site y accède par le proxy /api/portail)
"""
import datetime as dt
import hmac
import os
import time
from contextlib import contextmanager
from pathlib import Path

import psycopg
from fastapi import Body, FastAPI, Header, HTTPException
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

import securite as sec

ICI = Path(__file__).parent
STATUTS = {"en_attente", "en_etude", "complements", "acceptee", "refusee", "cloturee"}
DUREE_SESSION = dt.timedelta(days=7)
ESSAIS_MAX, FENETRE = 5, 15 * 60          # 5 mots de passe faux en 15 min -> compte bloqué 15 min


def charger_env() -> None:
    f = ICI / ".env"
    if f.exists():
        for ligne in f.read_text(encoding="utf-8").splitlines():
            if "=" in ligne and not ligne.lstrip().startswith("#"):
                k, v = ligne.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


charger_env()
coffre = sec.Coffre(os.environ["PORTAIL_SECRET"])
app = FastAPI(title="Portail AFI+ (comptes et demandes)")
echecs: dict[str, list[float]] = {}

SCHEMA = """
CREATE TABLE IF NOT EXISTS portail.comptes (
  id                 uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  email_empreinte    text UNIQUE NOT NULL,
  email_masque       text NOT NULL,
  initiales          text NOT NULL,
  profil_chiffre     bytea NOT NULL,
  mot_de_passe       text NOT NULL,
  cree_le            timestamptz NOT NULL DEFAULT now(),
  derniere_connexion timestamptz,
  nb_connexions      integer NOT NULL DEFAULT 0,
  actif              boolean NOT NULL DEFAULT true
);
COMMENT ON COLUMN portail.comptes.profil_chiffre IS 'Prénom, nom, e-mail, téléphone, CIN, sociétés : chiffrés (Fernet), lisibles par le titulaire seul.';
COMMENT ON COLUMN portail.comptes.mot_de_passe IS 'Empreinte scrypt salée, jamais le mot de passe.';
CREATE TABLE IF NOT EXISTS portail.sessions (
  jeton_empreinte text PRIMARY KEY,
  compte_id       uuid NOT NULL REFERENCES portail.comptes(id) ON DELETE CASCADE,
  cree_le         timestamptz NOT NULL DEFAULT now(),
  expire_le       timestamptz NOT NULL
);
CREATE TABLE IF NOT EXISTS portail.demandes (
  reference         text PRIMARY KEY,
  compte_id         uuid REFERENCES portail.comptes(id) ON DELETE SET NULL,
  statut            text NOT NULL DEFAULT 'en_attente',
  soumise_le        timestamptz NOT NULL DEFAULT now(),
  demandeur_type    text NOT NULL,
  demandeur_masque  text NOT NULL,
  demandeur_chiffre bytea NOT NULL,
  code_zone         text,
  zone_nom          text,
  gouvernorat       text,
  lot_num           text,
  surface_m2        numeric,
  projet            text,
  type_acquisition  text,
  dossier           jsonb NOT NULL,
  historique        jsonb NOT NULL,
  motif             text,
  traitee_le        timestamptz
);
COMMENT ON COLUMN portail.demandes.demandeur_chiffre IS 'Identité complète du demandeur (CIN, adresse, téléphone…) chiffrée.';
"""


@contextmanager
def base():
    with psycopg.connect(os.environ["PORTAIL_DATABASE_URL"], row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            yield cur


@app.on_event("startup")
def creer_tables() -> None:
    with base() as cur:
        cur.execute(SCHEMA)


def maintenant() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


# ---------------------------------------------------------------- authentification

def compte_connecte(authorization: str | None, cur) -> dict:
    jeton = (authorization or "").removeprefix("Bearer ").strip()
    if not jeton:
        raise HTTPException(401, "Connectez-vous.")
    cur.execute("""SELECT c.* FROM portail.sessions s JOIN portail.comptes c ON c.id = s.compte_id
                   WHERE s.jeton_empreinte = %s AND s.expire_le > now() AND c.actif""", (sec.empreinte_jeton(jeton),))
    c = cur.fetchone()
    if not c:
        raise HTTPException(401, "Session expirée : reconnectez-vous.")
    return c


def compte_optionnel(authorization: str | None, cur) -> dict | None:
    try:
        return compte_connecte(authorization, cur) if authorization else None
    except HTTPException:
        return None


def agent(authorization: str | None) -> None:
    attendu = os.environ.get("PORTAIL_ADMIN_PASSWORD", "")
    recu = (authorization or "").removeprefix("Bearer ").strip()
    if not attendu or not hmac.compare_digest(recu.encode(), attendu.encode()):
        raise HTTPException(401, "Mot de passe de l'espace agent incorrect.")


def ouvrir_session(cur, compte_id) -> str:
    jeton, empreinte = sec.nouveau_jeton()
    cur.execute("DELETE FROM portail.sessions WHERE expire_le < now()")
    cur.execute("INSERT INTO portail.sessions (jeton_empreinte, compte_id, expire_le) VALUES (%s, %s, %s)",
                (empreinte, compte_id, maintenant() + DUREE_SESSION))
    cur.execute("UPDATE portail.comptes SET derniere_connexion = now(), nb_connexions = nb_connexions + 1 WHERE id = %s",
                (compte_id,))
    return jeton


def vue_titulaire(c: dict) -> dict:
    """Ce que le titulaire voit de son propre compte (profil déchiffré)."""
    return {"id": str(c["id"]), "profil": coffre.dechiffrer(c["profil_chiffre"]), "cree_le": c["cree_le"]}


# ---------------------------------------------------------------- comptes

@app.get("/api/portail/sante")
def sante():
    with base() as cur:
        cur.execute("SELECT count(*) AS n FROM portail.comptes")
        return {"ok": True, "comptes": cur.fetchone()["n"]}


@app.post("/api/portail/comptes", status_code=201)
def creer_compte(d: dict = Body(...)):
    prenom, nom = str(d.get("prenom", "")).strip(), str(d.get("nom", "")).strip()
    email, mdp = str(d.get("email", "")), str(d.get("mot_de_passe", ""))
    if not prenom or not nom or not sec.email_valide(email):
        raise HTTPException(422, "Renseignez le prénom, le nom et une adresse e-mail valide.")
    if err := sec.mot_de_passe_valide(mdp):
        raise HTTPException(422, err)
    profil = {"prenom": prenom, "nom": nom, "email": sec.normaliser_email(email),
              "telephone": str(d.get("telephone", "")).strip(), "cin": "", "societes": []}
    with base() as cur:
        cur.execute("SELECT 1 FROM portail.comptes WHERE email_empreinte = %s", (coffre.empreinte_email(email),))
        if cur.fetchone():
            raise HTTPException(409, "Un compte existe déjà avec cette adresse : connectez-vous.")
        cur.execute("""INSERT INTO portail.comptes (email_empreinte, email_masque, initiales, profil_chiffre, mot_de_passe)
                       VALUES (%s, %s, %s, %s, %s) RETURNING *""",
                    (coffre.empreinte_email(email), sec.masquer_email(email), sec.initiales(prenom, nom),
                     coffre.chiffrer(profil), sec.hacher_mot_de_passe(mdp)))
        c = cur.fetchone()
        return {"jeton": ouvrir_session(cur, c["id"]), "compte": vue_titulaire(c)}


@app.post("/api/portail/session")
def connexion(d: dict = Body(...)):
    email, mdp = str(d.get("email", "")), str(d.get("mot_de_passe", ""))
    cle = coffre.empreinte_email(email)
    recents = [t for t in echecs.get(cle, []) if time.time() - t < FENETRE]
    if len(recents) >= ESSAIS_MAX:
        raise HTTPException(429, "Trop d'essais : réessayez dans 15 minutes.")
    with base() as cur:
        cur.execute("SELECT * FROM portail.comptes WHERE email_empreinte = %s", (cle,))
        c = cur.fetchone()
        if not c or not sec.verifier_mot_de_passe(mdp, c["mot_de_passe"]):
            echecs[cle] = recents + [time.time()]
            raise HTTPException(401, "Adresse e-mail ou mot de passe incorrect.")
        if not c["actif"]:
            raise HTTPException(403, "Ce compte est désactivé : contactez l'AFI.")
        echecs.pop(cle, None)
        return {"jeton": ouvrir_session(cur, c["id"]), "compte": vue_titulaire(c)}


@app.delete("/api/portail/session")
def deconnexion(authorization: str | None = Header(None)):
    with base() as cur:
        cur.execute("DELETE FROM portail.sessions WHERE jeton_empreinte = %s",
                    (sec.empreinte_jeton((authorization or "").removeprefix("Bearer ").strip()),))
    return {"ok": True}


@app.get("/api/portail/moi")
def moi(authorization: str | None = Header(None)):
    with base() as cur:
        c = compte_connecte(authorization, cur)
        cur.execute("""SELECT reference, statut, soumise_le, code_zone, zone_nom, lot_num, projet, motif FROM portail.demandes
                       WHERE compte_id = %s ORDER BY soumise_le DESC""", (c["id"],))
        return {**vue_titulaire(c), "demandes": cur.fetchall()}


@app.put("/api/portail/moi")
def modifier_profil(d: dict = Body(...), authorization: str | None = Header(None)):
    with base() as cur:
        c = compte_connecte(authorization, cur)
        profil = coffre.dechiffrer(c["profil_chiffre"])
        for k in ("prenom", "nom", "telephone", "cin"):
            if k in d:
                profil[k] = str(d[k]).strip()[:120]
        if isinstance(d.get("societes"), list):
            profil["societes"] = [{k: str(s.get(k, ""))[:160] for k in ("name", "rne", "sector")} for s in d["societes"][:20]]
        cur.execute("UPDATE portail.comptes SET profil_chiffre = %s, initiales = %s WHERE id = %s",
                    (coffre.chiffrer(profil), sec.initiales(profil["prenom"], profil["nom"]), c["id"]))
        return {"profil": profil}


# ---------------------------------------------------------------- demandes d'acquisition

@app.post("/api/portail/demandes", status_code=201)
def deposer_demande(brouillon: dict = Body(...), authorization: str | None = Header(None)):
    lot = brouillon.get("lot") or {}
    a = brouillon.get("applicant") or {}
    if not lot.get("lotNum"):
        raise HTTPException(422, "Aucun lot sélectionné.")
    morale = a.get("type") == "morale"
    masque = (f"{(a.get('companyName') or '').strip()[:1].upper()}••• (société)" if morale
              else sec.initiales(a.get("firstName", ""), a.get("lastName", "")))
    projet, fin = brouillon.get("project") or {}, brouillon.get("finance") or {}
    dossier = {   # sans donnée personnelle : le projet, le financement et les noms des pièces
        "projet": {k: projet.get(k) for k in ("name", "nature", "sector", "mainActivity", "description", "requiredArea",
                                              "budget", "directJobs", "indirectJobs", "startDate", "infra")},
        "financement": {k: fin.get(k) for k in ("acquisitionBudget", "fundingMode", "acquisitionType")},
        "lot": {k: lot.get(k) for k in ("governorate", "codeZone", "zoneName", "lotNum", "areaM2", "priceM2",
                                        "indicativePrice", "atAuction", "regionalDev")},
        "pieces": [{"type": x.get("type"), "nom": x.get("fileName")} for x in brouillon.get("documents") or []],
    }
    t = maintenant()
    ref = f"AFI-DA-{t.year}-{os.urandom(3).hex().upper()}"
    hist = [{"status": "soumise", "at": t.isoformat()}, {"status": "en_attente", "at": t.isoformat()}]
    with base() as cur:
        c = compte_optionnel(authorization, cur)
        cur.execute("""INSERT INTO portail.demandes (reference, compte_id, demandeur_type, demandeur_masque, demandeur_chiffre,
                         code_zone, zone_nom, gouvernorat, lot_num, surface_m2, projet, type_acquisition, dossier, historique)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (ref, c["id"] if c else None, "morale" if morale else "physique", masque, coffre.chiffrer(a),
                     lot.get("codeZone"), lot.get("zoneName"), lot.get("governorate"), str(lot.get("lotNum")),
                     lot.get("areaM2"), projet.get("name"), fin.get("acquisitionType"), Jsonb(dossier), Jsonb(hist)))
    return {"reference": ref, "submittedAt": t.isoformat(), "status": "en_attente", "history": hist}


@app.get("/api/portail/demandes/{reference}")
def suivre_demande(reference: str):
    """Suivi par référence : statut et historique seulement, aucune donnée du demandeur."""
    with base() as cur:
        cur.execute("""SELECT reference, statut, soumise_le, historique, zone_nom, lot_num, projet, motif
                       FROM portail.demandes WHERE reference = %s""", (reference.upper(),))
        r = cur.fetchone()
    if not r:
        raise HTTPException(404, "Référence inconnue.")
    return r


# ---------------------------------------------------------------- espace agent AFI

@app.get("/api/portail/admin/comptes")
def admin_comptes(authorization: str | None = Header(None)):
    agent(authorization)
    with base() as cur:
        cur.execute("""SELECT c.id, c.email_masque, c.initiales, c.cree_le, c.derniere_connexion, c.nb_connexions, c.actif,
                              (SELECT count(*) FROM portail.demandes d WHERE d.compte_id = c.id) AS demandes
                       FROM portail.comptes c ORDER BY c.cree_le DESC""")
        return {"comptes": cur.fetchall()}


@app.post("/api/portail/admin/comptes/{compte_id}/actif")
def admin_activer(compte_id: str, d: dict = Body(...), authorization: str | None = Header(None)):
    agent(authorization)
    with base() as cur:
        cur.execute("UPDATE portail.comptes SET actif = %s WHERE id = %s", (bool(d.get("actif")), compte_id))
        if not d.get("actif"):
            cur.execute("DELETE FROM portail.sessions WHERE compte_id = %s", (compte_id,))
    return {"ok": True}


@app.get("/api/portail/admin/demandes")
def admin_demandes(authorization: str | None = Header(None)):
    agent(authorization)
    with base() as cur:
        cur.execute("""SELECT reference, statut, soumise_le, demandeur_type, demandeur_masque, code_zone, zone_nom, gouvernorat,
                              lot_num, surface_m2, projet, type_acquisition, dossier, historique, motif, traitee_le,
                              compte_id IS NOT NULL AS avec_compte
                       FROM portail.demandes ORDER BY soumise_le DESC""")
        return {"demandes": cur.fetchall()}


@app.post("/api/portail/admin/demandes/{reference}/decision")
def admin_decision(reference: str, d: dict = Body(...), authorization: str | None = Header(None)):
    agent(authorization)
    statut, motif = d.get("statut"), (str(d.get("motif") or "").strip()[:500] or None)
    if statut not in STATUTS:
        raise HTTPException(422, "Statut inconnu.")
    if statut in ("refusee", "complements") and not motif:
        raise HTTPException(422, "Indiquez le motif : il est communiqué au demandeur.")
    with base() as cur:
        cur.execute("SELECT historique FROM portail.demandes WHERE reference = %s FOR UPDATE", (reference,))
        r = cur.fetchone()
        if not r:
            raise HTTPException(404, "Référence inconnue.")
        hist = r["historique"] + [{"status": statut, "at": maintenant().isoformat(), "motif": motif}]
        cur.execute("""UPDATE portail.demandes SET statut = %s, motif = %s, historique = %s, traitee_le = now()
                       WHERE reference = %s""", (statut, motif, Jsonb(hist), reference))
    return {"reference": reference, "statut": statut}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("PORTAIL_PORT", 8840)))
