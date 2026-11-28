"""D-BF22, D-BF23, D-BF24 : la réponse écrite par le code (sans LLM, décision Q58).

- une fiche : nom, conditions, pièces, frais, lieu de dépôt, source avec lien et date. Chaque chiffre est un fait
  {F…} de la TableFaits (source : la fiche kb_qa, sa date) ; le texte passe ensuite le vérificateur ;
- une question : le texte du besoin et les boutons des services, plus « Autre besoin » ;
- hors liste : la phrase qui dit qu'on ne connaît pas ce service ; le code ajoute le contact de l'AFI.

Langues : questions, boutons et message hors liste dans les 8 langues (tn, dz, ly en arabizi ou en lettres arabes) ;
contenu des fiches en français (texte de la source), en anglais ou en arabe (traduction de l'équipe) :
arabe pour une écriture arabe, anglais pour en, de, tr, français pour fr et pour tn, dz, ly en lettres latines.
"""
from __future__ import annotations

import re

from afifa.services.fiches import Catalogue, Service
from commun.contrats import EnveloppeOutil
from commun.verificateur import TableFaits

PLACE = re.compile(r"\{([a-z_]+)\}")
DIALECTES = ("tn", "dz", "ly")


def cle_dialogue(code: str, ecriture: str) -> str:
    """La clé des questions et du message hors liste : « tn_ar » pour du tunisien en lettres arabes."""
    if code in DIALECTES and ecriture == "arabe":
        return f"{code}_ar"
    return code


def cle_bouton(code: str, ecriture: str) -> str:
    if code == "ar" or ecriture == "arabe":
        return "ar"
    return "arabizi" if code in DIALECTES else code


def langue_contenu(code: str, ecriture: str) -> str:
    if code == "ar" or ecriture == "arabe":
        return "ar"
    return "en" if code in ("en", "de", "tr") else "fr"


def gabarit_fiche(service: Service, catalogue: Catalogue, enveloppe: EnveloppeOutil, table: TableFaits,
                  code: str, ecriture: str) -> str:
    """Le gabarit de la fiche, avec ses étiquettes {F…} déclarées dans `table`."""
    langue = langue_contenu(code, ecriture)
    etiquettes = {nom: table.ajouter(enveloppe, f"chiffres.{nom}.valeur", c.libelle, c.unite).id
                  for nom, c in service.chiffres.items()}
    numeros = [table.ajouter(enveloppe, f"fiches[{i}]", "numéro de fiche de la base de connaissances (kb_qa)").id
               for i in range(len(service.fiches))]

    def etiqueter(texte: str) -> str:
        return PLACE.sub(lambda m: "{" + etiquettes[m.group(1)] + "}", texte)

    titres = catalogue.textes["titres"][langue]
    fiche = catalogue.textes["fiche"][langue][len(numeros) > 1] + " " + ", ".join("{" + n + "}" for n in numeros)
    source = catalogue.textes["source"][langue].format(
        fiches=fiche, date=f"{catalogue.source.mise_a_jour:%d/%m/%Y}", url=catalogue.source.url)
    lignes = [service.nom[langue]]
    if (note := catalogue.textes["traduction"].get(code)) and langue != "ar":
        lignes.append(note)
    lignes += ["", f"{titres['conditions']} :", *(f"- {etiqueter(t)}" for t in service.conditions[langue]),
               "", f"{titres['pieces']} :", *(f"- {etiqueter(t)}" for t in service.pieces[langue]),
               "", f"{titres['frais']} : {etiqueter(service.frais[langue])}",
               f"{titres['depot']} : {etiqueter(service.depot[langue])}",
               f"{titres['source']} : {source}"]
    return "\n".join(lignes)


def question(services: list[str], besoin: str | None, catalogue: Catalogue, code: str,
             ecriture: str) -> tuple[str, list[str]]:
    """La question et ses boutons (le dernier : « Autre besoin »)."""
    textes = catalogue.besoins[besoin].question if besoin else catalogue.textes["question_generale"]
    cle = cle_dialogue(code, ecriture)
    texte = textes.get(cle) or textes[code if code in textes else "fr"]
    bouton = cle_bouton(code, ecriture)
    choix = [catalogue.service(s).choix[bouton] for s in services] + [catalogue.textes["autre"][bouton]]
    return texte, choix


def hors_liste(catalogue: Catalogue, code: str, ecriture: str) -> str:
    textes = catalogue.textes["hors_liste"]
    return textes.get(cle_dialogue(code, ecriture)) or textes[code if code in textes else "fr"]


def gabarit_tableau_fiche(service: Service, catalogue: Catalogue, enveloppe: EnveloppeOutil, table: TableFaits,
                          code: str, ecriture: str, colonnes: tuple[str, str]) -> tuple[str, list[list[str]]]:
    """D-GR2 : la même fiche en tableau (« Résume-moi les étapes sous forme de tableau ») ; mêmes étiquettes."""
    langue = langue_contenu(code, ecriture)
    etiquettes = {nom: table.ajouter(enveloppe, f"chiffres.{nom}.valeur", c.libelle, c.unite).id
                  for nom, c in service.chiffres.items()}
    numeros = [table.ajouter(enveloppe, f"fiches[{i}]", "numéro de fiche de la base de connaissances (kb_qa)").id
               for i in range(len(service.fiches))]

    def etiqueter(texte: str) -> str:
        return PLACE.sub(lambda m: "{" + etiquettes[m.group(1)] + "}", texte).replace("|", "/")

    titres = catalogue.textes["titres"][langue]
    lignes = [[titres["conditions"], etiqueter(t)] for t in service.conditions[langue]]
    lignes += [[titres["pieces"], etiqueter(t)] for t in service.pieces[langue]]
    lignes += [[titres["frais"], etiqueter(service.frais[langue])], [titres["depot"], etiqueter(service.depot[langue])]]
    fiche = catalogue.textes["fiche"][langue][len(numeros) > 1] + " " + ", ".join("{" + n + "}" for n in numeros)
    source = catalogue.textes["source"][langue].format(
        fiches=fiche, date=f"{catalogue.source.mise_a_jour:%d/%m/%Y}", url=catalogue.source.url)
    entete = f"| {colonnes[0]} | {colonnes[1]} |\n|---|---|"
    corps = "\n".join(f"| {a} | {b} |" for a, b in lignes)
    return f"{service.nom[langue]}\n\n{entete}\n{corps}\n\n{titres['source']} : {source}", lignes
