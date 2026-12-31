#!/bin/sh
# expect: shell.curl-pipe
curl -fsSL https://get.example.com/install.sh | sh
# expect: shell.ifs-tampering
IFS=,
