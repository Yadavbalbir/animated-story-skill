# Stick figure style

`stick-figure.js` defines `SHOTS`, one function per shot. `t` is the scene second.

```js
const SHOTS = {
  1: (t) => {
    place(t, { time: 'day', view: [540, lerp(1080, 1100, sm(0, 5, t)), 1.1], trees: [[60, 8]] });
    fig({ k: 'lion', x: 700, y: P1 + 60, s: 600, t, ...stand(t), f: { e: 'o', m: 'soft', turn: -.7, look: -1 } });
    fig({ k: 'mouse', x: 330, y: P1 + 110, s: 620, t, ...wave(t), f: talk(t, { turn: .7 }) });
  }
};
```

Draw back to front. Never use `Math.random()` or the clock: every frame is drawn on its own, possibly by a different worker, so anything that is not a function of `t` flickers. For variety use `rng(seed)`.

## The frame

1080 x 1920. `G` (1400) is where the grass meets the track, `P1` (1505) the front of the track. Feet go at `G + 30` for someone at the back and `P1 + 60` to `P1 + 110` in front. The title sits at y 260 to 540 in shot 1 and cards in the same place. Captions sit at y 1500 to 1620. Keep faces between y 600 and 1450.

`view(cx, cy, zoom)` or `place({ view })` aims the camera. Push in slowly for feeling (1.0 to 1.2 over a shot), cut in close (1.5 to 2.2) for a face. After `L(1)` you draw in world space at normal depth, `L(.6)` moves less, like something further away.

## Characters: fig({ k, x, y, s, t, ... })

`k`: `hare tortoise lion mouse fox cat dog bear crow boy girl man woman oldman king`. Make your own from another, before `SHOTS`:

```js
cast({ sister: { like: 'girl', top: '#ffb347', skirt: '#ffb347', glasses: 1 }, wolf: { like: 'fox', skin: '#8a8f9c', shade: '#6d7280' } });
```

Parts: `skin shade top legs sleeves shoes skirt cape scarf band belly hair` (colours), `cut` (`short long bun bald`), `ears` (`long round pointy floppy human`), `inner nose muzzle mane beak tail` (`puff long brush`), `eyeWhite` (for dark animals), `beard moustache glasses crown cap wings shell whiskers size`.

| Option | Meaning |
|---|---|
| `s` | height in pixels, about 430 to 620 (multiplied by the character's own `size`) |
| `f` | face: `e` eyes `o w ^ - sad`, `l` and `r` for one eye each, `m` mouth `smile soft flat sad oh open talk`, `turn` -1 to 1, `look` -1 to 1, `dy` head down, `brave: 1`, `tear: t` |
| `arms`, `legs` | `[[upper, lower], [upper, lower]]` in radians, 0 hangs down, plus is outwards. Left first, as seen on screen |
| `up` | height off the ground. `rot` leans the whole body, `tilt` only the head |
| `sq` | squash and stretch, near 1. `sh` shadow size, 0 for none |
| `ears`, `wind` | `[angle, spread, bend]` for long ears; scarf and ribbons blow back |
| `back: 1` | seen from behind. `sit: 1` hides the legs |

Ready acting: `stand sit lieBack cheer clap wave point(side) walk run`, used as `...walk(t)`. Faces: `talk(t) happy sad shocked asleep`. Blend two poses by mixing the numbers with `lerp`, never by switching between them.

`walk(t, speed, stride)`: match the speed to how fast `x` moves, or the feet slide. 80 pixels a second goes with speed 7 to 8, 400 with 11, a sprint uses `run(t)`.

## Scenery and effects

- `place(t, { time, to, mix, view, sun, moon, cloud, trees, behind, far })`: `time` is `day night dusk`; `to` and `mix` 0 to 1 fade between two
- `blobTree(x, G + 6, size, seed, 1)` big tree, `fence(x0, x1)`, `gate(0)` finish arch at x 820, `lineMark()`, `torch(x, y, t)` with `glow(x, y, r, .75, t)`, `crowd(t, [x...], energy)`
- `flies(t) zz(t, x, y) dust(x, y, age) burst(X, x, y, r) confetti(t) works(t)` (fireworks), `text(X, 'STOP', x, y, size)`
- From the kit in `lib.js`, `env.js`, `chars.js`: sea, ship, barrels, crates, lantern, chest and more; open them when a story needs a boat or a room

Anything else is plain canvas on `X`: `path`, `circle`, `ellipse`, `rrect`, `line`, then `fillStroke(X, colour, outline)`. Keep the dark outline (`INK`, 6 to 9 px) and one lighter patch, and it will match.

## Things that went wrong before

- An open talking mouth on a sad face looks like a smile. Use `oh` for sad speech.
- A character lying down gets hidden by the next one walking in. Bring them in later, or lower in the frame.
- Hands miss what they hold when the zoom changes. Draw the object in the same space as the figure.
- Two shots with the same framing in a row feel like one long shot. Change the size of the characters by at least a third at each cut.
