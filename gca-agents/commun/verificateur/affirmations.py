"""Affirmations de règle sans verdict d'outil (D-BNF1, étude du 27/11, cas L02).

Le vérificateur des chiffres ne voit pas « la tannerie est interdite dans MENZEL CHEKIR » : ce n'est pas un
chiffre. Or Menzel Chekir n'a pas de cahier de zone, donc l'interdiction est inconnue. Une phrase qui dit qu'une
activité est interdite ou autorisée n'est permise que si un outil a donné un verdict :
- zone_rules : `activity_check` = « banned » ou « not banned… » ;
- search_zones avec une activité : une zone avec `ban_rule` (interdite), ou une zone avec cahier de zone sans
  `ban_rule` (pas interdite par le cahier) ;
- score_inputs : `banned` d'une zone candidate qui a un cahier de zone (B13).
"""
from __future__ import annotations

import re

from commun.contrats import EnveloppeOutil

MOTS_DE_REGLE = re.compile(
    r"\b(interdit(?:e|s|es)?|autoris(?:é|e)(?:e|s|es)?|permise?s?|prohib(?:é|e)(?:e|s|es)?|forbidden|banned|"
    r"prohibited|not allowed|allowed|permitted|mamnou3|masmou7|(?:est|sont|is|are) (?:possible|impossible)s?|"
    r"peu(?:t|vent) (?:y )?(?:être )?(?:install|implant|exerc)\w*|peu(?:t|vent) s'(?:y )?installer|"
    r"can be (?:installed|set up|located|built))\b|"
    r"(ممنوع|محظور|مسموح|يُسمح|يسمح)",
    re.IGNORECASE)
# Une phrase qui dit que la règle n'est PAS connue est juste (mesure du 27/11 : « on ne sait pas quelles activités
# y sont interdites » était refusé à tort)
INCONNU = re.compile(r"(ne sai[st] pas|pas connue?s?|inconnue?s?|n'est pas (?:connu|indiqu|précis)|aucune information|"
                     r"pour savoir|à vérifier|unknown|not known|don't know|do not know|غير معروف|غير معلوم|لا نعرف|"
                     r"لا يعرف|لا توجد معلومات|ma na3rfouch|manich na3ref|"
                     # l'agent parle de lui-même (mesure du 27/11 : « je ne suis pas autorisée à donner le nom… »)
                     r"autoris\w* à (?:donner|fournir|communiquer|partager|divulguer|réserver)|"
                     r"allowed to (?:share|give|provide|disclose)|permitted to (?:share|give|provide|disclose))",
                     re.IGNORECASE)


def zones_avec_verdict(enveloppes: list[EnveloppeOutil]) -> set[str]:
    """Les codes des zones pour lesquelles un outil a dit si l'activité demandée est interdite ou non."""
    codes: set[str] = set()
    for env in enveloppes:
        data = env.data if isinstance(env.data, dict) else {}
        if env.tool == "zone_rules" and str(data.get("activity_check") or "").startswith(("banned", "not banned")):
            codes.add(str(data.get("code_zone")))
        if env.tool == "search_zones" and data.get("activity"):
            codes |= {str(z.get("code_zone")) for z in data.get("zones") or []
                      if z.get("ban_rule") or z.get("has_zone_spec")}
        if env.tool == "score_inputs" and data.get("activity"):                  # B13 : verdict du cahier par zone
            codes |= {str(z.get("code_zone")) for z in data.get("candidates") or []
                      if z.get("banned") is True or (z.get("has_zone_spec") and z.get("banned") is False)}
    return codes


def affirmations_sans_verdict(texte: str, enveloppes: list[EnveloppeOutil], table=None) -> list[str]:
    """Les motifs de refus : une phrase dit qu'une activité est interdite ou autorisée sans verdict d'un outil pour
    la zone dont elle parle (balises {Zn} de la phrase, lues dans `table`) ; sans balise, il faut au moins un
    verdict dans les résultats."""
    avec_verdict = zones_avec_verdict(enveloppes)
    for phrase in re.split(r"(?<=[.!?؟\n])", texte):
        m = MOTS_DE_REGLE.search(phrase)
        if m is None or INCONNU.search(phrase):
            continue
        balises = re.findall(r"\{(Z\d+)\}", phrase)
        codes = {table.entite_de_balise(b).split(":", 1)[1] for b in balises
                 if table is not None and table.entite_de_balise(b)} if balises else set()
        if (codes and codes <= avec_verdict) or (not balises and avec_verdict):
            continue
        return [f"« {m.group(0)} » : aucun outil n'a dit si cette activité est interdite ou autorisée dans cette "
                f"zone (pas de cahier de zone, ou règles non demandées). Dis que l'information n'est pas connue et "
                f"oriente vers l'AFI, sans écrire qu'elle est interdite ou autorisée"]
    return []
