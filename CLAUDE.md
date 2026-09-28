# Recorder — harness notes

Start here, in this order: `docs/STATUS.md` (what is done, what is open, gotchas),
`docs/ARCHITECTURE.md` (why it is built this way), then `README.md` for user-facing behavior.
Update `docs/STATUS.md` whenever you finish or discover something; the next session relies on it.

## Layout

| Path | What |
|---|---|
| `pkg/usr/bin/recorder` | GTK3 app: `Recording` (ffmpeg segments), `Transcriber` (queue client), `Window` |
| `pkg/usr/bin/recorder-transcribe` | queue worker; also `recorder-transcribe FILE…` by hand |
| `pkg/DEBIAN/control` | package metadata; **the version lives only here** |
| `build.sh` / `install.sh` | build `dist/*.deb` / build + `sudo apt install` + pipx whisper |
| `tests/test_queue.py` | end-to-end queue test, isolated XDG dirs, never records audio |

## This host

| Thing | Value |
|---|---|
| CPU / GPU | Ryzen 7 5700U, 8 cores; Radeon iGPU unusable for Whisper (no ROCm) → CPU, int8 |
| Audio | PipeWire with pipewire-pulse; ffmpeg `-f pulse` |
| Whisper | `whisper-ctranslate2` via pipx in `~/.local/bin`; models in `~/.cache/huggingface/hub` (large-v3 and large-v3-turbo downloaded) |
| Remote | `git@github.com:ShlomoSerber/Recorder.git` (`origin`) |

The user writes in Spanish (voseo) and prefers autonomy: do the work, confirm only before
destructive or outward-facing actions (pushing, deleting recordings or transcripts).

## Invariants

1. **Never lose a recording or a job.** Anything the user saved must end up as an mp3 in
   `~/Music/Recorder` and, eventually, a `.txt` or an entry in `failed/`. Writes are atomic
   (`.part` / `.tmp` + rename). Do not add in-memory-only state that matters.
2. **One whisper at a time**, enforced by the blocking `flock`, not by the GUI.
3. **Workers outlive the GUI** (`start_new_session`) and whisper dies with its worker (PDEATHSIG).
4. **Do not record audio in tests or checks without asking.** The user may be in a meeting.
   Transcription tests are fine; they run at `nice 19`.
5. **Everything in English**: code, comments, UI, file and package names, docs.

Conventions: Python stdlib + PyGObject only in the package; shell scripts `set -euo pipefail`;
bump `Version:` in `pkg/DEBIAN/control` for every change the user installs.

Useful commands:
```
./install.sh                         # build + install (asks for sudo)
python3 tests/test_queue.py          # ~3-5 min, CPU heavy but low priority
tail -f ~/.local/share/recorder/transcriber.log
ls ~/.local/share/recorder/{queue,failed}
```
