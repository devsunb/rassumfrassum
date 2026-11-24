#!/bin/bash
set -e
cd $(dirname "$0")

servers=(-- python ./server.py --name s1 --exit-marker s1.exited
         -- python ./server.py --name s2 --exit-marker s2.exited)

rm -f s1.exited s2.exited
python ../yoyo.py ./client.py --rass-- "${servers[@]}"

# An 'exit' that doesn't wait for the answer to 'shutdown' is still clean
python ../yoyo.py ./client.py --no-wait --rass-- "${servers[@]}"

# 'exit' without 'shutdown' makes rass exit with 1
rm -f s1.exited s2.exited
rc=0
python ../yoyo.py ./client.py --no-shutdown --rass-- "${servers[@]}" || rc=$?
[ "$rc" -eq 1 ]
