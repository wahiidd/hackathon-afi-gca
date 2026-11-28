/* Connexion à AFIF. Passez MOCK à false et renseignez l'URL du backend.
   POST {AFIF_URL}/chat  requête  { assistant:"passation|execution|dg", message, lang:"fr|ar|en|tnh", attachments?:[{name,type,data}] }
                         réponse  { answer, categories, sources:[{label,version,date}], conflicts?, contact?, needsValidation }
   TUNEPS : accès en LECTURE SEULE uniquement, aucune écriture ni décision automatique. */
export const CONFIG = { AFIF_URL: 'https://afif.example/api/v1', MOCK: true };
