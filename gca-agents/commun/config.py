"""Lecture de la configuration : config/*.yaml pour les réglages, .env pour les secrets.

Exigences servies :
- D-BNF10 et D-UC16 : moteurs, voix et langues se changent dans config/, jamais dans le code ;
- D-BNF9 : toute adresse de moteur ou de plateforme doit être locale ; les mots de passe ne s'affichent jamais.

Utilisation :
    from commun.config import charger_config
    cfg = charger_config()
    cfg.moteurs.llm.principal.modele

Ordre de priorité, du plus fort au plus faible :
1. les variables d'environnement (OLLAMA_URL, PLATEFORME_URL, GCA_CONFIG_DIR, mots de passe) ;
2. le fichier .env à la racine du dépôt ;
3. les fichiers config/*.yaml.
Une variable vide compte comme absente.
"""
from __future__ import annotations

import ipaddress
import os
from collections.abc import Mapping
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse

import yaml
from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationError, field_validator, model_validator

RACINE = Path(__file__).resolve().parents[1]

# Les 8 langues du cahier [01], section IV.3.
CodeLangue = Literal["tn", "fr", "en", "ar", "dz", "ly", "de", "tr"]
LANGUES_DU_CAHIER: tuple[str, ...] = ("tn", "fr", "en", "ar", "dz", "ly", "de", "tr")


class ConfigInvalide(Exception):
    """La configuration ne peut pas être utilisée. Le message dit quel fichier corriger et pourquoi."""


# ---------------------------------------------------------------- adresses locales (D-BNF9)

def adresse_locale(url: str) -> bool:
    """Vrai si l'adresse désigne la machine, un réseau privé (ex. partage de connexion) ou un nom en .local."""
    hote = urlparse(url).hostname
    if not hote:
        return False
    if hote == "localhost" or hote.endswith(".local"):
        return True
    try:
        ip = ipaddress.ip_address(hote)
    except ValueError:
        return False          # un nom de domaine public : refusé
    return ip.is_loopback or ip.is_private or ip.is_link_local


def _exiger_adresse_locale(url: str) -> str:
    if not adresse_locale(url):
        raise ValueError(
            f"D-BNF9 : « {url} » n'est pas une adresse locale. Tout tourne sur la machine ou sur le réseau "
            "privé de l'équipe : aucune API externe d'IA (CLAUDE.md, contrainte n° 1)."
        )
    return url


class _Strict(BaseModel):
    """Refuse les clés inconnues : une faute de frappe dans un YAML se voit tout de suite."""
    model_config = ConfigDict(extra="forbid")


# ---------------------------------------------------------------- moteurs.yaml

class ModeleLLM(_Strict):
    modele: str = Field(min_length=1)
    reflexion: bool = False
    temperature: float = Field(ge=0, le=2)
    # Q41 : au nouvel essai après un refus, une température plus haute pour ne pas renvoyer le même texte
    temperature_reessai: float | None = Field(None, ge=0, le=2)
    top_p: float = Field(gt=0, le=1)
    top_k: int = Field(ge=1)
    min_p: float = Field(ge=0, le=1)
    presence_penalty: float = Field(ge=0, le=2)        # contre les répétitions sans fin (recommandé par Qwen)
    max_jetons: int = Field(ge=64, le=8192)            # plafond de jetons générés (num_predict)
    contexte: int = Field(ge=2048, le=32768)           # taille du contexte (num_ctx)
    delai_s: float = Field(gt=0)


class LLM(_Strict):
    fournisseur: Literal["ollama"] = "ollama"
    url: str
    budget_s: float = Field(gt=0, lt=35)        # D-BNF2 : la réponse entière doit tenir en 35 s
    keep_alive: str = "30m"
    principal: ModeleLLM
    secours: ModeleLLM
    candidats_banc: list[str] = []              # modèles comparés par outils/banc_llm.py (Q20)

    @field_validator("url")
    @classmethod
    def _url_locale(cls, v: str) -> str:
        return _exiger_adresse_locale(v)


class Embeddings(_Strict):
    fournisseur: Literal["ollama", "sentence-transformers"]
    modele: str = Field(min_length=1)


class MoteurReconnaissance(_Strict):
    moteur: Literal["whisper_cpp", "faster_whisper", "vosk"]
    modele: str = Field(min_length=1)


class Reconnaissance(_Strict):
    defaut: MoteurReconnaissance
    par_langue: dict[CodeLangue, MoteurReconnaissance] = {}


class Synthese(_Strict):
    moteur: Literal["piper"]
    voix: dict[CodeLangue, str]
    repli: dict[CodeLangue, CodeLangue] = {}


class Moteurs(_Strict):
    llm: LLM
    embeddings: Embeddings
    reconnaissance: Reconnaissance
    synthese: Synthese

    def moteur_reconnaissance(self, code: str) -> MoteurReconnaissance:
        """Le moteur de reconnaissance vocale d'une langue, ou celui par défaut."""
        return self.reconnaissance.par_langue.get(code, self.reconnaissance.defaut)

    def noms_de_modeles(self) -> set[str]:
        """Tous les noms de modèles et de voix cités dans la configuration."""
        noms = {self.llm.principal.modele, self.llm.secours.modele, self.embeddings.modele,
                self.reconnaissance.defaut.modele, *self.llm.candidats_banc}
        noms |= {m.modele for m in self.reconnaissance.par_langue.values()}
        noms |= set(self.synthese.voix.values())
        return noms


# ---------------------------------------------------------------- langues.yaml

class Langue(_Strict):
    code: CodeLangue
    nom: str
    ecritures: list[Literal["arabe", "latine", "arabizi"]] = Field(min_length=1)
    rtl: bool
    voix_regionale: str
    actif: bool = True
    afif: bool = False


class Langues(_Strict):
    langues: list[Langue]

    @model_validator(mode="after")
    def _les_8_langues(self) -> Langues:
        codes = [l.code for l in self.langues]
        doublons = {c for c in codes if codes.count(c) > 1}
        manquantes = [c for c in LANGUES_DU_CAHIER if c not in codes]
        if doublons:
            raise ValueError(f"langues en double : {', '.join(sorted(doublons))}")
        if manquantes:
            raise ValueError(f"le cahier [01] exige les 8 langues ; il manque : {', '.join(manquantes)}")
        return self

    def codes(self, actives_seulement: bool = True) -> list[str]:
        return [l.code for l in self.langues if l.actif or not actives_seulement]


# ---------------------------------------------------------------- score.yaml

class Critere(_Strict):
    points: int = Field(ge=0)
    source: str
    eliminatoire: bool = False


class Score(_Strict):
    criteres: dict[str, Critere]
    seuil_reorientation: int = Field(ge=0, le=100)
    nombre_alternatives: int = Field(ge=1)

    @model_validator(mode="after")
    def _somme_100(self) -> Score:
        total = sum(c.points for c in self.criteres.values())
        if total != 100:
            raise ValueError(f"la somme des points des critères doit faire 100 (actuellement {total})")
        return self


# ---------------------------------------------------------------- afifa.yaml et afif.yaml

class Conversation(_Strict):
    message_max: int = Field(gt=0)
    historique_max: int = Field(gt=0)
    outils_tours_max: int = Field(ge=1, le=10)
    zones_max: int = Field(ge=1, le=50)


class Apprentissage(_Strict):
    sessions_distinctes_min: int = Field(ge=2)     # D-BNF18 : « plusieurs conversations distinctes »
    intervalle_minutes: int = Field(gt=0)
    similarite_min: float = Field(0.85, gt=0.5, le=1)   # B19 : ressemblance d'un mot mal compris avec un nom connu


class ContactAFI(_Strict):
    texte: str
    source: str = Field(min_length=1)              # Q14 : jamais un contact sans source
    url: str | None = None


class ConfigAfifa(_Strict):
    conversation: Conversation
    apprentissage: Apprentissage
    contact_afi: ContactAFI | None = None
    # Q93 : les réponses préparées par le code (salutation, refus, budget, graphique) sont rédigées par le LLM ;
    # le brouillon du code reste le repli si le LLM ne répond pas ou si sa rédaction est refusée par le contrôle
    redaction_llm: bool = True
    rechauffage_minutes: int = Field(15, ge=0)     # garde le modèle principal chargé (0 : jamais)


class Alertes(_Strict):
    rappel_jours_avant: int = Field(ge=0)


class ConversationAfif(_Strict):
    message_max: int = Field(gt=0)
    historique_max: int = Field(gt=0)


class ConfigAfif(_Strict):
    langues: list[CodeLangue]
    conversation: ConversationAfif
    alertes: Alertes
    profils: list[str] = Field(min_length=1)
    outils_tours_max: int = Field(ge=1, le=10)


# ---------------------------------------------------------------- services.yaml

class Plateforme(_Strict):
    url: str
    delai_s: float = Field(gt=0)

    @field_validator("url")
    @classmethod
    def _url_locale(cls, v: str) -> str:
        return _exiger_adresse_locale(v)


class Ecoute(_Strict):
    hote: str
    port: int = Field(ge=1, le=65535)
    # Origines du front autorisées à appeler l'API depuis le navigateur (CORS) ; locales seulement (D-BNF9)
    origines_front: list[str] = []

    @field_validator("hote")
    @classmethod
    def _hote_local(cls, v: str) -> str:
        _exiger_adresse_locale(f"http://{v}")
        return v


class Base(_Strict):
    """La base PostgreSQL de la plateforme, lue avec un rôle en lecture seule (afifa_ro, afif_ro)."""
    hote: str
    port: int = Field(ge=1, le=65535)
    nom: str = Field(min_length=1)

    @field_validator("hote")
    @classmethod
    def _hote_local(cls, v: str) -> str:
        _exiger_adresse_locale(f"http://{v}")
        return v


class Services(_Strict):
    plateforme: Plateforme
    base: Base
    afifa: Ecoute
    afif: Ecoute


# ---------------------------------------------------------------- secrets (.env)

class Secrets(BaseModel):
    """Mots de passe locaux. SecretStr : ils s'affichent « ********** » partout (repr, journaux, JSON)."""
    afifa_ro_password: SecretStr | None = None
    afif_ro_password: SecretStr | None = None
    afifa_admin_password: SecretStr | None = None
    afif_agent_password: SecretStr | None = None
    afif_dg_password: SecretStr | None = None


# ---------------------------------------------------------------- l'ensemble

class Config(BaseModel):
    dossier: Path
    moteurs: Moteurs
    langues: Langues
    score: Score
    afifa: ConfigAfifa
    afif: ConfigAfif
    services: Services
    secrets: Secrets


FICHIERS: dict[str, type[BaseModel]] = {
    "moteurs.yaml": Moteurs,
    "langues.yaml": Langues,
    "score.yaml": Score,
    "afifa.yaml": ConfigAfifa,
    "afif.yaml": ConfigAfif,
    "services.yaml": Services,
}


def lire_env(chemin: Path) -> dict[str, str]:
    """Lit un fichier .env simple : CLE=valeur, commentaires avec #, guillemets facultatifs."""
    valeurs: dict[str, str] = {}
    if not chemin.is_file():
        return valeurs
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#") or "=" not in ligne:
            continue
        cle, valeur = ligne.removeprefix("export ").split("=", 1)
        valeur = valeur.strip()
        if len(valeur) >= 2 and valeur[0] == valeur[-1] and valeur[0] in "\"'":
            valeur = valeur[1:-1]
        valeurs[cle.strip()] = valeur
    return valeurs


def _lire_yaml(chemin: Path) -> dict:
    if not chemin.is_file():
        raise ConfigInvalide(f"{chemin.name} : fichier manquant dans {chemin.parent}")
    try:
        contenu = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise ConfigInvalide(f"{chemin.name} : YAML illisible ({e})") from e
    return contenu or {}


def _expliquer(fichier: str, erreur: ValidationError) -> ConfigInvalide:
    lignes = [f"{fichier} : configuration invalide"]
    for e in erreur.errors():
        endroit = ".".join(str(x) for x in e["loc"]) or "(fichier entier)"
        lignes.append(f"  - {endroit} : {e['msg'].removeprefix('Value error, ')}")
    return ConfigInvalide("\n".join(lignes))


def _verifier_ensemble(moteurs: Moteurs, langues: Langues, afif: ConfigAfif) -> None:
    """Contrôles qui croisent plusieurs fichiers."""
    codes = set(langues.codes(actives_seulement=False))
    voix, repli = moteurs.synthese.voix, moteurs.synthese.repli
    for code in langues.codes():
        if code not in voix and code not in repli:
            raise ConfigInvalide(
                f"moteurs.yaml : la langue {code} n'a ni voix (synthese.voix) ni repli annoncé (synthese.repli) ; "
                "D-BF8 exige de lire en arabe en le signalant")
    for code, cible in repli.items():
        if cible not in voix:
            raise ConfigInvalide(f"moteurs.yaml : le repli de {code} vers {cible} n'a pas de voix {cible}")
    attendues = {l.code for l in langues.langues if l.afif}
    if set(afif.langues) != attendues or not set(afif.langues) <= codes:
        raise ConfigInvalide(
            f"afif.yaml et langues.yaml ne disent pas la même chose : afif.yaml = {sorted(afif.langues)}, "
            f"langues marquées afif dans langues.yaml = {sorted(attendues)}")


def charger_config(dossier: Path | str | None = None, env: Mapping[str, str] | None = None,
                   fichier_env: Path | None = None) -> Config:
    """Charge et valide toute la configuration.

    dossier     : dossier des YAML ; sinon GCA_CONFIG_DIR, sinon config/ à la racine du dépôt.
    env         : variables à utiliser. Si None : le .env de la racine (ou fichier_env), puis l'environnement réel.
                  Les tests passent env={} pour ne dépendre d'aucun réglage du poste.
    fichier_env : un autre fichier .env à lire (seulement quand env est None).
    """
    if env is None:
        variables = lire_env(fichier_env or RACINE / ".env")
        variables.update(os.environ)
    else:
        variables = dict(env)
    variables = {k: v for k, v in variables.items() if v != ""}

    dossier = Path(dossier or variables.get("GCA_CONFIG_DIR") or RACINE / "config")
    brut = {nom: _lire_yaml(dossier / nom) for nom in FICHIERS}

    if "OLLAMA_URL" in variables:
        brut["moteurs.yaml"].setdefault("llm", {})["url"] = variables["OLLAMA_URL"]
    if "PLATEFORME_URL" in variables:
        brut["services.yaml"].setdefault("plateforme", {})["url"] = variables["PLATEFORME_URL"]

    parties: dict[str, BaseModel] = {}
    for nom, modele in FICHIERS.items():
        try:
            parties[nom] = modele.model_validate(brut[nom])
        except ValidationError as e:
            raise _expliquer(nom, e) from None

    moteurs, langues, afif = parties["moteurs.yaml"], parties["langues.yaml"], parties["afif.yaml"]
    _verifier_ensemble(moteurs, langues, afif)

    secrets = Secrets(**{champ: variables.get(champ.upper()) for champ in Secrets.model_fields})
    return Config(dossier=dossier, moteurs=moteurs, langues=langues, score=parties["score.yaml"],
                  afifa=parties["afifa.yaml"], afif=afif, services=parties["services.yaml"], secrets=secrets)
