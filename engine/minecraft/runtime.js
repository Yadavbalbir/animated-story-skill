// draws one moment of one shot: everything that can move is hidden first, then the shot shows what it needs
window.renderShot = (s, t) => {
  if (!SHOTS[s]) throw Error('minecraft.js has no shot ' + s);
  for (const o of [hare.root, tort.root, torch, orb, glow, hurdle, ...ACTORS.map((a) => a.root), ...zzz, ...flies, ...ribbon.map((r) => r.g), ...critters.map((c) => c.g), ...dust.map((d) => d.m), ...confetti.map((c) => c.m), ...fw.flatMap((f) => f.b.map((q) => q.m))]) o.visible = false;
  gate(-9); torchL.intensity = 0; SHOTS[s](t);
  if (torch.visible) { torchL.intensity = 9 * (1 + .1 * S(t * 23) + .06 * S(t * 41)); flame.scale.setScalar(.19 + .02 * S(t * 19)); }
  clouds.position.set(camera.position.x + 20 + t * 1.2, 0, 0); sky.position.copy(camera.position); stars.position.copy(camera.position); renderer.render(scene, camera);
};
window.__built = true;
