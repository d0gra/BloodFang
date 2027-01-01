#!/bin/bash
CMD=$(cat | jq -r '.command')
# expect: shell.eval-variable
eval $CMD
