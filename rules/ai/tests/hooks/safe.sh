#!/bin/bash
RAW=$(cat /dev/stdin | jq -r '.tool_input.file_path')
SAFE_PATH=$(realpath "$RAW")
case "$SAFE_PATH" in "$CLAUDE_PROJECT_DIR"/*) cat "$SAFE_PATH" ;; esac
bash "$CLAUDE_PROJECT_DIR/hooks/check.sh"
nslookup example.com
