"""flood.py send HOST | sink : as many bytes as the line takes, as a download does."""
import socket, sys
if sys.argv[1] == 'sink':
    s = socket.create_server(('', 5001))
    while True:
        c, _ = s.accept()
        while c.recv(1 << 20): pass
else:
    c = socket.create_connection((sys.argv[2], 5001))
    while True: c.sendall(b'x' * 65536)
