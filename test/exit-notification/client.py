#!/usr/bin/env python
"""
Test that rass forwards 'exit' to its servers and exits even if the
client keeps its end of the connection open, as Eglot does.
"""

import argparse
import asyncio
import io
import os
import sys
from pathlib import Path

from rassumfrassum.json import read_message, write_message_sync
from rassumfrassum.test2 import LspTestEndpoint, log, scaled_timeout

parser = argparse.ArgumentParser()
parser.add_argument('--log-dir', type=Path, required=True)
parser.add_argument('--no-shutdown', action='store_true')
parser.add_argument('--no-wait', action='store_true')
parser.add_argument('--big-exit', action='store_true')
parser.add_argument('--expect', nargs='*', default=['s1', 's2'])
args = parser.parse_args()


async def main():
    client = await LspTestEndpoint.create()
    await client.initialize()

    if args.no_wait:
        # In a single write, so that rass reads both at once
        both = io.BytesIO()
        write_message_sync(
            {'jsonrpc': '2.0', 'id': 99, 'method': 'shutdown'}, both
        )
        write_message_sync({'jsonrpc': '2.0', 'method': 'exit'}, both)
        client.writer.write(both.getvalue())
        await client.writer.drain()
    else:
        if not args.no_shutdown:
            await client.read_response(await client.request('shutdown'))
        # A big one doesn't fit in the pipe to a server that isn't reading
        padding = {'padding': 'x' * 2**21} if args.big_exit else {}
        await client.notify('exit', padding)

    try:
        while msg := await asyncio.wait_for(
            read_message(client.reader), timeout=scaled_timeout(5)
        ):
            assert args.no_wait and msg.get('id') == 99, (
                f"Expected EOF after 'exit', got {msg}"
            )
    except asyncio.TimeoutError:
        raise AssertionError("rass still running after 'exit'")
    log("client", "rass exited on 'exit'")

    expected = ['initialize', 'initialized', 'shutdown', 'exit']
    if args.no_shutdown:
        expected.remove('shutdown')
    for name in args.expect:
        got = args.log_dir / name
        assert got.exists(), f"{name} didn't get 'exit'"
        methods = got.read_text().split()
        assert methods == expected, f"{name} got {methods}"
    log("client", "servers got 'exit'")

    if sys.platform == 'win32':
        os._exit(0)
    else:
        sys.exit(0)


if __name__ == '__main__':
    asyncio.run(main())
