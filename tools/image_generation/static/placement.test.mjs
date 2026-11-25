import assert from "node:assert/strict";
import { test } from "node:test";

import { candidateFootprintPathOverlap, upwardExtendedMaskEllipse } from "./placement.mjs";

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

test("upward extended mask keeps width and bottom while tripling upper extent", () => {
  const ellipse = upwardExtendedMaskEllipse(100, 200, 160, 100);

  assert.equal(ellipse.left, 20);
  assert.equal(ellipse.right, 180);
  assert.equal(ellipse.bottom, 250);
  assert.equal(ellipse.top, 50);
  assert.equal(ellipse.centerX, 100);
  assert.equal(ellipse.centerY, 150);
  assert.equal(ellipse.radiusX, 80);
  assert.equal(ellipse.radiusY, 100);
  assert.equal(ellipse.upwardRadiusY, 150);
  assert.equal(ellipse.downwardRadiusY, 50);
});
