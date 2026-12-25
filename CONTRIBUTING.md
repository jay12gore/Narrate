# Contributing to Narrate

Thanks for your interest in Narrate. You don't have to write code to help: testing, listening and improving the instructions are just as useful.

## Protect people's voices

A voice recording can be used to clone the person speaking, so please follow these rules:

- **Don't upload voice recordings** to issues, pull requests or discussions. That includes your own voice, cloned audio and the `takes` folder.
- **Clone only your own voice**, or the voice of someone who has clearly agreed to it.
- **Don't share your Hugging Face token.** Check error messages and screenshots before you post them.

Contributions that make it easier to copy someone's voice without their consent won't be accepted.

## Ways to help

| You want to | What would help |
|---|---|
| **Test** | Try Narrate on Windows, Linux or a different Mac, and report what worked and what didn't |
| **Listen** | Clone your own voice and tell us how close it sounds: the tone, accent, pitch and rhythm |
| **Write** | Fix or simplify any step in the README that confused you |
| **Code** | Fix a bug, or pick up one of the goals below |

## Current goals

- A closer voice match, especially accent and rhythm
- More natural speed and boldness controls
- Tested instructions for Windows and Linux
- Easier installation, for people who don't use a terminal
- Testing the page in Safari, Firefox and Edge

### Training our own model

Narrate uses Pocket TTS by Kyutai today. Training a model for a closer match is a future goal, and it's at the planning stage.

**Please don't send voice recordings for training.** If we ever need them, we'll first publish how they would be used, stored and released, and ask each person for written consent. For now, the most useful help is experience with training speech models, or knowledge of openly licensed English speech datasets.

## Report a problem

Open an issue and include:

1. Your computer and system, such as "MacBook Pro Apple M4 Pro, macOS 26"
2. Your Python version, from `python --version`, and your browser if the problem is on the page
3. The command you ran
4. The last few lines of the error, with any token or private details removed
5. What you expected to happen

If the problem is how the voice sounds, describe it in words instead of attaching audio.

## Set up the project

You need Python 3.11 or 3.12. Run:

```bash
git clone https://github.com/jay12gore/Narrate.git
cd Narrate
python3.11 -m venv venv
source venv/bin/activate
pip install "pocket-tts[audio]" "tokenizers<1" pyworld-prebuilt
```

Follow the README to get access to the voice cloning model.

## Make a change

1. For anything bigger than a small fix, open an issue first so we can agree on the approach.
2. Create a branch: `git checkout -b short-description`
3. Keep each pull request to one change.
4. Update the README if you change how something works.
5. Test it using the checklist below.
6. Click **Fork** on the [Narrate page](https://github.com/jay12gore/Narrate), then push your branch to your fork:

   ```bash
   git remote add fork https://github.com/YOUR-USERNAME/Narrate.git
   git push fork short-description
   ```

7. Open a pull request that says what changed, why, and which system you tested on.

### Review and merging

Every pull request is reviewed and merged by the maintainer, Jayesh Gore (Jay). You may be asked for changes first, and not every pull request will be accepted.

### Test checklist

There are no automated tests yet, so please check by hand:

- [ ] A new script with two paragraphs creates a narration that plays correctly
- [ ] Running it again without changes reuses the finished parts
- [ ] Editing one paragraph regenerates only the parts that changed
- [ ] `--redo 1` regenerates only the first part
- [ ] `--speed 1.1` and `--bold 0.5` change the sound without regenerating the speech
- [ ] A missing file gives a clear message
- [ ] No recordings, tokens, `takes`, `app_data` or `venv` folders are in your commit

If you changed the page, also check that:

- [ ] Recording a voice and choosing a file both work
- [ ] Creating, playing, redoing and downloading a narration all work
- [ ] It still works in a narrow window, and with the keyboard only

### What each file does

| File | What it does |
|---|---|
| `narrate.py` | Creates the narration. It also runs as a terminal command |
| `app.py` | Runs the page on the user's own computer |
| `page.html` | The page itself: design, controls and recording |

### Code guidelines

- Keep it simple. Narrate should stay small enough to read in one sitting.
- Keep everything on the user's computer. Don't add anything that uploads scripts or recordings, or that loads fonts, scripts or images from other websites.
- Add a new dependency only when it's really needed, and check that it has a permissive license, such as MIT, BSD or Apache 2.0. GPL-licensed packages don't fit this project.
- Write messages that someone who isn't a programmer can understand.

## Be kind

Assume good intentions, explain your reasoning and help newcomers. Harassment isn't welcome here.

## License

By contributing, you agree that your contribution is released under the [MIT License](LICENSE), the same as this project.
