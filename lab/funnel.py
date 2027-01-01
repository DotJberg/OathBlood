"""funnel.py DIR : stands in for Tailscale Funnel. Takes TLS on port 443 and passes the plain bytes on to localhost:47400,
which it calls before the greeting, as Tailscale does."""
import asyncio, ssl, sys
c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); c.load_cert_chain(sys.argv[1] + '/leaf.pem', sys.argv[1] + '/leaf.key')
async def copy(r, w):
    try:
        while b := await r.read(65536): w.write(b); await w.drain()
    except OSError: pass
    finally: w.close()
async def call(r, w):
    try:
        r2, w2 = await asyncio.open_connection('127.0.0.1', 47400)
        await w.start_tls(c)
    except OSError: return w.close()
    await asyncio.gather(copy(r, w2), copy(r2, w))
async def main():
    async with await asyncio.start_server(call, '', 443) as s: await s.serve_forever()
asyncio.run(main())
