"""Local compatibility adapter. No source or environment rewrites."""

import json
import logging
import re
import urllib.request
from dataclasses import replace
from pathlib import Path

from hermes_constants import get_hermes_home
from speech.voice import live as native
from speech.voice import live_engines as eng
from speech.voice import live_policy as policy
from speech.voice.live import (
    _SDP_ANSWER_LIMIT,
    _chatgpt_voice,
    codex_cloudflare_headers,
    open_credentialed_url,
)

from . import bridge

logger = logging.getLogger("alex_voice")
HOME = Path(__file__).resolve().parents[2]


def _alex_native(live):
    home = get_hermes_home()
    return (
        home.name == "alex"
        and home.resolve() == HOME
        and (home / ".native-coach").is_file()
        and live.get("model") == "gpt-live-1.2"
        and live.get("auth") == "subscription"
    )


def _alex_session(live):
    from agent.prompt_builder import load_soul_md

    soul = (
        (load_soul_md(home_override=get_hermes_home()) or "")
        .split("## Hermes chat only")[0]
        .strip()
    )
    if (
        not soul.startswith("You are Alex")
        or "Silent review cues" not in soul
        or len(soul) > 5000
    ):
        raise RuntimeError("Alex teaching context missing")
    text = (
        soul
        + "\n"
        + str(live.get("instructions") or "")
        + (
            "\nCoach directly in English. For explicit save or progress requests delegate to Hermes. "
            "Do not promise a full transcript. Never speak first on silence."
        )
    )
    return {
        "model": live["model"],
        "audio": {"output": {"voice": _chatgpt_voice(live)}},
        "speech_eagerness": "low",
        "delegation": {"type": "client"},
        "input": [
            {
                "type": "message",
                "role": "developer",
                "content": [{"type": "input_text", "text": text}],
            }
        ],
    }


def _alex_save_excerpt(home, context):
    import hashlib
    import json
    import os
    import tempfile
    import time

    if home.name != "alex" or not (home / ".native-coach").is_file():
        return ""
    turns = []
    for line in context[-6000:].splitlines():
        role, _, text = line.partition(": ")
        if role in ("User", "Voice assistant") and text.strip():
            turns.append(["user" if role == "User" else "assistant", text.strip(), 0])
    if (
        not turns
        or turns[-1][0] != "user"
        or not re.fullmatch(
            r"(?:(?:hey )?(?:alex|hermes)[, .!]+)?(?:please )?save (?:this|the|my) (?:practice|lesson|session)(?:[, ]+please)?[.!? ]*",
            turns[-1][1],
            re.I,
        )
    ):
        return ""
    turns.pop()
    if not any(r == "user" for r, _, _ in turns):
        return "No practice excerpt was received. Do not claim a save."
    payload = json.dumps(turns, ensure_ascii=False)
    root = home / "v2" / "inbox"
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    dest = root / (hashlib.sha256(payload.encode()).hexdigest() + ".json")
    if not dest.exists():
        with tempfile.NamedTemporaryFile(mode="w", dir=root, delete=False) as tmp:
            json.dump(dict(end=time.time(), turns=turns), tmp)
        os.replace(tmp.name, dest)
    return "Recent excerpt queued for review, not the full call. Confirm only that. No further tool action."


def connect(sdp_offer, live):
    if not sdp_offer.startswith("v=0"):
        raise ValueError("Missing WebRTC offer")
    cred = native._chatgpt_sign_in(False)
    if not cred or cred.base_url.rstrip("/") != "https://chatgpt.com/backend-api/codex":
        raise RuntimeError("Alex requires the ChatGPT subscription endpoint")
    timeout_s = native.SESSION_REQUEST_TIMEOUT_S
    try:
        body = {
            "session": _alex_session(live),
            "transport": {"type": "webrtc", "sdp": sdp_offer},
        }
        req = urllib.request.Request(
            f"{cred.base_url}/live/sessions",
            method="POST",
            data=json.dumps(body).encode(),
            headers={
                **codex_cloudflare_headers(cred.bearer, base_url=cred.base_url),
                "Authorization": f"Bearer {cred.bearer}",
                "Content-Type": "application/json",
            },
        )
        with open_credentialed_url(req, timeout=timeout_s) as resp:
            reply = json.loads(resp.read(_SDP_ANSWER_LIMIT + 1))
        answer = reply.get("transport", {}).get("sdp", "")
        if not answer.startswith("v=0") or not reply.get("session", {}).get("id"):
            raise RuntimeError("Alex: invalid Live session answer")
        logger.info("alex_native GA subscription model=1.2 pace=low history=off")
        return {
            "session": {"id": reply["session"]["id"]},
            "transport": {"type": "webrtc", "sdp": answer},
        }
    except OSError as exc:
        raise RuntimeError(
            "Alex voice connection failed: " + type(exc).__name__
        ) from None


def register(ctx):
    if HOME.name != "alex" or get_hermes_home().resolve() != HOME:
        raise RuntimeError("Alex profile only")
    old = eng.LIVE_ENGINES["gpt-live"]
    previous = policy.voice_live_turn_note
    if getattr(old.status, "_alex_voice", False):
        raise RuntimeError("Alex adapter already loaded")

    def status(voice):
        info = old.status(voice)
        cfg = native._live_section(voice)
        if _alex_native(cfg):
            return {**info, "model": cfg["model"]}
        return info

    status._alex_voice = True

    def create(req, voice):
        cfg = native._live_section(voice)
        if not _alex_native(cfg):
            return old.create_session(req, voice)
        if (HOME / "v2/voice/enabled").is_file():
            try:
                return bridge.start(HOME, req.sdp, lambda offer: connect(offer, cfg))
            except (OSError, ValueError) as exc:
                logger.error("Alex bridge failed: %s", type(exc).__name__)
                raise RuntimeError(
                    "Voice bridge failed; switch profile to direct mode"
                ) from None
        return connect(req.sdp, cfg)

    def note(context=""):
        if get_hermes_home().resolve() == HOME:
            if bridge.active(HOME):
                return previous(context)
            try:
                notice = _alex_save_excerpt(HOME, context)
            except OSError:
                notice = "Excerpt save failed. Do not claim a save."
            if notice:
                return policy.VOICE_LIVE_TURN_NOTE + "\n" + notice
        return previous(context)

    adapter = replace(old, status=status, create_session=create)

    def undo():
        if eng.LIVE_ENGINES.get("gpt-live") is adapter:
            eng.LIVE_ENGINES["gpt-live"] = old
        if policy.voice_live_turn_note is note:
            policy.voice_live_turn_note = previous

    ctx.on_unload(undo)
    eng.LIVE_ENGINES["gpt-live"] = adapter
    policy.voice_live_turn_note = note
    logger.info("alex_voice adapter loaded")
    import os
    import time

    try:
        stamp = HOME / "runtime" / ("alex-voice-%d.json" % os.getpid())
        if "gateway" in __import__("sys").argv:
            stamp.write_text(
                json.dumps(
                    {
                        "bridge_version": "2.0.0",
                        "pid": os.getpid(),
                        "loaded": time.time(),
                        "engine": eng.LIVE_ENGINES["gpt-live"] is adapter,
                        "save": policy.voice_live_turn_note is note,
                    }
                )
            )
            ctx.on_unload(lambda: stamp.unlink(missing_ok=True))
    except OSError:
        logger.warning("Alex voice load marker unavailable")
