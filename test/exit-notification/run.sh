#!/bin/bash
set -e
cd $(dirname "$0")

logs=$(mktemp -d)
trap 'rm -rf "$logs"' EXIT

s1=(-- python ./server.py --name s1 --log-dir "$logs")
s2=(-- python ./server.py --name s2 --log-dir "$logs")

run() {
    rm -f "$logs"/*
    python ../yoyo.py ./client.py --log-dir "$logs" "$@"
}

run --rass-- "${s1[@]}" "${s2[@]}"

# An 'exit' that doesn't wait for the answer to 'shutdown' still comes
# after it
run --no-wait --rass-- "${s1[@]}" "${s2[@]}"

# A server that's gone by the time of 'exit' doesn't keep it from others
run --expect s2 --rass-- "${s1[@]}" --gone before-exit "${s2[@]}"

# Nor does one that goes away while rass is still writing 'exit' to it
run --big-exit --expect s2 --rass-- "${s1[@]}" --gone amid-exit "${s2[@]}"

# 'exit' without 'shutdown' makes rass exit with 1
rc=0
run --no-shutdown --rass-- "${s1[@]}" "${s2[@]}" || rc=$?
[ "$rc" -eq 1 ]
