#!/bin/sh
# Starts Age of India on this computer (Mac or Linux): a small local web server, then the browser.
cd "$(dirname "$0")" || exit 1
PORT=8000
( sleep 1; (open "http://localhost:$PORT/" || xdg-open "http://localhost:$PORT/") >/dev/null 2>&1 ) &
exec python3 -m http.server "$PORT"
