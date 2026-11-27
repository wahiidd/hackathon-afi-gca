"""Dernier niveau du repli (D-BNF4) : quand aucun LLM ne répond, jamais de message d'erreur brut.

L'agent fournit d'habitude sa propre réponse sans IA (gabarit rempli avec les résultats des outils et la base
de connaissances) ; ce message poli ne sert que s'il n'en a pas. Il ne contient aucun chiffre.

Textes à faire relire par des locuteurs (tunisien, algérien, libyen, turc) : voir docs/a_faire.md.
"""

MESSAGES_INDISPONIBLE = {
    "fr": "Je ne peux pas rédiger de réponse détaillée pour le moment. Vous pouvez réessayer dans un instant "
          "ou contacter l'AFI.",
    "en": "I can't write a detailed answer right now. Please try again in a moment or contact AFI.",
    "ar": "لا يمكنني تحرير إجابة مفصّلة في الوقت الحالي. يُرجى إعادة المحاولة بعد قليل أو الاتصال بالوكالة "
          "العقارية الصناعية.",
    "tn": "Sme7li, ma najjamch nekteblek jaweb mfassel tawa. 3awed jarreb ba3d chwaya, walla kallem l'AFI.",
    "dz": "Smahli, ma nqderch nekteblek jawab mfassel dorka. 3awed jarreb men ba3d, wela 3ayet l'AFI.",
    "ly": "Smahli, ma nagdarsh nekteblak jawab mfassal tawwa. 3awed jarreb ba3d shwaya, walla tawasal m3a l'AFI.",
    "de": "Ich kann gerade keine ausführliche Antwort verfassen. Bitte versuchen Sie es gleich noch einmal "
          "oder wenden Sie sich an die AFI.",
    "tr": "Şu anda ayrıntılı bir yanıt sunamıyorum. Lütfen kısa bir süre sonra yeniden deneyin veya AFI ile iletişime geçin.",
}


def message_indisponible(langue: str | None) -> str:
    """Le message poli dans la langue du visiteur (en français si la langue est inconnue)."""
    return MESSAGES_INDISPONIBLE.get(langue or "fr", MESSAGES_INDISPONIBLE["fr"])
