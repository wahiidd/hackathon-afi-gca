"""Routes du back-office d'Afifa (`/afifa/admin/...`), consommées par le front de l'agent de l'AFI.

Protégées par le mot de passe local `AFIFA_ADMIN_PASSWORD` (.env, jamais dans Git), envoyé par le front dans
l'en-tête `Authorization: Bearer <mot de passe>`. Sans mot de passe configuré, les routes restent fermées (503).
La logique est dans `afifa/backoffice/` ; ici, seulement HTTP. Le contrat est publié par FastAPI (`/docs`).
"""
from __future__ import annotations

import secrets
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response

from afifa import apprentissage as ap
from afifa.backoffice import apprentissage as bo_apprentissage
from afifa.backoffice import questions as bo_questions
from afifa.backoffice import sources as bo_sources
from afifa.communication.limites import Limiteur
from afifa.services import JOURNAL as JOURNAL_BESOINS
from commun.config import Config
from commun.plateforme import ErreurPlateforme

if TYPE_CHECKING:
    from afifa.graphe.pipeline import Afifa


@dataclass
class Chemins:
    """Les journaux locaux lus par le back-office (var/, hors de Git) ; remplacés dans les tests."""
    questions: Path = field(default_factory=lambda: ap.QUESTIONS)
    besoins: Path = field(default_factory=lambda: JOURNAL_BESOINS)
    appris: Path = field(default_factory=lambda: ap.APPRIS)
    references: list[str] | None = None      # messages de référence du contrôle 6 (None : études et jeux de test)


def verifier_admin(config: Callable[[], Config], essais: Limiteur | None = None) -> Callable:
    """Mot de passe local ; D-SEC : au-delà de N mots de passe faux par minute et par adresse, HTTP 429."""
    def _verifier(http: Request,
                  authorization: str | None = Header(None, description="Bearer <AFIFA_ADMIN_PASSWORD>")) -> None:
        attendu = config().secrets.afifa_admin_password
        if attendu is None or not attendu.get_secret_value():
            raise HTTPException(503, "back-office fermé : AFIFA_ADMIN_PASSWORD n'est pas défini dans .env")
        adresse = http.client.host if http.client else "inconnu"
        if essais is not None and (attente := essais.attente(adresse)):
            raise HTTPException(429, f"Trop de mots de passe faux : réessayez dans {attente} s.",
                                headers={"Retry-After": str(attente)})
        donne = (authorization or "").removeprefix("Bearer ").strip()
        if not secrets.compare_digest(donne.encode("utf-8"), attendu.get_secret_value().encode("utf-8")):
            if essais is not None:
                essais.compter(adresse)
            raise HTTPException(401, "mot de passe d'administration manquant ou faux",
                                headers={"WWW-Authenticate": "Bearer"})
    return _verifier


def routes_admin(agent: Callable[[], "Afifa"], chemins: Chemins | None = None,
                 essais: Limiteur | None = None) -> APIRouter:
    chemins = chemins or Chemins()
    r = APIRouter(prefix="/afifa/admin", tags=["back-office"],
                  dependencies=[Depends(verifier_admin(lambda: agent().config, essais))])

    def plateforme():
        return agent().plateforme

    relances = bo_sources.SuiviRelances()

    @r.get("/sources", response_model=bo_sources.TableauSources,
           summary="D-BF15 : état de chaque source (dernière lecture, échec, prochaine lecture, relance)")
    def etat_des_sources(tous: bool = False) -> bo_sources.TableauSources:
        client = plateforme()
        try:
            return bo_sources.tableau(client.fraicheur(), client.taches(), client.controles(),
                                      agent=None if tous else "afifa", relances=relances.etat())
        except ErreurPlateforme as e:
            raise HTTPException(502, f"plateforme indisponible : {e}") from None

    @r.post("/sources/{source_id}/relancer", response_model=bo_sources.ResultatRelance, status_code=202,
            summary="D-BF15 : relancer la lecture d'une source (en arrière-plan ; suivre l'état par GET /sources)")
    def relancer(source_id: str, attendre: bool = False) -> bo_sources.ResultatRelance:
        client = plateforme()
        try:
            if source_id not in {e.source_id for e in client.fraicheur()}:
                raise HTTPException(404, f"source inconnue : {source_id}")
        except ErreurPlateforme as e:
            raise HTTPException(502, f"plateforme indisponible : {e}") from None
        relance = relances.demander(source_id, client.relancer, attendre=attendre)
        if attendre:
            relance = relances.etat()[source_id]
        return bo_sources.ResultatRelance(source=source_id, relance=relance, message={
            "en_cours": "relance demandée : la plateforme relit la source ; suivre l'état par GET /afifa/admin/sources",
            "terminee": "relance terminée", "echec": "la relance a échoué : voir le message"}[relance.statut])

    # ------------------------------------------------------------ D-BF12 : questions mal comprises
    def _liste(langue, dialectes, depuis, limite) -> bo_questions.ListeQuestions:
        return bo_questions.lister(ap.lire(chemins.questions), bo_questions.lire_besoins(chemins.besoins),
                                   ap.charger(chemins.appris), langue=langue, dialectes_seulement=dialectes,
                                   depuis=depuis, limite=limite)

    @r.get("/questions", response_model=bo_questions.ListeQuestions,
           summary="D-BF12 : questions mal comprises, regroupées, les dialectes d'abord (anonymisées)")
    def questions(langue: str | None = None, dialectes: bool = False, depuis: datetime | None = None,
                  limite: int = 200) -> bo_questions.ListeQuestions:
        return _liste(langue, dialectes, depuis, limite)

    @r.get("/questions.csv", summary="D-BF12 : la même liste en CSV (tableur), pour enrichir la base de l'AFI",
           response_class=Response)
    def questions_csv(langue: str | None = None, dialectes: bool = False, depuis: datetime | None = None) -> Response:
        texte = bo_questions.en_csv(_liste(langue, dialectes, depuis, 10_000))
        return Response("\ufeff" + texte, media_type="text/csv; charset=utf-8",
                        headers={"Content-Disposition": 'attachment; filename="questions_mal_comprises.csv"'})

    # ------------------------------------------------------------ D-BF21 : ce qui est appris, annulation
    @r.get("/apprentissage", response_model=bo_apprentissage.VueApprentissage,
           summary="D-BF21 : ajouts appris (publiés, rejetés, annulés) avec leurs contrôles, et le journal")
    def apprentissage() -> bo_apprentissage.VueApprentissage:
        return bo_apprentissage.vue(ap.charger(chemins.appris), ap.lire_journal(chemins.appris))

    @r.post("/apprentissage/{id_ajout}/annuler", response_model=ap.Ajout,
            summary="D-BF21 : annuler un ajout ; il n'est plus utilisé dès la réponse suivante")
    def annuler(id_ajout: str) -> ap.Ajout:
        if not any(a.id == id_ajout for a in ap.charger(chemins.appris).ajouts):
            raise HTTPException(404, f"ajout inconnu : {id_ajout}")
        ajout = ap.annuler(id_ajout, chemins.appris)
        agent().appliquer_apprentissage(chemins.appris)
        return ajout

    @r.post("/apprentissage/cycle", response_model=list[ap.Ajout],
            summary="BF19 : lancer un cycle d'apprentissage (propositions → 6 contrôles → publication ou rejet)")
    def cycle() -> list[ap.Ajout]:
        a = agent()
        if a.vocabulaire_de_base is None:
            raise HTTPException(503, "vocabulaire de la plateforme indisponible : apprentissage impossible")
        reglages = a.config.afifa.apprentissage
        graphe = None
        from afifa.ontologie.generer import EXPORT
        if EXPORT.exists():
            from rdflib import Graph
            graphe = Graph().parse(EXPORT, format="turtle")
        traites = ap.cycle_complet(ap.lire(chemins.questions), a.vocabulaire_de_base, reglages.sessions_distinctes_min,
                                   reglages.similarite_min, graphe, references=chemins.references,
                                   chemin=chemins.appris)
        a.appliquer_apprentissage(chemins.appris)
        return traites

    return r
