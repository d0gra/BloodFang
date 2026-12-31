#!/bin/bash
ACTIVE=$(jq -r '.stop_hook_active')
if [ "$ACTIVE" != "true" ]; then
  echo '{"decision": "block", "reason": "Run the tests first"}'
fi
