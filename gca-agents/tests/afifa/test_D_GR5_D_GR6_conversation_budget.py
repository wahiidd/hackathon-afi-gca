"""D-GR5 (conversation courante, suggestions) et D-GR6 (budget, estimation du coût) : demande de Wahid du 28/11.

« Salut, ça va ? » reçoit une réponse naturelle et professionnelle qui rappelle l'AFI et le rôle d'Afifa ; un calcul ou
une question de culture générale est refusé ; une question chiffrée du domaine (budget, coût) reçoit une recommandation
avec les chiffres des outils ; chaque réponse propose des questions suivantes. Le LLM est factice : ces tours ne
l'appellent pas (faux.requetes vide).
"""
import pytest

from afifa.communication.contrat import MessageHistorique, RequeteChat
from afifa.graphe.langue import detecter
from afifa.traitement import accueil, budget, perimetre

ZONES = ("Voici des zones : [[ZONE:931011:MENZEL CHEKIR]] et [[ZONE:931900:LASSOUDA]] et "
         "[[ZONE:931402:KAIROUAN II]].")


def _req(message, *historique):
    return RequeteChat(message=message, history=[MessageHistorique(role=r, content=c) for r, c in historique])


@pytest.mark.parametrize("message, langue, debut, presentation", [
    ("Salut, ça va ?", "fr", "Bonjour ! Je vais très bien, merci !", "Je suis Afifa, l'assistante des investisseurs"),
    ("Hello, how are you?", "en", "Hello! I'm very well, thank you!", "I am Afifa, the investors' assistant"),
    ("مرحبا، كيف حالك؟", "ar", "مرحبا ! أنا بخير، شكرا !", "أنا عفيفة، مساعدة المستثمرين"),
    ("Hallo, wie geht's?", "de", "Guten Tag! Mir geht es sehr gut, danke!", "Ich bin Afifa"),
    ("Merhaba, nasılsın?", "tr", "Merhaba! Çok iyiyim, teşekkür ederim!", "Ben Afifa"),
    ("aslema labes?", "tn", "Aslema ! Labes, el 7amdoulillah !", "Ena Afifa"),
    ("عسلامة، لاباس؟", "tn", "عسلامة ! لاباس، الحمد لله !", "أنا عفيفة"),
    ("wesh, rak labas?", "dz", "Aslema !", "Ena Afifa")])
def test_salut_ca_va_naturel_professionnel_et_le_contexte_de_l_afi(fabriquer, message, langue, debut, presentation):
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req(message))
    assert faux.requetes == [] and r.langue.code == langue and r.intention == "conversation"
    assert r.message.startswith(debut) and presentation in r.message
    assert len(r.suggestions) == 3 and all(f"[[CHOIX:{s}]]" in r.message for s in r.suggestions)
    assert "Chott Mariem" not in r.message                              # pas de contact sous une salutation


@pytest.mark.parametrize("message, formules", [
    ("Qui es-tu ?", {"qui"}), ("Tu peux faire quoi ?", {"capacites"}), ("ok merci", {"merci"}), ("bye", {"au_revoir"}),
    ("Bonjour, je cherche un terrain à Sfax", None), ("Salut, combien coûte un lot ?", None)])
def test_lire_les_formules(message, formules):
    assert accueil.lire(message) == formules


def test_merci_sans_presentation_ni_contact(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("Merci beaucoup", ("assistant", ZONES)))
    assert r.message.startswith("Avec plaisir !") and "Je suis Afifa" not in r.message and "Chott Mariem" not in r.message


@pytest.mark.parametrize("message, attendu", [("Salut, ça va ?", "fr"), ("Hallo, wie geht's?", "de"),
                                              ("Ça coûte combien ?", "fr"), ("Wer bist du?", "de")])
def test_ca_n_est_pas_du_turc(message, attendu):
    assert detecter(message).code == attendu


@pytest.mark.parametrize("message, refuse", [
    ("Combien font 12 x 7 ?", True), ("C'est quoi l'intelligence artificielle ?", True), ("What is machine learning?", True),
    ("ما هو الذكاء الاصطناعي؟", True), ("Yapay zeka nedir?", True), ("Qui est Messi ?", True),
    ("C'est quoi une zone de développement régional ?", False), ("Quels sont vos horaires ?", False),
    ("Combien coûterait 3000 m² à Menzel Chekir ?", False), ("Combien font 100000 dinars en euros ?", False),
    ("What is the price in Sousse?", False), ("Quel est le délai pour construire ?", False)])
def test_les_calculs_et_la_culture_generale_sont_refuses_pas_les_chiffres_du_domaine(message, refuse):
    assert perimetre.hors_domaine(message, False) is refuse


# ---------------------------------------------------------------- D-GR6 : budget et estimation

def test_estimation_du_cout_sur_les_zones_de_la_reponse_precedente(fabriquer):
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req("Combien coûterait 3000 m² ?", ("user", "terrain"), ("assistant", ZONES)))
    m = r.message.replace(" ", " ")
    assert faux.requetes == [] and r.verification.ok and r.intention == "recommandation"
    assert m.startswith("Estimation pour 3 000 m² :")
    assert "LASSOUDA]] : 32 DT/m² ; environ 96 000 DT pour 3 000 m²" in m
    assert "MENZEL CHEKIR]] : 38 DT/m² ; environ 114 000 DT pour 3 000 m²" in m
    assert m.index("LASSOUDA") < m.index("MENZEL CHEKIR")                 # de la moins chère à la plus chère
    assert "le prix définitif est fixé par l'AFI" in m and "aucun lot libre de 3 000 m²" in m   # LASSOUDA : 825 m²
    cout = next(f for f in r.faits if f.libelle.startswith("coût indicatif") and f.valeur == 96000)
    assert cout.source_id and cout.date                                 # fait dérivé, source et date de l'outil


def test_un_budget_garde_les_zones_qui_y_entrent(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("J'ai un budget de 100 000 DT pour 3000 m², que me conseilles-tu ?", ("assistant", ZONES)))
    m = r.message.replace(" ", " ")
    assert m.startswith("Avec un budget de 100 000 DT pour 3 000 m²")
    assert "LASSOUDA" in m and "KAIROUAN II" in m and "MENZEL CHEKIR" not in m     # 38 × 3000 > 100 000
    assert r.verification.ok and len(r.suggestions) == 3


def test_un_budget_trop_bas_le_dit_et_cherche_ailleurs(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("Je veux 3000 m² pour moins de 20 DT le m²", ("assistant", ZONES)))
    assert "n'entre dans ce budget" in r.message and "La moins chère" in r.message and r.verification.ok


def test_un_budget_sans_surface_demande_la_surface(fabriquer):
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req("J'ai un budget de 200 000 DT"))
    assert faux.requetes == [] and r.message.startswith("Pour estimer le coût total, quelle surface vous faut-il ?")


@pytest.mark.parametrize("message, champs", [
    ("J'ai un budget de 150 000 DT pour 3000 m²", {"budget_total": 150000, "surface": 3000}),
    ("Je veux 5000 m² à Sousse pour moins de 90 DT le m²", {"budget_m2": 90, "surface": 5000}),
    ("How much would 3000 m² cost in Sfax?", {"estimation": True, "surface": 3000}),
    ("كم سيكلف 2000 متر مربع في صفاقس؟", {"estimation": True, "surface": 2000}),
    ("9adech yeklef 2000 metre f Sfax?", {"estimation": True, "surface": 2000})])
def test_lire_budget_et_estimation(message, champs):
    l = budget.lire(message, [])
    assert all(getattr(l, k) == v for k, v in champs.items())


@pytest.mark.parametrize("message", ["Combien font 500 DT en euros ?", "Je cherche 3000 m² à Sfax", "Combien coûte un terrain ?"])
def test_pas_de_budget(message):
    assert budget.lire(message, []) is None


# ---------------------------------------------------------------- suggestions

def test_apres_des_zones_les_suggestions_menent_aux_presentations(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("Combien coûterait 3000 m² ?", ("assistant", ZONES)))
    # le graphique du coût est déjà joint (Q91) : on propose le tableau, la part des lots libres, puis l'achat
    assert r.suggestions == ["Mets-les dans un tableau", "Et un camembert des lots libres", "Comment acheter un lot à l'AFI ?"]
    attendu = {"Mets-les dans un tableau": "presentation", "Et un camembert des lots libres": "presentation",
               "Comment acheter un lot à l'AFI ?": "service_afi"}
    for s in r.suggestions:                                             # chaque suggestion est comprise par le code
        suite = afifa.repondre(_req(s, ("assistant", r.message)))
        assert suite.intention == attendu[s] and suite.verification.ok, (s, suite.intention)
        assert suite.tableau or suite.graphique or suite.intention == "service_afi", s


def test_une_estimation_apres_une_recherche_porte_sur_les_zones_montrees(fabriquer):
    """Campagne « conversation » (28/11) : après les zones de Sfax, « Combien coûterait 3000 m² ? » relançait une
    recherche à 3000 m² (vide à Sfax) et le modèle reprenait la main. On estime sur les zones montrées."""
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req("Combien coûterait 3000 m² ?", ("user", "Je cherche un terrain industriel à Sfax"),
                            ("assistant", "Voici [[ZONE:931011:MENZEL CHEKIR]].")))
    assert faux.requetes == [] and r.intention == "recommandation" and "MENZEL CHEKIR" in r.message
    assert "114" in r.message.replace(" ", " ") and "aucun lot libre de 3" in r.message.replace(" ", " ")
