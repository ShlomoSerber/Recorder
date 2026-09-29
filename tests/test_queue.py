#!/usr/bin/env python3
"""End-to-end test of the transcription queue, isolated from the real one.

Runs the scripts from pkg/usr/bin (not the installed ones) with temporary
XDG_DATA_HOME / XDG_CONFIG_HOME. It never records audio: it uses a public-domain
Spanish LibriVox clip cached in tests/.cache/. Takes a few minutes on CPU.

    python3 tests/test_queue.py
"""
import importlib.machinery
import importlib.util
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "pkg", "usr", "bin")
CACHE = os.path.join(ROOT, "tests", ".cache")
SAMPLE_URL = "https://archive.org/download/tiemposdificiles_2411_librivox/tiemposdificiles_01_dickens_64kb.mp3"


def sample_clip():
    os.makedirs(CACHE, exist_ok=True)
    clip = os.path.join(CACHE, "clip30s.mp3")
    if not os.path.exists(clip):
        full = os.path.join(CACHE, "chapter.mp3")
        urllib.request.urlretrieve(SAMPLE_URL, full)
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                        "-ss", "120", "-t", "30", "-i", full, "-ac", "1", clip], check=True)
        os.remove(full)
    return clip


def load_app():
    sys.dont_write_bytecode = True  # no __pycache__ inside pkg/
    loader = importlib.machinery.SourceFileLoader("recorder_app", os.path.join(BIN, "recorder"))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader("recorder_app", loader))
    loader.exec_module(mod)
    return mod


def wait_for(cond, timeout, what):
    end = time.time() + timeout
    while time.time() < end:
        if cond():
            return
        time.sleep(0.5)
    raise AssertionError(f"timeout waiting for {what}")


def main():
    clip = sample_clip()
    tmp = tempfile.mkdtemp(prefix="recorder-test-")
    os.environ["XDG_DATA_HOME"] = os.path.join(tmp, "data")
    os.environ["XDG_CONFIG_HOME"] = os.path.join(tmp, "config")
    os.environ["PATH"] = BIN + os.pathsep + os.environ["PATH"]
    os.environ["RECORDER_NOTIFY"] = "0"  # critical notifications would pile up on the desktop
    music = os.path.join(tmp, "music")
    os.makedirs(music)

    app = load_app()  # reads XDG_DATA_HOME at import time
    app.music_dir = lambda: music
    t = app.Transcriber()

    def files(i):
        return os.path.join(music, f"a{i}.mp3"), os.path.join(music, f"a{i}.txt")

    try:
        print("1. three saves back to back: one transcriber at a time, all finish")
        for i in (1, 2, 3):
            shutil.copy(clip, files(i)[0])
            t.enqueue(files(i)[0])
        wait_for(t.current, 60, "a transcriber to start")
        running = subprocess.run(["pgrep", "-f", "whisper-ctranslate2 " + music],
                                 capture_output=True, text=True).stdout.split()
        assert len(running) == 1, f"expected 1 whisper, got {running}"
        assert 29 < t.current()["duration"] < 31, t.current()
        wait_for(lambda: (c := t.current()) and c["position"] > 0, 120, "progress from whisper")
        assert [j["state"] for j in t.jobs()] == ["running", "queued", "queued"], t.jobs()
        assert t.is_queued(files(3)[0])

        print("2. kill the transcriber's process group mid-job: another one resumes it")
        wait_for(lambda: (c := t.current()) and c["file"].endswith("a2.mp3"), 300, "job a2")
        os.killpg(os.getpgid(t.current()["pid"]), signal.SIGKILL)
        assert not os.path.exists(files(2)[1]), "a2.txt must not exist after the kill"
        wait_for(lambda: (c := t.current()) and c["file"].endswith("a2.mp3"), 30, "a2 resumed")

        wait_for(lambda: t.pending() == 0, 600, "the queue to drain")
        for i in (1, 2, 3):
            text = open(files(i)[1]).read()
            assert len(text.split()) > 20, f"a{i}.txt looks empty: {text!r}"
            assert not os.path.exists(files(i)[1] + ".part")
        assert not os.path.exists(app.STATUS)

        print("3. kill only the python worker: whisper dies with it, the job stays queued")
        shutil.copy(clip, files(4)[0])
        t.enqueue(files(4)[0])
        wait_for(lambda: t.current(), 30, "job a4")
        pid = t.current()["pid"]
        wait_for(lambda: subprocess.run(["pgrep", "-P", str(pid)], capture_output=True).returncode == 0,
                 30, "whisper child")
        os.kill(pid, signal.SIGKILL)
        wait_for(lambda: subprocess.run(["pgrep", "-f", "whisper-ctranslate2 " + music],
                                        capture_output=True).returncode != 0, 10, "whisper to die")
        assert t.pending() == 1

        print("4. missing audio file: job moves to failed/ and the queue keeps going")
        with open(os.path.join(app.QUEUE, "0.job"), "w") as f:
            f.write(os.path.join(music, "gone.mp3") + "\n")
        subprocess.run(["recorder-transcribe"], check=True, capture_output=True)
        assert t.pending() == 0
        assert t.failed() == 1
        failed = [j for j in t.jobs() if j["state"] == "failed"]
        assert failed[0]["file"].endswith("gone.mp3") and "no longer exists" in failed[0]["reason"]
        t.dismiss(failed[0]["key"])
        assert t.failed() == 0 and not os.listdir(app.FAILED)
        assert os.path.exists(files(4)[1])

        print("5. manual use: recorder-transcribe FILE")
        shutil.copy(clip, files(5)[0])
        subprocess.run(["recorder-transcribe", files(5)[0]], check=True, capture_output=True)
        assert os.path.exists(files(5)[1])

        print("OK")
    finally:
        for c in t.children:
            if c.poll() is None:
                os.killpg(c.pid, signal.SIGKILL)
        subprocess.run(["pkill", "-9", "-f", "whisper-ctranslate2 " + music])
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
