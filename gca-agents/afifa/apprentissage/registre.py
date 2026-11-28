"""D-BF19, D-BF21, D-BNF15, D-BNF17, D-BNF18 : contrôler, publier, journaliser, annuler, revenir en arrière.

Chaque proposition passe 6 contrôles automatiques ; si tous passent, elle est publiée sans agent de l'AFI (BF19),
sinon rejetée ; dans les deux cas, elle est inscrite au journal avec son origine (nombre de conversations, langues,
exemples anonymisés), sa date et le résultat de chaque contrôle (BNF15). Le registre des ajouts
(var/apprentissage/appris.json) est versionné : chaque changement écrit une copie numérotée (versions/), et l'on
peut revenir à une version précédente. Un agent de l'AFI peut consulter le journal et annuler un ajout (BF21) : un
ajout annulé n'est plus chargé par Afifa.

Les 6 contrôles :
1. anonyme : le mot ne contient aucune donnée personnelle (anonymiseur, D-BNF16) ;
2. ni chiffre ni condition : pas de chiffre, pas de prix, de disponibilité ni de condition (D-BNF18) ;
3. plusieurs conversations : vu dans au moins `sessions_distinctes_min` conversations distinctes (D-BNF18) ;
4. source vérifiable : le nom visé existe dans les données de l'AFI (vocabulaire de la plateforme, BF19) ;
5. ontologie cohérente : le raisonneur ne trouve aucune incohérence avec le synonyme ajouté (BF19) ;
6. jeu de test non dégradé : aucun message de référence déjà compris ne change de sens (BF19, BNF17).
"""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

from afifa.apprentissage.journal import DOSSIER, SESSION_INCONNUE
from afifa.apprentissage.proposer import Cible, Proposition
from commun.anonymiser import anonymiser
from commun.vocabulaire import Vocabulaire

APPRIS = DOSSIER / "appris.json"
JOURNAL = DOSSIER / "journal.jsonl"
# D-BNF18 : jamais un prix, une disponibilité ou une condition venus d'un visiteur
INTERDITS = re.compile(r"(prix|price|soum|dinar|\bdt\b|tnd|euro|dollar|gratuit|free|libre|dispo|available|interdi|"
                       r"autoris|allowed|condition|garanti|subvention|aide|metre|m2|سعر|ثمن|مجان|ممنوع|مسموح)",
                       re.IGNORECASE)


class Controle(BaseModel):
    nom: str
    ok: bool
    detail: str


class Ajout(BaseModel):
    id: str
    terme: str
    cible: Cible
    similarite: float
    conversations: int
    langues: list[str]
    exemples: list[str]
    date: datetime
    controles: list[Controle]
    statut: Literal["publie", "rejete", "annule"]
    annule_le: datetime | None = None


class Registre(BaseModel):
    version: int = 0
    ajouts: list[Ajout] = []

    def publies(self) -> list[Ajout]:
        return [a for a in self.ajouts if a.statut == "publie"]


def identifiant(p: Proposition) -> str:
    return hashlib.sha256(f"{p.terme}|{p.cible.sorte}|{p.cible.cle}".encode("utf-8")).hexdigest()[:8]


# ---------------------------------------------------------------- appliquer au vocabulaire

def appliquer(vocabulaire: Vocabulaire, ajouts: list[Ajout]) -> Vocabulaire:
    """Une copie du vocabulaire avec les synonymes publiés (un lieu, une zone ou une activité de plus)."""
    if not ajouts:
        return vocabulaire
    lieux = {l.cle: l for l in vocabulaire.lieux}
    zones = {z.code: z for z in vocabulaire.zones}
    activites = {a.code: a for a in vocabulaire.activites}
    for a in ajouts:
        c = a.cible
        if c.sorte == "lieu" and c.cle in lieux:
            l = lieux[c.cle]
            lieux[c.cle] = l.model_copy(update={"synonymes": [*l.synonymes, a.terme]})
        elif c.sorte == "zone" and c.cle in zones:
            z = zones[c.cle]
            zones[c.cle] = z.model_copy(update={"noms": [*z.noms, a.terme]})
        elif c.sorte == "activite" and c.cle in activites:
            x = activites[c.cle]
            activites[c.cle] = x.model_copy(update={"synonymes": [*x.synonymes, a.terme],
                                                    "canonique": x.canonique or c.nom})
    return vocabulaire.model_copy(update={"lieux": list(lieux.values()), "zones": list(zones.values()),
                                          "activites": list(activites.values())})


def appliquer_si_possible(vocabulaire: Vocabulaire | None, chemin: Path = APPRIS) -> Vocabulaire | None:
    """Au démarrage d'Afifa : les ajouts publiés (les annulés ne sont plus chargés, BF21)."""
    if vocabulaire is None or not Path(chemin).exists():
        return vocabulaire
    return appliquer(vocabulaire, charger(chemin).publies())


# ---------------------------------------------------------------- contrôles

def controler(p: Proposition, vocabulaire: Vocabulaire, sessions_min: int, connus: set[str],
              comprendre: Callable[[str, Vocabulaire], dict], references: list[str],
              coherent: Callable[[Proposition], list[str]] | None) -> list[Controle]:
    c: list[Controle] = []
    anonyme = anonymiser(p.terme, connus) == p.terme and not re.search(r"\d{4,}|@", p.terme)
    c.append(Controle(nom="anonyme", ok=anonyme, detail="aucune donnée personnelle" if anonyme
                      else "le mot ressemble à une donnée personnelle"))
    interdit = INTERDITS.search(p.terme)
    chiffre = re.search(r"\d", p.terme)
    c.append(Controle(nom="ni chiffre ni condition", ok=not (interdit or chiffre),
                      detail="un mot seulement" if not (interdit or chiffre) else
                      f"« {(interdit or chiffre).group(0)} » : prix, disponibilité ou condition jamais appris d'un visiteur"))
    sessions = [s for s in p.sessions if s != SESSION_INCONNUE]
    c.append(Controle(nom="plusieurs conversations", ok=len(sessions) >= sessions_min,
                      detail=f"{len(sessions)} conversation(s) distincte(s), {sessions_min} exigées"))
    existe = {"lieu": [l.cle for l in vocabulaire.lieux], "zone": [z.code for z in vocabulaire.zones],
              "activite": [a.code for a in vocabulaire.activites]}[p.cible.sorte]
    c.append(Controle(nom="source vérifiable", ok=p.cible.cle in existe,
                      detail=f"{p.cible.sorte} « {p.cible.nom} » des données de l'AFI (vocabulaire de la plateforme)"
                      if p.cible.cle in existe else "le nom visé n'est pas dans les données de l'AFI"))
    if coherent is None:
        c.append(Controle(nom="ontologie cohérente", ok=True, detail="ontologie absente : contrôle fait à la génération"))
    else:
        motifs = coherent(p)
        c.append(Controle(nom="ontologie cohérente", ok=not motifs,
                          detail="aucune incohérence (owlrl + contrôles)" if not motifs else "; ".join(motifs[:2])))
    avec = appliquer(vocabulaire, [_ajout(p, [], "publie")])
    # Un message déjà compris ne doit pas changer de sens (« terrain » → Sousse changerait « Je cherche un terrain ») ;
    # un message qui n'était pas compris peut l'être après (c'est le gain)
    changes = []
    for m in references:
        if (avant := comprendre(m, vocabulaire)) and avant != comprendre(m, avec):
            changes.append(m)
    c.append(Controle(nom="jeu de test non dégradé", ok=not changes,
                      detail=f"{len(references)} messages de référence : aucun message compris ne change de sens"
                      if not changes else f"{len(changes)} message(s) compris changent de sens, ex. « {changes[0][:60]} »"))
    return c


def _ajout(p: Proposition, controles: list[Controle], statut: str) -> Ajout:
    return Ajout(id=identifiant(p), terme=p.terme, cible=p.cible, similarite=p.similarite,
                 conversations=len([s for s in p.sessions if s != SESSION_INCONNUE]), langues=p.langues,
                 exemples=p.exemples, date=datetime.now(timezone.utc), controles=controles, statut=statut)


# ---------------------------------------------------------------- registre, journal, versions

def charger(chemin: Path = APPRIS) -> Registre:
    return Registre.model_validate_json(Path(chemin).read_text(encoding="utf-8")) if Path(chemin).exists() \
        else Registre()


def _ecrire(registre: Registre, chemin: Path, evenements: list[dict]) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    registre.version += 1
    texte = registre.model_dump_json(indent=1)
    chemin.write_text(texte, encoding="utf-8")
    versions = chemin.parent / "versions"
    versions.mkdir(exist_ok=True)
    (versions / f"appris_v{registre.version}.json").write_text(texte, encoding="utf-8")
    with (chemin.parent / JOURNAL.name).open("a", encoding="utf-8") as f:
        for e in evenements:
            f.write(json.dumps({"date": datetime.now(timezone.utc).isoformat(), "version": registre.version, **e},
                               ensure_ascii=False) + "\n")


def cycle(propositions: list[Proposition], controler_une: Callable[[Proposition], list[Controle]],
          chemin: Path = APPRIS) -> list[Ajout]:
    """Contrôle chaque proposition nouvelle et la publie ou la rejette ; rend les ajouts traités."""
    registre = charger(chemin)
    deja = {a.id for a in registre.ajouts if a.statut != "rejete"}
    rejetes = {a.id: i for i, a in enumerate(registre.ajouts) if a.statut == "rejete"}
    traites: list[Ajout] = []
    for p in propositions:
        if identifiant(p) in deja:
            continue
        controles = controler_une(p)
        ajout = _ajout(p, controles, "publie" if all(c.ok for c in controles) else "rejete")
        if ajout.id in rejetes:                                    # une proposition rejetée peut repasser plus tard
            registre.ajouts[rejetes[ajout.id]] = ajout
        else:
            registre.ajouts.append(ajout)
        traites.append(ajout)
    if traites:
        _ecrire(registre, chemin, [{"evenement": a.statut, "id": a.id, "terme": a.terme, "cible": a.cible.nom,
                                    "conversations": a.conversations,
                                    "controles_echoues": [c.nom for c in a.controles if not c.ok]} for a in traites])
    return traites


def annuler(id_ajout: str, chemin: Path = APPRIS) -> Ajout:
    """BF21 : un agent de l'AFI annule un ajout ; il n'est plus chargé par Afifa."""
    registre = charger(chemin)
    ajout = next(a for a in registre.ajouts if a.id == id_ajout)
    ajout.statut, ajout.annule_le = "annule", datetime.now(timezone.utc)
    _ecrire(registre, chemin, [{"evenement": "annule", "id": ajout.id, "terme": ajout.terme, "cible": ajout.cible.nom}])
    return ajout


def revenir(version: int, chemin: Path = APPRIS) -> Registre:
    """BNF15 : retour à une version précédente du registre (elle devient la nouvelle version)."""
    ancienne = Registre.model_validate_json((chemin.parent / "versions" / f"appris_v{version}.json").read_text(
        encoding="utf-8"))
    courant = charger(chemin)
    ancienne.version = courant.version
    _ecrire(ancienne, chemin, [{"evenement": "retour", "vers_version": version}])
    return ancienne


def lire_journal(chemin: Path = APPRIS) -> list[dict]:
    j = chemin.parent / JOURNAL.name
    return [json.loads(l) for l in j.read_text(encoding="utf-8").splitlines() if l.strip()] if j.exists() else []
