"""Ce que le code écrit lui-même (sans LLM) : la réponse de seuil (A-BF04), la citation et le bloc des sources.

Les chiffres n'y entrent que par les étiquettes {Fn} de la table des faits (D-BNF1, A-BF02) ; les textes cités
(décret, version) viennent de la citation, que le vérificateur connaît. Le tunisien utilise pour l'instant le
gabarit français (le module langue arrive en B10, la réponse trilingue d'Afif en B38).
"""
from __future__ import annotations

import re

from commun.contrats import Citation, EnveloppeOutil, Fait
from commun.verificateur import formater
from commun.verificateur.sources import ETIQUETTES_RANG

CATEGORIES = {
    "fr": {"works": "Travaux", "it_studies_supplies": "Études et fournitures informatiques",
           "supplies_other": "Fournitures (autres secteurs)", "studies_other": "Études (autres secteurs)"},
    "ar": {"works": "أشغال", "it_studies_supplies": "دراسات ومقتنيات إعلامية",
           "supplies_other": "مقتنيات (قطاعات أخرى)", "studies_other": "دراسات (قطاعات أخرى)"},
}
PROCEDURES = {
    "fr": {"simplified": "procédure simplifiée", "call_for_tenders": "appel d'offres (au-dessus de la fourchette "
                                                                     "de la procédure simplifiée)",
           "below_simplified_range": "montant sous la fourchette de la procédure simplifiée"},
    "ar": {"simplified": "الإجراءات المبسطة", "call_for_tenders": "طلب العروض (فوق مجال الإجراءات المبسطة)",
           "below_simplified_range": "مبلغ دون مجال الإجراءات المبسطة"},
}
VERSION = re.compile(r"^(?P<texte>.*?)\s*\((?P<version>modifi[ée].*)\)\s*$")
# Rang des textes (A-BF03) : la règle de l'article 50 vient d'un décret, rang 1 « [Réglementaire] »
RANG_DECRET = 1


def _langue_gabarit(langue: str) -> str:
    return "ar" if langue == "ar" else "fr"


def citation_regle(enveloppe: EnveloppeOutil) -> Citation | None:
    """La citation de la règle d'un résultat de procedure_for_amount : texte, article, version, date, état."""
    regle = (enveloppe.data or {}).get("rule") or {}
    document = regle.get("document")
    if not document:
        return None
    m = VERSION.match(document)
    texte, version = (m.group("texte"), m.group("version")) if m else (document, "version initiale (non précisée)")
    source = enveloppe.sources[0]
    return Citation(citation=texte, url=None, date=source.data_as_of or source.last_success,
                    verifie=regle.get("verified") is True if regle.get("verified") is not None else None,
                    origine=f"outil:{enveloppe.tool}:{source.source_id}", source_a_jour=source.state == "ok",
                    rang=RANG_DECRET, article=str(regle["article"]) if regle.get("article") else None,
                    version=version)


def bloc_sources(citations: list[Citation], enveloppes: list[EnveloppeOutil], langue: str) -> str:
    """Les lignes « article, texte, version », « résumé non vérifié » et « source, date », écrites par le code."""
    lignes: list[str] = []
    ar = _langue_gabarit(langue) == "ar"
    for c in citations:
        etiquette = ETIQUETTES_RANG.get(c.rang if c.rang is not None else RANG_DECRET, "[Réglementaire]")
        decret = c.rang in (None, RANG_DECRET) and c.article and c.article[:1].isdigit()
        if not decret:                     # note interne, tableau de suivi, règle sans article (B30, A-BF03)
            lignes.append(f"{etiquette} {c.citation}" + (f", « {c.article} »" if c.article else "")
                          + (f", {'النسخة' if ar else 'version'} : {c.version}" if c.version else "") + ".")
        elif ar:
            lignes.append(f"{etiquette} الفصل {c.article} من {c.citation}، النسخة: {c.version}.")
        else:
            lignes.append(f"{etiquette} Article {c.article} du {c.citation[0].lower()}{c.citation[1:]}, "
                          f"version : {c.version}.")
        if c.verifie is False and not decret:
            lignes.append("غير متحقق منه في الوثيقة الأصلية: يجب التحقق منه في النص الأصلي." if ar else
                          "Non vérifié sur le document original : à vérifier sur l'original.")
        elif c.verifie is False:
            lignes.append("ملخص غير متحقق منه: نص الفصل مأخوذ من كراس شروط المساعد الذكي للوكالة، وليس من الرائد "
                          "الرسمي؛ يجب التحقق منه في النص الأصلي." if ar else
                          "Résumé non vérifié : le texte de l'article vient du cahier des charges de l'assistant de "
                          "l'AFI, pas du JORT ; à vérifier sur l'original.")
    vues: set[str] = set()
    for e in enveloppes:
        for s in e.sources:
            if s.source_id in vues:
                continue
            vues.add(s.source_id)
            date = s.data_as_of or s.last_success
            if s.state == "fictif":                       # B39 : données de démonstration, jamais celles de l'AFI
                lignes.append("المصدر: معطيات وهمية للعرض، ليست من قاعدة الوكالة." if ar else
                              "Source : DONNÉES FICTIVES de démonstration (gca-agents), pas la base de l'AFI.")
                continue
            quand = f" ({'بتاريخ' if ar else 'données du'} {formater(date, langue)})" if date else ""
            if s.state == "referentiel":                  # A-ANX2 : règle définie dans le seul référentiel YAML
                lignes.append(("المصدر: مرجع الآجال لعفيف" if ar else "Source : référentiel des délais d'Afif "
                               "(donnees/afif/referentiel_delais.yaml)") + quand + ".")
                continue
            lignes.append(f"{'المصدر: منصة بيانات الوكالة' if ar else 'Source : plateforme de données de l’AFI'}, "
                          f"« {s.source_id} »{quand}.")
    lignes.append("مشروع للمصادقة (PROJET À VALIDER): هذا توجيه وليس قرارًا؛ يعود القرار إلى الشخص المؤهل."
                  if ar else "PROJET À VALIDER : cette orientation n'est pas une décision ; elle revient à la "
                             "personne habilitée.")
    return "\n".join(lignes)


def _id(faits: list[Fait], chemin: str) -> str | None:
    return next((f"{{{f.id}}}" for f in faits if f.chemin == chemin), None)


def gabarit_seuil(enveloppe: EnveloppeOutil, faits: list[Fait], langue: str) -> str:
    """La phrase de résultat de procedure_for_amount, avec ses étiquettes {Fn} (sans les sources)."""
    lg = _langue_gabarit(langue)
    data = enveloppe.data
    categorie = CATEGORIES[lg].get(data.get("category"), data.get("category"))
    montant, taxe = _id(faits, "amount_tnd"), data.get("tax")
    plage = data.get("range_tnd") or {}
    mini, maxi = _id(faits, "range_tnd.min"), _id(faits, "range_tnd.max")
    comparable = plage.get("tax") in (None, taxe)
    if not comparable:                     # ex. montant HT, seuils TTC : la plateforme ne convertit pas
        if lg == "ar":
            return (f"{categorie} بقيمة {montant} دينار {taxe}: عتبات الفصل محددة {plage.get('tax')}، فيجب "
                    f"تحويل المبلغ إلى {plage.get('tax')} قبل المقارنة (نسبة الأداء على القيمة المضافة يجب "
                    f"تأكيدها). لا يمكنني الحسم دون هذا التحويل.")
        return (f"{categorie} de {montant} DT {taxe} : les seuils de l'article sont exprimés {plage.get('tax')} ; "
                f"il faut convertir le montant en {plage.get('tax')} avant de le comparer (taux de TVA à "
                f"confirmer). Je ne peux pas conclure sans cette conversion.")
    procedure = PROCEDURES[lg].get(data.get("procedure"), f"« {data.get('procedure')} »")
    if lg == "ar":
        texte = f"{categorie} بقيمة {montant} دينار {taxe}: {procedure}"
        if mini and maxi:
            texte += f" (مجال الإجراءات المبسطة لهذا الصنف: من {mini} إلى {maxi} دينار {plage.get('tax')})"
        return texte + "."
    texte = f"{categorie} de {montant} DT {taxe} : {procedure}"
    if mini and maxi:
        texte += (f" (fourchette de la procédure simplifiée pour cette catégorie : de {mini} à {maxi} DT "
                  f"{plage.get('tax')})")
    return texte + "."


def note_taxe_inconnue(langue: str) -> str:
    if _langue_gabarit(langue) == "ar":
        return ("لم يُذكر إن كان المبلغ HT أو TTC: النتيجة أعلاه تعتبره TTC (عتبات الفصل محددة TTC). إن كان "
                "المبلغ HT، يجب تحويله أولًا. يرجى التدقيق.")
    return ("HT ou TTC non précisé : le résultat ci-dessus lit le montant comme TTC (les seuils de l'article sont "
            "TTC). Si le montant est HT, il faut d'abord le convertir ; précisez HT ou TTC.")
