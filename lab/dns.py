"""dns.py V4 V6 : answers every A question with V4 and every AAAA with V6 (- for none), in its own namespace."""
import socket, struct, sys
v4, v6 = sys.argv[1:3]
s = socket.socket(socket.AF_INET6, socket.SOCK_DGRAM); s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0); s.bind(('::', 53))
while True:
    q, a = s.recvfrom(999)
    i = 12
    while q[i]: i += q[i] + 1
    kind = struct.unpack('>H', q[i+1:i+3])[0]; quest = q[12:i+5]
    ip = v4 if kind == 1 else v6 if kind == 28 else '-'
    if kind == 28 and v6.startswith('64:') and b'ipv4only' in quest: ip = '64:ff9b::192.0.0.170'
    data = b'' if ip == '-' else socket.inet_pton(socket.AF_INET if kind == 1 else socket.AF_INET6, ip)
    r = q[:2] + b'\x81\x80' + struct.pack('>HHHH', 1, 1 if data else 0, 0, 0) + quest
    if data: r += b'\xc0\x0c' + struct.pack('>HHIH', kind, 1, 60, len(data)) + data
    s.sendto(r, a)
