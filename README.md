# Recorder

Minimal Linux desktop recorder for meetings (Teams, Meet, Zoom, anything that plays audio).
It records the microphone and the system audio into one mp3, then transcribes it locally
with Whisper so the text can be handed to Claude for a summary.

- **Record / Pause / Save.** Files land in `~/Music/Recorder/YYYY-MM-DD_HH-MM-SS.mp3`.
- **Automatic transcript.** Saving queues a background job; `…/same-name.txt` appears when done
  and a desktop notification fires. Nothing leaves the machine.
- **Safe state.** The queue lives on disk, one transcriber runs at a time, jobs survive app
  close, crashes and reboots, and a new recording can start while an old one transcribes.

## Install

```bash
~/Desktop/My\ Projects/recorder/install.sh
```

Builds `dist/recorder_<version>_all.deb`, installs it with apt (asks for sudo) and installs
`whisper-ctranslate2` with pipx if missing. Works from any directory. Replaces the old
`grabadora` package if present.

The first transcription downloads the model (~1.6 GB for `large-v3-turbo`).

## Use

- Open **Recorder** from the app menu, or run `recorder`.
- Transcribe any audio file by hand: `recorder-transcribe path/to/file.mp3`
  (the `.txt` is written next to it).

## Settings

`~/.config/recorder/config`, one `key=value` per line (environment variables win):

| Key | Env | Default | Notes |
|---|---|---|---|
| `model` | `RECORDER_MODEL` | `large-v3-turbo` | `large-v3` is ~5× slower here and hallucinated more in tests |
| `language` | `RECORDER_LANGUAGE` | `es` | Whisper language code |

## Files

| Path | What |
|---|---|
| `~/Music/Recorder/` | recordings and transcripts |
| `~/.local/share/recorder/queue/` | pending jobs (`<ns>.job` holds the mp3 path) |
| `~/.local/share/recorder/failed/` | failed jobs + `.log` with the reason |
| `~/.local/share/recorder/transcriber.log` | transcriber log |

## Develop

```bash
./build.sh                  # build the .deb only
python3 tests/test_queue.py # queue/state end-to-end test (no audio recording)
```

Recording obviously captures whatever is playing and the mic. Tell meeting participants.
