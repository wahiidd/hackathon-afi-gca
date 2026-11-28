"""Suivi des commissions (B35 : A-BF05, A-BF09, A-BF10), par des règles fixes, sans LLM (Q37).

- A-BF05 : le référentiel des commissions (`referentiel.yaml`, tiré du cahier [06] III) : dénomination exacte,
  rôle, fondement, précaution ; les seuils de compétence sont absents de nos données (Q16) et Afif le dit.
- A-BF10 : pour chaque dossier, l'historique daté des transmissions, compléments demandés, complétude constatée
  par une personne, réserves et avis ; le délai de l'art. 72 est calculé par l'outil `deadline`
  (`deadline-art72-opinion`) À PARTIR DU DOSSIER COMPLET, jamais de la première transmission.
- A-BF09 : un critère créé après la date limite des offres, ou absent de la méthodologie publiée, est une
  anomalie signalée ; Afif n'élimine aucune offre et ne crée aucun critère.
Chaque élément est un « PROJET À VALIDER » (A-BF18). Les événements sont saisis par une personne et gardés dans un
registre en ajout seul (`var/afif/commissions.jsonl`, hors de Git) ; Afif ne transmet ni ne notifie rien.
"""
from __future__ import annotations

import json
from collections.abc import Callable
from datetime import date, datetime, timezone
from functools import cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

from commun.contrats import EnveloppeOutil, ReponseAgent
from commun.langue.notes_outils import traduire
from commun.plateforme import ClientPlateforme, ErreurPlateforme, PlateformeIndisponible
from commun.verificateur import TableFaits, formater, verifier

ICI = Path(__file__).resolve().parent
REGISTRE_PAR_DEFAUT = ICI.parents[1] / "var" / "afif" / "commissions.jsonl"
REGLE_ART72 = "deadline-art72-opinion"
PROJET = "PROJET À VALIDER : cette orientation n'est pas une décision ; elle revient à la personne ou à l'organe habilité."
FICTIF = "Données fictives (démonstration) : aucun vrai marché."

LIBELLES = {"transmis": "transmis", "complement_demande": "complément demandé", "complet": "dossier complet constaté",
            "reserve": "réserve", "reserve_levee": "réserve levée", "avis": "avis"}
TypeEvenement = Literal["transmis", "complement_demande", "complet", "reserve", "reserve_levee", "avis"]


class Evenement(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: TypeEvenement
    date: date
    auteur: str = Field(min_length=2, max_length=80, description="Rôle de la personne qui saisit (pas un nom)")
    piece: str | None = Field(None, max_length=200)
    note: str | None = Field(None, max_length=300)


class Critere(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nom: str = Field(min_length=1, max_length=120)
    publie: bool                                   # dans la méthodologie annoncée par le cahier des charges ?
    date: date                                     # date de création du critère


class Dossier(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ref: str = Field(min_length=1, max_length=40)
    objet: str | None = Field(None, max_length=200)
    commission: str
    fictif: bool = False
    date_limite_offres: date | None = None
    criteres: list[Critere] = []
    evenements: list[Evenement] = []


class Echeance(BaseModel):
    regle: str = REGLE_ART72
    declencheur: date | None = None
    echeance: date | None = None
    unite: str | None = None
    statut: str | None = None
    explication: str
    notes: list[str] = []
    sources: list[dict] = []


class SuiviDossier(BaseModel):
    ref: str
    objet: str | None
    commission: str
    nom_commission: str
    fictif: bool
    statut: Literal["non_transmis", "transmis_completude_non_constatee", "incomplet", "complet_avis_attendu",
                    "avis_rendu"]
    historique: list[Evenement]
    pieces_demandees: list[str] = []
    reserves_ouvertes: list[str] = []
    avis: str | None = None
    echeance_art72: Echeance | None = None
    alertes: list[str] = []
    anomalies: list[str] = []
    texte: str
    notes: list[str] = []
    verifie: bool
    projet_a_valider: bool = True


# ---------------------------------------------------------------- référentiel (A-BF05)

@cache
def referentiel() -> dict:
    return yaml.safe_load((ICI / "referentiel.yaml").read_text(encoding="utf-8"))


def commission(identifiant: str) -> dict:
    for c in referentiel()["commissions"]:
        if c["id"] == identifiant:
            return c
    raise KeyError(f"commission inconnue : {identifiant}")


def identifiants() -> list[str]:
    return [c["id"] for c in referentiel()["commissions"]]


# ---------------------------------------------------------------- dossiers : démo + registre

def dossiers_demo() -> list[Dossier]:
    brut = yaml.safe_load((ICI / "demo.yaml").read_text(encoding="utf-8"))
    return [Dossier.model_validate(d | {"fictif": True}) for d in brut["dossiers"]]


class RegistreCommissions:
    """Les événements saisis par une personne, en ajout seul (JSONL). Rien n'est jamais réécrit ni effacé."""

    def __init__(self, chemin: Path = REGISTRE_PAR_DEFAUT):
        self.chemin = Path(chemin)

    def ajouter(self, ref: str, commission_id: str, evenement: Evenement, objet: str | None = None) -> None:
        commission(commission_id)                                   # refuse une commission inconnue
        self.chemin.parent.mkdir(parents=True, exist_ok=True)
        ligne = {"ref": ref, "commission": commission_id, "objet": objet, "evenement": evenement.model_dump(mode="json"),
                 "enregistre_le": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        with self.chemin.open("a", encoding="utf-8") as f:
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")

    def dossiers(self) -> list[Dossier]:
        if not self.chemin.exists():
            return []
        par_ref: dict[str, Dossier] = {}
        for ligne in self.chemin.read_text(encoding="utf-8").splitlines():
            if not ligne.strip():
                continue
            e = json.loads(ligne)
            d = par_ref.setdefault(e["ref"], Dossier(ref=e["ref"], objet=e.get("objet"), commission=e["commission"]))
            d.evenements.append(Evenement.model_validate(e["evenement"]))
        return list(par_ref.values())


# ---------------------------------------------------------------- analyse d'un dossier (A-BF10, A-BF09)

def _jj(d: date | str | None) -> str:
    return formater(d, "fr") if d else "?"


def _statut(evenements: list[Evenement]) -> str:
    if not evenements:
        return "non_transmis"
    if any(e.type == "avis" for e in evenements):
        return "avis_rendu"
    dernier_complet = max((e.date for e in evenements if e.type == "complet"), default=None)
    derniere_demande = max((e.date for e in evenements if e.type == "complement_demande"), default=None)
    if dernier_complet and (derniere_demande is None or dernier_complet >= derniere_demande):
        return "complet_avis_attendu"
    if derniere_demande:
        return "incomplet"
    return "transmis_completude_non_constatee"


def _reserves_ouvertes(evenements: list[Evenement]) -> list[str]:
    ouvertes: list[str] = []
    for e in evenements:
        libelle = e.piece or e.note or "réserve"
        if e.type == "reserve" and libelle not in ouvertes:
            ouvertes.append(libelle)
        elif e.type == "reserve_levee" and libelle in ouvertes:
            ouvertes.remove(libelle)
    return ouvertes


def _anomalies_evaluation(d: Dossier) -> list[str]:
    """A-BF09 : aucun critère créé après publication (après la date limite des offres) ni hors méthodologie."""
    anomalies = []
    for c in d.criteres:
        if d.date_limite_offres and c.date > d.date_limite_offres:
            anomalies.append(f"Critère « {c.nom} » créé le {_jj(c.date)}, après la date limite des offres "
                             f"({_jj(d.date_limite_offres)}) : anomalie à examiner par la commission.")
        if not c.publie:
            anomalies.append(f"Critère « {c.nom} » absent de la méthodologie publiée dans le cahier des charges : "
                             f"anomalie à examiner par la commission.")
    return anomalies


def _echeance_art72(d: Dossier, plateforme: ClientPlateforme) -> tuple[Echeance | None, EnveloppeOutil | None]:
    if d.commission != "controle":
        return None, None
    complets = [e.date for e in d.evenements if e.type == "complet"]
    if not complets:
        explication = ("Complétude non constatée : le délai de l'avis (art. 72) ne court qu'à partir du dossier "
                       "complet, constaté par une personne ; la date de transmission ne le déclenche pas.")
        return Echeance(explication=explication), None
    declencheur = max(complets)
    try:
        env = plateforme.outil("deadline", rule_id=REGLE_ART72, trigger_date=declencheur.isoformat())
    except (PlateformeIndisponible, ErreurPlateforme) as e:
        return Echeance(declencheur=declencheur, explication=f"Échéance non calculée : la plateforme ne répond pas "
                                                               f"({type(e).__name__})."), None
    data = env.data or {}
    echeance = date.fromisoformat(data["due_date"]) if data.get("due_date") else None
    return Echeance(declencheur=declencheur, echeance=echeance, unite=data.get("unit"), statut=data.get("status"),
                    explication="Calculée par l'outil deadline à partir de la date du dossier complet.",
                    notes=list(env.notes),
                    sources=[s.model_dump(mode="json") for s in env.sources]), env


def _texte(d: Dossier, s: dict, nom: str) -> str:
    lignes = [f"Dossier {d.ref} — {nom}" + (f" ({FICTIF})" if d.fictif else "")]
    for e in sorted(d.evenements, key=lambda x: x.date):
        detail = " ; ".join(x for x in (e.piece, e.note) if x)
        lignes.append(f"- {_jj(e.date)} : {LIBELLES[e.type]} ({e.auteur})" + (f" — {detail}" if detail else ""))
    statut = {"non_transmis": "non transmis", "transmis_completude_non_constatee": "transmis, complétude non constatée",
              "incomplet": "incomplet, compléments demandés", "complet_avis_attendu": "complet, avis attendu",
              "avis_rendu": "avis rendu"}[s["statut"]]
    lignes.append(f"Statut : {statut}.")
    if s["pieces_demandees"] and s["statut"] == "incomplet":
        lignes.append("Pièces demandées : " + ", ".join(s["pieces_demandees"]) + ".")
    if s["reserves_ouvertes"]:
        lignes.append("Réserves non levées : " + ", ".join(s["reserves_ouvertes"]) + ".")
    ech: Echeance | None = s["echeance_art72"]
    if ech is not None:
        if ech.echeance:
            lignes.append(f"[Réglementaire] Avis de la commission de contrôle (art. 72) : échéance le "
                          f"{_jj(ech.echeance)}, à partir du dossier complet du {_jj(ech.declencheur)} "
                          f"(jours calendaires ; résumé non vérifié, à vérifier sur l'original).")
        else:
            lignes.append(ech.explication)
    lignes += s["alertes"] + s["anomalies"]
    lignes.append(PROJET)
    return "\n".join(lignes)


def saisie(d: Dossier, aujourdhui: Callable[[], date] = date.today) -> str:
    """Ce qu'une personne a saisi pour ce dossier (et la date du jour) : ses dates et références sont permises."""
    c = commission(d.commission)
    return (d.model_dump_json() + " " + json.dumps({"aujourdhui": aujourdhui().isoformat()}) + " "
            + " ".join(f"art. {a}" for a in c["fondement"]["articles"]))


def suivre(d: Dossier, plateforme: ClientPlateforme, aujourdhui: Callable[[], date] = date.today,
           collecte: list[EnveloppeOutil] | None = None) -> SuiviDossier:
    """Le suivi d'un dossier, écrit par le code et contrôlé par le vérificateur (D-BNF1)."""
    c = commission(d.commission)
    evenements = sorted(d.evenements, key=lambda x: x.date)
    statut = _statut(evenements)
    echeance, env = _echeance_art72(d, plateforme)
    if env is not None and collecte is not None:
        collecte.append(env)
    avis = next((e.note or "avis rendu" for e in reversed(evenements) if e.type == "avis"), None)
    date_avis = next((e.date for e in reversed(evenements) if e.type == "avis"), None)
    alertes = []
    if echeance and echeance.echeance:
        if date_avis and date_avis > echeance.echeance:
            alertes.append(f"Alerte : avis rendu le {_jj(date_avis)}, après l'échéance calculée.")
        elif not date_avis and aujourdhui() > echeance.echeance:
            alertes.append(f"Alerte : échéance de l'avis dépassée au {_jj(aujourdhui())}, sans avis enregistré.")
    s = {"statut": statut, "pieces_demandees": [e.piece for e in evenements if e.type == "complement_demande" and e.piece],
         "reserves_ouvertes": _reserves_ouvertes(evenements), "echeance_art72": echeance, "alertes": alertes,
         "anomalies": _anomalies_evaluation(d)}
    texte = _texte(d, s, c["nom"])
    notes = list(echeance.notes) if echeance else []
    if d.fictif:
        notes.append(FICTIF)
    # Les dates viennent de la saisie d'une personne (le « message ») ou de l'outil deadline (l'enveloppe)
    faits = TableFaits().depuis_enveloppe(env) if env else []
    v = verifier(ReponseAgent(texte=texte, faits=faits, notes=notes, source="sans_ia"), enveloppes=[env] if env else [],
                 message_visiteur=saisie(d, aujourdhui))
    if echeance and echeance.notes:                      # A-BF01 : notes de l'outil dites en français (route en français)
        rendues = [traduire(n, "fr") for n in echeance.notes]
        notes = rendues + notes[len(rendues):]
        echeance = echeance.model_copy(update={"notes": rendues})
    return SuiviDossier(ref=d.ref, objet=d.objet, commission=d.commission, nom_commission=c["nom"], fictif=d.fictif,
                        historique=evenements, avis=avis, texte=texte, notes=notes, verifie=v.ok,
                        **{k: s[k] for k in ("statut", "pieces_demandees", "reserves_ouvertes", "alertes", "anomalies")},
                        echeance_art72=echeance)


def texte_referentiel(cible: list[str] | None = None) -> str:
    """A-BF05 : les commissions (toutes, ou celles visées), avec leur fondement ; les seuils manquants sont dits."""
    ref = referentiel()
    lignes = []
    for c in ref["commissions"]:
        if cible and c["id"] not in cible:
            continue
        f = c["fondement"]
        etiquette = "[Réglementaire]" if f["rang"] == 1 else "[Interne AFI]"
        articles = (" art. " + ", ".join(f["articles"])) if f["articles"] else ""
        lignes.append(f"- {etiquette} {c['nom']} : {c['role']} Fondement : {f['texte']}{articles}. "
                      f"Précaution : {c['precaution']}")
    lignes.append(ref["seuils_manquants"])
    lignes.append(f"Source : {ref['source']} ; articles à vérifier sur l'original (version inconnue).")
    lignes.append(PROJET)
    return "\n".join(lignes)
