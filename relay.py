"""One short-lived, credential-free WebRTC bridge per live practice session."""

import asyncio
import ipaddress
import json
import os
import signal
import sys
import tempfile
import time
import uuid
from pathlib import Path

from aiortc import (
    AudioStreamTrack,
    RTCConfiguration,
    RTCPeerConnection,
    RTCSessionDescription,
)


class Forward(AudioStreamTrack):
    def __init__(self):
        super().__init__()
        self.source = asyncio.get_running_loop().create_future()

    async def recv(self):
        return await (await self.source).recv()


class Transcript:
    def __init__(self, path):
        self.path = path
        self.turns = []
        self.started = time.time()
        self.last = self.started
        self.size = 0
        self.dirty = False

    def delta(self, event):
        role = {
            "session.input_transcript.delta": "user",
            "session.output_transcript.delta": "assistant",
        }.get(event.get("type"))
        text = event.get("delta")
        if not role or not isinstance(text, str) or not text:
            return
        self.size += len(text)
        if self.size > 500000:
            raise ValueError("Transcript size limit")
        now = time.time()
        if self.turns and self.turns[-1][0] == role and now - self.last < 3:
            self.turns[-1][1] += text
        else:
            self.turns.append([role, text, now])
        self.last = now
        self.dirty = True

    def flush(self, final=False):
        if not self.turns or not (final or self.dirty):
            return
        data = {
            "start": self.started,
            "end": self.last,
            "turns": self.turns,
            "source": "voice-bridge",
            "final": final,
        }
        with tempfile.NamedTemporaryFile(
            mode="w", dir=self.path.parent, delete=False
        ) as f:
            json.dump(data, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(f.name, self.path if final else self.path.with_suffix(".partial"))
        if final:
            self.path.with_suffix(".partial").unlink(missing_ok=True)
        self.dirty = False


def clean_offer(sdp):
    # Let the authenticated client initiate ICE. Don't dial arbitrary candidate addresses.
    if (
        not sdp.startswith("v=0")
        or "m=audio " not in sdp
        or "m=application " not in sdp
        or "m=video " in sdp
    ):
        raise ValueError("Audio and data required")
    return (
        "\r\n".join(
            l
            for l in sdp.splitlines()
            if not l.startswith(("a=candidate:", "a=end-of-candidates"))
        )
        + "\r\n"
    )


def answer_sdp(sdp):
    lines = []
    for line in sdp.splitlines():
        if line.startswith("a=candidate:"):
            addr = ipaddress.ip_address(line.split()[4])
            if addr.version != 4 or not (
                addr.is_private or addr in ipaddress.ip_network("100.64.0.0/10")
            ):
                continue
        lines.append(line)
    if not any(x.startswith("a=candidate:") for x in lines):
        raise ValueError("No private candidates")
    return "\r\n".join(lines) + "\r\n"


async def main():
    os.umask(0o077)
    testing = sys.argv[1] == "test"
    folder = Path("test") if testing else Path(sys.argv[1])
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    record = Transcript(
        folder / ("complete.json" if testing else uuid.uuid4().hex + ".json")
    )
    stop = asyncio.Event()
    active = asyncio.Event()
    loop = asyncio.get_running_loop()
    loop.add_signal_handler(signal.SIGTERM, stop.set)
    client, provider = [
        RTCPeerConnection(RTCConfiguration(iceServers=[])) for _ in range(2)
    ]
    mic, speaker = Forward(), Forward()
    client.addTrack(speaker)
    provider.addTrack(mic)
    upstream = provider.createDataChannel("oai-events")
    downstream = None
    pending = []
    outgoing = []

    def attach(pc, target):
        @pc.on("track")
        def track(t):
            if t.kind == "audio" and not target.source.done():
                target.source.set_result(t)
            else:
                stop.set()

        @pc.on("connectionstatechange")
        def state():
            if pc.connectionState in ("closed", "failed"):
                stop.set()

    attach(client, mic)
    attach(provider, speaker)

    def send(channel, x, buffer):
        if len(x) > 1048576:
            stop.set()
            return
        if channel and channel.readyState == "open":
            if channel.bufferedAmount > 2097152:
                stop.set()
                return
            channel.send(x)
        elif len(buffer) < 64:
            buffer.append(x)
        else:
            stop.set()

    @upstream.on("open")
    def opened():
        for x in outgoing:
            upstream.send(x)
        outgoing.clear()
        if downstream:
            active.set()

    upstream.on("close", stop.set)

    @client.on("datachannel")
    def connected(c):
        nonlocal downstream
        if downstream:
            c.close()
            return
        downstream = c
        c.on("close", stop.set)
        c.on("message", lambda x: send(upstream, x, outgoing))
        for x in pending:
            c.send(x)
        pending.clear()
        if upstream.readyState == "open":
            active.set()

    @upstream.on("message")
    def receive(x):
        try:
            record.delta(json.loads(x))
        except (ValueError, TypeError, AttributeError):
            pass
        send(downstream, x, pending)

    def read():
        return json.loads(sys.stdin.buffer.readline(524288))

    try:
        offer = read()
        await client.setRemoteDescription(
            RTCSessionDescription(clean_offer(offer), "offer")
        )
        await client.setLocalDescription(await client.createAnswer())
        answer = answer_sdp(client.localDescription.sdp)
        await provider.setLocalDescription(await provider.createOffer())
        print(json.dumps(provider.localDescription.sdp), flush=True)
        remote = read()
        await provider.setRemoteDescription(RTCSessionDescription(remote, "answer"))
        print(json.dumps(answer), flush=True)
        begin = time.monotonic()
        while not stop.is_set():
            elapsed = time.monotonic() - begin
            if (not active.is_set() and elapsed > 30) or elapsed > 7200:
                break
            try:
                await asyncio.wait_for(stop.wait(), 2)
            except asyncio.TimeoutError:
                record.flush()
    finally:
        record.flush(True)
        await asyncio.gather(client.close(), provider.close(), return_exceptions=True)


if __name__ == "__main__":
    asyncio.run(main())
