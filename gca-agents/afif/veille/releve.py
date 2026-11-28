"""Le relevé de veille du jour (B37, A-ANX1), écrit par le code, sans LLM.

Annexe 1 §1.3 du cahier [06] et annexe 3 (« test de veille », « test FAQ ») :
- un relevé chaque jour, y compris « aucune nouvelle publication détectée » quand rien n'a changé ;
- chaque nouveauté : intitulé, rubrique, date de publication et de détection, lien direct, dispositions du
  référentiel potentiellement touchées (passages de `/search?agent=afif`), statut de validation ;
- une nouvelle règle n'est que signalée « à valider par un juriste » : jamais activée ;
- une question de FAQ sans réponse n'est pas une position officielle de l'ONMP ;
- une source en échec ou périmée est dite telle quelle, d'après `/freshness` : « rien de nouveau » ne s'écrit
  que si la source a vraiment tourné. Afif ne répare pas la plateforme.
Le résumé fidèle d'une nouveauté demande l'original : la veille ne lit que l'intitulé, Afif le dit.
"""
from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta, timezone
from typing import TYPE_CHECKING

from afif.graphe import redaction
from afif.graphe.appel_direct import appeler, etiquette
from afif.juridique.citations import SOURCES_JURIDIQUES, citation_juridique
from afif.veille.validations import A_VALIDER, RegistreValidations
from commun.contrats import EnveloppeOutil, EtatSource, SourceOutil
from commun.plateforme import ErreurPlateforme, PlateformeIndisponible
from commun.verificateur import formater, remplir
from commun.verificateur.sources import ETIQUETTES_RANG

if TYPE_CHECKING:
    from afif.communication.contrat import ReponseAfif
    from afif.graphe.pipeline import Afif, Tour

RUBRIQUES = {"announcement": "annonce", "tender": "appel d'offres", "award": "résultat d'attribution",
             "annual_plan_project": "projet de plan annuel", "legal_texts": "textes juridiques", "guide": "guide",
             "faq": "FAQ", "opinion": "avis", "exclusion_list": "liste d'exclusion", "page": "page du portail"}
RUBRIQUES_JURIDIQUES = {"legal_texts", "guide", "faq", "opinion", "page"}
SOURCES_VEILLE = {"onmp_watch": "Portail ONMP/HAICOP", "jort": "JORT"}
LIMITE = 20
COMPARAISON_MAX = 3


def jour_ouvrable_precedent(jour: date) -> date:
    d = jour - timedelta(days=1)
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    return d


def _jj(d) -> str:
    return formater(d, "fr")


# ---------------------------------------------------------------- état des sources (/freshness)

def _etats(afif: Afif, tour: Tour) -> tuple[dict[str, EtatSource], EnveloppeOutil | None]:
    """L'état des sources de veille, et une enveloppe pour que leurs dates soient des faits citables."""
    try:
        etats = {e.source_id: e for e in afif.plateforme.fraicheur() if e.source_id in SOURCES_VEILLE}
    except (PlateformeIndisponible, ErreurPlateforme):
        tour.panne_plateforme = True
        return {}, None
    if not etats:
        return {}, None
    data = {sid: {"state": e.state, "last_success": e.last_success and e.last_success.isoformat(),
                  "last_failure": e.last_failure and e.last_failure.isoformat()} for sid, e in etats.items()}
    env = EnveloppeOutil(tool="freshness", data=data, appel_id=uuid.uuid4().hex[:12],
                         sources=[SourceOutil(source_id="freshness", state="ok",
                                              last_success=datetime.now(timezone.utc))])
    tour.enveloppes.append(env)
    tour.table.depuis_enveloppe(env)
    return etats, env


def _phrase_etat(nom: str, sid: str, etat: EtatSource | None, env: EnveloppeOutil | None, tour: Tour) -> str | None:
    """Une phrase si la source n'est pas à jour (None si elle l'est)."""
    if etat is None:
        return f"{nom} : état de la source inconnu (la plateforme ne l'a pas donné) ; le relevé peut être incomplet."
    if not etat.a_signaler:
        return None
    reussite = etiquette(tour, env, f"{sid}.last_success") if env else None
    echec = etiquette(tour, env, f"{sid}.last_failure") if env else None
    depuis = f" (dernier échec : {echec})" if echec else ""
    derniere = f"dernière lecture réussie : {reussite}" if reussite else "jamais chargée"
    if etat.state == "failing":
        cause = (etat.last_error or "").splitlines()[0][:120] if etat.last_error else ""
        cause = cause if cause and not any(c.isdigit() for c in cause) else ""
        return (f"{nom} : source en échec{depuis}, {derniere}. Un relevé vide ne veut donc PAS dire qu'il n'y a "
                f"rien de nouveau : la source n'a pas pu être lue." + (f" Cause signalée : « {cause} »." if cause else ""))
    return (f"{nom} : source dans l'état « {etat.state} » ({derniere}) ; ses résultats peuvent manquer des "
            f"publications récentes.")


# ---------------------------------------------------------------- comparaison avec le référentiel

def _dispositions(afif: Afif, tour: Tour, titre: str) -> list[str]:
    """Les dispositions du référentiel que la nouveauté pourrait toucher (rapprochement par le texte, à vérifier)."""
    try:
        passages = afif.plateforme.chercher(titre, limit=COMPARAISON_MAX)
    except (PlateformeIndisponible, ErreurPlateforme, ValueError):
        return []
    lignes, vues = [], set()
    for p in passages:
        if p.doc_kind not in SOURCES_JURIDIQUES:
            continue
        c = citation_juridique(p, {"legal_version": p.legal_version, "in_force_from": p.in_force_from})
        if (c.citation, c.article) in vues:
            continue
        vues.add((c.citation, c.article))
        tour.citations.append(c)
        article = f"article {c.article} du " if c.article else ""
        lignes.append(f"{ETIQUETTES_RANG.get(c.rang or 0, '[Recommandation]')} {article}{c.citation}")
    return lignes


def _bloc_validation(statut: str) -> str:
    if statut == A_VALIDER:
        return ("Statut : à valider par un juriste. Aucune règle n'est activée : la collecte ne vaut pas "
                "validation juridique.")
    if statut == "validé":
        return ("Statut : validé par le juriste. Afif n'active rien lui-même : le paramétrage d'une règle ou d'un "
                "délai reste une action humaine.")
    return "Statut : rejeté par le juriste (motif au registre de veille)."


# ---------------------------------------------------------------- les deux sources

def _onmp(afif: Afif, tour: Tour, depuis: date, etat, env_etat, registre: RegistreValidations, details: dict) -> list[str]:
    nom = SOURCES_VEILLE["onmp_watch"]
    env = appeler(afif, tour, "onmp_watch", since=depuis.isoformat(), limit=LIMITE)
    probleme = _phrase_etat(nom, "onmp_watch", etat, env_etat, tour)
    if env is None:
        details["onmp"] = {"resultat": "indisponible"}
        return [f"{nom} : l'outil de veille n'a pas répondu ; aucun relevé possible aujourd'hui."]
    data = env.data or {}
    items = data.get("items") or []
    details["onmp"] = {"resultat": data.get("result"), "nouveautes": []}
    lignes = []
    if not items:
        if probleme:
            lignes.append(probleme)
        else:
            controle = etiquette(tour, env, "last_check")
            pages = etiquette(tour, env, "watched_pages")
            lignes.append(f"{nom} : aucune nouvelle publication détectée"
                          + (f" (dernier contrôle : {controle} ; {pages} pages suivies)." if controle and pages else "."))
        return lignes
    if probleme:
        lignes.append(probleme)
    total = etiquette(tour, env, "count")
    lignes.append(f"{nom} : {total} nouveauté(s) ou modification(s) depuis le {etiquette(tour, env, 'since')}.")
    for i, it in enumerate(items):
        statut = registre.statut(it["url"])
        rubrique = RUBRIQUES.get(it.get("kind"), it.get("kind") or "?")
        publie = etiquette(tour, env, f"items[{i}].published_on")
        detecte = etiquette(tour, env, f"items[{i}].detected_at")
        change = "nouvelle" if it.get("change") == "new" else "modifiée"
        lignes.append(f"- « {it.get('title') or 'sans titre'} » — rubrique : {rubrique} ; {change} ; "
                      + (f"publiée le {publie} ; " if publie else "date de publication non lue ; ")
                      + (f"détectée le {detecte}." if detecte else "date de détection inconnue."))
        lignes.append(f"  Lien : {it['url']}")
        lignes.append("  Résumé : non rédigé, la veille ne lit que l'intitulé ; à établir sur l'original.")
        dispositions: list[str] = []
        if it.get("kind") in RUBRIQUES_JURIDIQUES:
            dispositions = _dispositions(afif, tour, it.get("title") or "")
            lignes.append("  Dispositions du référentiel potentiellement touchées (rapprochement à vérifier) : "
                          + ("; ".join(dispositions) if dispositions else "aucune disposition rapprochée") + ".")
            if it.get("kind") == "faq":
                lignes.append("  FAQ : une question sans réponse n'est pas une position officielle de l'ONMP ; une "
                              "réponse particulière doit être replacée dans son contexte avant tout usage.")
            lignes.append("  " + _bloc_validation(statut))
        else:
            lignes.append("  Publication de marché, pas une règle : pas de comparaison au référentiel.")
        details["onmp"]["nouveautes"].append({"url": it["url"], "rubrique": it.get("kind"), "statut": statut,
                                              "dispositions": dispositions})
    return lignes


def _jort(afif: Afif, tour: Tour, depuis: date, etat, env_etat, registre: RegistreValidations, details: dict) -> list[str]:
    nom = SOURCES_VEILLE["jort"]
    env = appeler(afif, tour, "jort_watch", topic="procurement", limit=LIMITE)
    probleme = _phrase_etat(nom, "jort", etat, env_etat, tour)
    if env is None:
        details["jort"] = {"resultat": "indisponible"}
        return [f"{nom} : l'outil de veille n'a pas répondu ; aucun relevé possible aujourd'hui."]
    textes = [(i, t) for i, t in enumerate(env.data or []) if str(t.get("issue_date") or "") >= depuis.isoformat()]
    details["jort"] = {"textes": [t.get("title") for _, t in textes], "source_en_echec": bool(probleme)}
    if probleme:
        return [probleme]
    if not textes:
        return [f"{nom} : aucune nouvelle publication détectée sur les marchés publics depuis le "
                f"{_jj(depuis)}."]
    lignes = [f"{nom} : texte(s) sur les marchés publics paru(s) depuis le {_jj(depuis)} :"]
    for i, t in textes:
        numero, parution = etiquette(tour, env, f"[{i}].issue_no"), etiquette(tour, env, f"[{i}].issue_date")
        lignes.append(f"- « {t.get('title')} » — JORT n° {numero} du {parution}.")
        lignes.append("  Résumé : non rédigé ; extraction du PDF non vérifiée, à vérifier sur l'original.")
        dispositions = _dispositions(afif, tour, t.get("title") or "")
        lignes.append("  Dispositions du référentiel potentiellement touchées (rapprochement à vérifier) : "
                      + ("; ".join(dispositions) if dispositions else "aucune disposition rapprochée") + ".")
        lignes.append("  " + _bloc_validation(A_VALIDER))
    return lignes


# ---------------------------------------------------------------- le relevé

def releve(afif: Afif, tour: Tour, debut: float, registre: RegistreValidations | None = None,
           depuis: date | None = None) -> ReponseAfif:
    registre = registre or RegistreValidations()
    jour = afif.aujourd_hui()
    depuis = depuis or jour_ouvrable_precedent(jour)
    tour.saisies = f"{tour.saisies} aujourd'hui {jour.isoformat()} depuis {depuis.isoformat()}".strip()
    details: dict = {"jour": jour.isoformat(), "depuis": depuis.isoformat(), "jour_ouvrable": jour.weekday() < 5}
    etats, env_etat = _etats(afif, tour)
    lignes = [f"Relevé de veille du {_jj(jour)} (publications depuis le {_jj(depuis)})."]
    if jour.weekday() >= 5:
        lignes.append("Jour non ouvrable : la veille automatique du portail tourne du lundi au vendredi.")
    lignes.append("")
    lignes += _onmp(afif, tour, depuis, etats.get("onmp_watch"), env_etat, registre, details)
    lignes.append("")
    lignes += _jort(afif, tour, depuis, etats.get("jort"), env_etat, registre, details)
    lignes.append("")
    if tour.citations:
        lignes.append("Références du référentiel : résumés non vérifiés, à vérifier sur l'original (version inconnue).")
    texte = remplir("\n".join(lignes), tour.table, tour.langue)
    texte += "\n" + redaction.bloc_sources([], [e for e in tour.enveloppes if e.tool != "freshness"], tour.langue)
    return afif._reponse(tour, debut, texte, "sans_ia", "veille", projet=True, details=details)
