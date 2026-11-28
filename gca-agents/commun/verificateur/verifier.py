"""Le vérificateur codé : aucune réponse ne sort sans lui (docs/architecture.md §4.4, mécanisme 2).

Exigences servies : D-BNF1 (tout chiffre vient d'un outil), D-BNF13 (mêmes chiffres dans les 8 langues),
A-BF02 (citation juridique complète), A-BF03 (étiquette du rang), D-BF3 (écriture du visiteur), D-BF5 (balises),
règles 2 et 3 de CLAUDE.md (notes et mention « à vérifier », aucune promesse).

Un chiffre est permis s'il est :
- un Fait déclaré dans la réponse (TableFaits) ;
- un nombre du message du visiteur, repris tel quel (« vos 3 000 m² ») ;
- un nombre d'une citation de la réponse (« décret 2014-1039, art. 50 ») ;
- une date de fait, de citation ou de source.
Un chiffre présent dans les données mais non déclaré est refusé : il pourrait être attribué à la mauvaise zone.
"""
from __future__ import annotations

import re
from collections.abc import Iterator
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from commun.contrats import EnveloppeOutil, ReponseAgent, Verification
from commun.verificateur.chiffres import BALISE, decimal, lire_chiffres, lire_dates, nettoyer_pour_lecture
from commun.verificateur.ecriture import Ecriture, ecriture_conforme
from commun.verificateur.sources import ETIQUETTES_RANG, contient_mention, promesses_trouvees
from commun.verificateur.notes import pour_l_agent

# Champs des données dont le texte peut apparaître tel quel dans une réponse : noms et références.
CLES_LIBELLES = {"name", "name_fr", "name_ar", "name_en", "governorate_fr", "governorate_ar", "ref", "title",
                 "title_fr", "title_ar", "subject", "document", "citation", "label_fr", "label_ar"}
DATE_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})")
FRACTION_SEULE = re.compile(r"^\s*(\d+)\s*/\s*(\d+)\s*$")
SANS_LETTRE = re.compile(r"^[\d\s.,:/+\-TZ]+$")


def _feuilles(valeur: Any, cle: str | None = None) -> Iterator[tuple[str | None, Any]]:
    if isinstance(valeur, dict):
        for k, v in valeur.items():
            yield from _feuilles(v, k)
    elif isinstance(valeur, list):
        for v in valeur:
            yield from _feuilles(v, cle)
    else:
        yield cle, valeur


def _en_date(valeur: Any) -> date | None:
    if isinstance(valeur, datetime):
        return valeur.date()
    if isinstance(valeur, date):
        return valeur
    if isinstance(valeur, str) and (m := DATE_ISO.match(valeur)):
        try:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return None
    return None


class _Permis:
    """Tout ce que la réponse a le droit de contenir, tiré des enveloppes, des faits, des citations et du visiteur."""

    def __init__(self, reponse: ReponseAgent, enveloppes: list[EnveloppeOutil], message_visiteur: str, langue: str):
        self.valeurs: set[Decimal] = set()
        self.dates: set[date] = set()
        self.zones: set[str] = set()
        self.lots: set[str] = set()
        self.urls: set[str] = {c.url for c in reponse.citations if c.url}
        self.libelles: set[str] = set()

        for e in enveloppes:
            for s in e.sources:
                self.dates |= {d for d in (_en_date(s.data_as_of), _en_date(s.last_success)) if d}
            for cle, feuille in _feuilles(e.data):
                if cle == "code_zone" and feuille is not None:
                    self.zones.add(str(feuille))
                elif cle == "lot_id" and feuille is not None:
                    self.lots.add(str(feuille))
                if isinstance(feuille, str):
                    if feuille.startswith(("http://", "https://")):
                        self.urls.add(feuille)
                    elif (cle in CLES_LIBELLES and any(c.isdigit() for c in feuille) and len(feuille) <= 160
                          and not SANS_LETTRE.match(feuille)):
                        self.libelles.add(feuille)

        for f in reponse.faits:
            self._ajouter_valeur(f.valeur, langue)
            if f.date:
                self.dates.add(f.date.date())
        for c in reponse.citations:
            if c.date:
                self.dates.add(c.date.date() if isinstance(c.date, datetime) else c.date)
            for morceau in (c.citation, c.article, c.version):
                if morceau:
                    self._ajouter_texte(morceau, langue)
        self._ajouter_texte(message_visiteur, langue)

    def _ajouter_valeur(self, valeur: Any, langue: str = "fr") -> None:
        if (d := _en_date(valeur)) is not None:
            self.dates.add(d)
        elif isinstance(valeur, str) and (m := FRACTION_SEULE.match(valeur)) and int(m.group(2)):
            self.valeurs.add(decimal(Decimal(m.group(1)) / Decimal(m.group(2))))
        elif (v := decimal(valeur)) is not None:
            self.valeurs.add(v)
        elif isinstance(valeur, str):                      # fait texte : « Titre II art. 1 (5) » (B07)
            self._ajouter_texte(valeur, langue)

    def _ajouter_texte(self, texte: str, langue: str) -> None:
        dates, reste = lire_dates(nettoyer_pour_lecture(texte, set()))
        self.dates |= {d.date for d in dates if d.date}
        for n in lire_chiffres(reste, langue):
            self.valeurs |= n.valeurs


def _controler_balises(texte: str, permis: _Permis) -> list[str]:
    rejets = []
    for contenu in BALISE.findall(texte):
        sorte, _, reste = contenu.partition(":")
        if sorte in ("ZONE", "LOT"):
            identifiant = reste.split(":", 1)[0]
            if identifiant not in (permis.zones if sorte == "ZONE" else permis.lots):
                rejets.append(f"[[{contenu}]] : {sorte.lower()} absente des résultats des outils")
        elif sorte == "PDF":
            url = reste.rsplit(":", 1)[0] if reste.count(":") > 1 else reste
            if url not in permis.urls:
                rejets.append(f"[[{contenu}]] : lien absent des sources")
        elif sorte != "CHOIX":
            rejets.append(f"[[{contenu}]] : type de balise inconnu")
    reste = BALISE.sub(" ", texte)
    if "[[" in reste or "]]" in reste:
        rejets.append("balise mal fermée")
    return rejets


def verifier(reponse: ReponseAgent, *, enveloppes: list[EnveloppeOutil], message_visiteur: str = "",
             langue: str = "fr", ecriture: Ecriture | None = None, exiger_citation_juridique: bool = False,
             exiger_etiquettes: bool = False) -> Verification:
    """Contrôle une réponse avant son envoi. Elle ne sort que si le résultat est ok."""
    permis = _Permis(reponse, enveloppes, message_visiteur, langue)
    texte = reponse.texte
    motifs: list[str] = []

    balises_rejetees = _controler_balises(texte, permis)

    # Les chiffres, sous toutes leurs formes
    chiffres_rejetes: list[str] = []
    dates_lues, reste = lire_dates(nettoyer_pour_lecture(texte, permis.libelles))
    nombres = lire_chiffres(reste, langue)
    for d in dates_lues:
        if d.date not in permis.dates:
            chiffres_rejetes.append(f"date {d.texte}")
    for n in nombres:
        if not (n.valeurs & permis.valeurs):
            chiffres_rejetes.append(n.texte if n.sorte != "mot" else f"« {n.texte} » (en lettres)")
    if chiffres_rejetes:
        motifs.append(f"chiffres absents des faits et du message : {', '.join(chiffres_rejetes)}")

    # Règle 2 : notes des outils transmises ; mention « à vérifier » si une source n'est pas vérifiée
    for e in enveloppes:
        for note in e.notes:
            if note not in reponse.notes and not pour_l_agent(note):
                motifs.append(f"note d'outil non transmise ({e.tool}) : {note}")
    non_verifiee = any(c.verifie is False for c in reponse.citations) or any(f.verifie is False for f in reponse.faits)
    if non_verifiee and not contient_mention(" ".join([texte, *reponse.notes])):
        motifs.append("une source n'est pas vérifiée : la mention « à vérifier sur l'original » manque")

    # Règle 3 : aucune promesse de prix ou d'attribution
    for promesse in promesses_trouvees(texte):
        motifs.append(f"promesse interdite : « {promesse} »")

    # A-BF02 : citation juridique complète
    if exiger_citation_juridique:
        if not reponse.citations:
            motifs.append("réponse juridique sans citation")
        for c in reponse.citations:
            for champ, valeur in (("texte", c.citation), ("article", c.article), ("version", c.version),
                                  ("url", c.url)):
                if not valeur:
                    motifs.append(f"citation sans {champ} : {c.citation or c.origine}")

    # A-BF03 : étiquette du rang de chaque source citée
    if exiger_etiquettes:
        for c in reponse.citations:
            etiquette = ETIQUETTES_RANG.get(c.rang) if c.rang is not None else None
            if etiquette is None:
                motifs.append(f"citation sans rang de source : {c.citation}")
            elif etiquette not in texte:
                motifs.append(f"étiquette {etiquette} absente pour : {c.citation}")

    # D-BF3 : écriture du visiteur
    ecriture_ok = ecriture is None or ecriture_conforme(texte, ecriture)
    if not ecriture_ok:
        motifs.append(f"la réponse n'est pas écrite en {ecriture}")

    controles = len(dates_lues) + len(nombres)
    ok = not motifs and not balises_rejetees
    return Verification(ok=ok, chiffres_controles=controles, chiffres_rejetes=chiffres_rejetes,
                        balises_rejetees=balises_rejetees, ecriture_ok=ecriture_ok, motifs=motifs)
