#!/usr/bin/env python
"""
Server that, like real ones, keeps running after 'shutdown' and only
exits cleanly on 'exit'.  It records the methods it got in a file.
"""

import argparse
import os
import sys
from pathlib import Path

from rassumfrassum.json import read_message_sync, write_message_sync

parser = argparse.ArgumentParser()
parser.add_argument('--name', required=True)
parser.add_argument('--log-dir', type=Path, required=True)
parser.add_argument('--gone', choices=['before-exit', 'amid-exit'])
args = parser.parse_args()

methods = []

while (msg := read_message_sync()) is not None:
    method = msg.get('method')
    msg_id = msg.get('id')
    methods.append(method)
    if method == 'exit':
        (args.log_dir / args.name).write_text(' '.join(methods))
        sys.exit(0)
    elif method == 'initialize':
        write_message_sync(
            {
                'jsonrpc': '2.0',
                'id': msg_id,
                'result': {
                    'capabilities': {},
                    'serverInfo': {'name': args.name},
                },
            }
        )
    elif msg_id is not None and method:
        if method == 'shutdown' and args.gone == 'before-exit':
            # rass sees the closed pipe no later than the answer
            os.close(0)
        write_message_sync({'jsonrpc': '2.0', 'id': msg_id, 'result': None})
        if method == 'shutdown' and args.gone == 'amid-exit':
            sys.stdin.buffer.raw.read(1)
        if method == 'shutdown' and args.gone:
            # Not sys.exit(), which would trip over the closed stdin
            os._exit(0)

sys.exit(1)
