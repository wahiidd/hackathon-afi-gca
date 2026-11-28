"""Ce que le code écrit pour le suivi d'exécution fictif (B39). Chaque date et chaque montant passe par une étiquette
{Fn} : données fictives (enveloppe `execution_fictive`) ou échéance de l'outil `deadline`. Texte en français (B38)."""
from __future__ import annotations

from afif.execution.moteur import AlerteAvenant, Controle
from commun.contrats import Fait

AVERTISSEMENT = "⚠ DONNÉES FICTIVES (démonstration) : aucun marché réel de l'AFI."
ETATS = {"fait_dans_les_delais": "fait dans les délais", "fait_en_retard": "fait EN RETARD",
         "a_venir": "à venir", "rappel": "RAPPEL : l'échéance approche", "echeance": "ÉCHÉANCE ce jour",
         "depassee": "DÉPASSÉE, rien n'est enregistré", "declencheur_non_saisi": "déclencheur non saisi"}
NATURES = {"travaux": "travaux", "fournitures": "fournitures", "etudes": "études"}
SORTES = {"provisoire": "provisoire", "definitif": "définitif"}
NIVEAUX = {"alerte": "ALERTE", "depassement": "DÉPASSEMENT", "ok": "conforme"}


class Etiquettes:
    def __init__(self, faits: list[Fait]):
        self.faits = faits

    def de(self, appel: str | None, chemin: str | None) -> str | None:
        if chemin is None:
            return None
        return next((f"{{{f.id}}}" for f in self.faits if f.appel_id == appel and f.chemin == chemin), None)


def _ligne_controle(c: Controle, e: Etiquettes, appel_fictif: str) -> str:
    article, duree = e.de(c.appel, "rule.article"), e.de(c.appel, "duration")
    regle = f"art. {article}, {duree} jours calendaires" if article and duree else c.regle
    morceaux = [f"  • {c.libelle} ({regle})"]
    if c.etat == "declencheur_non_saisi":
        return morceaux[0] + " : déclencheur non saisi."
    morceaux.append(f"déclencheur le {e.de(appel_fictif, c.declencheur)}")
    morceaux.append(f"échéance le {e.de(c.appel, 'due_date')}")
    if c.etat in ("fait_dans_les_delais", "fait_en_retard"):
        morceaux.append(f"fait le {e.de(appel_fictif, c.realise)} : {ETATS[c.etat]}")
    else:
        morceaux.append(ETATS[c.etat])
    return " ; ".join(morceaux) + "."


def gabarit_marche(marche: dict, controles: list[Controle], avenants: list[AlerteAvenant], e: Etiquettes,
                   appel_fictif: str) -> str:
    lignes = [AVERTISSEMENT,
              f"Marché {marche['ref']} — {marche['objet']} ({NATURES.get(marche.get('nature'), marche.get('nature'))}"
              f", {e.de(appel_fictif, 'montant_ht_tnd')} DT HT), titulaire : {marche.get('titulaire')}.",
              f"Ordre de service de démarrage le {e.de(appel_fictif, 'ordre_service_demarrage_le')} ; délai "
              f"contractuel : {e.de(appel_fictif, 'delai_contractuel_jours')} jours (délai contractuel, marché)."]
    par_decompte: dict[str, list[Controle]] = {}
    for c in controles:
        par_decompte.setdefault(c.code.rsplit(".", 1)[0], []).append(c)
    for i, d in enumerate(marche.get("decomptes") or []):
        p = f"decomptes[{i}]"
        lignes.append(f"Décompte n° {e.de(appel_fictif, f'{p}.numero')} ({SORTES.get(d.get('sorte'), d.get('sorte'))}, "
                      f"{e.de(appel_fictif, f'{p}.montant_tnd')} DT), constatation, mandatement et paiement :")
        lignes += [_ligne_controle(c, e, appel_fictif) for c in par_decompte.get(p, [])]
    receptions = marche.get("receptions") or {}
    recu = [f"provisoire le {e.de(appel_fictif, 'receptions.provisoire_le')}" if receptions.get("provisoire_le")
            else "provisoire : non saisie",
            f"définitive le {e.de(appel_fictif, 'receptions.definitive_le')}" if receptions.get("definitive_le")
            else "définitive : non saisie"]
    lignes.append(f"Réceptions : {', '.join(recu)}. Règlement définitif :")
    lignes += [_ligne_controle(c, e, appel_fictif) for c in par_decompte.get("reglement", [])]
    if marche.get("avenants"):
        lignes.append("Avenants (le texte des articles sur les avenants manque dans nos données : l'avis requis est à "
                      "confirmer par le juriste) :")
        par_numero = {a.numero: a for a in avenants}
        for i, a in enumerate(marche["avenants"]):
            p = f"avenants[{i}]"
            ligne = f"  • Avenant n° {e.de(appel_fictif, f'{p}.numero')} — {a.get('objet')}"
            if a.get("avis_prealable_requis"):
                alerte = par_numero.get(a["numero"])
                ligne += f" ; avis préalable requis : {a.get('organe')} ({a.get('motif')})"
                if a.get("avis_obtenu_le"):
                    ligne += f" ; avis obtenu le {e.de(appel_fictif, f'{p}.avis_obtenu_le')}"
                if a.get("mise_en_oeuvre_prevue_le"):
                    ligne += f" ; mise en œuvre prévue le {e.de(appel_fictif, f'{p}.mise_en_oeuvre_prevue_le')}"
                if alerte:
                    ligne += f" ; [{NIVEAUX[alerte.niveau]}] {alerte.libelle}"
            lignes.append(ligne + ".")
    alertes = [c for c in controles if c.etat in ("rappel", "echeance", "depassee", "fait_en_retard")]
    nb_avenants = [a for a in avenants if a.niveau != "ok"]
    if not alertes and not nb_avenants:
        lignes.append("Aucune alerte d'exécution à la date de consultation.")
    return "\n".join(lignes)


def gabarit_liste(lignes_marches: list[tuple[dict, list[Controle], list[AlerteAvenant]]]) -> str:
    lignes = [AVERTISSEMENT, "Marchés en exécution (fictifs) et alertes à la date de consultation :"]
    for marche, controles, avenants in lignes_marches:
        alertes = [ETATS[c.etat] + f" ({c.libelle.lower()})" for c in controles
                   if c.etat in ("rappel", "echeance", "depassee", "fait_en_retard")]
        alertes += [f"avenant : {a.libelle}" for a in avenants if a.niveau != "ok"]
        lignes.append(f"- {marche['ref']} — {marche['objet']} : " + ("; ".join(alertes) if alertes else
                                                                      "aucune alerte") + ".")
    lignes.append("Demandez « suivi d'exécution du marché <référence> » pour le détail.")
    return "\n".join(lignes)
