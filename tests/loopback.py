import asyncio
import json
import pathlib
import sys

from aiortc import (
    AudioStreamTrack,
    RTCConfiguration,
    RTCPeerConnection,
    RTCSessionDescription,
)


async def test():
    p = RTCPeerConnection(RTCConfiguration(iceServers=[]))
    p.addTrack(AudioStreamTrack())
    ch = p.createDataChannel("oai-events")
    rx = []
    up = RTCPeerConnection(RTCConfiguration(iceServers=[]))
    up.addTrack(AudioStreamTrack())
    opened = asyncio.Event()
    out = []

    @up.on("datachannel")
    def connected(c):
        out.append(c)
        c.on("message", lambda s: rx.append(s))
        opened.set()

    events = []
    ch.on("message", lambda s: events.append(s))
    await p.setLocalDescription(await p.createOffer())
    child = await asyncio.create_subprocess_exec(
        sys.executable, "relay.py", "test", stdin=-1, stdout=-1
    )

    async def send(s):
        child.stdin.write((json.dumps(s) + "\n").encode())
        await child.stdin.drain()
        return json.loads(await asyncio.wait_for(child.stdout.readline(), 8))

    try:
        offer = await send(p.localDescription.sdp)
        await up.setRemoteDescription(RTCSessionDescription(offer, "offer"))
        await up.setLocalDescription(await up.createAnswer())
        answer = await send(up.localDescription.sdp)
        await p.setRemoteDescription(RTCSessionDescription(answer, "answer"))
        await asyncio.wait_for(opened.wait(), 5)
        for side, text in [("input", "Hello"), ("input", " world"), ("output", "Hey!")]:
            out[0].send(
                json.dumps(
                    dict(type="session." + side + "_transcript.delta", delta=text)
                )
            )
        await asyncio.sleep(0.8)
        assert len(events) == 3
        ch.send("control")
        await asyncio.sleep(0.3)
        assert rx == ["control"]
        await p.close()
        await asyncio.wait_for(child.wait(), 6)
        assert child.returncode == 0
        t = json.loads(pathlib.Path("test/complete.json").read_text())["turns"]
        assert [x[:2] for x in t] == [["user", "Hello world"], ["assistant", "Hey!"]]
        print(
            "PASS: bidirectional RTC events, grouping, hangup and isolated transcript"
        )
    finally:
        if child.returncode is None:
            child.kill()
            await child.wait()
        await p.close()
        await up.close()


asyncio.run(test())
