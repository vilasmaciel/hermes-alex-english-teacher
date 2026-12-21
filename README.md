# Alex · English conversation teacher for Hermes

**Project direction:** See the [product specification and release gates](SPEC.md). This repository is the source of truth for future changes. The installation instructions below describe the experimental prototype, not the target architecture.

An experimental, profile-scoped GPT-Live voice plugin for a **dedicated** `alex` profile. Uses the existing ChatGPT subscription sign-in and the Hermes voice client. No separate API-key fallback. Tested against Hermes Agent 1.0.8 on Linux with Python 3.14. This is not an official integration. The voice registry and subscription transport are internal interfaces and can change.

## What it does

- Loads a short teacher persona from the profile's `SOUL.md` instead of replaying chat history. Selects GPT-Live 1.2 with low speech eagerness and the configured voice.
- Direct mode connects the client to the provider. A delegated “Save this lesson” can save the available recent excerpt if the client supplies labeled context. This is not a full transcript.
- Optional bridge mode terminates two WebRTC connections, relays audio and control messages and assembles timestamped transcript fragments by speaker. A separate process receives no provider credentials. Audio is processed in memory, not recorded by the plugin.
- The plugin writes data for downstream review. It does not ship a learner profile, a grading service, previous conversations, a dashboard or a scheduled evaluator.

## Installation

Use a new local profile, or back up an existing one first. Install the plugin as a real directory, not a symlink. Start in the repository root. The following assumes the default Hermes home and an existing `alex` profile with ChatGPT voice access. Do not overwrite another plugin or an existing persona.

```sh
P="$HOME/.hermes/profiles/alex"
D="$P/plugins/alex-voice"
mkdir -p "$P/plugins"
mkdir "$D" && cp __init__.py bridge.py relay.py plugin.yaml "$D/"
# On a fresh profile only, review the example and replace the default persona manually.
# SOUL.md must begin with 'You are Alex' and contain 'Silent review cues'.
touch "$P/.native-coach"
hermes -p alex config set voice.voice_chat_mode gpt-live
hermes -p alex config set voice.gpt_live.auth subscription
hermes -p alex config set voice.gpt_live.voice breeze
hermes -p alex config set voice.gpt_live.model gpt-live-1.2
hermes -p alex config set voice.greeting false
hermes -p alex plugins enable alex-voice
hermes -p alex plugins show alex-voice
```

Keep the voice persona under 5,000 characters. Content after `## Hermes chat only` is not seeded. If the gateway has not picked up the plugin, restart it from an external shell. Speak first.

## Optional transcript mode

Only enable with the informed consent of participants. The client must reach the host's private IPv4 ICE candidates over UDP (LAN or private VPN). No TURN server is provided. One concurrent bridged call per profile, two-hour limit. The relay adds latency. If setup fails, end the call, disable the bridge and reconnect. Do not expose public ports.

```sh
umask 077
mkdir -p "$P/v2/voice"
python3 -m venv "$P/v2/voice/env"
"$P/v2/voice/env/bin/python" -m pip install -r requirements.txt
"$P/v2/voice/env/bin/python" tests/loopback.py
touch "$P/v2/voice/enabled"
```

To return to direct mode, remove only the `enabled` marker before the next call. Use `hermes -p alex plugins disable alex-voice` to unload the plugin. No edits to Hermes core are needed.

## Data and limitations

Completed calls: `v2/voice/calls/<random-id>.json` under the profile. `turns` contains `[role, text, received_at]` triples; timestamps are approximate Unix seconds, not exact speech timing. Incomplete `.partial` snapshots may remain after a crash. Direct excerpts go to `v2/inbox/`. Files contain private plaintext; keep them access-restricted, apply your own retention policy, and never commit them. Only text delivered by the provider can be saved. Disconnects, overlapping speech and transcription errors can affect completeness. The local loopback test uses synthetic text, no account and no provider requests. It does not test a real phone or mobile network.
