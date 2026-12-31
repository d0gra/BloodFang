#!/bin/bash
FILE_PATH=$(cat /dev/stdin | jq -r '.tool_input.file_path')
# expect: ai.hook-unchecked-path
cat $FILE_PATH
