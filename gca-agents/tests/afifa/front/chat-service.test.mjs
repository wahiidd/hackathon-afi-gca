import test from "node:test";
import assert from "node:assert/strict";

import {
  creerReponseDemo,
  validerReponseChat,
  verifierEndpointLocal,
} from "../../../afifa/front/chat-service.mjs";

test("la réponse de démonstration contient des balises cliquables et des actions carte", () => {
  const response = creerReponseDemo("Je cherche un lot à Sfax", "fr");

  assert.match(response.message, /\[\[ZONE:\d+:[^\]]+\]\]/);
  assert.match(response.message, /\[\[LOT:[^:\]]+:[^\]]+\]\]/);
  assert.equal(response.mapActions[0].type, "flyToZone");
  assert.equal(response.mapActions[1].type, "highlightLot");
  assert.ok(response.choices.length > 0);
});

test("le contrat rejette les actions carte inconnues et les réponses incomplètes", () => {
  assert.throws(() => validerReponseChat({ message: "Réponse" }), /mapActions/);
  assert.throws(
    () => validerReponseChat({
      message: "Réponse",
      mapActions: [{ type: "deleteLot", lotId: "12" }],
      choices: [],
    }),
    /action carte invalide/,
  );
});

test("le service de chat refuse les endpoints qui sortent de la machine", () => {
  assert.equal(
    verifierEndpointLocal("/chat", "http://localhost:8000"),
    "http://localhost:8000/chat",
  );
  assert.throws(
    () => verifierEndpointLocal("https://example.com/chat", "http://localhost:8000"),
    /doit rester sur cette machine/,
  );
});
