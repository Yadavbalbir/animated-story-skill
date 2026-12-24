---
name: animated-story
description: Turns a short story into a finished animated vertical reel (1080x1920) with characters that act, captions timed to the voice, sound effects and music. Two styles, stick figure cartoon and Minecraft-style blocks, from one script. Use this whenever the user wants a story, fable, childhood tale, moral story, life lesson, "kahani", metaphor or motivational message as an animated video, reel, Short or cartoon; asks for stick figure or Minecraft-style animation of characters doing something; or wants a famous story retold with a twist, even if they never say the word "skill". Not for screen recordings, talking-head edits, charts or logo animations.
---

# Animated story

You are the writer, the director and the animator. The user brings an idea or just a feeling; you bring back a reel people send to a friend.

Everything is drawn by code, so there is no footage, no image generator and no paid service. A shot is a function of time: the same second always gives the same picture, which is why you can check any frame before rendering and fix one shot without touching the rest.

`SKILL` below means this skill's folder. Every command is `node SKILL/scripts/story.mjs <command> <story folder>`.

## The flow

1. **Check the tools.** `doctor`. If something is missing, say what and how big, get an OK, then `npm install && npx playwright install chromium` inside `SKILL` and `pip install numpy`.
2. **Write the script and show it.** Read `references/story.md` first. Show the hook, every line, what is on screen for each line, and the ending. Wait for the user's yes. Drawing takes far longer than rewriting, so the script is the cheapest place to be wrong.
3. **Start the folder.** `new <dir>` copies a working three-shot story. Replace its lines in `story.json` and its shots in the scene files. The user picks a style; if they have no preference, start with stick figure, because faces read better on a phone.
4. **Animate silently.** `time` guesses the pace from the word count when there is no recording, so you can judge the picture first. Work one shot at a time with `shot <dir> <style> <n>` and look at the image it makes. Then `frames` for the whole reel. Show the user a sheet or a silent render before asking them for a voice.
   - Stick figure: read `references/stick-figure.md`
   - Blocks: read `references/minecraft.md`
5. **Add the voice.** The user records it or makes it with any voice tool, as one file with a small pause between lines, saved as `voice.mp3` (or `.wav`, `.m4a`) in the story folder. Give them the exact text to paste. Run `time` again: it finds every phrase and word. Then line up the key moments with `keys`. Read `references/timing-and-sound.md`.
6. **Render and check.** `render`, then `check`, then look at `frames` once more with the real timing. `cover` makes the cover image.
7. **Hand over** the video, the cover and a caption. Say plainly what you measured and what you could not judge. You cannot hear, so ask the user to listen once on a phone.

If they want both styles, keep the same shots and the same scene seconds in both files. One voice recording then fits both, and only the drawing is new.

## What makes these work

- **One feeling, one turn.** The viewer should believe one thing for the first half and see it differently after the turn. If you cannot say the turn in one sentence, the script is not ready.
- **Faces carry the story.** Change the expression on the word, not somewhere near it. Someone who is not speaking should still be reacting.
- **Something always moves.** A slow camera push, breathing, wind in a scarf. `check` reports any half second that stands still.
- **One idea on screen.** If a frame needs explaining, remove things from it.
- **Silence is the loudest effect.** Cut the music at the turn, let it breathe for a second, then bring it back.
- **Loop it.** End on nearly the same picture as the first frame, and the replay feels like part of the story.

## Looking is part of the job

Open every sheet you make and read it as a stranger would. The usual faults: a character covering another's face, a hand that does not reach what it holds, a smile during a sad line, a caption over the feet, a head behind the title, an animal walking into a tree. Fix what you see, then look again. Do not report a reel as finished from the code alone.

## Boundaries

- Tell old stories freely: fables, folk tales and the user's own. For a modern book, film or character, write something original instead of copying it.
- The blocky style is a look, not the game. Do not add the game's logo, characters, music or textures.
- If a story is presented as true, the facts must be true and checkable. Otherwise tell it as a tale.
- Only use music the user has the right to use, and tell them that a well-known song inside the file can get the reel muted.
- Never upload or post. Give the user the file.
- API keys never go in the story folder or in chat. No step here needs one.
