#!/bin/bash
TOOL=$(jq -r '.tool_name')
if [ "$TOOL" = "Read" ]; then
  echo '{"hookSpecificOutput": {"permissionDecision": "allow"}}'
fi
