"""Outils internes au code offerts au LLM (architecture.md §5) : ils ne touchent pas la plateforme.

- orienter_vers_afi(motif) : D-BF6, D-BF24 ; le code ajoute le contact sourcé de l'AFI (Q14) ;
- poser_question_a_choix(question, choix) : D-BF5 ; le code pose les balises [[CHOIX:…]].
"""
from __future__ import annotations

SCHEMAS = {
    "orienter_vers_afi": {"type": "function", "function": {
        "name": "orienter_vers_afi",
        "description": "À appeler quand la demande sort des zones industrielles de l'AFI (météo, politique, "
                       "autre sujet) ou quand aucun outil n'a la réponse.",
        "parameters": {"type": "object", "properties": {
            "motif": {"type": "string", "description": "Pourquoi tu ne peux pas répondre, en quelques mots"}},
            "required": ["motif"]}}},
    "poser_question_a_choix": {"type": "function", "function": {
        "name": "poser_question_a_choix",
        "description": "Un critère clé manque : pose une question au visiteur avec 2 à 5 réponses possibles.",
        "parameters": {"type": "object", "properties": {
            "question": {"type": "string", "description": "La question, dans la langue du visiteur"},
            "choix": {"type": "array", "items": {"type": "string"}, "description": "2 à 5 réponses courtes"}},
            "required": ["question", "choix"]}}},
}
