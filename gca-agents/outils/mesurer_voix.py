"""Mesure de la reconnaissance vocale (D-BNF3, D-LIV3) : temps de transcription et erreurs, langue par langue.

Pour chaque phrase de référence (questions du domaine dans les 5 langues des voix locales), le service vocal local
(afi-data-platform/voix, port 8830) la lit avec Piper puis la transcrit avec Whisper, exactement comme le site
(`/api/voice/speech` puis `/api/voice/transcribe`). On mesure :
- le temps de transcription (de l'envoi de l'audio au texte), à comparer au seuil de 4 s (D-BNF3) ;
- le taux d'erreur par mot (WER : substitutions + suppressions + insertions, divisées par le nombre de mots attendus),
  après normalisation (casse, accents, ponctuation, chiffres arabes orientaux,
  « 3 000 » = « 3000 », « metre » = « meter ») ; un nombre dit en toutes lettres peut être écrit en chiffres
  (« trois mille » ou « 3000 » : les deux sont justes).
Limite à dire au jury : ce sont des voix de synthèse ; de vraies voix (accents, bruit, tunisien) donneront plus
d'erreurs. Le tunisien est dicté avec la reconnaissance arabe (pas de modèle tunisien local, voix.toml).

    python -m outils.mesurer_voix                         # écrit docs/mesures_voix.md et .json
    python -m outils.mesurer_voix --url http://127.0.0.1:8830 --repetitions 3
"""
from __future__ import annotations

import argparse
import json
import platform
import re
import statistics
import time
import unicodedata
import urllib.request
from datetime import datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
SORTIE = RACINE / "docs" / "mesures_voix.md"
SEUIL_S = 4.0

PHRASES = {
    "fr": ["Je cherche un terrain industriel à Sousse.", "Quel est le prix du mètre carré à Monastir ?",
           "J'ai besoin de trois mille mètres carrés pour une usine de plastique.",
           "Quelles zones ont encore des lots libres à Bizerte ?", "Comment acheter un lot à l'Agence Foncière Industrielle ?",
           "Mets les zones dans un tableau."],
    "en": ["I am looking for industrial land in Sfax.", "What is the price per square meter in Monastir?",
           "I need three thousand square meters for a food factory.", "Which zones still have free plots in Bizerte?",
           "How do I buy a plot from the industrial land agency?", "Put the zones in a table."],
    "ar": ["أبحث عن أرض صناعية في سوسة.", "كم سعر المتر المربع في المنستير؟", "أحتاج ثلاثة آلاف متر مربع لمصنع بلاستيك.",
           "ما هي المناطق التي فيها مقاسم شاغرة في بنزرت؟", "كيف أقتني مقسما من الوكالة العقارية الصناعية؟",
           "ضع المناطق في جدول."],
    "de": ["Ich suche ein Industriegrundstück in Sousse.", "Wie viel kostet der Quadratmeter in Monastir?",
           "Ich brauche dreitausend Quadratmeter für eine Fabrik.", "Welche Zonen haben noch freie Grundstücke in Bizerte?",
           "Wie kaufe ich ein Grundstück bei der Agentur?", "Zeig mir die Zonen in einer Tabelle."],
    "tr": ["Sousse'ta sanayi arsası arıyorum.", "Monastir'de metrekare fiyatı ne kadar?",
           "Plastik fabrikası için üç bin metrekare lazım.", "Bizerte'de hangi bölgelerde boş arsa var?",
           "Ajanstan nasıl arsa satın alırım?", "Bölgeleri tablo halinde göster."],
}
# deux orthographes du même mot ne sont pas une erreur de reconnaissance
ORTHOGRAPHES = {"metre": "meter", "metres": "meters"}
# le nombre dit dans les phrases, et ses écritures justes en chiffres
NOMBRES = {"trois mille": "3000", "three thousand": "3000", "ثلاثة آلاف": "3000", "dreitausend": "3000", "üç bin": "3000",
           "3 bin": "3000"}
ORIENTAUX = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def normaliser(texte: str) -> list[str]:
    t = unicodedata.normalize("NFKD", texte.lower().translate(ORIENTAUX))
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[ً-ْـ]", "", t)                   # voyelles brèves et tatweel arabes
    t = t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
    t = re.sub(r"(?<=\d)[ .,\u202f\u00a0](?=\d{3}\b)", "", t)        # 3 000, 3.000 → 3000
    return [ORTHOGRAPHES.get(m, m) for m in re.findall(r"\w+", t)]


def _chiffres(texte: str) -> str:
    for mots, chiffres in NOMBRES.items():
        texte = texte.replace(mots, chiffres)
    return texte


def wer(reference: str, hypothese: str) -> float:
    """Taux d'erreur par mot (distance d'édition sur les mots / nombre de mots de la référence).

    Un nombre dit en lettres est juste en lettres comme en chiffres : on compare dans les deux écritures et on garde
    la meilleure (« trois mille » ou « 3000 »)."""
    if _chiffres(reference) != reference:
        return min(_wer(reference, hypothese), _wer(_chiffres(reference), _chiffres(hypothese)))
    return _wer(reference, hypothese)


def _wer(reference: str, hypothese: str) -> float:
    r, h = normaliser(reference), normaliser(hypothese)
    if not r:
        return 0.0 if not h else 1.0
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        precedent, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            courant = min(d[j] + 1, d[j - 1] + 1, precedent + (r[i - 1] != h[j - 1]))
            precedent, d[j] = d[j], courant
    return d[len(h)] / len(r)


def _post(url: str, corps: bytes, type_: str, timeout: int = 120) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, corps, {"Content-Type": type_}), timeout=timeout) as r:
        return r.read()


def mesurer(url: str, repetitions: int = 1) -> list[dict]:
    lignes = []
    for langue, phrases in PHRASES.items():
        for phrase in phrases:
            wav = _post(f"{url}/api/voice/speech", json.dumps({"text": phrase, "langue": langue}).encode(), "application/json")
            duree_audio = (len(wav) - 44) / 2 / 22050
            for essai in range(repetitions):
                t = time.monotonic()
                texte = json.loads(_post(f"{url}/api/voice/transcribe?langue={langue}", wav, "audio/wav"))["text"]
                lignes.append({"langue": langue, "phrase": phrase, "essai": essai + 1, "transcription": texte,
                               "duree_audio_s": round(duree_audio, 2), "temps_s": round(time.monotonic() - t, 2),
                               "wer": round(wer(phrase, texte), 3)})
                print(f"{langue} {lignes[-1]['temps_s']:5.2f}s wer={lignes[-1]['wer']:.2f} | {texte}", flush=True)
    return lignes


def rapport(lignes: list[dict], url: str) -> str:
    l = [f"# Mesures de la reconnaissance vocale ({datetime.now():%d/%m/%Y %H:%M})", "",
         f"Machine : {platform.machine()}, {platform.system()} {platform.release()} · service : {url} "
         "(faster-whisper small int8 sur CPU, voix Piper ; `afi-data-platform/voix/voix.toml`).", "",
         "Phrases du domaine lues par les voix de synthèse Piper, puis transcrites par Whisper (`outils/mesurer_voix.py`). "
         f"Seuil D-BNF3 : {SEUIL_S:.0f} s de la fin de la phrase au texte.", "",
         "| Langue | Phrases | Temps médian | Temps max | Sous 4 s | Erreurs par mot (WER) | Phrases exactes |",
         "|---|---|---|---|---|---|---|"]
    for langue in PHRASES:
        x = [m for m in lignes if m["langue"] == langue]
        if not x:
            continue
        temps = [m["temps_s"] for m in x]
        l.append(f"| {langue} | {len(x)} | {statistics.median(temps):.2f} s | {max(temps):.2f} s | "
                 f"{sum(t <= SEUIL_S for t in temps)}/{len(x)} | {statistics.mean(m['wer'] for m in x) * 100:.1f} % | "
                 f"{sum(m['wer'] == 0 for m in x)}/{len(x)} |")
    temps = [m["temps_s"] for m in lignes]
    l += [f"| **Total** | {len(lignes)} | {statistics.median(temps):.2f} s | {max(temps):.2f} s | "
          f"{sum(t <= SEUIL_S for t in temps)}/{len(lignes)} | {statistics.mean(m['wer'] for m in lignes) * 100:.1f} % | "
          f"{sum(m['wer'] == 0 for m in lignes)}/{len(lignes)} |", "",
          "Limites : voix de synthèse (de vraies voix, des accents et du bruit donneront plus d'erreurs) ; le tunisien "
          "est dicté avec la reconnaissance arabe (pas de modèle tunisien local) ; les noms de lieux sont aidés par une "
          "liste de vocabulaire donnée à Whisper (`voix.py`, INVITES).", "", "## Détail", "",
          "| Langue | Attendu | Transcrit | Temps | WER |", "|---|---|---|---|---|"]
    l += [f"| {m['langue']} | {m['phrase']} | {m['transcription']} | {m['temps_s']} s | {m['wer'] * 100:.0f} % |"
          for m in lignes]
    return "\n".join(l) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--url", default="http://127.0.0.1:8830")
    p.add_argument("--repetitions", type=int, default=1)
    p.add_argument("--sortie", type=Path, default=SORTIE)
    a = p.parse_args(argv)
    lignes = mesurer(a.url, a.repetitions)
    a.sortie.write_text(rapport(lignes, a.url), encoding="utf-8")
    a.sortie.with_suffix(".json").write_text(json.dumps(lignes, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"écrit : {a.sortie}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
