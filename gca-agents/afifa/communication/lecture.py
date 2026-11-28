"""D-BF8 : le texte que la voix lit (Piper, service `afi-data-platform/voix/`) et la voix à utiliser.

Le message d'Afifa est fait pour l'écran : balises [[ZONE:…]], boutons [[CHOIX:…]], tableau Markdown, contact complet,
unités abrégées (DT/m²) et nombres à espace fine (96 000). Lu tel quel, Piper épelle les balises et coupe les nombres.
Ce module, sans LLM et en moins d'une milliseconde, rend un texte prononçable dans la langue du visiteur :
- une zone devient son nom ; les boutons, le tableau et le contact sont remplacés par une phrase courte (« affiché à
  l'écran ») ;
- les unités sont écrites en toutes lettres (« dinars le mètre carré ») et les nombres sont recollés (96000) ;
- la voix est celle de la langue (config/moteurs.yaml, `synthese.voix`) ; un dialecte sans voix est lu avec la voix
  de repli (`synthese.repli`, Q8) et le repli est ANNONCÉ au visiteur (note). Le tunisien en lettres latines (arabizi)
  ne peut pas être lu par la voix arabe : il est lu avec la voix française, et c'est annoncé aussi.
Aucun chiffre n'est ajouté ni modifié : le texte lu dit exactement les nombres du message.
"""
from __future__ import annotations

import re

from commun.config import Synthese

LONGUEUR_MAX = 380                 # ≈ 20 à 25 s de lecture (mesure du 28/11) ; au-delà, coupée à la fin d'une phrase

UNITES = {
    "fr": [(r"(?:DT|TND)\s*/\s*m[²2]", "dinars le mètre carré"), (r"(au|par|le) m[²2]", r"\1 mètre carré"), (r"km[²2]", "kilomètres carrés"),
           (r"m[²2]", "mètres carrés"), (r"km", "kilomètres"), (r"(?:DT|TND)", "dinars"), (r"%", " pour cent")],
    "en": [(r"(?:DT|TND)\s*/\s*m[²2]", "dinars per square metre"), (r"(per|a) m[²2]", r"\1 square metre"), (r"km[²2]", "square kilometres"),
           (r"m[²2]", "square metres"), (r"km", "kilometres"), (r"(?:DT|TND)", "dinars"), (r"%", " percent")],
    "de": [(r"(?:DT|TND)\s*/\s*m[²2]", "Dinar pro Quadratmeter"), (r"km[²2]", "Quadratkilometer"),
           (r"m[²2]", "Quadratmeter"), (r"km", "Kilometer"), (r"(?:DT|TND)", "Dinar"), (r"%", " Prozent")],
    "tr": [(r"(?:DT|TND)\s*/\s*m[²2]", "metrekare başına dinar"), (r"km[²2]", "kilometrekare"),
           (r"m[²2]", "metrekare"), (r"km", "kilometre"), (r"(?:DT|TND)", "dinar")],
    "ar": [(r"(?:DT|TND)\s*/\s*m[²2]", "دينار للمتر المربع"), (r"km[²2]", "كيلومتر مربع"), (r"m[²2]", "متر مربع"),
           (r"km", "كيلومتر"), (r"(?:DT|TND)", "دينار"), (r"%", " بالمائة")],
}

# Phrases courtes à la place de ce que l'écran montre mieux que la voix
ECRAN = {
    "fr": {"suite": "La suite est affichée à l'écran.", "contact": "Les coordonnées de l'AFI sont affichées à l'écran.", "tableau": "Le tableau est affiché à l'écran.",
           "document": "document"},
    "en": {"suite": "The rest is shown on screen.", "contact": "AFI's contact details are shown on screen.", "tableau": "The table is shown on screen.",
           "document": "document"},
    "de": {"suite": "Der Rest steht auf dem Bildschirm.", "contact": "Die Kontaktdaten der AFI stehen auf dem Bildschirm.", "tableau": "Die Tabelle steht auf dem Bildschirm.",
           "document": "Dokument"},
    "tr": {"suite": "Devamı ekranda.", "contact": "AFI'nin iletişim bilgileri ekranda.", "tableau": "Tablo ekranda gösteriliyor.", "document": "belge"},
    "ar": {"suite": "البقية معروضة على الشاشة.", "contact": "معطيات الاتصال بالوكالة معروضة على الشاشة.", "tableau": "الجدول معروض على الشاشة.", "document": "وثيقة"},
}

# Repli annoncé (D-BF8) : dans la langue et l'écriture du visiteur
NOTES_REPLI = {
    "tn": "Ma famech sout tounsi : el jweb yetqra bel sout el fransawi.",
    "tn_ar": "ما فماش صوت تونسي : الجواب يتقرا بالصوت العربي.",
}

BALISE = re.compile(r"\[\[(ZONE|LOT|CHOIX|PDF):([^\]]*)\]\]")
EMOJIS = re.compile("[\U0001F300-\U0001FAFF☀-➿←-⇿✅✓✔️]")
ESPACES_DE_NOMBRE = re.compile(r"(?<=\d)[    ](?=\d{3}(?!\d))")


def _voix(code: str, ecriture: str, synthese: Synthese) -> tuple[str, bool]:
    """La langue de la voix et vrai si c'est un repli (une autre langue que celle du visiteur)."""
    if code in synthese.voix and not (ecriture == "arabe" and code != "ar"):
        return code, False
    if ecriture == "arabe":
        return ("ar" if "ar" in synthese.voix else synthese.repli.get(code, "fr")), code != "ar"
    cible = synthese.repli.get(code, "fr")
    if cible == "ar":                          # arabizi : la voix arabe ne lit pas les lettres latines
        cible = "fr"
    return cible, True


def texte_a_lire(message: str, code: str, ecriture: str, synthese: Synthese,
                 contact: str | None = None) -> dict | None:
    """Le champ `voix` de la réponse : {texte, langue, voix, repli, note}, ou None si rien n'est à lire."""
    langue, repli = _voix(code, ecriture, synthese)
    textes_langue = "ar" if langue == "ar" else langue if langue in ECRAN else "fr"
    ecran = ECRAN[textes_langue]
    texte = message
    if contact and contact in texte:
        texte = texte.replace(contact, ecran["contact"])
    lignes, tableau = [], False
    for ligne in texte.split("\n"):
        if re.match(r"^\s*\|", ligne):
            if not tableau:
                lignes.append(ecran["tableau"])
            tableau = True
            continue
        ligne = re.sub(r"^\s*(?:[-•*]|\d+[.)])\s+", "", ligne).strip()
        if ligne:
            lignes.append(ligne if re.search(r"[.!?؟:;،]$", ligne) else ligne + ".")

    def balise(m: re.Match) -> str:
        sorte, corps = m.group(1), m.group(2)
        if sorte == "CHOIX":
            return ""
        if sorte == "PDF":
            return ecran["document"]
        return corps.split(":", 1)[1] if ":" in corps else corps

    texte = BALISE.sub(balise, " ".join(lignes))
    texte = ESPACES_DE_NOMBRE.sub("", texte)
    for motif, mots in UNITES.get(textes_langue, UNITES["fr"]):
        texte = re.sub(rf"(?<![^\W\d_]){motif}(?![^\W\d_])", " " + mots, texte)
    texte = EMOJIS.sub("", texte).replace("**", "")
    texte = re.sub(r"\s+([.,;:!?،؟)])", r"\1", re.sub(r"\s+", " ", texte)).strip(" .")
    texte = re.sub(r"\(\s+", "(", texte)
    texte = re.sub(r"\.(\s*\.)+", ".", texte)
    if not texte:
        return None
    if len(texte) > LONGUEUR_MAX:
        coupe = max(texte.rfind(p, 0, LONGUEUR_MAX) for p in (". ", "? ", "! ", "؟ "))
        texte = (texte[: coupe + 1] if coupe > 0 else texte[:LONGUEUR_MAX]) + " " + ecran["suite"]
    note = None
    if repli:
        cle = ("tn_ar" if ecriture == "arabe" else "tn") if code in ("tn", "dz", "ly") else None
        note = NOTES_REPLI.get(cle) if cle else None
    return {"texte": texte + ("" if texte.endswith((".", "?", "!", "؟")) else "."), "langue": langue,
            "voix": synthese.voix.get(langue), "repli": repli, "note": note}
