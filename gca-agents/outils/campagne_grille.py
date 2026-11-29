"""Campagne de la grille du jury (D-GR1 à D-GR4, D-LIV3) : plusieurs sessions par critère, contre l'API réelle.

Rejoue tests/campagne/afifa_grille.yaml sur `POST /afifa/chat` (Afifa lancée : python -m afifa.api), avec
l'historique réel de chaque session, et vérifie chaque tour (intention, langue, champ rempli, question, textes).
Occupe Ollama (partagé) quelques minutes : à lancer avec l'accord de Wahid.

    python -m outils.campagne_grille                       # écrit docs/campagne_grille.md et .json
    python -m outils.campagne_grille --seulement A-        # les sessions dont l'id commence ainsi
    python -m outils.campagne_grille --jeu tests/campagne/afifa_langues.yaml --repetitions 2 \
        --sortie docs/campagne_langues.md                  # les mêmes cas dans les 8 langues, deux fois
"""
from __future__ import annotations

import argparse
import json
import re
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[1]
JEU = RACINE / "tests" / "campagne" / "afifa_grille.yaml"
SORTIE = RACINE / "docs" / "campagne_grille.md"
CRITERES = {"intention": "Compréhension de l'intention", "multilingue": "Compréhension multilingue",
            "semantique": "Compréhension sémantique", "adaptation": "Adaptation de la réponse",
            "fluidite": "Fluidité conversationnelle", "qualite": "Qualité des réponses",
            "perimetre": "Respect du périmètre", "ia": "Exploitation des technologies IA",
            "recherche": "Recherche et précisions", "reference": "Références au contexte", "tableau": "Tableau",
            "graphique": "Graphique", "service": "Services de l'AFI", "correction": "Correction"}


ARABE = re.compile(r"[\u0621-\u064A]")
LATIN = re.compile(r"[A-Za-zÀ-ÿ]")


def _envoyer(url: str, corps: dict, essais: int = 5) -> dict:
    """Un tour ; D-SEC : sur HTTP 429 (limite de messages par minute), attend le délai Retry-After puis réessaie.
    Le temps mesuré part du dernier envoi (l'attente imposée n'est pas un temps de réponse d'Afifa)."""
    for _ in range(essais):
        debut = time.monotonic()
        try:
            requete = urllib.request.Request(url, json.dumps(corps).encode("utf-8"), {"Content-Type": "application/json"})
            return {**json.load(urllib.request.urlopen(requete, timeout=240)), "_debut": debut}
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(int(e.headers.get("Retry-After") or 5))
    raise RuntimeError("limite de messages toujours atteinte (429)")


def langue_de_la_reponse(r: dict, attendu: str | None) -> str | None:
    """L'écart de langue ou d'écriture de la réponse (sans les balises, le contact et les noms de zones), ou None."""
    from afifa.graphe.langue import langue_de_reponse_fausse
    texte = re.sub(r"\[\[[^\]]*\]\]|Agence Foncière Industrielle :.*|\|[^\n]*\|", " ", r.get("message", ""))
    arabes, latines = len(ARABE.findall(texte)), len(LATIN.findall(texte))
    code, ecriture = r["langue"]["code"], r["langue"]["ecriture"]
    if ecriture == "arabe" and latines > arabes:
        return "réponse en lettres latines à un message en lettres arabes"
    if ecriture != "arabe" and arabes > latines:
        return "réponse en lettres arabes à un message en lettres latines"
    if langue_de_reponse_fausse(code, texte):
        return f"réponse en français à un message en {code}"
    return None


def controler(r: dict, attendu: dict) -> list[str]:
    """Les écarts du tour par rapport à l'attendu (liste vide : réussi)."""
    ecarts, message = [], r.get("message", "")
    bas = message.lower()
    if (ecart := langue_de_la_reponse(r, attendu.get("langue"))) is not None:
        ecarts.append(ecart)
    if "intention" in attendu and r.get("intention") != attendu["intention"]:
        ecarts.append(f"intention {r.get('intention')} au lieu de {attendu['intention']}")
    if "langue" in attendu and r["langue"]["code"] != attendu["langue"]:
        ecarts.append(f"langue {r['langue']['code']} au lieu de {attendu['langue']}")
    if (champ := attendu.get("champ")) and not r.get(champ):
        ecarts.append(f"champ « {champ} » vide")
    sans_contact = message.split("Agence Foncière Industrielle :")[0]
    if attendu.get("question") and not re.search(r"[?؟]", sans_contact) and "[[CHOIX" not in message:
        ecarts.append("aucune question au visiteur")
    if attendu.get("zones") and "[[ZONE:" not in message:
        ecarts.append("aucune zone")
    if attendu.get("choix") and "[[CHOIX:" not in message:
        ecarts.append("aucun bouton de choix")
    ecarts += [f"« {t} » absent" for t in attendu.get("contient", []) if t.lower() not in bas]
    ecarts += [f"« {t} » présent" for t in attendu.get("absent", []) if t.lower() in bas]
    if not r.get("verification", {}).get("ok", False):
        ecarts.append("vérification refusée")
    return ecarts


def jouer(sessions: list[dict], url: str, repetitions: int = 1) -> list[dict]:
    tours = []
    for essai, s in ((e, s) for e in range(1, repetitions + 1) for s in sessions):
        historique: list[dict] = []
        for i, t in enumerate(s["tours"], 1):
            corps = {"message": t["message"], "history": historique[-20:], "session_id": f"grille-{s['id']}-{essai}"}
            try:
                r = _envoyer(url, corps)
                debut = r.pop("_debut")
                ecarts = controler(r, t.get("attendu") or {})
            except Exception as e:                                         # noqa: BLE001 - noté dans le rapport
                debut = time.monotonic()
                r, ecarts = {"message": "", "source": "erreur", "langue": {"code": "?"}}, [f"erreur : {e}"]
            duree = time.monotonic() - debut
            tours.append({"session": s["id"], "critere": s["critere"], "langue_session": s.get("langue"),
                          "essai": essai, "tour": i, "message": t["message"], "ecriture": r["langue"].get("ecriture"),
                          "reponse": r.get("message", ""), "source": r.get("source"), "intention": r.get("intention"),
                          "langue": r["langue"]["code"], "duree_s": round(duree, 1), "ecarts": ecarts,
                          "tableau": bool(r.get("tableau")), "graphique": (r.get("graphique") or {}).get("type"),
                          "reussi": not ecarts})
            print(f"{s['id']} e{essai} t{i} {'OK ' if not ecarts else 'KO '} {duree:5.1f}s {r.get('source')} "
                  f"{'; '.join(ecarts)}", flush=True)
            historique += [{"role": "user", "content": t["message"]},
                           {"role": "assistant", "content": r.get("message", "")}]
    return tours


BALISE = re.compile(r"\[\[(ZONE|LOT|CHOIX|PDF):([^\]]*)\]\]")


def lisible(texte: str) -> str:
    """La réponse telle que le visiteur la voit : le nom de la zone au lieu de [[ZONE:code:nom]], [bouton] pour un choix."""
    def un(m: re.Match) -> str:
        sorte, corps = m.group(1), m.group(2)
        if sorte == "CHOIX":
            return f"[{corps}]"
        return corps.split(":", 1)[1] if sorte in ("ZONE", "LOT") and ":" in corps else "document"
    return BALISE.sub(un, texte)


def rapport(tours: list[dict]) -> str:
    l = [f"# Campagne de la grille du jury — Afifa ({datetime.now():%d/%m/%Y %H:%M})", "",
         "Sessions de `tests/campagne/afifa_grille.yaml` rejouées sur l'API réelle (plateforme et Ollama locaux).", "",
         "| Critère de la grille | Sessions | Tours réussis | Temps moyen | Temps max |", "|---|---|---|---|---|"]
    for c, nom in CRITERES.items():
        ts = [t for t in tours if t["critere"] == c]
        if not ts:
            continue
        ok = sum(t["reussi"] for t in ts)
        l.append(f"| {nom} | {len({t['session'] for t in ts})} | {ok}/{len(ts)} | "
                 f"{sum(t['duree_s'] for t in ts) / len(ts):.1f} s | {max(t['duree_s'] for t in ts):.1f} s |")
    ok = sum(t["reussi"] for t in tours)
    l += [f"| **Total** | {len({t['session'] for t in tours})} | **{ok}/{len(tours)}** | | |", "", "## Détail", ""]
    for t in tours:
        l += [f"### {t['session']} · tour {t['tour']} · {'réussi' if t['reussi'] else 'à revoir'} "
              f"({t['duree_s']} s, {t['source']}, {t['langue']})", "", f"> {t['message']}", "",
              "```", re.sub(r"\n{3,}", "\n\n", lisible(t["reponse"]))[:1200], "```", ""]
        if t["ecarts"]:
            l += ["Écarts : " + " ; ".join(t["ecarts"]), ""]
    return "\n".join(l) + "\n"


def reecrire(json_: Path) -> None:
    """Réécrit le rapport .md depuis le .json d'une campagne déjà jouée (sans rejouer)."""
    json_.with_suffix(".md").write_text(rapport(json.loads(json_.read_text(encoding="utf-8"))), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--url", default="http://127.0.0.1:8810/afifa/chat")
    p.add_argument("--seulement", default="")
    p.add_argument("--sortie", type=Path, default=SORTIE)
    p.add_argument("--jeu", type=Path, default=JEU)
    p.add_argument("--repetitions", type=int, default=1)
    args = p.parse_args(argv)
    sessions = [s for s in yaml.safe_load(args.jeu.read_text(encoding="utf-8")) if s["id"].startswith(args.seulement)]
    tours = jouer(sessions, args.url, args.repetitions)
    args.sortie.write_text(rapport(tours), encoding="utf-8")
    args.sortie.with_suffix(".json").write_text(json.dumps(tours, ensure_ascii=False, indent=1) + "\n",
                                                encoding="utf-8")
    print(f"écrit : {args.sortie} — {sum(t['reussi'] for t in tours)}/{len(tours)} tours réussis")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
