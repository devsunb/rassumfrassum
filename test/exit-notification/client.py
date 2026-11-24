#!/usr/bin/env python
"""
Test that rass forwards 'exit' to its servers and exits even if the
client keeps its end of the connection open, as Eglot does.
"""

import argparse
import asyncio
import os
import sys
from pathlib import Path

from rassumfrassum.json import read_message
from rassumfrassum.test2 import LspTestEndpoint, log, scaled_timeout

parser = argparse.ArgumentParser()
parser.add_argument('--no-shutdown', action='store_true')
parser.add_argument('--no-wait', action='store_true')
args = parser.parse_args()


async def main():
    client = await LspTestEndpoint.create()
    await client.initialize()

    if not args.no_shutdown:
        req_id = await client.request('shutdown')
        if not args.no_wait:
            await client.read_response(req_id)
    await client.notify('exit', {})

    try:
        msg = await asyncio.wait_for(
            read_message(client.reader), timeout=scaled_timeout(2)
        )
        if args.no_wait and msg:
            msg = await asyncio.wait_for(
                read_message(client.reader), timeout=scaled_timeout(2)
            )
    except asyncio.TimeoutError:
        raise AssertionError("rass still running after 'exit'")
    assert msg is None, f"Expected EOF after 'exit', got {msg}"
    log("client", "rass exited on 'exit'")

    for name in () if args.no_wait else ('s1', 's2'):
        marker = Path(f'{name}.exited')
        assert marker.exists(), f"{name} didn't get 'exit'"
        marker.unlink()
    log("client", "servers got 'exit'")

    if sys.platform == 'win32':
        os._exit(0)
    else:
        sys.exit(0)


if __name__ == '__main__':
    asyncio.run(main())
