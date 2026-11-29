"""B19 : l'apprentissage contrôlé d'Afifa (D-BF18, D-BF19, D-BF21, D-BNF15, D-BNF16, D-BNF17, D-BNF18).

La boucle : Afifa note les questions mal comprises (journal.py, anonymisées) → on en tire des propositions de
synonymes (proposer.py) → 6 contrôles automatiques → publication ou rejet, au journal, versionné (registre.py) →
Afifa charge les ajouts publiés au démarrage ; un agent de l'AFI peut annuler un ajout ou revenir à une version.
La mesure (BNF17) compare, langue par langue, les questions comprises avant et après.

    python -m afifa.apprentissage cycle        # propose, contrôle, publie (journal de var/apprentissage/)
    python -m afifa.apprentissage journal      # ce qui a été appris ou rejeté, et pourquoi
    python -m afifa.apprentissage annuler ID   # BF21
    python -m afifa.apprentissage revenir N    # BNF15
    python -m afifa.apprentissage mesurer      # BNF17 : avant / après, par langue
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from afifa.apprentissage.journal import QUESTIONS, Question, lire, noter
from afifa.apprentissage.proposer import Proposition, forme, proposer
from afifa.apprentissage.registre import (APPRIS, Ajout, Controle, annuler, appliquer, appliquer_si_possible, charger,
                                          controler, cycle, lire_journal, revenir)
from commun.vocabulaire import Vocabulaire

RACINE = Path(__file__).resolve().parents[2]
# Mots à majuscule fréquents en tête de phrase : pas des noms de personne (anonymisation, D-BNF16)
COURANTS = {"bonjour", "bonsoir", "salut", "salam", "aslema", "merci", "je", "j'ai", "nous", "vous", "le", "la", "les",
            "un", "une", "des", "quel", "quelle", "quels", "est", "zone", "zones", "lot", "lots", "terrain", "prix",
            "hello", "hi", "thanks", "i", "the", "what", "where", "ich", "die", "der", "das", "merhaba", "agence",
            "fonciere", "industrielle", "afi", "apii", "apia", "tia", "tunisie", "tunisia", "sidi", "ben", "el"}
LANGUES_BCP47 = {"fr": "fr", "en": "en", "ar": "ar", "de": "de", "tr": "tr", "tn": "aeb-Latn", "dz": "arq-Latn",
                 "ly": "ayl-Latn"}

__all__ = ["QUESTIONS", "APPRIS", "Question", "Proposition", "Ajout", "Controle", "noter", "lire", "proposer",
           "controler", "cycle", "annuler", "revenir", "appliquer", "appliquer_si_possible", "charger",
           "lire_journal", "comprendre", "noms_propres", "messages_de_reference", "cycle_complet", "mesurer"]


def noms_propres(vocabulaire: Vocabulaire | None) -> set[str]:
    """Les noms propres connus (lieux, zones) et les mots courants : l'anonymiseur ne les retire pas."""
    noms = set(COURANTS)
    if vocabulaire is not None:
        for l in vocabulaire.lieux:
            for n in [l.cle, *l.noms, *l.synonymes]:
                noms.add(forme(n))
                noms.update(forme(n).split())
        for z in vocabulaire.zones:
            for n in z.noms:
                noms.add(forme(n))
                noms.update(forme(n).split())
    return noms


def comprendre(message: str, vocabulaire: Vocabulaire) -> dict:
    """Ce que le code tire d'un message, sans LLM : critères de recherche, cible du score, zone nommée."""
    from afifa.graphe import regles
    from afifa.graphe.langue import detecter
    from afifa.traitement.qualification import arguments_score
    from commun.llm.garde_arguments import _dans, normaliser
    c = dict(regles.criteres(message, detecter(message).code, vocabulaire))
    if score := arguments_score(message, vocabulaire):
        c["score"] = {k: v for k, v in score.items() if k != "limit"}
    texte = normaliser(message)
    zones = sorted({z.code for z in vocabulaire.zones for n in z.noms
                    if len(normaliser(n).strip()) >= 4 and _dans(normaliser(n).strip(), texte)})
    if zones:
        c["zones"] = zones
    return c


def messages_de_reference(racine: Path = RACINE) -> list[str]:
    """Les messages des études, du jeu de test et de la campagne : ce qui est compris ne doit pas changer (BF19)."""
    import yaml
    messages: set[str] = set()

    def parcourir(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("message", "question") and isinstance(v, str):
                    messages.add(v)
                else:
                    parcourir(v)
        elif isinstance(x, list):
            for v in x:
                parcourir(v)
    fichiers = [*(racine / "tests" / "jeu_test").rglob("*"), *(racine / "tests" / "campagne").rglob("*"),
                racine / "docs" / "etude_comportement.json", racine / "docs" / "etude_conversations.json"]
    for p in fichiers:
        if p.suffix == ".json" and p.exists():
            parcourir(json.loads(p.read_text(encoding="utf-8")))
        elif p.suffix in (".yaml", ".yml"):
            parcourir(yaml.safe_load(p.read_text(encoding="utf-8")))
    return sorted(messages)


def _coherence_par_lot(propositions: list[Proposition], graphe) -> dict[str, list[str]]:
    """Le raisonneur une seule fois pour tout le lot (7 s), puis une par une seulement en cas d'incohérence."""
    from rdflib import Graph, Literal
    from rdflib.namespace import SKOS

    from afifa.ontologie.controle import incoherences
    from afifa.ontologie.generer import AFI

    def iri(p: Proposition):
        if p.cible.sorte == "zone":
            return AFI[f"zone_{p.cible.cle}"]
        if p.cible.sorte == "activite":
            return AFI[f"activite_{p.cible.cle}"]
        from afifa.ontologie.concepts import IndexConcepts
        c = [x for x in IndexConcepts(graphe).chercher(p.cible.cle) if x.famille == "Lieu"]
        return c[0].iri if c else None

    def essayer(lot: list[Proposition]) -> list[str]:
        g = Graph()
        for t in graphe:
            g.add(t)
        for p in lot:
            if (sujet := iri(p)) is not None:
                from rdflib import URIRef
                g.add((URIRef(str(sujet)), SKOS.altLabel, Literal(p.terme, lang=LANGUES_BCP47.get(
                    p.langues[0] if p.langues else "fr", "fr"))))
        return incoherences(g)
    if not propositions:
        return {}
    if not essayer(propositions):
        return {p.terme: [] for p in propositions}
    return {p.terme: essayer([p]) for p in propositions}


def cycle_complet(questions: list[Question], vocabulaire: Vocabulaire, sessions_min: int, similarite_min: float,
                  graphe=None, references: list[str] | None = None, chemin: Path = APPRIS) -> list[Ajout]:
    """Une boucle d'apprentissage : propositions → 6 contrôles → publication ou rejet (au journal, versionné)."""
    registre = charger(chemin)
    deja = appliquer(vocabulaire, registre.publies())             # ce qui est déjà appris compte comme connu
    props = proposer(questions, deja, similarite_min)
    references = messages_de_reference() if references is None else references
    coherences = _coherence_par_lot(props, graphe) if graphe is not None else None
    connus = noms_propres(deja)
    return cycle(props, lambda p: controler(p, deja, sessions_min, connus, comprendre, references,
                                            (lambda q: coherences.get(q.terme, [])) if coherences is not None
                                            else None), chemin)


def mesurer(questions: list[str], langues: list[str], avant: Vocabulaire, apres: Vocabulaire) -> dict:
    """BNF17 : par langue, la part des questions comprises par le code avant et après l'apprentissage.

    Une question est comprise quand le code en tire au moins un critère reconnu. Une activité recopiée telle quelle
    (« masna3 » après « bech na3mel ») n'est pas comprise : la plateforme la refuserait (« activité non reconnue »).
    """
    par_langue: dict[str, dict[str, int]] = defaultdict(lambda: {"questions": 0, "avant": 0, "apres": 0})
    for q, lg in zip(questions, langues):
        m = par_langue[lg]
        m["questions"] += 1
        m["avant"] += comprise(q, avant)
        m["apres"] += comprise(q, apres)
    return dict(par_langue)


def comprise(message: str, vocabulaire: Vocabulaire) -> bool:
    """Au moins un critère reconnu (une activité hors du vocabulaire ne compte pas)."""
    from commun.llm.garde_arguments import normaliser
    c = comprendre(message, vocabulaire)
    if "activity" in c:
        connues = {normaliser(x).strip() for a in vocabulaire.activites
                   for x in [a.code, *a.libelles, *a.synonymes, a.canonique or ""] if x}
        if normaliser(c["activity"]).strip() not in connues:
            c.pop("activity")
    return bool(c)
