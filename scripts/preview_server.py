#!/usr/bin/env python3
"""Adapter for preview runners that pass Vite-style host/port flags."""

import argparse
import os
import sys
from pathlib import Path

import uvicorn

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


parser = argparse.ArgumentParser()
parser.add_argument("--host", default="127.0.0.1")
parser.add_argument("--port", type=int, default=8765)
parser.add_argument("--strictPort", action="store_true")
args = parser.parse_args()
os.environ.setdefault("NP_BASE_URL", f"http://127.0.0.1:{args.port}")
uvicorn.run("night_porter.app:app", host=args.host, port=args.port)
