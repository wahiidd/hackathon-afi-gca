"""Le tableau de bord de la Direction Générale (B36, A-BF16) : chaque indicateur calculé par le code, avec sa fiche.

    tableau = calculer(afif, date(2026, 11, 28))      # TableauDeBord(indicateurs=[Indicateur(id="ao_suivis", ...)])

Règles (décision Q80) :
- les FICHES (libellé, définition, calcul, nature, fictif) sont des données : donnees/afif/indicateurs.yaml ;
- les VALEURS sont calculées ici à chaque appel, à partir des outils de la plateforme (`tender_deadlines`,
  `procedure_for_amount`, `deadline`, `late_penalty`), de la lecture du plan 2026 (Q53) et des modules d'Afif
  (alertes de B32, contrôle du plan de B31, exécution FICTIVE de B39). Aucun LLM, aucune valeur stockée ;
- chaque indicateur porte ses sources datées (`data_as_of` de l'outil) et la date de consultation ;
- un indicateur qui repose sur des données fictives porte `fictif: true` et une note qui le dit ;
- une source en panne rend l'indicateur « indisponible » (valeur None) : jamais un chiffre inventé ;
- nature : fait, alerte ou recommandation ([06] III) ; une recommandation est un « PROJET À VALIDER ».
"""
from __future__ import annotations

import logging
import statistics
from collections import Counter
from collections.abc import Callable
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

import yaml
from pydantic import BaseModel

from afif.execution import moteur as execution_moteur
from afif.plan import chemin as plan_chemin
from afif.plan.controle import NOMS_CATEGORIES, proposer_categorie
from afif.plan.lecture import SOURCE_ID as SOURCE_PLAN
from afif.suivi import moteur as suivi_moteur
from commun.contrats import EnveloppeOutil
from commun.langue.notes_outils import traduire
from commun.plateforme import ErreurPlateforme

if TYPE_CHECKING:
    from afif.graphe.pipeline import Afif

journal = logging.getLogger("afif")
FICHIER = Path(__file__).resolve().parents[2] / "donnees" / "afif" / "indicateurs.yaml"
Nature = Literal["fait", "alerte", "recommandation"]
NOTE_FICTIVE = {"fr": "DONNÉES FICTIVES de démonstration : aucun marché réel de l'AFI (B39).",
                "ar": "معطيات وهمية للعرض: لا تخصّ أي صفقة حقيقية للوكالة."}
NOTE_PROJET = {"fr": "PROJET À VALIDER : Afif ne décide rien ; la décision revient à la personne habilitée.",
               "ar": "مشروع يخضع للمصادقة: عفيف لا يقرّر شيئًا، والقرار للشخص المؤهّل."}
NOTE_PLAN = {"fr": "Plan lu en lecture seule (rôle afif_ro) : la plateforme n'a pas encore d'outil pour le plan.",
             "ar": "قُرئ المخطّط للقراءة فقط (الدور afif_ro): لا توجد بعد أداة للمخطّط في المنصّة."}
NOTE_HT_TTC = {"fr": "Le plan ne dit pas si ses coûts sont HT ou TTC.",
               "ar": "لا يحدّد المخطّط إن كانت الكلفة دون الأداءات أو مع الأداءات."}
NOTE_INDISPONIBLE = {"fr": "Source indisponible : aucune valeur n'est affichée.",
                     "ar": "المصدر غير متاح: لا تُعرض أي قيمة."}
ETATS = {  # libellés des états de la plateforme (tender_deadlines.status)
    "not_started": {"fr": "non lancé", "ar": "لم ينطلق"},
    "published": {"fr": "publié", "ar": "منشور"},
    "under_evaluation": {"fr": "en évaluation", "ar": "في طور التقييم"},
    "before_committee": {"fr": "devant la commission", "ar": "أمام اللجنة"},
    "awarded_awaiting_contract": {"fr": "attribué, contrat en attente", "ar": "مُسنَد، العقد في الانتظار"},
    "signed": {"fr": "signé", "ar": "ممضى"},
    "unsuccessful": {"fr": "infructueux", "ar": "غير مثمر"},
}
TYPES_ALERTE = {
    "j120_moins_45": {"fr": "J120 − 45 atteinte", "ar": "بلوغ ي120 − 45"},
    "j120_moins_45_rappel": {"fr": "rappel J120 − 45", "ar": "تذكير ي120 − 45"},
    "validite_depassee": {"fr": "validité des offres dépassée", "ar": "تجاوز صلوحية العروض"},
    "evaluation_depassee": {"fr": "évaluation en retard", "ar": "تأخّر التقييم"},
    "autorisation_dg": {"fr": "autorisation DG requise", "ar": "ترخيص الإدارة العامة مطلوب"},
}
ECHEANCES = {
    "j120_alert": {"fr": "alerte J120 − 45", "ar": "تنبيه ي120 − 45"},
    "j120": {"fr": "fin de validité des offres (J120)", "ar": "نهاية صلوحية العروض (ي120)"},
    "eval_due_calendar": {"fr": "fin d'évaluation (jours calendaires)", "ar": "نهاية التقييم (أيام تقويمية)"},
    "eval_due_working": {"fr": "fin d'évaluation (jours ouvrables, note DG)", "ar": "نهاية التقييم (أيام عمل)"},
}
NOMS_CATEGORIES_AR = {"works": "أشغال", "it_studies_supplies": "دراسات وتزويدات إعلامية",
                      "supplies_other": "تزويدات (قطاعات أخرى)", "studies_other": "دراسات (قطاعات أخرى)",
                      "a_confirmer": "للتأكيد"}
ETATS_EXECUTION_ALERTE = {"rappel", "echeance", "depassee", "fait_en_retard"}
LIBELLES_EXECUTION = {
    "rappel": {"fr": "rappel", "ar": "تذكير"}, "echeance": {"fr": "échéance aujourd'hui", "ar": "حلول الأجل"},
    "depassee": {"fr": "délai dépassé", "ar": "أجل متجاوز"},
    "fait_en_retard": {"fr": "fait en retard", "ar": "أُنجز متأخّرًا"},
    "alerte": {"fr": "avenant : avis préalable manquant", "ar": "ملحق: الرأي المسبق غير متوفّر"},
    "depassement": {"fr": "avenant mis en œuvre sans avis", "ar": "ملحق نُفّذ دون رأي"},
}


class SourceIndicateur(BaseModel):
    source_id: str
    outil: str
    date: datetime | None = None                  # data_as_of (ou last_success) rendu par l'outil
    etat: str | None = None


class Ventilation(BaseModel):
    """Une part de l'indicateur (barre ou secteur du graphique)."""
    cle: str
    libelle: dict[str, str]
    valeur: float | int


class Indicateur(BaseModel):
    id: str
    nature: Nature
    unite: str
    fictif: bool
    libelle: dict[str, str]
    definition: dict[str, str]
    calcul: dict[str, str]
    frequence: dict[str, str]
    outil: str
    disponible: bool = True
    valeur: float | int | None = None
    numerateur: float | int | None = None         # pour un taux : les deux nombres comptés
    denominateur: float | int | None = None
    ventilation: list[Ventilation] = []
    elements: list[dict[str, Any]] = []           # le détail traçable (lignes, alertes, échéances…)
    sources: list[SourceIndicateur] = []
    date: date                                    # date de consultation (calcul)
    notes: list[dict[str, str]] = []
    projet_a_valider: bool = False


class TableauDeBord(BaseModel):
    a_la_date: date
    genere_le: datetime
    horizon_echeances_jours: int
    indicateurs: list[Indicateur]
    sources: list[SourceIndicateur]
    projet_a_valider: bool = True                 # rien n'est une décision (A-BF18)
    avertissement: dict[str, str] = {
        "fr": "Indicateurs calculés par le code à partir des outils de la plateforme, sans IA. Faits, alertes et "
              "recommandations sont séparés ; toute recommandation est un PROJET À VALIDER.",
        "ar": "مؤشّرات يحسبها البرنامج من أدوات المنصّة دون ذكاء اصطناعي. الوقائع والتنبيهات والتوصيات مفصولة؛ "
              "كل توصية مشروع يخضع للمصادقة."}


@lru_cache(maxsize=1)
def fiches(fichier: Path = FICHIER) -> dict:
    return yaml.safe_load(fichier.read_text(encoding="utf-8"))


def taux(numerateur: int, denominateur: int) -> float | None:
    return None if denominateur == 0 else round(numerateur * 100 / denominateur, 1)


def _sources(env: EnveloppeOutil) -> list[SourceIndicateur]:
    return [SourceIndicateur(source_id=s.source_id, outil=env.tool, date=s.data_as_of or s.last_success, etat=s.state)
            for s in env.sources]


class Contexte:
    """Les lectures faites UNE fois pour tout le tableau (une source en panne est retenue comme None)."""

    def __init__(self, afif: Afif, a_la_date: date):
        self.afif, self.a_la_date = afif, a_la_date
        self.horizon = int(fiches()["horizon_echeances_jours"])
        self._memo: dict[str, Any] = {}

    def _une_fois(self, cle: str, lire: Callable[[], Any]) -> Any:
        if cle not in self._memo:
            try:
                self._memo[cle] = lire()
            except Exception:                                             # noqa: BLE001 - jamais d'erreur brute
                journal.exception("tableau de bord : lecture %s impossible", cle)
                self._memo[cle] = None
        return self._memo[cle]

    def outil(self, nom: str, **params) -> EnveloppeOutil | None:
        cle = f"{nom}:{sorted(params.items())}"

        def lire():
            try:
                return self.afif.plateforme.outil(nom, **params)
            except ErreurPlateforme:
                journal.warning("tableau de bord : outil %s indisponible", nom)
                return None
        return self._une_fois(cle, lire)

    @property
    def appels_d_offres(self) -> EnveloppeOutil | None:
        return self.outil("tender_deadlines")

    @property
    def plan(self):
        return self._une_fois("plan", self.afif.lire_plan)

    @property
    def controle_plan(self):
        """Le contrôle de B31 (procedure_for_amount par ligne), refait ici sans rédaction."""
        def lire():
            from afif.communication.contrat import RequeteAfif
            from afif.graphe.pipeline import Tour
            tour = Tour(requete=RequeteAfif(message="contrôle du plan 2026"), langue="fr", echeance=0)
            resultat = plan_chemin.controler(self.afif, tour)
            return None if resultat is None else (resultat[0], [e for e in tour.enveloppes if e.tool != "plan_2026"])
        return self._une_fois("controle_plan", lire)


# ---------------------------------------------------------------- un calcul par indicateur

def _ao_suivis(ctx: Contexte, ind: Indicateur) -> None:
    env = ctx.appels_d_offres
    if env is None:
        return _indisponible(ind)
    compte = Counter(ao.get("status") or "not_started" for ao in env.data)
    ind.valeur = len(env.data)
    ind.ventilation = [Ventilation(cle=k, libelle=ETATS.get(k, {"fr": k, "ar": k}), valeur=compte[k])
                       for k in ETATS if compte.get(k)]
    ind.sources = _sources(env)


def _taux_ao(lancement: bool, statuts: set[str] | None):
    def calcul(ctx: Contexte, ind: Indicateur) -> None:
        env = ctx.appels_d_offres
        if env is None:
            return _indisponible(ind)
        lances = [ao for ao in env.data if (ao.get("status") or "not_started") != "not_started"]
        if lancement:
            num, den = len(lances), len(env.data)
        else:
            num, den = sum(1 for ao in lances if ao.get("status") in statuts), len(lances)
        ind.numerateur, ind.denominateur, ind.valeur = num, den, taux(num, den)
        ind.sources = _sources(env)
    return calcul


def _glissement_moyen(ctx: Contexte, ind: Indicateur) -> None:
    env = ctx.appels_d_offres
    if env is None:
        return _indisponible(ind)
    avec = [ao for ao in env.data if isinstance(ao.get("plan_slip_days"), (int, float))]
    if not avec:
        ind.notes.append({"fr": "Aucun glissement calculé par la plateforme.", "ar": "لا يوجد انزلاق محسوب."})
    else:
        ind.valeur = round(statistics.fmean(ao["plan_slip_days"] for ao in avec), 1)
        ind.denominateur = len(avec)
        pire = max(avec, key=lambda ao: ao["plan_slip_days"])
        ind.elements = [{"type": "maximum", "ref": pire.get("ref"), "row_no": pire.get("row_no"),
                         "plan_slip_days": pire["plan_slip_days"]}]
    ind.sources = _sources(env)


SENS_ECART = {  # libellé de l'écart prévu / réel (A-CBF2)
    "en_retard": {"fr": "en retard", "ar": "متأخّر"},
    "a_temps": {"fr": "à temps", "ar": "في الوقت"},
    "date_reelle_absente": {"fr": "date réelle absente", "ar": "تاريخ فعلي غائب"},
}
NOTE_ECART_PLATEFORME = {"fr": "La plateforme donne l'écart calculé (date réelle − date prévue), pas les deux dates brutes.",
                         "ar": "المنصّة تعطي الفارق المحسوب (التاريخ الفعلي − التاريخ المبرمج)، لا التاريخين الخامّين."}


def _glissement_ecarts(ctx: Contexte, ind: Indicateur) -> None:
    """A-CBF2 : l'écart prévu / réel de chaque appel d'offres, sa médiane et le nombre en retard (aucun recalcul)."""
    env = ctx.appels_d_offres
    if env is None:
        return _indisponible(ind)
    ecarts: list[float] = []
    compte = Counter()
    for ao in env.data:
        ecart = ao.get("plan_slip_days")
        if isinstance(ecart, (int, float)):
            ecarts.append(ecart)
            cle = "en_retard" if ecart > 0 else "a_temps"
        else:
            cle = "date_reelle_absente"                          # jamais « à temps » sans date réelle
        compte[cle] += 1
        ind.elements.append({"ref": ao.get("ref") or "", "row_no": ao.get("row_no"), "ecart_jours": ecart,
                              "statut_date": SENS_ECART[cle]})
    ind.ventilation = [Ventilation(cle=k, libelle=SENS_ECART[k], valeur=compte[k])
                       for k in SENS_ECART if compte.get(k)]
    ind.sources = _sources(env)
    ind.notes.append(NOTE_ECART_PLATEFORME)
    if not ecarts:
        _indisponible(ind)
        return
    ind.valeur = round(statistics.median(ecarts), 1)
    ind.numerateur = compte["en_retard"]
    ind.denominateur = len(ecarts)
    if compte["date_reelle_absente"]:
        ind.notes.append({"fr": f"{compte['date_reelle_absente']} appel(s) d'offres sans date réelle : comptés « date réelle absente ».",
                          "ar": f"{compte['date_reelle_absente']} طلب/طلبات عروض بلا تاريخ فعلي: محسوبة « تاريخ فعلي غائب »."})


def _plan(ctx: Contexte, ind: Indicateur):
    plan = ctx.plan
    if plan is None:
        _indisponible(ind)
        return None
    ind.sources = [SourceIndicateur(source_id=SOURCE_PLAN, outil="plan_2026", date=plan.lu_le, etat="ok")]
    ind.notes.append(NOTE_PLAN)
    return plan


def _plan_lignes(ctx: Contexte, ind: Indicateur) -> None:
    if (plan := _plan(ctx, ind)) is None:
        return
    compte = Counter(ligne.sheet for ligne in plan.lignes)
    ind.valeur = len(plan.lignes)
    ind.ventilation = [Ventilation(cle="ao", libelle={"fr": "appels d'offres", "ar": "طلبات عروض"},
                                   valeur=compte["ao"]),
                       Ventilation(cle="consultation", libelle={"fr": "consultations", "ar": "استشارات"},
                                   valeur=compte["consultation"])]


def _plan_avancement_prevu(ctx: Contexte, ind: Indicateur) -> None:
    if (plan := _plan(ctx, ind)) is None:
        return
    mois = ctx.a_la_date.replace(day=1).isoformat()
    echus, sans_date = [], []
    for ligne in plan.lignes:
        prevu = (ligne.planned.get("announcement") or {}).get("month")
        if prevu is None:
            sans_date.append(ligne.id)
        elif prevu <= mois:
            echus.append(ligne.id)
    ind.numerateur, ind.denominateur = len(echus), len(plan.lignes)
    ind.valeur = taux(len(echus), len(plan.lignes))
    if sans_date:
        ind.notes.append({"fr": f"Lignes sans mois d'annonce prévu : {', '.join(sans_date)}.",
                          "ar": f"أسطر دون شهر إعلان مبرمج: {', '.join(sans_date)}."})


def _plan_montant_categorie(ctx: Contexte, ind: Indicateur) -> None:
    if (plan := _plan(ctx, ind)) is None:
        return
    sommes: dict[str, float] = {}
    for ligne in plan.lignes:
        if ligne.cost_kdt is None:
            continue
        categorie = proposer_categorie(ligne.subject)[0] or "a_confirmer"
        sommes[categorie] = sommes.get(categorie, 0.0) + ligne.cost_kdt
    ind.valeur = round(sum(sommes.values()), 3)
    ind.ventilation = [Ventilation(cle=k, libelle={"fr": NOMS_CATEGORIES.get(k, "à confirmer"),
                                                   "ar": NOMS_CATEGORIES_AR[k]}, valeur=round(v, 3))
                       for k, v in sorted(sommes.items(), key=lambda kv: -kv[1])]
    ind.notes.append(NOTE_HT_TTC)


def _alertes_ouvertes(ctx: Contexte, ind: Indicateur) -> None:
    env = ctx.appels_d_offres
    if env is None:
        return _indisponible(ind)
    rappel = ctx.afif.config.afif.alertes.rappel_jours_avant
    elements = []
    for ao in env.data:
        for a in suivi_moteur.alertes(ao, ctx.a_la_date, rappel):
            elements.append({"row_no": ao.get("row_no"), "ref": ao.get("ref"), "type": a.type, "niveau": a.niveau,
                             "libelle": a.libelle, "regle": a.regle, "origine": a.origine,
                             "echeance": a.echeance.valeur if a.echeance else None, "projet_a_valider": True})
    compte = Counter(e["type"] for e in elements)
    ind.valeur, ind.elements = len(elements), elements
    ind.ventilation = [Ventilation(cle=k, libelle=TYPES_ALERTE.get(k, {"fr": k, "ar": k}), valeur=n)
                       for k, n in compte.most_common()]
    ind.sources = _sources(env)


def _echeances_a_venir(ctx: Contexte, ind: Indicateur) -> None:
    env = ctx.appels_d_offres
    if env is None:
        return _indisponible(ind)
    fin = ctx.a_la_date + timedelta(days=ctx.horizon)
    elements = []
    for ao in env.data:
        if ao.get("status") in suivi_moteur.CLOS or (ao.get("status") or "not_started") == "not_started":
            continue
        for cle in ECHEANCES:
            if not (brute := ao.get(cle)):
                continue
            jour = date.fromisoformat(brute[:10])
            if cle.startswith("eval_") and ao.get("status") != "under_evaluation":
                continue                                                  # l'évaluation est finie
            if ctx.a_la_date <= jour <= fin:
                elements.append({"row_no": ao.get("row_no"), "ref": ao.get("ref"), "type": cle,
                                 "libelle": ECHEANCES[cle], "date": jour})
    elements.sort(key=lambda e: e["date"])
    compte = Counter(e["type"] for e in elements)
    ind.valeur, ind.elements = len(elements), elements
    ind.ventilation = [Ventilation(cle=k, libelle=ECHEANCES[k], valeur=compte[k]) for k in ECHEANCES if compte[k]]
    ind.sources = _sources(env)
    ind.notes.append({"fr": f"Fenêtre : du {ctx.a_la_date:%d/%m/%Y} au {fin:%d/%m/%Y} (paramètre d'affichage "
                            f"interne, il ne crée aucun délai).",
                      "ar": f"الفترة: من {ctx.a_la_date:%d/%m/%Y} إلى {fin:%d/%m/%Y} (إعداد عرض داخلي لا "
                            f"يُنشئ أي أجل)."})


def _execution_alertes(ctx: Contexte, ind: Indicateur) -> None:
    rappel = ctx.afif.config.afif.alertes.rappel_jours_avant
    envs: dict[str, EnveloppeOutil] = {}

    def deadline(regle: str, jour: date) -> EnveloppeOutil | None:
        env = ctx.outil("deadline", rule_id=regle, trigger_date=jour.isoformat())
        if env is not None:
            envs[env.tool + regle] = env
        return env

    elements = []
    for ref in execution_moteur.references():
        marche = execution_moteur.enveloppe(ref).data
        for c in execution_moteur.evaluer(marche, ctx.a_la_date, rappel, deadline):
            if c.etat in ETATS_EXECUTION_ALERTE:
                elements.append({"ref": ref, "fictif": True, "controle": c.libelle, "regle": c.regle, "etat": c.etat,
                                 "echeance": c.echeance, "projet_a_valider": True})
        for a in execution_moteur.avenants(marche, ctx.a_la_date):
            if a.niveau != "ok":
                elements.append({"ref": ref, "fictif": True, "controle": f"avenant n° {a.numero}", "regle": None,
                                 "etat": a.niveau, "echeance": None, "libelle": a.libelle, "projet_a_valider": True})
    compte = Counter(e["etat"] for e in elements)
    ind.valeur, ind.elements = len(elements), elements
    ind.ventilation = [Ventilation(cle=k, libelle=LIBELLES_EXECUTION.get(k, {"fr": k, "ar": k}), valeur=n)
                       for k, n in compte.most_common()]
    fictive = execution_moteur.enveloppe(execution_moteur.references()[0])
    ind.sources = _sources(fictive) + [s for e in list(envs.values())[:1] for s in _sources(e)]


def _plan_a_revoir(ctx: Contexte, ind: Indicateur) -> None:
    resultat = ctx.controle_plan
    if resultat is None:
        return _indisponible(ind)
    controles, envs = resultat
    elements = []
    for c in controles:
        if c.verdict == "non_conforme" or c.anomalies_dates:
            elements.append({"ref": c.ref, "id": c.id, "verdict": c.verdict, "procedure_plan": c.procedure_plan,
                             "procedure_art50": c.procedure_art50, "article": c.article,
                             "corrections": c.corrections, "projet_a_valider": True})
    ind.valeur, ind.elements = len(elements), elements
    ind.ventilation = [
        Ventilation(cle="non_conforme", libelle={"fr": "procédure à revoir (art. 50)", "ar": "إجراء للمراجعة"},
                    valeur=sum(1 for c in controles if c.verdict == "non_conforme")),
        Ventilation(cle="dates", libelle={"fr": "dates prévues dans le désordre", "ar": "تواريخ غير مرتّبة"},
                    valeur=sum(1 for c in controles if c.anomalies_dates))]
    plan = ctx.plan
    ind.sources = ([SourceIndicateur(source_id=SOURCE_PLAN, outil="plan_2026", date=plan.lu_le, etat="ok")]
                   if plan else []) + (_sources(envs[0]) if envs else [])
    ind.notes += [NOTE_PLAN, NOTE_HT_TTC]


def _penalites_projets(ctx: Contexte, ind: Indicateur) -> None:
    elements, envs = [], []
    for ref in execution_moteur.references():
        p = execution_moteur.enveloppe(ref).data.get("penalite_retard")
        if not p:
            continue
        env = ctx.outil("late_penalty", amount_ht=p["montant_ht_tnd"], final_amount_ht=p["montant_definitif_ht_tnd"],
                        daily_rate=p["taux_journalier"], days_late=p["jours_retard"])
        if env is None:
            return _indisponible(ind)
        envs.append(env)
        d = env.data
        elements.append({"ref": ref, "fictif": True, "penalite_tnd": d["penalty_tnd"], "sans_plafond_tnd":
                         d["uncapped_tnd"], "plafond_tnd": d["cap_tnd"], "plafonnee": d["capped"],
                         "entrees": d["inputs"], "formule": (d.get("rule") or {}).get("params", {}).get("formula"),
                         "regle": (d.get("rule") or {}).get("document"), "projet_a_valider": True})
    ind.valeur = round(sum(e["penalite_tnd"] for e in elements), 3)
    ind.elements = elements
    ind.ventilation = [Ventilation(cle=e["ref"], libelle={"fr": e["ref"], "ar": e["ref"]}, valeur=e["penalite_tnd"])
                       for e in elements]
    fictive = execution_moteur.enveloppe(execution_moteur.references()[0])
    ind.sources = _sources(fictive) + (_sources(envs[0]) if envs else [])
    for env in envs[:1]:
        for n in env.notes:
            ind.notes.append({"fr": traduire(n, "fr"), "ar": traduire(n, "ar")})      # A-BF01, A-UI


def _indisponible(ind: Indicateur) -> None:
    ind.disponible, ind.valeur = False, None
    ind.notes.append(NOTE_INDISPONIBLE)


CALCULS: dict[str, Callable[[Contexte, Indicateur], None]] = {
    "ao_suivis": _ao_suivis,
    "taux_lancement": _taux_ao(True, None),
    "taux_attribution": _taux_ao(False, {"awarded_awaiting_contract", "signed"}),
    "taux_infructueux": _taux_ao(False, {"unsuccessful"}),
    "glissement_moyen": _glissement_moyen,
    "glissement_ecarts": _glissement_ecarts,
    "plan_lignes": _plan_lignes,
    "plan_avancement_prevu": _plan_avancement_prevu,
    "plan_montant_categorie": _plan_montant_categorie,
    "alertes_ouvertes": _alertes_ouvertes,
    "echeances_a_venir": _echeances_a_venir,
    "execution_alertes": _execution_alertes,
    "plan_a_revoir": _plan_a_revoir,
    "penalites_projets": _penalites_projets,
}


def calculer(afif: Afif, a_la_date: date | None = None) -> TableauDeBord:
    """Tous les indicateurs, dans l'ordre du fichier, calculés à la date de consultation."""
    a_la_date = a_la_date or afif.aujourd_hui()
    donnees = fiches()
    ctx = Contexte(afif, a_la_date)
    indicateurs = []
    for f in donnees["indicateurs"]:
        ind = Indicateur(id=f["id"], nature=f["nature"], unite=f["unite"], fictif=f["fictif"], libelle=f["libelle"],
                         definition=f["definition"], calcul=f["calcul"], frequence=donnees["frequence"],
                         outil=f["outil"], date=a_la_date, projet_a_valider=f["nature"] == "recommandation")
        try:
            CALCULS[f["id"]](ctx, ind)
        except Exception:                                                 # noqa: BLE001 - jamais d'erreur brute
            journal.exception("tableau de bord : indicateur %s", f["id"])
            ind.ventilation, ind.elements = [], []
            _indisponible(ind)
        if ind.fictif:
            ind.notes.insert(0, NOTE_FICTIVE)
        if ind.projet_a_valider:
            ind.notes.append(NOTE_PROJET)
        indicateurs.append(ind)
    vues: dict[tuple[str, str], SourceIndicateur] = {}
    for ind in indicateurs:
        for s in ind.sources:
            vues.setdefault((s.source_id, s.outil), s)
    return TableauDeBord(a_la_date=a_la_date, genere_le=datetime.now(timezone.utc),
                         horizon_echeances_jours=ctx.horizon, indicateurs=indicateurs, sources=list(vues.values()))
