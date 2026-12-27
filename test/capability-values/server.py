#!/usr/bin/env python
"""
Server whose provider capabilities are given on the command line as
JSON.
"""

import argparse
import json
import time

from rassumfrassum.test2 import run_toy_server

parser = argparse.ArgumentParser()
parser.add_argument('--name', required=True)
parser.add_argument('--code-action', type=json.loads, required=True)
parser.add_argument('--definition', type=json.loads, required=True)
parser.add_argument('--hover', type=json.loads, required=True)
parser.add_argument('--completion', type=json.loads)
parser.add_argument('--startup-delay', type=float, default=0)
args = parser.parse_args()

time.sleep(args.startup_delay)


def handle_code_action(msg_id, params):
    return [{'title': f'Fix from {args.name}', 'kind': 'quickfix'}]


def handle_completion(msg_id, params):
    return {'isIncomplete': False, 'items': [{'label': f'from {args.name}'}]}


def handle_definition(msg_id, params):
    line = int(args.name.lstrip('s'))
    return [
        {
            'uri': f'file:///{args.name}.py',
            'range': {
                'start': {'line': line, 'character': 0},
                'end': {'line': line, 'character': 10},
            },
        }
    ]


def handle_hover(msg_id, params):
    return {'contents': f'from {args.name}'}


capabilities = {
    'codeActionProvider': args.code_action,
    'definitionProvider': args.definition,
    'hoverProvider': args.hover,
}
if args.completion is not None:
    capabilities['completionProvider'] = args.completion

run_toy_server(
    name=args.name,
    capabilities=capabilities,
    request_handlers={
        'textDocument/codeAction': handle_code_action,
        'textDocument/completion': handle_completion,
        'textDocument/definition': handle_definition,
        'textDocument/hover': handle_hover,
    },
)
