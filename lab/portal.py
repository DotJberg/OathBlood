"""A hotel's login page: answers whatever anybody says with a web page."""
import socket, threading, sys
def serve(p):
    s = socket.create_server(('', p))
    while True:
        c, _ = s.accept()
        def talk(c=c):
            try:
                c.settimeout(20); c.recv(500); c.sendall(b'HTTP/1.1 302 Found\r\nLocation: http://login.hotel/\r\nContent-Length: 0\r\nConnection: close\r\n\r\n'); c.close()
            except OSError: pass
        threading.Thread(target=talk, daemon=True).start()
serve(8080)
