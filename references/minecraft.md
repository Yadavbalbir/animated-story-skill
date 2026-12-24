# Blocky style

`minecraft.js` defines `SHOTS`, one function per shot. It runs inside one three.js scene that is already built: textures, light, sky, trees, characters. Build your own characters and props **once, above `SHOTS`**; inside a shot, only show, move and pose them. Everything that moves is hidden before each frame, so a shot shows exactly what it asks for.

```js
const lion = actor('lion'), girl = actor({ like: 'girl', top: '#ffb347' });
const SHOTS = {
  1: (t) => {
    mood('day');
    look(mix3([13, 1.5, 6.9], [13.2, 1.45, 6.1], smooth(0, 5, t)), [13.5, 1.3, 0], 40);
    lion.pose({ x: 14, z: .1, yaw: -.5, face: 'ok' });
    girl.pose({ x: 12.7, z: .7, yaw: .7, ...wave(t), face: talking(t) });
  }
};
```

Never call `rnd()`, `Math.random()` or the clock inside a shot. Several browsers draw parts of the reel at once and must agree on every pixel.

## Places

x runs along the track, y is up, z comes towards the camera. One block is 1; a person is about 2 tall.

| Place | Where | Good for |
|---|---|---|
| Track | x -40 to 60, z -1 to 1, big tree at `TX, TZ` (20, -2.7), finish gate at x 27 with `gate(9)` | most scenes |
| Mountain | x 400 (`MX`), path to a flag; set `FL.visible = true` and wave `FLAG` | "the long way up" |
| Ledge | x -160 (`SX`), 5 blocks up, over hills | two friends at sunset, `mood('dusk', 'dusk', 0, [SX, 5, 1])` |

Trees at the back stand anywhere from z -8. If one blocks a shot, move the shot along x.

## Camera and light

`look([from], [to], fov)`; blend positions with `mix3(a, b, smooth(t0, t1, t))`. Two people head to toe: z about 6 to 7, fov 40. A face: z about 3, fov 38. For a hero shot put the camera low and look up.

`mood('day' | 'night' | 'dusk', to, mix, [x, y, z])` sets light and sky; the last argument is where shadows are sharp, so pass it when you film away from the tree. `orbAt(x, y, z, size, colour, glow)` is the sun or moon. `torchAt(x, y, z)` adds warm light at night, and night scenes need it.

## Characters

`actor(name)` or `actor({ like, ... })`: `lion mouse fox cat dog bear boy girl man woman oldman king`. Parts: `skin top legs hair long bald beard moustache crown mane muzzle nose ears` (`round big pointy floppy`) `inner tail scarf size`.

`.pose({ x, y, z, yaw, face, ... })`: `yaw` 0 faces the camera, plus turns to the right of the screen. `L` and `R` arms and `ll`, `lr` legs are `[x, y, z]` rotations: negative x swings forward, about -1.4 points ahead, z near 2.7 (L) or -2.7 (R) raises an arm. Also `tor` body, `head`, `hip` height, `pitch`, `roll`, `ear`, `tail`, `s`.

Faces: `ok smile happy sad wow talk sleep brave`. Ready acting: `walk(t) sit() cheer(t) wave(t)`, and `talking(t)` as a face.

Two detailed ones are built in: `poseHare({...})` (faces `open sleep one happy smile wow calm`, poses `LIE` and `run(t)`) and `poseTort({...})`, on four legs (faces `ok happy sad brave shut talk`). `examples/hare-and-tortoise/minecraft.js` uses both in ten shots.

## Props and effects

`crowd(t, energy)` animals at the finish, `puff(x, y, z, age)` dust, `works(t)` fireworks, `conf(t)` confetti near the finish, `zz(t, x, y, z)` sleep, `fireflies(t)`, `hurdle`, `ribbon`.

Own props: a group with `const g = G3(scene)` and blocks with `bx(g, w, h, d, material, x, y, z)`. Materials: `noisy('#colour')`, `wool('#colour')`, `MAT_LOG`, `MAT_PLANK`, `MAT_COBBLE`. Then `ACTORS.push({ root: g })` so it hides by itself, and `g.visible = true` in the shots that use it. Things that must be seen at night need `warm(noisy('#c'), '#c', .4)`.

## Things that went wrong before

- The title covers a tall character's head: look a little higher, so people sit lower in the frame.
- A body block turned past about 0.6 hides the far eye. Turn the head back towards the camera.
- Clapping with straight arms misses. Rotate both arms inwards around y, as in shot 7 of the example.
- "GRAPHICS CONTEXT LOST" or a slow computer: render with `--workers 2`.
