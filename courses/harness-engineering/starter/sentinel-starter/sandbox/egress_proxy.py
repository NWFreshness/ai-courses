"""A tiny allowlist forward proxy for HTTPS (CONNECT only). Teaching code, not a product.

Why each rule exists:
- CONNECT only. The proxy never makes an HTTP request itself, so it never follows a
  redirect: if the API redirects the client elsewhere, the client must ask again with a
  new CONNECT, and that host is checked like any other.
- Exact hostnames, port 443, no IP literals. "api.anthropic.com.evil.example" and
  "1.2.3.4" don't match.
- Resolve once, check every address, then connect to the address we checked. Checking
  one lookup and connecting with another is how DNS rebinding gets in: the name resolves
  to a public IP for the check, then to 169.254.169.254 or 10.x for the connection.
- Refuse non-global addresses (private, loopback, link-local, metadata, multicast).

What it doesn't solve: an allowed host can still carry data out (that's the point of
allowing it), and a shared front such as a CDN can serve other sites behind one name.

  python egress_proxy.py --allow api.anthropic.com --port 3128
"""
from __future__ import annotations

import argparse
import asyncio
import ipaddress
import socket
from typing import Callable

Resolver = Callable[[str, int], list[str]]


def system_resolver(host: str, port: int) -> list[str]:
    return sorted({ai[4][0] for ai in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)})


def decide(target: str, allow: set[str], resolve: Resolver = system_resolver) -> tuple[bool, str]:
    """For 'host:port', return (True, ip_to_connect) or (False, reason)."""
    host, sep, port_s = target.rpartition(":")
    if not sep or not port_s.isdigit():
        return False, "target must be host:port"
    host = host.strip("[]").lower().rstrip(".")
    if int(port_s) != 443:
        return False, "only port 443"
    try:
        ipaddress.ip_address(host)
        return False, "IP literals aren't allowed; use an allowed hostname"
    except ValueError:
        pass
    if host not in allow:
        return False, f"{host} is not on the allowlist"
    try:
        addrs = resolve(host, 443)
    except OSError as e:
        return False, f"lookup failed: {e}"
    if not addrs:
        return False, "no addresses"
    for a in addrs:
        if not ipaddress.ip_address(a).is_global:
            return False, f"{host} resolved to non-public address {a}"
    return True, addrs[0]


async def handle(reader, writer, allow: set[str]):
    try:
        request = (await reader.readuntil(b"\r\n\r\n")).decode("latin-1")
        method, target, _ = request.split("\r\n", 1)[0].split(" ", 2)
        ok, info = (decide(target, allow) if method == "CONNECT" else (False, "CONNECT only"))
        if not ok:
            writer.write(f"HTTP/1.1 403 Forbidden\r\nContent-Length: {len(info)}\r\n\r\n{info}".encode())
            print(f"deny  {method} {target}: {info}", flush=True)
            return
        up_r, up_w = await asyncio.open_connection(info, 443)      # the address we checked
        writer.write(b"HTTP/1.1 200 Connection Established\r\n\r\n")
        print(f"allow {target} -> {info}", flush=True)
        await asyncio.gather(pipe(reader, up_w), pipe(up_r, writer))
    except (ValueError, asyncio.IncompleteReadError, ConnectionError, OSError):
        pass
    finally:
        writer.close()


async def pipe(src, dst):
    try:
        while data := await src.read(65536):
            dst.write(data)
            await dst.drain()
    finally:
        dst.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow", action="append", required=True, help="hostname to allow (repeatable)")
    ap.add_argument("--port", type=int, default=3128)
    args = ap.parse_args()
    allow = {h.lower().rstrip(".") for h in args.allow}

    async def serve():
        server = await asyncio.start_server(lambda r, w: handle(r, w, allow), "0.0.0.0", args.port)
        print(f"egress proxy on :{args.port}, allowing {', '.join(sorted(allow))}", flush=True)
        async with server:
            await server.serve_forever()
    asyncio.run(serve())


if __name__ == "__main__":
    main()
