"""D-BNF16 : questions anonymisées avant analyse ou apprentissage.

Critère : « aucun nom, téléphone, CIN ou RNE dans ce qui est appris ». On suit des données personnelles de bout en bout :
le message du visiteur → le journal des questions (var/, `noter`) → la liste de l'espace agent (`lister`, CSV) →
l'apprentissage (propositions, registre publié). Aucune n'arrive au bout, dans les 8 langues.
"""
from datetime import datetime, timezone

import pytest

from afifa import apprentissage as ap
from afifa.apprentissage.journal import Question, empreinte
from afifa.backoffice import questions as bo
from commun.anonymiser import anonymiser

PERSONNEL = ["Amira Ben Salah", "Trabelsi", "amira.bensalah@gmail.com", "+216 22 123 456", "22123456", "98 765 432",
             "08123456", "1234567A", "Karim Jaziri"]


@pytest.mark.parametrize("message, interdits, garde", [
    ("Je m'appelle Amira Ben Salah, je cherche un lot à Sousse", ["Amira", "Salah"], "Sousse"),
    ("Mon e-mail : amira.bensalah@gmail.com, tél +216 22 123 456", ["amira.bensalah", "22 123 456"], "e-mail"),
    ("Appelez-moi au 98 765 432", ["98 765 432"], "Appelez-moi"),
    ("Ma CIN est 08123456 et mon RNE 1234567A", ["08123456", "1234567A"], "CIN"),
    ("M. Trabelsi veut un terrain à Sfax", ["Trabelsi"], "Sfax"),
    ("My name is Karim Jaziri, I need land in Bizerte", ["Karim", "Jaziri"], "Bizerte"),
    ("Ich heiße Karim Jaziri und suche ein Grundstück", ["Karim", "Jaziri"], "Grundstück"),
    ("Benim adım Karim Jaziri, arsa arıyorum", ["Karim", "Jaziri"], "arsa"),
    ("ana esmi Karim Jaziri, n7eb terrain f Sousse", ["Karim", "Jaziri"], "Sousse"),
    ("اسمي كريم الجزيري وأبحث عن أرض", ["كريم", "الجزيري"], "أرض"),
    ("السيد الطرابلسي يبحث عن مقسم، الهاتف 22123456", ["الطرابلسي", "22123456"], "مقسم"),
])
def test_l_anonymiseur_retire_les_donnees_personnelles_dans_les_8_langues(message, interdits, garde):
    sortie = anonymiser(message)
    assert all(x not in sortie for x in interdits), sortie
    assert garde in sortie                                             # le reste de la question est gardé


def test_un_nom_seul_est_retire_mais_pas_un_nom_de_zone(vocabulaire):
    """Un prénom et un nom écrits sans « je m'appelle » partent ; « Menzel Chekir », « Sidi Bouzid » restent."""
    connus = ap.noms_propres(vocabulaire) | {"menzel chekir", "sidi bouzid"}
    sortie = anonymiser("Karim Jaziri cherche un lot à Menzel Chekir ou Sidi Bouzid", connus)
    assert "Karim" not in sortie and "Jaziri" not in sortie and "Menzel Chekir" in sortie and "Sidi Bouzid" in sortie


def test_de_bout_en_bout_rien_de_personnel_n_arrive_dans_le_journal_l_espace_agent_ni_l_apprentissage(tmp_path,
                                                                                                         vocabulaire):
    journal = tmp_path / "questions.jsonl"
    messages = [f"Je m'appelle Amira Ben Salah, tél +216 22 123 456, CIN 08123456, lot à jkendouba",
                f"Mon e-mail amira.bensalah@gmail.com, RNE 1234567A, lot de 2000 m² a jkendouba",
                f"M. Trabelsi (98 765 432) cherche un lot a jkendouba"]
    for i, m in enumerate(messages * 2):                                # plusieurs conversations : l'apprentissage publie
        ap.noter(m, f"session-{i}", "fr", [], "llm", [], ap.noms_propres(vocabulaire), journal, mots_inconnus=True)
    brut = journal.read_text(encoding="utf-8")
    assert all(x not in brut for x in PERSONNEL), brut
    assert all(f"session-{i}" not in brut for i in range(6))            # empreinte de la conversation, jamais l'identifiant

    questions = ap.lire(journal)
    liste = bo.lister(questions, [])
    vue = liste.model_dump_json() + bo.en_csv(liste)                    # ce que voit l'agent de l'AFI
    assert all(x not in vue for x in PERSONNEL)

    traites = ap.cycle_complet(questions, vocabulaire, 3, 0.85, None, references=["Bonjour"], chemin=tmp_path / "appris.json")
    registre = (tmp_path / "appris.json").read_text(encoding="utf-8") if (tmp_path / "appris.json").exists() else ""
    appris = registre + "".join(a.model_dump_json() for a in traites)
    assert all(x not in appris for x in PERSONNEL)
