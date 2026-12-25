"""Send remote-control keys to the Samsung Frame over its network remote API.

Usage:
  python scripts/tvremote.py KEY_DOWN KEY_ENTER        # send keys in order
  python scripts/tvremote.py --delay 1.0 KEY_RETURN    # pause between keys (seconds)
  python scripts/tvremote.py --launch org.tizen.netflix-app [--meta "m=..."]

First run shows an Allow/Deny prompt on the TV; the user must press Allow.
The pairing token is saved to scripts/.tv-token (gitignored). Never commit it.
Common keys: KEY_UP KEY_DOWN KEY_LEFT KEY_RIGHT KEY_ENTER KEY_RETURN KEY_HOME
KEY_PLAY KEY_PAUSE KEY_CHUP KEY_CHDOWN.
"""
import argparse
import base64
import json
import os
import ssl
import sys
import time

import websocket

import household

TV = household.TV
NAME = base64.b64encode(b"tv-revamp-dev").decode()
TOKEN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".tv-token")


def connect():
    token = ""
    if os.path.exists(TOKEN_FILE):
        token = open(TOKEN_FILE).read().strip()
    url = "wss://%s:8002/api/v2/channels/samsung.remote.control?name=%s" % (TV, NAME)
    if token:
        url += "&token=" + token
    ws = websocket.create_connection(url, sslopt={"cert_reqs": ssl.CERT_NONE}, timeout=40)
    msg = json.loads(ws.recv())
    if msg.get("event") != "ms.channel.connect":
        raise SystemExit("TV refused the connection: %s" % msg)
    new = msg.get("data", {}).get("token")
    if new and new != token:
        with open(TOKEN_FILE, "w") as f:
            f.write(new)
    return ws


def key(ws, k):
    ws.send(json.dumps({"method": "ms.remote.control", "params": {
        "Cmd": "Click", "DataOfCmd": k, "Option": "false", "TypeOfRemote": "SendRemoteKey"}}))


def launch(ws, app_id, meta=None):
    data = {"appId": app_id, "action_type": "DEEP_LINK" if meta else "NATIVE_LAUNCH"}
    if meta:
        data["metaTag"] = meta
    ws.send(json.dumps({"method": "ms.channel.emit", "params": {"event": "ed.apps.launch", "to": "host", "data": data}}))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("keys", nargs="*")
    p.add_argument("--delay", type=float, default=0.4)
    p.add_argument("--launch")
    p.add_argument("--meta")
    a = p.parse_args()
    ws = connect()
    try:
        if a.launch:
            launch(ws, a.launch, a.meta)
            print("launch sent:", a.launch, a.meta or "")
        for i, k in enumerate(a.keys):
            if i:
                time.sleep(a.delay)
            key(ws, k)
            print("key:", k)
        time.sleep(0.3)
    finally:
        ws.close()


if __name__ == "__main__":
    sys.exit(main())
