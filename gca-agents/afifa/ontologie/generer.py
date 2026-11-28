"""D-BF16, D-BNF19 : l'ontologie d'Afifa en OWL 2 / RDF, générée depuis les données de l'AFI, exportée en Turtle.

    graphe = construire(Instantane.depuis_base())
    exporter(graphe, chemin)                     # Turtle

La TBox (les 9 familles du cahier [01], IV.5, leurs sous-classes et relations) est écrite à la main dans tbox.ttl.
Les individus viennent de la base de l'AFI (lue avec afifa_ro), des fiches des 8 services (B14) et d'un complément
relu (donnees/ontologie/complements.yaml : libellés allemands et turcs, sens des commodités, organismes, démarches).
Chaque libellé porte sa balise de langue BCP 47 (décision Q11) ; un synonyme est un skos:altLabel.
Aucun prix, surface, statut ni disponibilité n'entre dans le graphe : la base reste la seule source des chiffres.
"""
from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from pathlib import Path

import yaml
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS, XSD

from afifa.ontologie.instantane import Instantane
from afifa.services import charger_catalogue

DOSSIER = Path(__file__).resolve().parent
TBOX = DOSSIER / "tbox.ttl"
# L'espace de noms est déclaré une seule fois, dans tbox.ttl (aucune adresse en dur dans le code, D-BNF9)
AFI = Namespace(str(dict(Graph().parse(TBOX, format="turtle").namespaces())["afi"]))
ONTOLOGIE = URIRef(str(AFI).rstrip("#"))
COMPLEMENTS = Path(__file__).resolve().parents[2] / "donnees" / "ontologie" / "complements.yaml"
EXPORT = Path(__file__).resolve().parents[2] / "var" / "ontologie" / "afi.ttl"
LANGUES_SERVICES = {"fr": "fr", "en": "en", "ar": "ar", "de": "de", "tr": "tr", "arabizi": "aeb-Latn"}


@lru_cache(maxsize=1)
def complements() -> dict:
    return yaml.safe_load(COMPLEMENTS.read_text(encoding="utf-8"))


def _slug(texte: str) -> str:
    t = unicodedata.normalize("NFKD", texte)
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "_", t).strip("_")


def _langue_du_texte(texte: str) -> str:
    return "ar" if re.search(r"[؀-ۿ]", texte) else "fr"


class _Constructeur:
    def __init__(self, graphe: Graph):
        self.g = graphe

    def individu(self, iri: URIRef, classe: URIRef, libelles: dict[str, str | None], code: str | None = None):
        self.g.add((iri, RDF.type, OWL.NamedIndividual))
        self.g.add((iri, RDF.type, classe))
        for langue, texte in libelles.items():
            if texte and texte.strip():
                self.g.add((iri, RDFS.label, Literal(texte.strip(), lang=langue)))
        if code is not None:
            self.g.add((iri, AFI.code, Literal(str(code), datatype=XSD.string)))
        return iri

    def synonyme(self, iri: URIRef, texte: str, langue: str) -> None:
        texte = texte.strip()
        if texte and (iri, RDFS.label, Literal(texte, lang=langue)) not in self.g:
            self.g.add((iri, SKOS.altLabel, Literal(texte, lang=langue)))


def construire(instantane: Instantane, version: str | None = None) -> Graph:
    """Le graphe complet : TBox + individus des 9 familles, reliés aux données de l'AFI."""
    g = Graph()
    g.parse(TBOX, format="turtle")
    g.bind("afi", AFI)
    g.bind("skos", SKOS)
    g.bind("dcterms", DCTERMS)
    c = complements()
    langue = c["langues"]
    b = _Constructeur(g)

    g.add((ONTOLOGIE, RDF.type, OWL.Ontology))
    g.add((ONTOLOGIE, RDFS.label, Literal("Ontologie d'Afifa (zones industrielles de l'AFI)", lang="fr")))
    g.add((ONTOLOGIE, OWL.versionInfo, Literal(version or instantane.lu_le.strftime("%Y-%m-%dT%H:%MZ"))))
    g.add((ONTOLOGIE, DCTERMS.source, Literal(f"{instantane.origine}, lue le {instantane.lu_le:%d/%m/%Y %H:%M} UTC")))
    g.add((ONTOLOGIE, DCTERMS.created, Literal(instantane.lu_le.isoformat(), datatype=XSD.dateTime)))

    # ------------------------------------------------------------ Organismes
    for sigle, noms in c["organismes"].items():
        iri = b.individu(AFI[f"organisme_{sigle}"], AFI.Organisme, noms, code=sigle)
        for l in ("fr", "en", "ar"):
            b.synonyme(iri, sigle, l)

    # ------------------------------------------------------------ Lieux : gouvernorats, villes, zones
    for gv in instantane.gouvernorats:
        b.individu(AFI[f"gouvernorat_{gv.id}"], AFI.Gouvernorat, {"fr": gv.fr, "ar": gv.ar, "en": gv.en}, code=gv.id)
    gouv_par_nom = {_slug(gv.fr): gv.id for gv in instantane.gouvernorats}
    for lieu in instantane.lieux:
        if lieu.sorte == "governorate" and lieu.gouv_id is not None:
            iri = AFI[f"gouvernorat_{lieu.gouv_id}"]
        else:
            iri = b.individu(AFI[f"ville_{_slug(lieu.fr)}"], AFI.Ville, {"fr": lieu.fr, "ar": lieu.ar, "en": lieu.en})
            if lieu.gouv_id is not None:
                g.add((iri, AFI.situeDans, AFI[f"gouvernorat_{lieu.gouv_id}"]))
        for l, t in (("fr", lieu.fr), ("ar", lieu.ar), ("en", lieu.en)):
            if t:
                b.synonyme(iri, t, l)
    lieux_iri = {_slug(p.fr): (AFI[f"gouvernorat_{p.gouv_id}"] if p.sorte == "governorate" and p.gouv_id
                               else AFI[f"ville_{_slug(p.fr)}"]) for p in instantane.lieux}
    for nom, langues in c.get("lieux", {}).items():                      # B17 : noms de et tr (Karthago…)
        if (iri := lieux_iri.get(_slug(nom))) is not None:
            for l, textes in langues.items():
                for texte in textes:
                    b.synonyme(iri, texte, l)
    for s in [*instantane.libelles, *instantane.synonymes]:
        if s.sorte == "place" and (iri := lieux_iri.get(_slug(s.cle)) or (
                AFI[f"gouvernorat_{gouv_par_nom[_slug(s.cle)]}"] if _slug(s.cle) in gouv_par_nom else None)):
            b.synonyme(iri, s.texte, langue.get(s.langue, s.langue))

    zones = {z.code for z in instantane.zones}
    for z in instantane.zones:
        iri = b.individu(AFI[f"zone_{z.code}"], AFI.ZoneIndustrielle, {"fr": z.nom_fr, "ar": z.nom_ar}, code=z.code)
        if z.gouv_id is not None:
            g.add((iri, AFI.situeDans, AFI[f"gouvernorat_{z.gouv_id}"]))
        if z.developpement_regional:
            g.add((iri, AFI.beneficieDe, AFI.incitation_regional_dev))
    for s in instantane.libelles:
        if s.sorte == "zone" and s.cle in zones:
            b.synonyme(AFI[f"zone_{s.cle}"], s.texte, langue.get(s.langue, s.langue))

    # ------------------------------------------------------------ Lots et projets (le lien seulement)
    for lot in instantane.lots:
        if lot.zone not in zones:
            continue
        iri = b.individu(AFI[f"lot_{lot.id}"], AFI.Lot, {}, code=lot.id)
        g.add((iri, AFI.appartientALaZone, AFI[f"zone_{lot.zone}"]))
        if lot.numero:
            g.add((iri, AFI.numeroLot, Literal(lot.numero, datatype=XSD.string)))
        if lot.secteur_projet:
            projet = b.individu(AFI[f"projet_lot_{lot.id}"], AFI.Projet, {})
            g.add((projet, AFI.installeSur, iri))
            g.add((projet, AFI.secteurDeclare, Literal(lot.secteur_projet, lang=_langue_du_texte(lot.secteur_projet))))

    # ------------------------------------------------------------ Secteurs d'activité
    for code, noms in c["secteurs"].items():
        b.individu(AFI[f"secteur_{_slug(code)}"], AFI.Secteur, {"en": code, **noms})
    for cle, noms in c["categories"].items():
        b.individu(AFI[f"categorie_{cle}"], AFI.CategorieReglementee, noms, code=cle)
    for a in instantane.activites:
        iri = b.individu(AFI[f"activite_{a.code}"], AFI.Activite,
                         {"fr": a.fr, "ar": a.ar, "en": a.en, **c["activites"].get(a.code, {})}, code=a.code)
        if a.secteur:
            g.add((iri, AFI.relevantDuSecteur, AFI[f"secteur_{_slug(a.secteur)}"]))
        if a.categorie:
            g.add((iri, AFI.reglementeeComme, AFI[f"categorie_{a.categorie}"]))
    activites = {a.code for a in instantane.activites}
    try:                                                                  # B19 : synonymes appris et publiés
        from afifa.apprentissage import APPRIS, LANGUES_BCP47, charger as charger_appris
        appris = charger_appris(APPRIS).publies() if APPRIS.exists() else []
    except Exception:                                                     # noqa: BLE001
        appris = []
    for x in appris:
        if x.cible.sorte == "activite" and x.cible.cle in activites:
            b.synonyme(AFI[f"activite_{x.cible.cle}"], x.terme, LANGUES_BCP47.get(x.langues[0] if x.langues else "fr", "fr"))
        elif x.cible.sorte == "zone" and x.cible.cle in {z.code for z in instantane.zones}:
            b.synonyme(AFI[f"zone_{x.cible.cle}"], x.terme, LANGUES_BCP47.get(x.langues[0] if x.langues else "fr", "fr"))
        elif x.cible.sorte == "lieu" and (iri := lieux_iri.get(_slug(x.cible.cle))) is not None:
            b.synonyme(iri, x.terme, LANGUES_BCP47.get(x.langues[0] if x.langues else "fr", "fr"))
    for code, langues in c.get("synonymes_activites", {}).items():      # B17 : formes courantes de et tr
        if code in activites:
            for l, textes in langues.items():
                for texte in textes:
                    b.synonyme(AFI[f"activite_{code}"], texte, l)
    for s in [*instantane.libelles, *instantane.synonymes]:
        l = langue.get(s.langue, s.langue)
        if s.sorte == "activity" and s.cle in activites:
            b.synonyme(AFI[f"activite_{s.cle}"], s.texte, l)
        elif s.sorte == "ban_category" and s.cle in c["categories"]:
            g.add((AFI[f"categorie_{s.cle}"], RDFS.label, Literal(s.texte, lang=l)))

    # ------------------------------------------------------------ Commodités
    for com_id, d in c["commodites"].items():
        iri = b.individu(AFI[f"commodite_{d['code']}"], AFI[d["classe"]],
                         {k: d[k] for k in ("fr", "ar", "en", "de", "tr")}, code=com_id)
        g.add((iri, RDFS.comment, Literal("Sens du code inféré des valeurs par la plateforme, à confirmer par l'AFI",
                                          lang="fr")))
    for cat, noms in c["services_proches"].items():
        b.individu(AFI[f"proximite_{cat}"], AFI.ServiceDeProximite, noms, code=cat)
    for zone, com_id in instantane.commodites:
        if zone in zones and com_id in c["commodites"]:
            g.add((AFI[f"zone_{zone}"], AFI.offre, AFI[f"commodite_{c['commodites'][com_id]['code']}"]))
    seuils = c.get("proximite_km", {})                                   # B20 : « proche de » sous le seuil
    for zone, com_id, km in instantane.distances:
        d = c["commodites"].get(com_id)
        if zone in zones and d is not None and d["code"] in seuils and km <= seuils[d["code"]]:
            g.add((AFI[f"zone_{zone}"], AFI.procheDe, AFI[f"commodite_{d['code']}"]))

    # ------------------------------------------------------------ B20 : secteurs-conseils et organismes (sourcés)
    secteurs_iri = {code: AFI[f"secteur_{_slug(code)}"] for code in c["secteurs"]}
    for cle, sc in c.get("secteurs_conseil", {}).items():
        iri = b.individu(AFI[f"secteur_{cle}"], AFI.Secteur, sc["noms"], code=cle)
        for l, textes in sc.get("synonymes", {}).items():
            for texte in textes:
                b.synonyme(iri, texte, l)
        for sigle in sc.get("organismes", []):
            g.add((iri, AFI.relevantDeLOrganisme, AFI[f"organisme_{sigle}"]))
        for code in sc.get("besoins", []):
            g.add((iri, AFI.aBesoinDe, AFI[f"commodite_{code}"]))
        for source in sc.get("sources", {}).values():
            g.add((iri, DCTERMS.source, Literal(source, lang="fr")))
    for sigle, so in c.get("secteurs_organismes", {}).items():
        for code in so["secteurs"]:
            if code in secteurs_iri:
                g.add((secteurs_iri[code], AFI.relevantDeLOrganisme, AFI[f"organisme_{sigle}"]))
                g.add((secteurs_iri[code], DCTERMS.source, Literal(so["source"], lang="fr")))
    for zone, cat in instantane.services_proches:
        if zone in zones and cat in c["services_proches"]:
            g.add((AFI[f"zone_{zone}"], AFI.offre, AFI[f"proximite_{cat}"]))

    # ------------------------------------------------------------ Incitations
    for cle, d in c["incitations"].items():
        noms = {s.langue: s.texte for s in instantane.libelles if s.sorte == "aid" and s.cle == cle}
        iri = b.individu(AFI[f"incitation_{cle}"], AFI.Incitation, {**noms, "de": d["de"], "tr": d["tr"]}, code=cle)
        g.add((iri, AFI.accordePar, AFI[f"organisme_{d['organisme']}"]))

    # ------------------------------------------------------------ Démarches et étapes
    for cle, d in c["demarches"].items():
        iri = b.individu(AFI[f"demarche_{cle}"], AFI.Demarche, {k: d[k] for k in ("fr", "ar", "en", "de", "tr")})
        g.add((iri, AFI.tutelle, AFI[f"organisme_{d['organisme']}"]))
    for cle, d in c["etapes"].items():
        noms = {s.langue: s.texte for s in instantane.libelles if s.sorte == "procedure_step" and s.cle == cle}
        iri = b.individu(AFI[f"etape_{cle}"], AFI.EtapeDemarche, {**noms, "de": d["de"], "tr": d["tr"]}, code=cle)
        g.add((iri, AFI.etapeDe, AFI[f"demarche_{d['demarche']}"]))

    # ------------------------------------------------------------ Services de l'AFI (B14)
    catalogue = charger_catalogue()
    for s in catalogue.services:
        iri = b.individu(AFI[f"service_{s.code}"], AFI.ServiceAFI,
                         {"fr": s.nom["fr"], "en": s.nom["en"], "ar": s.nom["ar"], "de": s.choix["de"],
                          "tr": s.choix["tr"], "aeb-Latn": s.choix["arabizi"]}, code=s.code)
        g.add((iri, AFI.delivrePar, AFI.organisme_AFI))
        g.add((iri, RDFS.seeAlso, URIRef(catalogue.source.url)))
        g.add((iri, DCTERMS.source, Literal(f"base de connaissances de l'AFI, fiches kb_qa n° "
                                            f"{', '.join(map(str, s.fiches))}", lang="fr")))
        for cle, mots in s.mots.items():
            for mot in mots:
                b.synonyme(iri, mot, LANGUES_SERVICES[cle])
        if (demarche := c["services_demarches"].get(s.code)) is not None:
            g.add((iri, AFI.correspondA, AFI[f"demarche_{demarche}"]))
    return g


def exporter(graphe: Graph, chemin: Path = EXPORT) -> Path:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    graphe.serialize(destination=str(chemin), format="turtle", encoding="utf-8")
    return chemin
