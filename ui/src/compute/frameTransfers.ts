import type { Frame, LineFrame, MeshFrame, NetworkFrame } from "../compute-interface/messages";

/** Move the snapshot arrays to the UI. Mesh speed can double as the colour
 * field, and postMessage rejects a transfer list containing a buffer twice.
 * Only frame-owned arrays may be detached. The worker retains its day files. */
export function frameTransfers(frame: Frame): Transferable[] {
  const buffers = new Set<Transferable>();
  function add(part: Frame | LineFrame | NetworkFrame | MeshFrame) {
    if ("particleX" in part) {
      buffers.add(part.particleX.buffer).add(part.particleLateral.buffer).add(part.particleSpeed.buffer);
      buffers.add(part.parcelX.buffer);
    } else if ("particleTriangle" in part) {
      buffers.add(part.particleTriangle.buffer).add(part.particleWeights.buffer).add(part.particleSpeed.buffer);
      buffers.add(part.parcelTriangle.buffer).add(part.parcelWeights.buffer);
    } else {
      buffers.add(part.velocity.buffer).add(part.particleElement.buffer).add(part.particleFraction.buffer);
      if (part.wetGround) buffers.add(part.wetGround.buffer);
      if (part.groundValue) buffers.add(part.groundValue.buffer);
      buffers.add(part.particlePool.buffer).add(part.parcelElement.buffer).add(part.parcelFraction.buffer);
    }
    buffers.add(part.parcelConcentration.buffer);
    if (part.particleValue) buffers.add(part.particleValue.buffer);
    if ("particleFlood" in part && part.particleFlood) buffers.add(part.particleFlood.buffer);
  }
  add(frame);
  frame.lines.forEach(add);
  frame.networks.forEach(add);
  frame.meshes.forEach(add);
  if (frame.flood) buffers.add(frame.flood.categories.buffer).add(frame.flood.land.buffer);
  return [...buffers];
}
