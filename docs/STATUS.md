# Status and open work

Keep this file current. A fresh Claude session reads it first (see `CLAUDE.md`).

## 2026-09-29 — v2.1.0: manual Transcribe button, Transcriptions tab, sticky notification

User request: transcription must not be automatic; after a meeting a Transcribe button with the
last recording preselected (or any other file); a loader so they know what is happening, in a
new tab of active transcriptions; a notification when it finishes.

- Save no longer queues. Record tab: file chooser (newest mp3 preselected, updated on save,
  audio/video filter) + Transcribe. Duplicate files already queued are refused.
- Transcriptions tab: running (spinner, % bar, elapsed, time left), queued, failed
  (Retry / Dismiss), done this session (Open). Tab label has a spinner and counts.
- Worker: real progress in `status.json` (see ARCHITECTURE), critical notification with Open.
- Verified: `tests/test_queue.py` passes (now also checks progress, `jobs()`, `dismiss()`).
  The window was clicked through on Claude's own ccdp display (`:103`, isolated XDG dirs, Record
  disabled): preselect, Transcribe, file chooser, queue behind a running job, progress bar,
  Dismiss, done rows. The notification Open path was checked with fake `notify-send`/`xdg-open`;
  a real notification on the user's desktop was not shown by Claude.
- Not verified: Record → Pause → Resume → Save with the new layout (needs recording; ask first).
- Pushed to `origin/main` (837c142). The user runs `install.sh` themselves; check with
  `dpkg -s recorder | grep Version` that 2.1.0 is installed before assuming it.

## 2026-09-28 — v2.0.0: renamed to Recorder, moved to its own repo

History: built in a scratch session on 2026-09-25 as `grabadora` (Spanish names, v1.0.0
record-only, v1.1.0 with the transcription queue). The user wanted everything in English
and a proper project, so on 2026-09-28:

- Package `grabadora` → `recorder` (`Conflicts/Replaces: grabadora`, apt removes the old one).
- Binaries `grabadora`, `grabadora-transcribir` → `recorder`, `recorder-transcribe`.
- Paths: `~/Music/Grabadora` → `~/Music/Recorder` (moved by hand, it only had one recording);
  `~/.local/share/grabadora` → `~/.local/share/recorder`;
  config `~/.config/grabadora/modelo` → `~/.config/recorder/config` (`model=`, `language=`).
- New: `recorder-transcribe FILE…` queues files by hand; `install.sh` builds + installs from
  any directory; `tests/test_queue.py`.
- The old scratch copy (`~/Desktop/No memory/grabadora/`) and `~/.local/share/grabadora` were deleted;
  recorder 2.0.0 is installed and apt removed `grabadora`.

## Verified

- v1.1.0 logic (same code, Spanish names): pause/resume concat, back-to-back saves queue
  behind one worker, killing the worker group mid-job resumes the job, killing only the
  worker kills whisper (PDEATHSIG).
- Transcribed a real 34-minute meeting recorded with v1.0.0 using `large-v3-turbo`: 17 min
  (≈0.5× audio length), 3474 words, no repetition loops.
- v2.0.0: `tests/test_queue.py` passes (all 5 scenarios, 3 min). Installed 2026-09-28; the
  window was not clicked through by Claude; the user installed it and uses it.

## Open / not verified

- Record → Pause → Resume → Save has not been clicked by Claude (it records). After any UI
  change to recording, ask the user before trying it.
- No Cancel for a queued or running transcription yet.
- No volume balance between mic and system audio. If one side is too loud or quiet, add a
  `volume=` filter per input before `amix`.
- Language is fixed per config, not per recording.
- Transcripts have no timestamps or speaker labels (whisper `txt` output). `srt`/`vtt` are one
  flag away; diarization would need another tool (e.g. pyannote).

## Gotchas

- GUI checks: run the window on Claude's ccdp display (`list_surfaces`/`new_display`, then
  `DISPLAY=:NNN`), never on the user's screen. Load the app from `pkg/usr/bin` with isolated
  `XDG_DATA_HOME`/`XDG_CONFIG_HOME` and a patched `music_dir`, and disable the Record button.
- `pkill -f <script>` inside a Bash call also kills that Bash call (its command line matches).

- Tests or manual checks that call `Recording.start_segment()` record the real mic and system
  audio. On 2026-09-25 a test captured a few seconds of a live Meet. Use `tests/test_queue.py`
  (no recording) and ask the user before anything that records.
- A GUI launched from the desktop may not have `~/.local/bin` in `PATH`; `whisper_bin()` falls
  back to it explicitly.
