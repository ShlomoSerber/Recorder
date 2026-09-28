# Architecture

Two Python scripts (stdlib + PyGObject), packaged as an `Architecture: all` .deb.

```
recorder (GTK3 window)                     recorder-transcribe (detached process)
  Recording ── ffmpeg per segment            flock(transcriber.lock)   ← one at a time
     pause = close segment                   while queue/*.job:
     save  = concat segments → mp3             status.json {pid, file, started}
  Transcriber                                   nice/ionice whisper-ctranslate2 → work/
     enqueue: queue/<ns>.job (atomic)           move txt → <mp3>.txt.part → rename
     launch worker (start_new_session)          delete job  | on error → failed/
     summary() reads queue + status.json      notify-send
```

## Recording

- Inputs: default source (mic) and `<default sink>.monitor` (system audio) via ffmpeg's `pulse`
  demuxer, which works on PipeWire through pipewire-pulse. Both are resolved with `pactl`
  at every segment start, so pausing and resuming picks up a device change.
- Mixed with `amix normalize=0` (no halving of volume), mono, 44.1 kHz, 96 kbit/s mp3.
- **Pause does not SIGSTOP ffmpeg.** A stopped pulse client overflows and the resume is
  unpredictable. Instead each pause ends a segment (`q` on stdin) and resume starts a new one.
  Save concatenates with the concat demuxer (`-c copy`).
- Save writes `<name>.mp3.part` then renames. If concat fails the segments stay in `/tmp/recorder-*`
  and the path is shown. Each recording gets its own `Recording` object and temp dir, so a
  failed save never mixes into the next recording.
- If ffmpeg dies mid-recording (device gone), the window switches to paused and keeps the segments.
- Closing the window while recording or paused saves and queues.

## Transcription

- The queue is on disk so nothing lives only in the GUI's memory. Job files are written to
  `.tmp` and renamed, so a worker never reads a half-written job.
- Workers take a **blocking** `flock`. The app launches one per save and one at startup when
  jobs are pending; extra workers just wait and then find an empty queue. A non-blocking
  lock would race: worker A sees an empty queue, B fails the lock and exits, the job is orphaned.
- Workers run in their own session (`start_new_session`) so closing the app does not kill them.
  whisper gets `PR_SET_PDEATHSIG=SIGKILL` so killing only the worker never leaves an orphan
  whisper running in parallel with the next worker.
- A killed job stays in `queue/` and is retried by the next worker (next save or next app start).
- Output is atomic: whisper writes into `work/`, the txt is moved to `<mp3>.txt.part` next to
  the audio and renamed. A `.txt` either is complete or does not exist.
- Low priority (`nice 19`, `ionice idle`) so a transcription does not disturb a live call.
- `--vad_filter True` skips silence: faster, and fewer hallucinations on silent stretches.

## Model choice (measured 2026-09-25, Ryzen 7 5700U, CPU only, int8)

| Model | 2 min of Spanish speech | RAM | Notes |
|---|---|---|---|
| `large-v3` | 6 min 48 s (3.4× audio length) | 5.2 GB | invented a phrase with a Russian word, dropped the ending |
| `large-v3-turbo` | 1 min 17 s (0.64×) | 1.7 GB | correct in those spots; default |

The Radeon iGPU (Lucienne) is not supported by ROCm, so everything runs on CPU.
`openai-whisper` (the reference implementation) was not used: large-v3 needs ~10 GB RAM there.
