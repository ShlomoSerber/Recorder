# Status and open work

Keep this file current. A fresh Claude session reads it first (see `CLAUDE.md`).

## 2026-09-28 — v2.0.0: renamed to Recorder, moved to its own repo

History: built in a scratch session on 2026-09-25 as `grabadora` (Spanish names, v1.0.0
record-only, v1.1.0 with the transcription queue). The user wanted everything in English
and a proper project, so on 2026-09-28:

- Package `grabadora` → `recorder` (`Conflicts/Replaces: grabadora`, apt removes the old one).
- Binaries `grabadora`, `grabadora-transcribir` → `recorder`, `recorder-transcribe`.
- Paths: `~/Music/Grabadora` → `~/Music/Recorder` (moved by hand, it only had one recording);
  `~/.local/share/grabadora` → `~/.local/share/recorder` (old one was empty, can be deleted);
  config `~/.config/grabadora/modelo` → `~/.config/recorder/config` (`model=`, `language=`).
- New: `recorder-transcribe FILE…` queues files by hand; `install.sh` builds + installs from
  any directory; `tests/test_queue.py`.
- The old scratch copy lives in `~/Desktop/No memory/grabadora/`; superseded.

## Verified

- v1.1.0 logic (same code, Spanish names): pause/resume concat, back-to-back saves queue
  behind one worker, killing the worker group mid-job resumes the job, killing only the
  worker kills whisper (PDEATHSIG).
- Transcribed a real 34-minute meeting recorded with v1.0.0 using `large-v3-turbo`: 17 min
  (≈0.5× audio length), 3474 words, no repetition loops.
- v2.0.0 itself (English rename) is built but **not installed or run yet**; run
  `python3 tests/test_queue.py` and click through the window after `./install.sh`.

## Open / not verified

- The GTK window has not been clicked through end to end by a test (only its classes were
  driven from Python). After any UI change, open it and click Record → Pause → Resume → Save.
- No volume balance between mic and system audio. If one side is too loud or quiet, add a
  `volume=` filter per input before `amix`.
- Language is fixed per config, not per recording.
- Transcripts have no timestamps or speaker labels (whisper `txt` output). `srt`/`vtt` are one
  flag away; diarization would need another tool (e.g. pyannote).

## Gotchas

- Tests or manual checks that call `Recording.start_segment()` record the real mic and system
  audio. On 2026-09-25 a test captured a few seconds of a live Meet. Use `tests/test_queue.py`
  (no recording) and ask the user before anything that records.
- A GUI launched from the desktop may not have `~/.local/bin` in `PATH`; `whisper_bin()` falls
  back to it explicitly.
