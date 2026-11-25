function finiteNumber(value, fallback = 0) {
  const number = Number(value);
  return Number.isFinite(number) ? number : fallback;
}

export const MASK_UPWARD_EXTENSION = 3;

export function upwardExtendedMaskEllipse(centerX, centerY, maskWidth, maskHeight, { upwardExtension = MASK_UPWARD_EXTENSION } = {}) {
  const x = finiteNumber(centerX, 0);
  const y = finiteNumber(centerY, 0);
  const radiusX = Math.max(0, finiteNumber(maskWidth, 0) / 2);
  const baseRadiusY = Math.max(0, finiteNumber(maskHeight, 0) / 2);
  const upwardRadiusY = baseRadiusY * Math.max(1, finiteNumber(upwardExtension, MASK_UPWARD_EXTENSION));
  const downwardRadiusY = baseRadiusY;
  const radiusY = (upwardRadiusY + downwardRadiusY) / 2;
  const ellipseCenterY = y - (upwardRadiusY - downwardRadiusY) / 2;

  return {
    centerX: x,
    centerY: ellipseCenterY,
    radiusX,
    radiusY,
    left: x - radiusX,
    right: x + radiusX,
    top: ellipseCenterY - radiusY,
    bottom: ellipseCenterY + radiusY,
    upwardRadiusY,
    downwardRadiusY,
  };
}

function maskPixelEnabled(data, pixelIndex, threshold) {
  const rgbaIndex = pixelIndex * 4;
  if (rgbaIndex + 3 < data.length) {
    const alpha = data[rgbaIndex + 3];
    const brightness = (data[rgbaIndex] + data[rgbaIndex + 1] + data[rgbaIndex + 2]) / 3;
    return alpha > 0 && brightness > threshold;
  }
  return data[pixelIndex] > threshold;
}

export function footprintPathOverlap(footprint, pathMaskData, { threshold = 128 } = {}) {
  if (!pathMaskData?.data || !pathMaskData.width || !pathMaskData.height) return false;

  const centerX = finiteNumber(footprint.centerX, NaN);
  const centerY = finiteNumber(footprint.centerY, NaN);
  const radiusX = Math.max(0, finiteNumber(footprint.radiusX, 0));
  const radiusY = Math.max(0, finiteNumber(footprint.radiusY, 0));
  if (!Number.isFinite(centerX) || !Number.isFinite(centerY) || radiusX <= 0 || radiusY <= 0) return false;

  const width = Math.max(1, Math.floor(pathMaskData.width));
  const height = Math.max(1, Math.floor(pathMaskData.height));
  const minX = Math.max(0, Math.floor(centerX - radiusX));
  const maxX = Math.min(width - 1, Math.ceil(centerX + radiusX));
  const minY = Math.max(0, Math.floor(centerY - radiusY));
  const maxY = Math.min(height - 1, Math.ceil(centerY + radiusY));
  if (minX > maxX || minY > maxY) return false;

  const radiusXSquared = radiusX * radiusX;
  const radiusYSquared = radiusY * radiusY;

  for (let y = minY; y <= maxY; y += 1) {
    const dy = y + 0.5 - centerY;
    const dyRatio = (dy * dy) / radiusYSquared;
    if (dyRatio > 1) continue;
    for (let x = minX; x <= maxX; x += 1) {
      const dx = x + 0.5 - centerX;
      if ((dx * dx) / radiusXSquared + dyRatio > 1) continue;
      if (maskPixelEnabled(pathMaskData.data, y * width + x, threshold)) return true;
    }
  }

  return false;
}

export function candidateFootprintPathOverlap(candidate, footprintRadiusX, footprintRadiusY, pathMaskData) {
  return footprintPathOverlap(
    {
      centerX: candidate?.imageCenterX ?? candidate?.imageX,
      centerY: candidate?.imageCenterY ?? candidate?.imageY,
      radiusX: footprintRadiusX,
      radiusY: footprintRadiusY,
    },
    pathMaskData,
  );
}
