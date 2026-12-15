#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ ! -f "$SCRIPT_DIR/.env" ]; then
    echo "No .env found. Copy .env.example to .env and set your paths." >&2
    exit 1
fi


source "$SCRIPT_DIR/.env"

LOCK_FILE="/tmp/unflow.lock"

if [ -f "$LOCK_FILE" ] && kill -0 "$(cat "$LOCK_FILE")" 2>/dev/null; then
    kill -SIGTERM "$(cat "$LOCK_FILE")"
    rm -f "$LOCK_FILE"
else
    cd "$PROJECT_DIR" || exit 1
    nohup "$PYTHON_BIN" main.py > /tmp/unflow.log 2>&1 &
    disown
    echo $! > "$LOCK_FILE"
fi