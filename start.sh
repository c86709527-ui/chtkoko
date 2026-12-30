#!/bin/bash
set -e
cd "$HOME/Downloads/SHADOW_TikTok_Downloader"
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate
if [ -f .env ]; then
  set -a
  source .env
  set +a
fi
exec python3 bot.py
