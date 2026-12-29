#!/bin/sh
# Starts Legends of India on this computer (Mac or Linux): a small local web server (tools/serve.py), then the browser.
cd "$(dirname "$0")" || exit 1
exec python3 tools/serve.py
