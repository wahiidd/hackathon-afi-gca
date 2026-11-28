import test from "node:test";
import assert from "node:assert/strict";

import {
  audioEstSilencieux,
  analyserBalises,
  construireJournalDialogue,
  directionPourLangue,
  formaterUI,
  traduireUI,
} from "../frontend/dialogue-core.mjs";

test("analyse les liens de zone, lot et choix sans interpréter leur contenu comme du HTML", () => {
  assert.deepEqual(
    analyserBalises("Voir [[ZONE:17:Mghira]] et [[LOT:lot-2:<Lot A>]] [[CHOIX:Comparer]]"),
    [
      { type: "texte", texte: "Voir " },
      { type: "zone", id: "17", label: "Mghira" },
      { type: "texte", texte: " et " },
      { type: "lot", id: "lot-2", label: "<Lot A>" },
      { type: "texte", texte: " " },
      { type: "choix", label: "Comparer" },
    ],
  );
});

test("fournit les traductions d’interface et le sens RTL pour l’arabe", () => {
  assert.equal(traduireUI("send", "fr"), "Envoyer");
  assert.equal(traduireUI("send", "en"), "Send");
  assert.equal(traduireUI("send", "ar"), "إرسال");
  assert.equal(traduireUI("stopVoice", "fr"), "Arrêter la conversation vocale");
  assert.equal(traduireUI("stopVoice", "en"), "Stop voice conversation");
  assert.equal(traduireUI("stopVoice", "ar"), "إيقاف المحادثة الصوتية");
  assert.equal(traduireUI("voiceNoSpeech", "en"), "I didn’t hear anything. Listening again…");
  assert.equal(traduireUI("voiceNoSpeech", "ar"), "لم أسمع شيئاً. سأستمع مجدداً…");
  assert.notEqual(traduireUI("voiceModelsMissing", "fr"), traduireUI("voiceModelsMissing", "en"));
  assert.equal(traduireUI("arabicVoiceNote", "fr"), "La voix arabe est jordanienne, pas tunisienne.");
  assert.equal(directionPourLangue("ar"), "rtl");
  assert.equal(directionPourLangue("en"), "ltr");
});

test("explique l’état d’enregistrement sans transcription dans les trois langues", () => {
  for (const langue of ["fr", "en", "ar"]) {
    assert.notEqual(traduireUI("recordingOnly", langue), "recordingOnly");
    assert.notEqual(traduireUI("recordedNoRecognition", langue), "recordedNoRecognition");
  }
});

test("formate les messages de visite selon la langue sans laisser leurs paramètres bruts", () => {
  assert.equal(
    formaterUI("tourZonesCount", "en", { zones: 2, lots: "1,200" }),
    "**2 zones** have available lots, **1,200 lots** in total.",
  );
  assert.equal(formaterUI("lotSummary", "ar", { number: "A1", area: 900, source: "source" }),
    "المقسم رقم A1 — 900 م².\nsource");
});

test("distingue le silence du signal vocal pour détecter la fin de parole", () => {
  assert.equal(audioEstSilencieux(new Float32Array([0, 0, 0])), true);
  assert.equal(audioEstSilencieux(new Float32Array([0.1, -0.1, 0.1])), false);
  assert.equal(audioEstSilencieux(new Float32Array()), true);
});

test("construit le journal de dialogue style Dialogue Review avec orateur et options", () => {
  assert.equal(traduireUI("dialogueReview", "fr"), "Revue du dialogue");
  assert.equal(traduireUI("dialogueReview", "en"), "Dialogue Review");
  assert.equal(traduireUI("dialogueReview", "ar"), "سجل الحوار");
  assert.equal(traduireUI("landingContinue", "fr"), "Continuer");
  assert.equal(traduireUI("landingContinue", "en"), "Continue");
  assert.equal(traduireUI("landingContinue", "ar"), "متابعة");

  const journal = construireJournalDialogue({
    accueil: "Bonjour !",
    tours: [
      {
        question: "J’ai besoin d’un lot",
        reponse: { message: "Voici [[ZONE:1:Mghira]].", sources: ["AFI"] },
      },
      {
        question: "Merci",
        reponse: null,
      },
    ],
    langue: "fr",
  });

  assert.deepEqual(journal, [
    { role: "agent", speaker: "Afifa", text: "Bonjour !", sources: [] },
    { role: "options", speaker: "Options", text: "J’ai besoin d’un lot", sources: [] },
    { role: "agent", speaker: "Afifa", text: "Voici [[ZONE:1:Mghira]].", sources: ["AFI"] },
    { role: "options", speaker: "Options", text: "Merci", sources: [] },
  ]);
});
