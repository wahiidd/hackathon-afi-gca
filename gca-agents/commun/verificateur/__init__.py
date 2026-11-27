"""Le vérificateur de chiffres et de sources, commun à Afifa et Afif (D-BNF1, D-BNF13, A-BF02, A-BF03).

    table = TableFaits(); table.ajouter(enveloppe, "zones[0].price_m2", "prix du m²", unite="DT/m²")
    texte = remplir(gabarit_ecrit_par_le_llm, table, langue)
    verification = verifier(ReponseAgent(texte=texte, faits=table.faits, notes=...), enveloppes=[...], ...)
"""
from commun.verificateur.chiffres import chiffres_de
from commun.verificateur.ecriture import ecriture_conforme
from commun.verificateur.faits import GabaritInvalide, TableFaits, controler_gabarit, formater, remplir
from commun.verificateur.sources import ETIQUETTES_RANG, MENTIONS_A_VERIFIER
from commun.verificateur.verifier import verifier

__all__ = ["ETIQUETTES_RANG", "MENTIONS_A_VERIFIER", "GabaritInvalide", "TableFaits", "chiffres_de", "controler_gabarit",
           "ecriture_conforme", "formater", "remplir", "verifier"]
