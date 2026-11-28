"""D'un passage de `/search?agent=afif` à une citation juridique (A-BF02, A-BF03, A-BF17).

Règles (note de Wahid, 27/11/2026, et décision Q15) :
- `Citation.version` vient de `legal_version` (avec `in_force_from` s'il est connu), JAMAIS de `stored_revision`
  (numéro de notre copie, pas une version du texte) ; `legal_version` vide = version inconnue, et la citation
  est incomplète ;
- `Citation.url` n'est rempli que par un vrai lien (http ou https) : « JORT; summary source: … » n'en est pas un ;
- l'article vient de la fin de la citation de la plateforme (« … — 72 ») ;
- le rang (A-BF03) : décret ou loi 1 [Réglementaire] ; page de l'ONMP/HAICOP 2 [Doctrine ONMP] ;
  règle ou note interne de l'AFI 3 [Interne AFI] ; document du marché 4 [Contractuel].
"""
from __future__ import annotations

import re
from datetime import date

from commun.contrats import Citation, Passage

SOURCES_JURIDIQUES = ("legal_article", "legal_rule")
ARTICLE_EN_FIN = re.compile(r"\s+—\s+(?P<article>[\w.\- ]{1,40})$")
REGLEMENTAIRE = re.compile(r"^\s*(?:d[ée]cret|loi|arr[êe]t[ée]|circulaire|أمر|قانون|قرار)", re.IGNORECASE)
CONTRACTUEL = re.compile(r"\b(?:ccap|cctp|cpt|cahier des clauses|contrat|march[ée] n°)\b", re.IGNORECASE)
ONMP = re.compile(r"marchespublics\.gov\.tn|onmp|haicop", re.IGNORECASE)
CHAMPS = ("texte", "article", "version", "lien")


def rang(passage: Passage) -> int | None:
    """Le rang de la source du passage (A-BF03), ou None si ce n'est pas une source juridique."""
    if passage.doc_kind in SOURCES_JURIDIQUES:
        intitule = passage.title or passage.citation or ""
        if REGLEMENTAIRE.match(intitule):
            return 1
        if CONTRACTUEL.search(intitule):
            return 4
        return 3                                  # tableau de suivi, règle appliquée par l'AFI, note DG
    if passage.doc_kind == "official_page" and ONMP.search(f"{passage.url or ''} {passage.citation}"):
        return 2
    return None


def _lien(url: str | None) -> str | None:
    return url if url and url.startswith(("http://", "https://")) else None


def _version(legal_version: str | None, en_vigueur: str | date | None) -> str | None:
    if not legal_version:
        return None                               # inconnue : jamais stored_revision à la place
    if en_vigueur:
        jour = en_vigueur if isinstance(en_vigueur, date) else date.fromisoformat(str(en_vigueur)[:10])
        return f"{legal_version} (en vigueur depuis le {jour.strftime('%d/%m/%Y')})"
    return legal_version


def citation_juridique(passage: Passage, extra: dict | None = None) -> Citation:
    """La citation d'un passage juridique. `extra` : les champs de version du passage brut (legal_version,
    in_force_from), que le modèle commun `Passage` ne garde pas."""
    extra = extra or {}
    m = ARTICLE_EN_FIN.search(passage.citation)
    texte = passage.title or (passage.citation[:m.start()] if m else passage.citation)
    return Citation(citation=texte, url=_lien(passage.url), date=passage.as_of,
                    verifie=passage.verified is True, origine=f"passage:{passage.id}", rang=rang(passage),
                    article=m.group("article").strip() if m else None,
                    version=_version(extra.get("legal_version"), extra.get("in_force_from")))


def champs_manquants(citation: Citation) -> list[str]:
    """Ce qui manque à une citation pour fonder une réponse juridique (A-BF02) : texte, article, version, lien."""
    valeurs = (citation.citation, citation.article, citation.version, citation.url)
    return [nom for nom, valeur in zip(CHAMPS, valeurs, strict=True) if not valeur]


def est_complete(citation: Citation) -> bool:
    return not champs_manquants(citation) and citation.rang is not None
