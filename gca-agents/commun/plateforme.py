"""Client de la plateforme afi-data-platform (API sur 127.0.0.1:8800), pour Afifa et pour Afif.

Exigences servies :
- D-BNF1 : les chiffres viennent des outils (/tools/<nom>) ; chaque résultat est une EnveloppeOutil validée,
  avec ses sources datées, ses notes et un identifiant d'appel que le vérificateur (B03) retrouvera ;
- A-BF02 : les passages de /search arrivent avec citation, lien, date et état de vérification ;
- décision Q26 : un agent n'appelle que ses outils, avec des paramètres validés ; le schéma de chaque outil
  est prêt pour l'appel d'outils du LLM (schema_outil) ;
- D-BNF9 : l'adresse de la plateforme doit être locale.

Utilisation :
    with ClientPlateforme("afifa") as client:
        zones = client.outil("search_zones", activity="huilerie", near="Sfax", limit=3)
        passages = client.chercher("attestation hypothèque")

Toute panne devient une erreur typée (ErreurPlateforme et ses sous-classes) : l'agent répond alors
« je ne peux pas vérifier ce chiffre maintenant », jamais avec un chiffre inventé.
"""
from __future__ import annotations

import time
import uuid
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any, Literal

import httpx
from pydantic import BaseModel, ValidationError

from commun.config import adresse_locale, charger_config
from commun.contrats import Controle, EnveloppeOutil, EtatSource, Passage
from commun.parametres_outils import PARAMETRES

Agent = Literal["afifa", "afif"]


# ---------------------------------------------------------------- erreurs

class ErreurPlateforme(Exception):
    """Base de toutes les erreurs du client."""


class PlateformeIndisponible(ErreurPlateforme):
    """La plateforme ne répond pas, trop lentement, ou par une erreur interne (HTTP 5xx)."""


class OutilNonAutorise(ErreurPlateforme):
    """L'outil n'existe pas, ou n'appartient pas à cet agent."""


class ParametresInvalides(ErreurPlateforme):
    """Les paramètres sont refusés avant tout appel ; le message peut être renvoyé au LLM pour qu'il corrige."""


class ErreurOutil(ErreurPlateforme):
    """La plateforme a refusé la demande (HTTP 400 ou 404), par exemple une zone inconnue."""


class ReponsePlateformeInvalide(ErreurPlateforme):
    """La réponse ne respecte pas le contrat attendu (enveloppe sans source, mauvais outil, JSON illisible)."""


# ---------------------------------------------------------------- aides

def _en_texte(valeur: Any) -> str:
    """Valeur d'un paramètre de requête : true/false, entiers sans « .0 »."""
    if isinstance(valeur, bool):
        return "true" if valeur else "false"
    if isinstance(valeur, float) and valeur.is_integer():
        return str(int(valeur))
    return str(valeur)


def _expliquer(erreur: ValidationError) -> str:
    return " ; ".join(f"{'.'.join(str(x) for x in e['loc']) or 'paramètres'} : {e['msg']}" for e in erreur.errors())


def _simplifier(schema: dict) -> dict:
    """Schéma JSON plus simple pour le LLM : un paramètre facultatif garde son type (sans « null »), sans titres."""
    proprietes = {}
    for nom, prop in schema.get("properties", {}).items():
        prop = {k: v for k, v in prop.items() if k not in ("title", "default")}
        if "anyOf" in prop:
            branches = [b for b in prop.pop("anyOf") if b.get("type") != "null"]
            if len(branches) == 1:
                prop = {**branches[0], **prop}
            else:
                prop["anyOf"] = branches
        proprietes[nom] = prop
    return {"type": "object", "properties": proprietes, "required": schema.get("required", [])}


def schema_outil(nom: str) -> dict:
    """Le schéma d'un outil au format de l'appel d'outils d'Ollama : {"type": "function", "function": {...}}."""
    modele: type[BaseModel] = PARAMETRES[nom]
    description = (modele.__doc__ or nom).strip().splitlines()[0]
    return {"type": "function",
            "function": {"name": nom, "description": description,
                         "parameters": _simplifier(modele.model_json_schema())}}


# ---------------------------------------------------------------- le client

class ClientPlateforme:
    """Accès à la plateforme pour UN agent ("afifa" ou "afif") : lecture, plus la relance d'une source (D-BF15)."""

    def __init__(self, agent: Agent, url: str | None = None, delai_s: float | None = None,
                 transport: httpx.BaseTransport | None = None, horloge: Callable[[], float] = time.monotonic,
                 cache_s: float = 60.0):
        if agent not in ("afifa", "afif"):
            raise ValueError(f"agent inconnu : {agent}")
        if url is None or delai_s is None:
            plateforme = charger_config().services.plateforme
            url, delai_s = url or plateforme.url, delai_s or plateforme.delai_s
        if not adresse_locale(url):
            raise ValueError(f"D-BNF9 : « {url} » n'est pas une adresse locale")
        self.agent = agent
        self._http = httpx.Client(base_url=url, timeout=delai_s, transport=transport)
        self._horloge = horloge
        self._cache_s = cache_s
        self._cache: dict[tuple, tuple[float, EnveloppeOutil]] = {}
        self._outils: list[str] | None = None
        self._delai_relance = 120.0          # D-BF15 : une relance relit la source (site, PDF) ; plus long qu'un outil

    def __enter__(self) -> ClientPlateforme:
        return self

    def __exit__(self, *exc) -> None:
        self.fermer()

    def fermer(self) -> None:
        self._http.close()

    # -------------------------------------------------- HTTP

    def _get(self, chemin: str, params: dict[str, str] | None = None) -> Any:
        try:
            reponse = self._http.get(chemin, params=params)
        except httpx.HTTPError as e:
            raise PlateformeIndisponible(f"plateforme injoignable ({type(e).__name__}) : {e}") from e
        if reponse.status_code in (400, 404):
            try:
                detail = reponse.json().get("detail", reponse.text)
            except ValueError:
                detail = reponse.text
            raise ErreurOutil(f"{chemin} : {detail}")
        if reponse.status_code != 200:
            raise PlateformeIndisponible(f"{chemin} : HTTP {reponse.status_code}")
        try:
            return reponse.json()
        except ValueError as e:
            raise ReponsePlateformeInvalide(f"{chemin} : réponse qui n'est pas du JSON") from e

    # -------------------------------------------------- outils

    def outils_autorises(self) -> list[str]:
        """Les outils de cet agent : ceux que la plateforme lui attribue ET dont on connaît les paramètres."""
        if self._outils is None:
            liste = self._get("/tools")
            try:
                noms = [o["name"] for o in liste[self.agent]]
            except (KeyError, TypeError) as e:
                raise ReponsePlateformeInvalide(f"/tools : pas de liste d'outils pour {self.agent}") from e
            self._outils = [n for n in noms if n in PARAMETRES]
        return list(self._outils)

    def outil(self, nom: str, **params: Any) -> EnveloppeOutil:
        """Appelle un outil et rend son enveloppe validée. Le résultat reste en cache cache_s secondes."""
        if nom not in PARAMETRES or nom not in self.outils_autorises():
            raise OutilNonAutorise(f"« {nom} » n'est pas un outil de {self.agent} ; "
                                   f"outils permis : {', '.join(self.outils_autorises())}")
        try:
            valides = PARAMETRES[nom].model_validate(params)
        except ValidationError as e:
            raise ParametresInvalides(f"{nom} : {_expliquer(e)}") from None
        types = valides.model_dump(exclude_none=True)
        requete = {k: _en_texte(v) for k, v in types.items()}

        cle = (nom, tuple(sorted(requete.items())))
        maintenant = self._horloge()
        if cle in self._cache and maintenant - self._cache[cle][0] < self._cache_s:
            return self._cache[cle][1].model_copy(update={"appel_id": uuid.uuid4().hex[:12]})

        brut = self._get(f"/tools/{nom}", requete)
        try:
            enveloppe = EnveloppeOutil.model_validate(brut)
        except ValidationError as e:
            raise ReponsePlateformeInvalide(f"{nom} : enveloppe invalide ({_expliquer(e)})") from None
        if enveloppe.tool != nom:
            raise ReponsePlateformeInvalide(f"{nom} : la plateforme a répondu pour l'outil « {enveloppe.tool} »")
        enveloppe = enveloppe.model_copy(update={"params": types, "appel_id": uuid.uuid4().hex[:12],
                                                 "recu_le": datetime.now(UTC)})
        self._cache[cle] = (maintenant, enveloppe)
        return enveloppe

    # -------------------------------------------------- passages, fraîcheur, contrôles

    def chercher(self, q: str, code_zone: str | None = None, kinds: list[str] | None = None,
                 limit: int = 8) -> list[Passage]:
        """Passages à expliquer et à citer, pour cet agent. Ils ne donnent jamais un chiffre."""
        if not q.strip():
            raise ParametresInvalides("chercher : la question est vide")
        if not 1 <= limit <= 50:
            raise ParametresInvalides("chercher : limit doit être entre 1 et 50")
        params = {"q": q, "agent": self.agent, "limit": str(limit)}
        if code_zone:
            params["code_zone"] = code_zone
        if kinds:
            params["kinds"] = ",".join(kinds)
        brut = self._get("/search", params)
        try:
            return [Passage.model_validate(p) for p in brut]
        except (ValidationError, TypeError) as e:
            raise ReponsePlateformeInvalide(f"/search : passage invalide ({e})") from None

    def fraicheur(self) -> list[EtatSource]:
        """L'état de chaque source : dernière lecture, échec, périmée ou non."""
        try:
            return [EtatSource.model_validate(e) for e in self._get("/freshness")]
        except (ValidationError, TypeError) as e:
            raise ReponsePlateformeInvalide(f"/freshness : réponse invalide ({e})") from None

    def taches(self) -> dict[str, str]:
        """La prochaine lecture planifiée de chaque source (/jobs) : source → date ISO."""
        try:
            return {str(j["source"]): str(j["next_run"]) for j in self._get("/jobs")}
        except (KeyError, TypeError) as e:
            raise ReponsePlateformeInvalide(f"/jobs : réponse invalide ({e})") from None

    def relancer(self, source_id: str) -> dict:
        """D-BF15 : relance la lecture d'une source par la plateforme (POST /run/<source>) ; rend sa réponse."""
        try:
            reponse = self._http.post(f"/run/{source_id}", timeout=self._delai_relance)
        except httpx.HTTPError as e:
            raise PlateformeIndisponible(f"plateforme injoignable ({type(e).__name__}) : {e}") from e
        if reponse.status_code == 404:
            raise ErreurOutil(f"source inconnue de la plateforme : {source_id}")
        if reponse.status_code != 200:
            raise PlateformeIndisponible(f"/run/{source_id} : HTTP {reponse.status_code}")
        try:
            corps = reponse.json()
        except ValueError:
            corps = {}
        return corps if isinstance(corps, dict) else {"resultat": corps}

    def controles(self, echecs_seulement: bool = True) -> list[Controle]:
        """Les contrôles des données de la plateforme (/checks) ; par défaut, seulement ceux en échec."""
        params = {"failed_only": "true"} if echecs_seulement else None
        try:
            return [Controle.model_validate(c) for c in self._get("/checks", params)]
        except (ValidationError, TypeError) as e:
            raise ReponsePlateformeInvalide(f"/checks : réponse invalide ({e})") from None
