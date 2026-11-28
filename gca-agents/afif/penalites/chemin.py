"""Le chemin « pénalité de retard » d'Afif (B33, A-BF14) : règles → `late_penalty` → réponse écrite par le code.

Utilisé par `POST /afif/chat` (« pénalité de retard : marché de … DT HT, … jours, taux 1/1000 ») et par la route
typée `POST /afif/penalites`. La réponse montre :
- la formule de la règle de l'AFI et les entrées, telles que l'outil les a lues ;
- le calcul sans plafond, le plafond (5 % du montant définitif HT) et s'il s'applique ;
- la règle citée avec son rang « [Interne AFI] » (A-BF03 : ce n'est ni le décret ni le marché), sa source et
  sa date ; ce qu'il faut vérifier dans le marché et le CCAG ;
- « PROJET À VALIDER » : Afif ne décide jamais d'appliquer une pénalité (A-BF18 ; la garde refuse « applique la
  pénalité »).
Tous les chiffres sont des étiquettes {Fn} tirées de l'enveloppe de `late_penalty` (règle 1 de CLAUDE.md).
Texte en français pour les trois langues (réponse trilingue en B38, a_faire.md).
"""
from __future__ import annotations

from typing import TYPE_CHECKING

from afif.graphe import redaction
from afif.penalites.regles import ELEMENTS, DemandePenalite
from commun.contrats import Citation, EnveloppeOutil
from commun.llm.sans_ia import message_indisponible
from commun.verificateur import remplir

if TYPE_CHECKING:
    from afif.communication.contrat import ReponseAfif
    from afif.graphe.pipeline import Afif, Tour

RANG_INTERNE = 3                          # « [Interne AFI] » (commun/verificateur/sources.py)
A_VERIFIER = ("À vérifier dans le marché et le CCAG applicable : le taux, l'assiette (marché entier ou partie "
              "retardée), les exonérations et les suspensions de délai. Afif ne décide pas d'appliquer une "
              "pénalité : la décision, puis sa notification, reviennent à la personne habilitée.")
NOTE_HT_LU = ("HT ou TTC non précisé : les montants sont lus HT (l'assiette de la règle est HTVA). S'ils sont TTC, "
              "ce calcul ne vaut pas : donnez les montants HT.")
TTC_REFUSE = ("L'assiette de la pénalité de retard est le montant du marché hors TVA (HTVA), et son plafond se "
              "calcule sur le montant définitif HTVA. Je ne convertis pas un montant TTC : donnez-moi les montants "
              "HT tels qu'ils figurent au marché.")


def citation_penalite(enveloppe: EnveloppeOutil) -> Citation | None:
    regle = (enveloppe.data or {}).get("rule") or {}
    if not regle.get("document"):
        return None
    source = enveloppe.sources[0]
    return Citation(citation=regle["document"], url=None, date=source.data_as_of or source.last_success,
                    verifie=regle["verified"] if isinstance(regle.get("verified"), bool) else None,
                    origine=f"outil:{enveloppe.tool}:{source.source_id}", source_a_jour=source.state == "ok",
                    rang=RANG_INTERNE, article=str(regle["article"]) if regle.get("article") else None,
                    version=regle.get("legal_version") or "version non précisée par la source")


def texte_manquants(demande: DemandePenalite) -> str:
    lignes = ["Pour préparer un projet de calcul de pénalité de retard, il me manque :"]
    lignes += [f"- {ELEMENTS[cle]} ;" for cle in demande.manquants]
    lignes.append("Je n'utilise aucune valeur par défaut : ces éléments se lisent dans le marché.")
    return "\n".join(lignes)


def gabarit_penalite(enveloppe: EnveloppeOutil, tour: Tour, citation: Citation | None) -> str:
    faits = [f for f in tour.table.faits if f.appel_id == enveloppe.appel_id]

    def f(chemin: str) -> str:
        return next(f"{{{x.id}}}" for x in faits if x.chemin == chemin)

    data = enveloppe.data
    lignes = [
        "Projet de calcul de pénalité de retard (règle appliquée par l'AFI) :",
        f"- Formule : pénalité = le plus petit de (taux journalier × montant du marché HT × jours de retard) et "
        f"({f('rule.params.cap_pct')} % du montant définitif HT).",
        f"- Entrées : montant du marché HT {f('inputs.amount_ht')} DT ; montant définitif HT "
        f"{f('inputs.final_amount_ht')} DT ; taux journalier {f('inputs.daily_rate')} ; "
        f"{f('inputs.days_late')} jours de retard.",
        f"- Calcul sans plafond : {f('inputs.daily_rate')} × {f('inputs.amount_ht')} × {f('inputs.days_late')} = "
        f"{f('uncapped_tnd')} DT.",
        f"- Plafond : {f('rule.params.cap_pct')} % × {f('inputs.final_amount_ht')} = {f('cap_tnd')} DT.",
    ]
    if data.get("capped"):
        lignes.append(f"- Le calcul dépasse le plafond : le plafond s'applique. Projet de pénalité : "
                      f"{f('penalty_tnd')} DT (au lieu de {f('uncapped_tnd')} DT).")
    else:
        lignes.append(f"- Le calcul reste sous le plafond. Projet de pénalité : {f('penalty_tnd')} DT.")
    lignes.append(A_VERIFIER)
    if citation is not None:
        lignes.append(f"[Interne AFI] Article {citation.article} de « {citation.citation} », version : "
                      f"{citation.version}.")
    return "\n".join(lignes)


def chemin_penalite(afif: Afif, tour: Tour, debut: float, demande: DemandePenalite) -> ReponseAfif:
    details = {"entrees_lues": demande.model_dump(), "manquants": demande.manquants}
    if demande.taxe == "TTC":
        return afif._reponse(tour, debut, TTC_REFUSE, "sans_ia", "penalite", projet=False, details=details)
    if demande.manquants:
        return afif._reponse(tour, debut, texte_manquants(demande), "sans_ia", "penalite", projet=False,
                             details=details)
    avant = len(tour.enveloppes)
    afif._executer("late_penalty", {"amount_ht": demande.montant_ht, "final_amount_ht": demande.montant_definitif_ht,
                                    "daily_rate": demande.taux, "days_late": demande.jours}, tour)
    if len(tour.enveloppes) == avant:
        return afif._reponse(tour, debut, message_indisponible(tour.langue), "sans_ia", "penalite", projet=False,
                             details=details)
    enveloppe = tour.enveloppes[-1]
    citation = citation_penalite(enveloppe)
    if citation is not None:
        tour.citations.append(citation)
    texte_gabarit = gabarit_penalite(enveloppe, tour, citation)
    if demande.taxe is None:
        tour.notes_code.append(NOTE_HT_LU)
        texte_gabarit = texte_gabarit.replace("\n", "\n" + NOTE_HT_LU + "\n", 1)
    texte_gabarit += "\n" + redaction.bloc_sources([], tour.enveloppes, "fr")
    data = enveloppe.data
    details |= {"formule": ((data.get("rule") or {}).get("params") or {}).get("formula"),
                "penalite_tnd": data.get("penalty_tnd"), "sans_plafond_tnd": data.get("uncapped_tnd"),
                "plafond_tnd": data.get("cap_tnd"), "plafond_applique": data.get("capped")}
    return afif._reponse(tour, debut, remplir(texte_gabarit, tour.table, "fr"), "sans_ia", "penalite", projet=True,
                         gabarit=texte_gabarit, details=details)
