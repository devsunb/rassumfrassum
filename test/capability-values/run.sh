#!/bin/bash
set -e
cd $(dirname "$0")

# codeAction goes to s1 and s2, completion to s1, definition and hover
# to s2, which answers 'initialize' after s1's false
python ../yoyo.py ./client.py --rass-- \
    -- python ./server.py --name s1 \
       --code-action '{}' --definition false --hover false --completion '{}' \
    -- python ./server.py --name s2 \
       --code-action true --definition true --hover true --startup-delay 0.3

# A triggered completion gets an answer
python ../yoyo.py ./client.py --trigger --rass-- \
    -- python ./server.py --name s1 \
       --code-action true --definition true --hover true --completion '{}' \
    -- python ./server.py --name s2 \
       --code-action true --definition true --hover true --completion true
