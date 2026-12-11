# Status and open work

Keep this file current. A fresh Claude session reads it first (see `CLAUDE.md`). It describes the project as it is now; git history keeps how it got here.

## Current state

Version 2.1.0, installed on the user's machine with `install.sh`. Check `dpkg -s recorder | grep Version` before assuming a newer build is installed; the user runs `install.sh` themselves.

- Record tab: record, pause, resume, save. Saving does not queue a transcription. A file chooser (newest mp3 preselected, updated on save, audio/video filter) and a Transcribe button queue one by hand. Files already queued are refused.
- Transcriptions tab: running (spinner, % bar, elapsed, time left), queued, failed (Retry / Dismiss), done this session (Open). The tab label shows a spinner and counts.
- Worker: real progress in `status.json` (see `docs/ARCHITECTURE.md`); a critical notification with Open when a job finishes.
- `recorder-transcribe FILE…` queues files from the command line.
- Config in `~/.config/recorder/config` (`model=`, `language=`); recordings in `~/Music/Recorder`; state in `~/.local/share/recorder`.

## Verified

- `tests/test_queue.py` passes: queue, progress, `jobs()`, `dismiss()`.
- The window was clicked through on Claude's ccdp display with Record disabled: preselect, Transcribe, file chooser, queueing behind a running job, progress bar, Dismiss, done rows.
- The notification Open path, with fake `notify-send`/`xdg-open`. A real notification on the user's desktop was not shown by Claude.
- Recording logic: pause/resume concat; back-to-back saves queue behind one worker; killing the worker group mid-job resumes the job; killing only the worker kills whisper (PDEATHSIG).
- A real 34-minute meeting with `large-v3-turbo`: 17 min (≈0.5× audio length), 3474 words, no repetition loops.

## Open / not verified

- Record → Pause → Resume → Save has not been clicked by Claude with the current layout (it records). After any UI change to recording, ask the user before trying it.
- No Cancel for a queued or running transcription.
- No volume balance between mic and system audio. If one side is too loud or quiet, add a `volume=` filter per input before `amix`.
- Language is fixed per config, not per recording.
- Transcripts have no timestamps or speaker labels (whisper `txt` output). `srt`/`vtt` are one flag away; diarization would need another tool (e.g. pyannote).

## Gotchas

- GUI checks: run the window on Claude's ccdp display (`list_surfaces`/`new_display`, then `DISPLAY=:NNN`), never on the user's screen. Load the app from `pkg/usr/bin` with isolated `XDG_DATA_HOME`/`XDG_CONFIG_HOME` and a patched `music_dir`, and disable the Record button.
- `pkill -f <script>` inside a Bash call also kills that Bash call (its command line matches).
- Tests or manual checks that call `Recording.start_segment()` record the real mic and system audio, including a live call. Use `tests/test_queue.py` (no recording) and ask the user before anything that records.
- A GUI launched from the desktop may not have `~/.local/bin` in `PATH`; `whisper_bin()` falls back to it explicitly.
