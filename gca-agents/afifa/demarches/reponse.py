"""B15 : la réponse « aides et délais », écrite par le code à partir des outils (D-PRD5). Décision Q73.

1. Les zones : celles que le visiteur nomme, sinon celles de la dernière réponse d'Afifa ; avec un gouvernorat dans
   la conversation, complétées (3 au plus) par les zones de développement régional proches, avec lots libres
   (search_zones near + regional_dev : c'est là que s'appliquent l'aide APII et la règle des 4 mois).
2. Pour chaque zone : zone_details (développement régional, procédure regional_dev_procedure) et zone_rules
   (verdict sur l'activité du visiteur, délais de clôture et de construction du cahier de la zone).
3. deadline_rules(scope=land) : la règle des 4 mois après la lettre d'affectation ; deadline si le visiteur donne la
   date de sa lettre.
4. Le gabarit met les deux délais côte à côte, dit le conflit ouvert sans trancher, liste les organismes (APII,
   APIA, TIA) sans aucun montant ni taux, et finit par le bouton « parler à un conseiller » (D-PRD7).
Chaque chiffre (mois, article, page, sanction, document, date) est un fait {F…} de la table : le vérificateur
habituel relit le texte, comme pour une réponse du LLM.
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field

from afifa.demarches.lecture import Lecture
from afifa.demarches.textes import donnees, langue_contenu
from afifa.graphe import regles
from commun.contrats import EnveloppeOutil, Fait
from commun.llm.garde_arguments import _dans, normaliser
from commun.plateforme import ClientPlateforme, ErreurPlateforme
from commun.verificateur import TableFaits
from commun.vocabulaire import Vocabulaire

ZONE_DE_L_HISTORIQUE = re.compile(r"\[\[ZONE:(\w+):")
ZONES_MAX = 3
REGLE_4_MOIS = "land-regional-4-months"
AIDE_APII = "land-apii-aid-deduction"


@dataclass
class Collecte:
    """Ce que les outils ont rendu pour ce tour."""
    table: TableFaits = field(default_factory=TableFaits)
    enveloppes: list[EnveloppeOutil] = field(default_factory=list)
    faits: dict[str, list[Fait]] = field(default_factory=dict)        # appel_id → faits déclarés
    appels: list[tuple[str, dict]] = field(default_factory=list)
    duree_ms: float = 0.0

    def appeler(self, plateforme: ClientPlateforme, nom: str, **arguments) -> EnveloppeOutil | None:
        """Un appel d'outil ; une erreur de paramètre ou une zone inconnue est sautée (rien n'est inventé à la place).
        Une panne de la plateforme remonte : Afifa répond alors comme avant."""
        self.appels.append((nom, dict(arguments)))
        t0 = time.monotonic()
        try:
            enveloppe = plateforme.outil(nom, **arguments)
        except ErreurPlateforme:
            return None
        finally:
            self.duree_ms += (time.monotonic() - t0) * 1000
        self.enveloppes.append(enveloppe)
        self.faits[enveloppe.appel_id] = self.table.depuis_enveloppe(enveloppe)
        return enveloppe

    def fait(self, enveloppe: EnveloppeOutil, chemin: str, libelle: str | None = None) -> str:
        """L'étiquette {F…} du fait à ce chemin ; un texte (document, sanction) est déclaré à la demande."""
        for f in self.faits.get(enveloppe.appel_id, []):
            if f.chemin == chemin:
                return "{" + f.id + "}"
        fait = self.table.ajouter(enveloppe, chemin, libelle or chemin.rsplit(".", 1)[-1])
        self.faits.setdefault(enveloppe.appel_id, []).append(fait)
        return "{" + fait.id + "}"


# -------------------------------------------------- ce que le visiteur a dit

def _messages_visiteur(message: str, historique: list) -> list[str]:
    """Le message, puis les messages précédents du visiteur, du plus récent au plus ancien."""
    return [message, *(m.content for m in reversed(historique) if m.role == "user")]


def zones_nommees(message: str, vocabulaire: Vocabulaire | None) -> list[str]:
    if vocabulaire is None:
        return []
    texte = " ".join(normaliser(message).split())
    trouvees = [(texte.find(" ".join(normaliser(n).split())), z.code) for z in vocabulaire.zones for n in z.noms
                if len(n) >= 4 and _dans(" ".join(normaliser(n).split()), texte)]
    return list(dict.fromkeys(code for _, code in sorted(trouvees)))


def zones_de_l_historique(historique: list) -> list[str]:
    derniere = next((m.content for m in reversed(historique)
                     if m.role == "assistant" and ZONE_DE_L_HISTORIQUE.search(m.content)), "")
    return list(dict.fromkeys(ZONE_DE_L_HISTORIQUE.findall(derniere)))


def _premier(fonction, messages: list[str]):
    return next((v for m in messages if (v := fonction(m)) is not None), None)


# -------------------------------------------------- la collecte

def collecter(plateforme: ClientPlateforme, vocabulaire: Vocabulaire | None, message: str, historique: list,
              lecture: Lecture) -> tuple[Collecte, list[EnveloppeOutil], str | None, EnveloppeOutil | None,
                                         EnveloppeOutil | None]:
    """Rend (collecte, zone_details des zones, activité, règles foncières, échéance calculée)."""
    c = Collecte()
    messages = _messages_visiteur(message, historique)
    activite = _premier(lambda m: regles.activite(m, vocabulaire), messages)
    codes = zones_nommees(message, vocabulaire)
    if not codes:
        codes = zones_de_l_historique(historique)
        lieu = _premier(regles.gouvernorat, messages)
        if lieu and len(codes) < ZONES_MAX:
            arguments = {"near": lieu, "regional_dev": True, "only_available": True, "limit": ZONES_MAX}
            if activite:
                arguments["activity"] = activite
            if (env := c.appeler(plateforme, "search_zones", **arguments)) is not None:
                codes += [str(z["code_zone"]) for z in (env.data or {}).get("zones") or []]
    details = []
    for code in list(dict.fromkeys(codes))[:ZONES_MAX]:
        if (env := c.appeler(plateforme, "zone_details", code_zone=code)) is None:
            continue
        details.append(env)
        arguments = {"code_zone": code, **({"activity": activite} if activite else {})}
        c.appeler(plateforme, "zone_rules", **arguments)
    foncier = c.appeler(plateforme, "deadline_rules", scope="land")
    echeance = None
    if lecture.date and foncier is not None and _regle(foncier, REGLE_4_MOIS) is not None:
        echeance = c.appeler(plateforme, "deadline", rule_id=REGLE_4_MOIS, trigger_date=lecture.date)
    return c, details, activite, foncier, echeance


def _regle(foncier: EnveloppeOutil, rule_id: str) -> int | None:
    """L'indice de la règle dans le résultat de deadline_rules."""
    regles_ = foncier.data if isinstance(foncier.data, list) else []
    return next((i for i, r in enumerate(regles_) if r.get("rule_id") == rule_id), None)


def _regles_de_zone(c: Collecte, code: str) -> EnveloppeOutil | None:
    return next((e for e in c.enveloppes if e.tool == "zone_rules" and str((e.data or {}).get("code_zone")) == code),
                None)


# -------------------------------------------------- le gabarit

def gabarit(c: Collecte, details: list[EnveloppeOutil], activite: str | None, foncier: EnveloppeOutil | None,
            echeance: EnveloppeOutil | None, lecture: Lecture, code: str, ecriture: str) -> str:
    langue = langue_contenu(code, ecriture)
    d = donnees()
    t = d["textes"][langue]
    i4 = _regle(foncier, REGLE_4_MOIS) if foncier is not None else None
    mois = c.fait(foncier, f"[{i4}].n") if i4 is not None else None

    nom_activite = t["activite"].format(nom=activite) if activite else ""
    blocs = []
    if langue != code and ecriture != "arabe" and code in d["traduction"]:
        blocs.append(d["traduction"][code])
    titre = "titre_zones" if details else ("titre" if lecture.aides else "titre_delais")
    blocs.append(t[titre].format(activite=nom_activite))

    for env in details:
        zone = (env.data or {}).get("zone") or {}
        code_zone = str(zone.get("code_zone") or env.params.get("code_zone"))
        balise = "{" + c.table.balise_de(f"zone:{code_zone}") + "}"
        regionale = bool(zone.get("regional_dev"))
        if regionale:
            lignes = [f"{balise} : {t['regionale']}"]
        elif mois is not None:
            lignes = [f"{balise} : {t['non_regionale'].format(mois=mois)}"]
        else:
            lignes = [f"{balise} :"]
        regles_zone = _regles_de_zone(c, code_zone)
        donnees_regles = (regles_zone.data or {}) if regles_zone is not None else {}
        if activite and regles_zone is not None:
            verdict = str(donnees_regles.get("activity_check") or "")
            if verdict == "banned" and donnees_regles.get("activity_rule"):
                lignes.append("- " + t["interdite"].format(article=c.fait(regles_zone, "activity_rule.article"),
                                                           page=c.fait(regles_zone, "activity_rule.page")))
            elif verdict.startswith("not banned"):
                lignes.append("- " + t["non_interdite"])
            else:
                lignes.append("- " + t["activite_inconnue"])
        if lecture.aides and regionale:
            procedure = (env.data or {}).get("regional_dev_procedure") or []
            k = next((k for k, r in enumerate(procedure) if r.get("id") == AIDE_APII), None)
            if k is not None:
                lignes.append("- " + t["aide_apii"].format(
                    source=c.fait(env, f"regional_dev_procedure[{k}].source", "source de la règle")))
        lignes.append("- " + _delais_zone(c, regles_zone, donnees_regles, t))
        blocs.append("\n".join(lignes))

    if i4 is not None and (lecture.delais or details):
        etapes = (foncier.data[i4].get("params") or {}).get("steps") or []
        noms_etapes = ("، " if langue == "ar" else ", ").join(d["etapes"].get(e, {}).get(langue, e) for e in etapes)
        conflit = [t["conflit_titre"],
                   t["conflit_4_mois"].format(article=c.fait(foncier, f"[{i4}].article"), mois=mois,
                                              etapes=noms_etapes),
                   t["conflit_zone" if details else "conflit_zone_sans"]]
        blocs.append("\n".join(conflit))
        if echeance is not None and (echeance.data or {}).get("due_date"):
            blocs.append(t["echeance"].format(depart=c.fait(echeance, "trigger_date"),
                                              echeance=c.fait(echeance, "due_date")))
        blocs.append(t["conflit_fin"])

    if lecture.aides:
        organismes = [t["organismes"].format(source=d["source_organismes"][langue])]
        organismes += [t["organisme"].format(sigle=o["sigle"], nom=o["nom"][langue], role=o["role"][langue],
                                             url=o["url"]) for o in d["organismes"]]
        blocs.append("\n".join(organismes))
        blocs.append(t["sans_taux"])
    if not details:
        blocs.append(t["sans_zone"])
    return "\n\n".join(blocs)


def _delais_zone(c: Collecte, regles_zone: EnveloppeOutil | None, donnees_regles: dict, t: dict) -> str:
    """Clôture et construction du cahier de la zone (comptées depuis le contrat), ou « inconnus »."""
    delais = donnees_regles.get("deadlines") or []
    par_obligation = {(r.get("params") or {}).get("obligation"): i for i, r in enumerate(delais)}
    if regles_zone is None or "fence" not in par_obligation or "build" not in par_obligation:
        return t["delais_zone_inconnus"]
    i, j = par_obligation["fence"], par_obligation["build"]
    article = c.fait(regles_zone, f"deadlines[{i}].article")
    page = c.fait(regles_zone, f"deadlines[{i}].page")
    if (delais[i].get("article"), delais[i].get("page")) != (delais[j].get("article"), delais[j].get("page")):
        article += " ; " + c.fait(regles_zone, f"deadlines[{j}].article")
        page += " ; " + c.fait(regles_zone, f"deadlines[{j}].page")
    sanction = (c.fait(regles_zone, f"deadlines[{i}].params.sanction", "sanction du cahier de la zone")
                if (delais[i].get("params") or {}).get("sanction") else "—")
    return t["delais_zone"].format(cloture=c.fait(regles_zone, f"deadlines[{i}].params.months"),
                                   construction=c.fait(regles_zone, f"deadlines[{j}].params.months"),
                                   article=article, page=page, sanction=sanction)
