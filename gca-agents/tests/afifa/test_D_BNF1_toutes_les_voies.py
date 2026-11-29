"""D-BNF1 : tout chiffre vient des données de l'AFI (critère : 100 % sur le jeu de test).

Preuve de bout en bout, indépendante du vérificateur : pour chaque voie de réponse écrite par le code (salutation,
refus, budget, estimation, tableau, graphique, figure « génère / crée », comparaison entre villes, fiche de service),
chaque nombre affiché au visiteur est soit la valeur d'un fait des outils (`faits`, avec source et date), soit un
nombre que le visiteur a lui-même écrit. Les balises [[…]], les boutons et le contact de l'AFI (source citée) sont
retirés avant le contrôle. Chaque graphique ne contient que des valeurs de faits.
"""
import re
from decimal import Decimal

import pytest
import yaml
from pathlib import Path

from afifa.communication.contrat import MessageHistorique, RequeteChat
from commun.config import charger_config

CONTACT = charger_config().afifa.contact_afi.texte
ZONES = ("Voici des zones : [[ZONE:931011:MENZEL CHEKIR]] et [[ZONE:931900:LASSOUDA]] et "
         "[[ZONE:931402:KAIROUAN II]].")
JEU = yaml.safe_load((Path(__file__).resolve().parents[1] / "non_regression" / "afifa_fr_en_ar.yaml")
                     .read_text(encoding="utf-8"))
AUTRES = [
    {"message": "Genere un tableau comparatif entre la zone la moins chère de sfax, Tunis, sousse et kef"},
    {"message": "Crée un camembert des lots libres à Sousse"},
    {"message": "Je veux 3000 m² pour moins de 40 DT le m²", "contexte": "zones"},
    {"message": "Et un camembert des lots libres", "contexte": "zones"},
    {"message": "Plus de détails", "contexte": "zones"},
    {"message": "En bref ?", "contexte": "zones"},
    {"message": "Comment acheter un lot à l'AFI ?"},
]
NOMBRE = re.compile(r"\d+(?:[   .,]\d{3})*(?:[.,]\d+)?")
ORIENTAUX = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def _valeur(texte: str) -> Decimal:
    t = re.sub(r"(?<=\d)[   .,](?=\d{3}(?!\d))", "", texte).replace(",", ".")
    return Decimal(t).normalize()


def _permis(r, message_visiteur: str) -> set[Decimal]:
    permis = {Decimal(str(f.valeur)).normalize() for f in r.faits
              if isinstance(f.valeur, (int, float)) and not isinstance(f.valeur, bool)}
    for f in r.faits:                                                     # faits texte : « fiche n° 12 », « 4 mois »
        if isinstance(f.valeur, str):
            permis |= {_valeur(n) for n in NOMBRE.findall(f.valeur.translate(ORIENTAUX))}
    permis |= {_valeur(n) for n in NOMBRE.findall(message_visiteur.translate(ORIENTAUX))}
    return permis


def _affiches(r) -> list[str]:
    texte = r.message.replace(CONTACT, " ")
    texte = re.sub(r"\[\[[^\]]*\]\]", " ", texte).translate(ORIENTAUX)
    texte = re.sub(r"m[²2]|km[²2]", " ", texte)                            # unités (« m² » : le 2 n'est pas un nombre)
    return NOMBRE.findall(texte)


@pytest.mark.parametrize("cas", JEU + AUTRES, ids=[c["message"][:40] for c in JEU + AUTRES])
def test_chaque_nombre_affiche_vient_d_un_fait_ou_du_visiteur(fabriquer, cas):
    afifa, _ = fabriquer({})
    historique = [MessageHistorique(role="assistant", content=ZONES)] if cas.get("contexte") == "zones" else []
    r = afifa.repondre(RequeteChat(message=cas["message"], history=historique))
    permis = _permis(r, cas["message"])
    inventes = [n for n in _affiches(r) if _valeur(n) not in permis]
    assert not inventes, f"nombres sans fait ni visiteur : {inventes}\n{r.message[:400]}"
    if r.graphique:
        faits = {f.id: f for f in r.faits}
        assert all(fid in faits for fid in r.graphique["faits"])
        assert [Decimal(str(faits[fid].valeur)) for fid in r.graphique["faits"]] == \
               [Decimal(str(v)) for v in r.graphique["valeurs"]]
    assert all(f.source_id and f.date for f in r.faits if isinstance(f.valeur, (int, float)))   # source et date


def test_le_controle_voit_un_chiffre_invente(fabriquer):
    """Le test lui-même : un prix ajouté dans la réponse (« 12 DT/m² », absent des faits) est bien repéré."""
    afifa, _ = fabriquer({})
    r = afifa.repondre(RequeteChat(message="Combien coûterait 3000 m² ?",
                                   history=[MessageHistorique(role="assistant", content=ZONES)]))
    triche = r.model_copy(update={"message": r.message + "\nPromo : 12 DT/m² seulement !"})
    permis = _permis(triche, "Combien coûterait 3000 m² ?")
    assert [n for n in _affiches(triche) if _valeur(n) not in permis] == ["12"]
