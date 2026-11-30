from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
import sys
import time
from urllib.request import urlopen

from .agent import NightPorter
from .settings import BASE_URL, CONFIG, ensure_state


def wait_for_server(timeout=12):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urlopen(BASE_URL + "/", timeout=1) as response:
                if response.status == 200:
                    return
        except Exception:
            time.sleep(.2)
    raise RuntimeError("Sandbox did not start")


async def execute(fault: str):
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "night_porter.app:app", "--host", "127.0.0.1", "--port", "8765"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        wait_for_server()
        ensure_state()
        agent = NightPorter()
        if fault == "broken":
            temp = CONFIG.with_suffix(".json.tmp")
            temp.write_text(json.dumps({"form_action": "/api/register-broken"}, indent=2) + "\n")
            os.replace(temp, CONFIG)
            agent.emit("fault_injected", kind="broken_form_target", target="/api/register-broken")
        result = await agent.run()
        print(json.dumps(result, indent=2))
        return 0 if result["status"] == "passed" else 1
    finally:
        server.terminate()
        server.wait(timeout=5)


def main():
    parser = argparse.ArgumentParser(prog="night-porter")
    parser.add_argument("command", choices=["run", "serve"])
    parser.add_argument("--fault", choices=["broken", "none"], default="broken")
    args = parser.parse_args()
    if args.command == "serve":
        from uvicorn import run
        run("night_porter.app:app", host="127.0.0.1", port=8765)
    else:
        raise SystemExit(asyncio.run(execute(args.fault)))


if __name__ == "__main__":
    main()

