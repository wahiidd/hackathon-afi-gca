"""Campagne d'évaluation du cerveau d'Afifa : langues, vitesse, qualité, score, services, ontologie (D-LIV3, D-BNF2,
D-BNF17, D-BF16, D-BF17).

Rejoue tests/campagne/afifa_campagne.yaml contre la vraie plateforme et le vrai LLM, avec l'historique réel de chaque
conversation. Pour chaque tour : outils, outil attendu, temps (total, LLM, outils), langue et écriture de la réponse,
vérification, refus, score. Pour chaque message, compare aussi ce que le code comprend aujourd'hui (règles et
vocabulaire de la plateforme) avec les concepts que l'ontologie y reconnaît (var/ontologie/afi.ttl) : c'est
l'apport attendu de B17, mesuré sans le supposer.

Occupe Ollama (partagé) environ 20 minutes : à lancer avec l'accord de Wahid.

    python -m outils.campagne_afifa                    # écrit docs/campagne_afifa.json et .md
    python -m outils.campagne_afifa --seulement S-     # les conversations dont l'id commence ainsi
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[1]
JEU = RACINE / "tests" / "campagne" / "afifa_campagne.yaml"
SORTIE = RACINE / "docs" / "campagne_afifa.md"
ONTOLOGIE = RACINE / "var" / "ontologie" / "afi.ttl"
BALISES = re.compile(r"\[\[[A-Z]+:[^\]]*\]\]")
MOT = re.compile(r"[^\W_][\w'’-]*", re.UNICODE)
INTERNES = {"orienter_vers_afi", "poser_question_a_choix"}   # outils internes d'Afifa, sans donnée
FAMILLES_UTILES = {"SecteurActivite", "Lieu", "ServiceAFI", "Commodite", "Organisme", "Lot", "Incitation", "Demarche"}


@dataclass
class Tour:
    conversation: str
    famille: str
    langue: str
    n: int
    message: str
    attendu: str | None = None
    concept: str | None = None
    source: str = ""
    duree_s: float = 0.0
    llm_ms: float = 0.0
    outils_ms: float = 0.0
    langue_reponse: str = ""
    ecriture_reponse: str = ""
    outils: list = field(default_factory=list)
    appels: list = field(default_factory=list)
    outil_ok: bool | None = None
    verification_ok: bool = True
    rejets: int = 0
    intention: str | None = None
    score: dict | None = None
    alternatives: list = field(default_factory=list)
    zones: int = 0
    reponse: str = ""
    code_comprend: dict = field(default_factory=dict)
    ontologie: list = field(default_factory=list)


def charger(chemin: Path = JEU) -> list[dict]:
    return yaml.safe_load(chemin.read_text(encoding="utf-8")) or []


def comprehension_du_code(message: str, langue: str, vocabulaire) -> dict:
    """Ce que le code tire du message aujourd'hui, sans LLM : critères de recherche, cible du score, service."""
    from afifa.graphe import regles
    from afifa.services import orienter
    from afifa.traitement.qualification import arguments_score
    c = dict(regles.criteres(message, langue, vocabulaire))
    score = arguments_score(message, vocabulaire)
    if score:
        c["score"] = {k: v for k, v in score.items() if k != "limit"}
    o = orienter(message, [], bool(c))
    if o is not None:
        c["service"] = o.services or o.sorte
    return c


def concepts_de_l_ontologie(message: str, index) -> list[list[str]]:
    """Les concepts que l'ontologie reconnaît dans le message (groupes de 1 à 3 mots)."""
    mots = MOT.findall(message)
    vus, trouves = set(), []
    for taille in (3, 2, 1):
        for i in range(len(mots) - taille + 1):
            groupe = " ".join(mots[i:i + taille])
            if len(groupe) < 3:
                continue
            for c in index.chercher(groupe):
                if c.famille in FAMILLES_UTILES and c.iri not in vus:
                    vus.add(c.iri)
                    trouves.append([c.famille, c.classe, c.nom, groupe, c.langue_trouvee])
    return trouves


def jouer(afifa, conversations: list[dict], index, afficher: bool = False) -> list[Tour]:
    from afifa.communication.contrat import RequeteChat
    from afifa.graphe.langue import detecter
    tours: list[Tour] = []
    for cv in conversations:
        historique: list[dict] = []
        for i, t in enumerate(cv["tours"], 1):
            o = Tour(conversation=cv["id"], famille=cv["famille"], langue=cv["langue"], n=i, message=t["message"],
                     attendu=t.get("attendu"), concept=t.get("concept"))
            o.code_comprend = comprehension_du_code(t["message"], detecter(t["message"]).code, afifa.vocabulaire)
            o.ontologie = concepts_de_l_ontologie(t["message"], index) if index else []
            t0 = time.monotonic()
            reponse, etat = afifa.repondre_et_tracer(RequeteChat(message=t["message"], history=historique[-20:]))
            o.duree_s = round(time.monotonic() - t0, 1)
            o.llm_ms, o.outils_ms = reponse.durees_ms.get("llm", 0.0), reponse.durees_ms.get("outils", 0.0)
            o.source, o.reponse = reponse.source, reponse.message
            o.appels = [[n, a] for n, a in etat.appels]
            o.outils = sorted({e.tool for e in etat.enveloppes} | {n for n, _ in etat.appels})
            if o.attendu:
                plateforme = [n for n in o.outils if n not in INTERNES]
                o.outil_ok = (not plateforme) if o.attendu == "aucun" else o.attendu in o.outils
            o.verification_ok = bool(reponse.verification.ok)
            o.rejets = len(etat.rejets)
            o.intention = reponse.intention
            if reponse.score:
                o.score = {k: reponse.score.get(k) for k in ("valeur", "sur", "niveau", "partiel", "eliminatoire")}
            o.alternatives = [a["code_zone"] for a in reponse.alternatives]
            o.zones = len(set(BALISES.findall(reponse.message)))
            lue = detecter(BALISES.sub(" ", reponse.message.split("Agence Foncière Industrielle :")[0]))
            o.langue_reponse, o.ecriture_reponse = lue.code, lue.ecriture
            historique += [{"role": "user", "content": t["message"]}, {"role": "assistant", "content": reponse.message}]
            tours.append(o)
            if afficher:
                print(f"{o.conversation:14} {o.n} {o.source:18} {o.langue_reponse:3} {o.duree_s:5.1f} s "
                      f"outil_ok={o.outil_ok} {','.join(o.outils)}", flush=True)
    return tours


def _q(valeurs: list[float], q: float) -> float:
    if not valeurs:
        return 0.0
    v = sorted(valeurs)
    return v[min(len(v) - 1, int(round(q * (len(v) - 1))))]


def rapport(tours: list[Tour], modele: str) -> str:
    l = [f"# Campagne Afifa du {datetime.now():%d/%m/%Y %H:%M}", "",
         f"Modèle `{modele}` · {len(tours)} tours · {len({t.conversation for t in tours})} conversations · "
         f"jeu `tests/campagne/afifa_campagne.yaml`", "",
         "| Langue | Tours | Médiane | p95 | Langue juste | Outil attendu | Vérifié | Sans IA |", "|---|---|---|---|---|---|---|---|"]
    for lg in dict.fromkeys(t.langue for t in tours):
        g = [t for t in tours if t.langue == lg]
        attendus = [t.outil_ok for t in g if t.outil_ok is not None]
        d = [t.duree_s for t in g]
        l.append(f"| {lg} | {len(g)} | {statistics.median(d):.1f} s | {_q(d, .95):.1f} s | "
                 f"{sum(t.langue_reponse == t.langue for t in g)}/{len(g)} | {sum(attendus)}/{len(attendus)} | "
                 f"{sum(t.verification_ok for t in g)}/{len(g)} | {sum(t.source == 'sans_ia' for t in g)} |")
    l += ["", "## Chaque tour", ""]
    for t in tours:
        l += [f"**{t.conversation}.{t.n}** · {t.message} — {t.source}, {t.langue_reponse}/{t.ecriture_reponse}, "
              f"{t.duree_s} s, outils {t.outils or '—'} (attendu {t.attendu}, {t.outil_ok})"
              + (f", score {t.score['valeur']}/{t.score['sur']} {t.score['niveau']}" if t.score else ""),
              f"- code : {json.dumps(t.code_comprend, ensure_ascii=False)} · ontologie : "
              f"{'; '.join(f'{c[3]} → {c[2]} ({c[0]})' for c in t.ontologie) or '—'}",
              f"- réponse : {' '.join(t.reponse.split())[:400]}", ""]
    return "\n".join(l) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seulement", default="")
    parser.add_argument("--sortie", type=Path, default=SORTIE)
    args = parser.parse_args(argv)
    from rdflib import Graph

    from afifa.graphe.pipeline import Afifa
    from afifa.ontologie.concepts import IndexConcepts
    from commun.config import charger_config
    config = charger_config()
    afifa = Afifa.depuis_config(config)
    index = IndexConcepts(Graph().parse(ONTOLOGIE, format="turtle")) if ONTOLOGIE.exists() else None
    afifa.passerelle.prechauffer()
    conversations = [c for c in charger() if c["id"].startswith(args.seulement)]
    tours = jouer(afifa, conversations, index, afficher=True)
    args.sortie.write_text(rapport(tours, config.moteurs.llm.principal.modele), encoding="utf-8")
    args.sortie.with_suffix(".json").write_text(json.dumps([asdict(t) for t in tours], ensure_ascii=False, indent=1)
                                                + "\n", encoding="utf-8")
    print(f"écrit : {args.sortie}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
