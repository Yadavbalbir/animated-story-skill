# animated-story-skill

Give Claude a story. Get back an **animated reel**: characters that act, captions that follow the voice, sound effects and music, 1080 x 1920, ready to post.

No footage, no video editor, no image generator. Claude writes the script, draws every frame with code and renders the video on your computer.

| Stick figure | Blocky (Minecraft-style) |
|---|---|
| ![Stick figure version](docs/stick-figure.gif) | ![Blocky version](docs/minecraft.gif) |

*Both are the same story, "The Hare and the Tortoise", with one question changed: why did the hare fall asleep?*

## How to use

**Once:** open [Claude Code](https://claude.com/claude-code) and paste:

```
Install this skill: https://github.com/Yadavbalbir/animated-story-skill
```

**Then, for every story:** just say it.

```
Make an animated story reel: the hare and the tortoise, but the hare lost on purpose
```

```
Make a stick figure reel about a boy who was afraid to ask questions
```

```
Tell the lion and the mouse story in Minecraft style, in Hinglish, with a twist about asking for help
```

What happens next:

1. Claude shows you the **script**: the hook, every line and what is on screen. Change anything you like.
2. It animates the story and shows you the **silent picture**.
3. You record the voice on your phone, or make it with any voice tool, and drop the file in the story folder.
4. Claude fits every shot and caption to your voice, adds sound and music, and gives you the **video and a cover**.

You can also stop at step 2 and use it without a voice.

**Needs:** Claude Code, [Node 18+](https://nodejs.org), Python 3 with numpy, and [ffmpeg](https://ffmpeg.org). Claude checks these and asks before installing anything. A 50-second reel takes a few minutes to render on a recent laptop.

## What's inside

- **15 ready stick figure characters** and **14 blocky ones**: hare, tortoise, lion, mouse, fox, crow, boy, girl, king and more. Claude makes new ones by changing colours, ears, hair and clothes.
- **Day, night and sunset**, a forest track, a mountain, a ledge to sit on, fireworks, confetti, fireflies.
- **Voice matching**: it finds every phrase and word in your recording, so a character stops exactly when the voice says "but he stopped".
- **Sound effects made from scratch**, so there is nothing to download or credit.
- **Two complete stories** to learn from: [the starter](templates/starter) (3 shots) and [The Hare and the Tortoise](examples/hare-and-tortoise) (10 shots), each in both styles.

![Ten shots of The Hare and the Tortoise](docs/shots.jpg)

## Without Claude

```bash
git clone https://github.com/Yadavbalbir/animated-story-skill && cd animated-story-skill
npm install && npx playwright install chromium && pip install numpy
node scripts/story.mjs new my-story
node scripts/story.mjs render my-story stick-figure
```

That gives you `my-story/stick-figure.mp4` straight away. Then edit `my-story/story.json` and `my-story/stick-figure.js`. The guides in [references](references) explain both.

## For the AI agent

If the user asks you to install this skill:

1. Clone it into their personal skills folder (create `~/.claude/skills` if it is missing):

   ```
   git clone --depth 1 https://github.com/Yadavbalbir/animated-story-skill ~/.claude/skills/animated-story
   ```

   If the folder exists, update it instead: `git -C ~/.claude/skills/animated-story pull`. On Windows the folder is `%USERPROFILE%\.claude\skills\animated-story`.
2. Run `node ~/.claude/skills/animated-story/scripts/story.mjs doctor`. For anything missing, tell the user what it is and ask before installing: `npm install` and `npx playwright install chromium` inside that folder, `pip install numpy`, and ffmpeg from their usual package manager. `pip install stable-ts` is optional: it times captions to the exact word and downloads a speech model of about 140 MB on first use.
3. Tell them it is ready and that they only need to describe a story. If the skill does not show up, `/reload-skills`.

If the user gave you a story and this link without installing, clone it into the current folder and follow its `SKILL.md`.

## Good to know

- Works offline once installed. Nothing is uploaded, and no account or API key is needed.
- Use music you have the right to use. A well-known song inside the video can get it muted.
- Not affiliated with Minecraft. The blocky style draws its own textures and uses nothing from the game.

## Credits

The blocky renderer and the drawing helpers come from [claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills) by Artem Novitckii (MIT). Details in [THIRD_PARTY.md](THIRD_PARTY.md).

Made by [@sudoengineer.ai](https://instagram.com/sudoengineer.ai). MIT licence.
