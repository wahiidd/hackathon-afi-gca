import test from "node:test";
import assert from "node:assert/strict";

import {
  creerAdaptateurCarteAFI,
  creerServiceCarteHote,
} from "../../../afifa/front/map-actions-service.mjs";

test("l'adaptateur AFI ouvre une zone et une fiche de lot avec les hooks de la carte", async () => {
  const appels = [];
  const carte = {
    openZoneFromChat: (id) => appels.push(["zone", id]),
    openLotFromChat: (id) => appels.push(["lot", id]),
  };
  const adaptateur = creerAdaptateurCarteAFI(carte);

  await adaptateur.flyToZone("931208");
  await adaptateur.highlightLot("lot-42");

  assert.deepEqual(appels, [["zone", "931208"], ["lot", "lot-42"]]);
});

test("l'adaptateur AFI signale un hook manquant au lieu de basculer en démo", async () => {
  const adaptateur = creerAdaptateurCarteAFI({
    openZoneFromChat: () => {},
  });

  await assert.rejects(adaptateur.highlightLot("lot-42"), /openLotFromChat/);
});

test("le service hôte préfère l'adaptateur complet et détecte les hooks AFI", async () => {
  const servicePersonnalise = { flyToZone: () => "personnalisé" };
  assert.equal(
    creerServiceCarteHote({
      MapActionsService: servicePersonnalise,
      openZoneFromChat: () => {},
    }),
    servicePersonnalise,
  );

  const serviceAFI = creerServiceCarteHote({
    openZoneFromChat: (id) => id,
  });
  assert.equal(await serviceAFI.flyToZone("931208"), "931208");
  assert.equal(creerServiceCarteHote({}), null);
});
