import assert from "node:assert/strict";
import { test } from "node:test";

import { candidateFootprintPathOverlap } from "./placement.mjs";

function makePathMask(width, height, pathPixels = []) {
  const data = new Uint8ClampedArray(width * height * 4);
  for (let index = 0; index < width * height; index += 1) {
    data[index * 4 + 3] = 255;
  }
  for (const [x, y] of pathPixels) {
    const index = (y * width + x) * 4;
    data[index] = 255;
    data[index + 1] = 255;
    data[index + 2] = 255;
    data[index + 3] = 255;
  }
  return { width, height, data };
}

test("candidate is invalid when footprint overlaps pathMask", () => {
  const pathMaskData = makePathMask(12, 12, [[6, 6]]);
  const overlap = candidateFootprintPathOverlap(
    { imageX: 6, imageY: 6 },
    3,
    2,
    pathMaskData,
  );

  assert.equal(overlap, true);
});

test("candidate remains valid when footprint does not overlap pathMask", () => {
  const pathMaskData = makePathMask(12, 12, [[1, 1]]);
  const overlap = candidateFootprintPathOverlap(
    { imageX: 9, imageY: 9 },
    2,
    2,
    pathMaskData,
  );

  assert.equal(overlap, false);
});

test("candidate remains valid when pathMask is unavailable", () => {
  const overlap = candidateFootprintPathOverlap(
    { imageX: 6, imageY: 6 },
    3,
    2,
    null,
  );

  assert.equal(overlap, false);
});
