"""Start a relay without sharing process environment or provider credentials."""

import fcntl
import json
import select
import subprocess
import threading
from pathlib import Path


def start(home, offer, open_session):
    root = home / "v2" / "voice"
    lock = (root / "active.lock").open("a")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock.close()
        raise RuntimeError("Another practice session is still active") from None
    try:
        child = subprocess.Popen(
            [
                str(root / "env/bin/python"),
                "-I",
                str(Path(__file__).with_name("relay.py")),
                str(root / "calls"),
            ],
            cwd=root,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env={"LANG": "C.UTF-8"},
            pass_fds=(lock.fileno(),),
            start_new_session=True,
        )
    finally:
        lock.close()

    def exchange(sdp):
        data = json.dumps(sdp).encode() + b"\n"
        if len(data) > 500000:
            raise ValueError("SDP offer too large")
        child.stdin.write(data)
        child.stdin.flush()
        if not select.select([child.stdout], [], [], 9)[0]:
            raise TimeoutError("Voice relay timeout")
        answer = json.loads(child.stdout.readline(524288))
        if not isinstance(answer, str) or not answer.startswith("v=0"):
            raise ValueError("Invalid relay answer")
        return answer

    try:
        local = exchange(offer)
        result = open_session(local)
        result["transport"]["sdp"] = exchange(result["transport"]["sdp"])
    except Exception:
        child.kill()
        child.wait()
        raise
    finally:
        child.stdin.close()
        child.stdout.close()
    threading.Thread(target=child.wait, daemon=True, name="alex-voice-reap").start()
    return result


def active(home):
    root = home / "v2" / "voice"
    if not (root / "active.lock").exists():
        return False
    with (root / "active.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    return False
