"""Routes typées des délais (A-ANX2, B30) : réponse exacte, sans LLM.

- `GET /afif/delais/regles?scope=procurement` : le référentiel (règles de la plateforme + fiche d'Afif : catégorie,
  phase, déclencheur, pièce, responsable) ;
- `GET /afif/delais/calcul?regle=deadline-art104-file&declencheur=2026-11-02[&unite=working][&a_la_date=…]` :
  l'échéance avec le détail du calcul, l'article, les conflits (les deux dates, sans choisir) et la situation à une
  date (rappel, échéance, dépassement). Toujours « PROJET À VALIDER ».
"""
from __future__ import annotations

from datetime import date
from typing import Any, Literal

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel

from afif.communication.contrat import ReponseAfif, SourceReponse
from afif.delais import moteur
from afif.delais.referentiel import LIBELLES_CATEGORIE, charger_referentiel
from commun.langue.notes_outils import traduire
from commun.plateforme import ErreurPlateforme, PlateformeIndisponible

routeur = APIRouter(tags=["délais"])
MOTIF_REGLE = r"^[a-z0-9][a-z0-9:\-]{2,80}$"


class RegleDelai(BaseModel):
    rule_id: str
    resume: str | None
    duree: int | None
    unite: str | None
    sens: str | None
    evenement: str | None
    article: str | None
    document: str | None
    statut: str | None
    verifie: bool | None
    categorie: str
    libelle_categorie: str
    phase: str
    declencheur: str
    piece: str
    responsable: str


class ReferentielDelais(BaseModel):
    regles: list[RegleDelai]
    sources: list[SourceReponse]
    notes: list[str]


@routeur.get("/afif/delais/regles", response_model=ReferentielDelais,
             summary="Référentiel des délais : règles de la plateforme et fiches d'Afif (A-ANX2)")
def regles(request: Request, scope: str | None = Query(None, pattern=r"^(procurement|land|zone:\d{5,7})$")):
    afif = request.app.state.afif
    try:
        enveloppe = afif.plateforme.outil("deadline_rules", **({"scope": scope} if scope else {}))
    except PlateformeIndisponible as e:
        raise HTTPException(503, f"plateforme de données indisponible : {e}") from None
    except ErreurPlateforme as e:
        raise HTTPException(400, str(e)) from None
    referentiel = charger_referentiel()
    lignes: list[RegleDelai] = []
    for r in enveloppe.data:
        fiche = referentiel.fiche(r["rule_id"])
        lignes.append(RegleDelai(
            rule_id=r["rule_id"], resume=r.get("summary"), duree=r.get("n"), unite=r.get("unit"),
            sens=r.get("direction"), evenement=r.get("event"), article=r.get("article"), document=r.get("document"),
            statut=r.get("status"), verifie=r.get("verified"), categorie=fiche.categorie,
            libelle_categorie=LIBELLES_CATEGORIE[fiche.categorie], phase=fiche.phase, declencheur=fiche.declencheur,
            piece=fiche.piece, responsable=fiche.responsable))
    sources = [SourceReponse(source_id=s.source_id, citation=f"Plateforme de données de l'AFI, source « {s.source_id} »",
                             date=s.data_as_of or s.last_success) for s in enveloppe.sources]
    notes = [traduire(n, "fr") for n in enveloppe.notes]            # A-BF01 : route en français
    # A-ANX2 : les règles que seul le référentiel YAML définit (bloc `calcul`), dans la version valable aujourd'hui
    locales = moteur.regles_du_referentiel(referentiel, afif.aujourd_hui(), exclure={x.rule_id for x in lignes})
    if not scope or scope == "procurement":
        for r in locales:
            fiche = referentiel.regles[r["rule_id"]]
            lignes.append(RegleDelai(
                rule_id=r["rule_id"], resume=r["summary"], duree=r["n"], unite=r["unit"], sens=r["direction"],
                evenement=r["event"], article=r["article"], document=r["document"], statut=r["status"],
                verifie=r["verified"], categorie=fiche.categorie, libelle_categorie=LIBELLES_CATEGORIE[fiche.categorie],
                phase=fiche.phase, declencheur=fiche.declencheur, piece=fiche.piece, responsable=fiche.responsable))
        if locales:
            src = moteur.source(referentiel)
            sources.append(SourceReponse(source_id=src.source_id, citation=moteur.CITATION_SOURCE,
                                         date=src.data_as_of))
            notes.append(moteur.NOTE_SOURCE)
    return ReferentielDelais(regles=lignes, sources=sources, notes=notes)


@routeur.get("/afif/delais/calcul", response_model=ReponseAfif,
             summary="Échéance d'un délai, détail du calcul, conflits et situation à une date (A-ANX2)")
def calcul(request: Request, regle: str = Query(pattern=MOTIF_REGLE), declencheur: date = Query(),
           unite: Literal["calendar", "working"] | None = None, a_la_date: date | None = None) -> Any:
    reponse = request.app.state.afif.delai(regle, declencheur, unite, a_la_date)
    erreur = reponse.details.get("erreur")
    if erreur == "regle_inconnue":
        raise HTTPException(404, f"règle de délai inconnue : {regle} (voir /afif/delais/regles)")
    if erreur == "plateforme":
        raise HTTPException(503, "plateforme de données indisponible")
    return reponse
