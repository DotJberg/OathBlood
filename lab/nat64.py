"""NAT64 for TCP: connections to 64:ff9b::a.b.c.d arrive here (the prefix is routed to this computer) and go on to a.b.c.d."""
import socket, threading
s = socket.create_server(('::', 47400), family=socket.AF_INET6)
t = socket.create_server(('::', 443), family=socket.AF_INET6)
def pump(a, b):
    try:
        while (d := a.recv(65536)): b.sendall(d)
    except OSError: pass
    for x in (a, b):
        try: x.shutdown(2)
        except OSError: pass
def serve(s):
    while True:
        c, _ = s.accept(); ip = socket.inet_pton(socket.AF_INET6, c.getsockname()[0])
        print('to', socket.inet_ntoa(ip[12:]), flush=True)
        try: o = socket.create_connection((socket.inet_ntoa(ip[12:]), s.getsockname()[1]), 10)
        except OSError: c.close(); continue
        for x in (c, o): x.setsockopt(6, 1, 1)
        for a, b in ((c, o), (o, c)): threading.Thread(target=pump, args=(a, b), daemon=True).start()
threading.Thread(target=serve, args=(t,), daemon=True).start(); serve(s)
