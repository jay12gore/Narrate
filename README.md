# Narrate

Turn a written script into narration in your own voice, on your own computer. It is free and open source, with no subscription and no usage limits. After the first model download, your recordings and scripts stay on your machine.

Narrate is for English and runs on ordinary computers, with no graphics card needed. It is a small tool built on [Pocket TTS](https://github.com/kyutai-labs/pocket-tts), an open speech model from Kyutai.

## Demo

https://github.com/user-attachments/assets/8da2829b-630f-4595-99c7-debc4e37930f

*Turn the sound on. The voice in this demo is an AI copy of my own voice, made with Narrate.*

## What you need

- A Mac, Windows or Linux computer
- Python 3.11 or 3.12
- A free Hugging Face account, to download the Pocket TTS voice cloning model

## Install

**Check Python first:**

```bash
python3.11 --version
```

If the command isn't found, install Python 3.11 from [python.org](https://www.python.org/downloads/). On a Mac with Homebrew, you can run `brew install python@3.11` instead.

**Download Narrate.** On the [Narrate page](https://github.com/jay12gore/Narrate), click **Code**, then **Download ZIP**, and unzip it. If you use Git, you can run `git clone https://github.com/jay12gore/Narrate.git` instead.

**Open the project folder in a terminal.** On a Mac, open Terminal, type `cd ` with a space after it, drag the project folder into the window and press Enter.

**Install Narrate:**

```bash
python3.11 -m venv venv
source venv/bin/activate
pip install "pocket-tts[audio]" "tokenizers<1" pyworld-prebuilt
```

Then get access to the voice cloning model. You do this once:

1. Accept the terms at https://huggingface.co/kyutai/pocket-tts
2. Run `hf auth login` and paste an access token from your Hugging Face settings.

Don't share your token or upload it anywhere.

On Windows, use `py -3.11 --version` to check Python, and `py -3.11 -m venv venv` and `venv\Scripts\activate` for the first two install lines.

**Each time you open a new terminal**, go to the project folder and run `source venv/bin/activate` again. Your prompt should start with `(venv)`.

## Use the page

This is the easiest way. In the project folder, run:

```bash
source venv/bin/activate
python app.py
```

Your browser opens the Narrate page. Keep the terminal window open while you use it, and press Control + C there to stop.

1. **Add your voice.** Record it on the page, or choose a WAV, M4A or MP3 file. About 20-25 seconds of clear speech works best. You do this once.
2. **Write your script.** Adjust the speed, boldness and smoothness if you like.
3. **Create your narration.** Listen to it, redo any passage that doesn't sound right, then download it as a WAV file.

The page runs on your computer only. Other people can't open it, and it doesn't send your voice or script anywhere. Start it with `python app.py`, because it doesn't work if you double-click `page.html`.

The first narration is slow because it downloads the voice model.

### Write a script that reads well

Use plain text. Emojis, symbols and decorative text can make the voice break or skip words.

- **Remove emojis and symbols**, such as 🎙️, 🔒, 1️⃣ and →.
- **Replace decorative letters with normal ones.** Bold text copied from social media posts, such as 𝗡𝗮𝗿𝗿𝗮𝘁𝗲, is made of special symbols. Type it again as Narrate.
- **End every line with a full stop**, including items in a list. Otherwise the lines run together.
- **Leave a blank line between paragraphs** for a short pause.

| Instead of | Write |
|---|---|
| 🎙️ 𝗖𝗮𝗻 𝘆𝗼𝘂𝗿 𝗹𝗮𝗽𝘁𝗼𝗽 𝗹𝗲𝗮𝗿𝗻? | Can your laptop learn? |
| 1️⃣ Record your voice | First, record your voice. |
| 🔒 No subscription | No subscription. |

## Use the terminal

You can also create narrations with a command:

1. Record about 20-25 seconds of clean speech in a quiet room. Save it as `my_voice.wav`.
2. Write your script in `script.txt`, with a blank line between paragraphs.
3. Run:

```bash
python narrate.py script.txt --voice my_voice.wav
```

Your narration is saved as `narration.wav`. On a Mac, play it with `open narration.wav`. The first run is slow because it downloads the model, so start with two or three sentences.

### Mac tips for the terminal

**Voice Memos recordings** are saved as `.m4a`, and renaming the file doesn't convert it. Put the recording in the project folder as `my_voice.m4a`, then run:

```bash
afconvert my_voice.m4a my_voice.wav -f WAVE -d LEI16 -c 1
```

**TextEdit** doesn't save plain text by default. Choose **Format > Make Plain Text** before saving `script.txt`.

## If something goes wrong

| Problem | What to do |
|---|---|
| `python3.11: command not found` | Install Python 3.11, then open a new terminal |
| `Operation not permitted` on a Mac | macOS is blocking the terminal from that folder. Move the project out of Desktop, Documents or Downloads, for example into your home folder |
| `'Tokenizer' object has no attribute 'get_vocab_size'` | Run `pip install "tokenizers<1"` |
| The page says Narrate isn't running | Run `python app.py` in the project folder, then reload the page |
| The microphone is blocked | Allow it for the page in your browser, and for your browser in your computer's privacy settings. You can also choose a recording instead |
| `No module named ...` or `these parts are missing` | Run `source venv/bin/activate`, then try again |
| `Not found: my_voice.wav` or `script.txt` | Check that the file is in the project folder and the name matches exactly |
| The voice breaks or skips words | Remove emojis, symbols and decorative letters from the script |
| `The voice cloning model could not be downloaded` | Accept the model terms, then run `hf auth login` again |

## Terminal options

The page has controls for speed, boldness, smoothness and pitch. In the terminal, use these:

| Option | What it does |
|---|---|
| `--redo 3` | Generates chunk 3 again if you didn't like it |
| `--out intro.wav` | Saves under a different name |
| `--speed 1.1` | Speaks 10% faster. Use 0.7 to 1.5; 0.9 to 1.2 sounds most natural |
| `--bold 0.5` | Sounds louder and more expressive. Use 0 to 1; higher values move further from your real voice |
| `--smooth 0.5` | Softens a rough or raspy voice. Use 0 to 1; start at 0.3 to 0.5, because high values can sound dull |
| `--no-pitch-match` | Keeps the pitch the model produced |

You can combine them:

```bash
python narrate.py script.txt --voice my_voice.wav --speed 1.1 --bold 0.3
```

**Pitch matching** is automatic. A cloned voice can come out slightly deeper or higher than yours, so Narrate measures your recording and corrects the difference.

Speed, boldness, smoothness and pitch are applied at the end, so changing them doesn't generate the speech again. For a truly confident delivery, record your voice sample that way, because the model copies how you speak.

Finished chunks are kept in the `takes` folder, so editing one line regenerates only that chunk. Delete the folder to start fresh.

## How close will it sound?

Close, but not identical. Results vary from voice to voice, and accents can be less accurate. A clear recording in a quiet room, spoken the way you want the narration to sound, helps the most.

## Contributing

Help is welcome, including testing and feedback from people who don't write code. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Use it responsibly

- Clone only your own voice, or the voice of someone who has clearly agreed to it.
- Don't use it to impersonate, deceive or defraud anyone.
- Follow the AI labeling rules where you publish. Instagram and Facebook require a label on realistic AI voiceovers.
- Narrate does not add a watermark. Some places have rules about marking AI-generated audio, so check what applies to you.

## License

Narrate is open source under the [MIT License](LICENSE). You can use, change and share it, including in videos that earn money. Please keep the copyright notice in any copy.

## Credits

Speech generation is by Pocket TTS from Kyutai (code under MIT, model weights under CC-BY-4.0). The model is downloaded separately and keeps its own license and terms of use. Pitch detection is by PyWORLD (MIT).
