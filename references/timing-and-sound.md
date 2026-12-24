# Timing and sound: story.json

```json
{
  "title": ["Woh soya", "*kyun *tha?"],
  "language": "hi",
  "speed": 1.2,
  "music": { "file": "music.mp3", "peak": 24.8, "land": "7/start" },
  "shots": [
    {
      "phrases": [
        { "say": "पर वो रुक गया.", "caption": "Par woh *ruk *gaya.", "pause": 0.2 }
      ],
      "keys": [["start", 0], ["phrase:1", 2.6], ["end", 4.4]],
      "lead": 0.25, "tail": 1.0,
      "music": [["start", "soft"], ["phrase:1-0.1", "off"]],
      "card": { "text": ["Some wins are", "*not *yours."], "at": "phrase:1" },
      "sfx": [{ "at": 2.6, "play": "scuff" }, { "at": "start", "play": "steps", "until": "phrase:1" }]
    }
  ]
}
```

## Words

- One **phrase** is one stretch of speech between two pauses.
- `caption` is what appears. `|` starts a new caption, `*` makes a word turn yellow as it is spoken. Keep each piece to 2 to 5 words.
- `say` is what is actually spoken, when it differs, for example Hindi script for a Hindi voice with Roman captions. Keep the **same number of words** in both, or the words in that phrase are only estimated (`time` warns you).
- `speed` speeds up the recording without changing the pitch. Emotional stories want 1.0 to 1.2, quick explainers up to 1.4.
- `pause` adds silence before a phrase, `tail` after the shot. This is how you make a moment breathe without a new recording.
- `language` is the two-letter code, used to find the words. `"whisper": "small"` listens more carefully, but slower.

## Moments

`"start"`, `"end"`, `"voiceend"`, `"phrase:2"`, `"word:5"` (counted within the shot), each with an optional `+0.2` or `-0.1`. In `cards` and `music`, a plain number means seconds after the cut. In `sfx`, a plain number means a **scene second**, so an effect stays glued to the action whichever way the shot is stretched.

## keys: fitting the acting to the voice

A shot is animated in its own scene seconds. `keys` says which scene second belongs to which moment of the voice, and everything between is stretched evenly.

```json
"keys": [["start", 0], ["phrase:3-0.14", 2.7], ["end", 4.4]]
```

Animate the stop at scene second 2.7, and it will land just before the third phrase whatever the voice does. Without `keys`, one scene second is one real second. Stretch by at most about a third either way: beyond that, walking looks like floating, so change the shot instead. If the two styles need different numbers, write `"keys": { "minecraft": [...], "stick-figure": [...] }`.

## The recording

Ask for the whole script in one file, with a short pause between lines and no music. If `time` finds fewer pieces than phrases, two lines were read without a pause: join them in `story.json`. Changing a word in the script means a new recording of at least that line.

Without a recording, `time` uses a draft pace and `check` keeps saying so.

## Music

Put the song in the story folder. `peak` is the second in the song where it opens up, `land` is where that should happen (`"shot/moment"`, such as `"7/start"` or `"7/phrase:2"`). `from` is a simpler option: the second of the song to start from.

Each shot has a level: `full`, `soft`, `low`, `off`, or a list of changes. The mixer evens out the song, lowers it while someone speaks and masters to -14 LUFS. A good arc: `soft` for the hook, `low` for the sad part, `off` at the turn, `soft` as it settles, `full` for the payoff. No song is fine too: voice and effects alone work well when the user will add a song in the app.

## Effects

Made by the mixer, so there is nothing to download or credit.

- Once: `whoosh` `pop` `thump` `boom` `chime` `clap` `scuff` `splash`
- For a while (`for` seconds, or `until` a moment, else to the end of the shot): `steps` `crickets` `claps` `crowd` `rain`; `steps` and `claps` take `every`, the seconds between two

`v` is the volume, 1 by default. Give a sound to things that touch, land, open or appear. Two or three per shot is plenty, and the turn should have almost none.
