"""B10-tn : une réponse qui mêle un autre alphabet (« لотов », étude du 27/11) ou un faux mot arabe pour « lot »
(« لوحات », « tableaux ») est refusée ; l'anglais ne reçoit pas une réponse en français."""
from afifa.graphe.langue import ecriture_parasite, langue_de_reponse_fausse


def test_des_lettres_cyrilliques_sont_refusees():
    assert ecriture_parasite("19 لотов خالية")
    assert ecriture_parasite("توجد 19 لوحات حرة")
    assert not ecriture_parasite("19 مقاسم شاغرة, 38 DT/m²")


def test_une_reponse_francaise_a_une_question_anglaise_est_refusee():
    assert langue_de_reponse_fausse("en", "Bonjour ! Je suis Afifa, votre agente de l'Agence. Comment puis-je vous aider ?")
    assert not langue_de_reponse_fausse("en", "Here are the zones: {Z1}: 120 DT/m², 37 available lots.")
    assert not langue_de_reponse_fausse("fr", "Voici les zones de l'AFI.")
