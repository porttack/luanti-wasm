#!/usr/bin/env python3
"""Serve the built www/ folder on localhost with the two headers the page needs.

    python3 tools/serve.py www 8099

then open http://127.0.0.1:8099/. A third argument is the address to listen on (default 127.0.0.1), and --tls CERT KEY serves HTTPS. A page is "cross-origin isolated" only when these are sent:
Cross-Origin-Embedder-Policy and Cross-Origin-Opener-Policy. Without them the browser will not
give the page SharedArrayBuffer, and the game will not start. (www/.htaccess says the same for
Apache.) By default it listens only on 127.0.0.1.
"""
import http.server, socketserver, sys, os
args = sys.argv[1:]
tls = None
if "--tls" in args:                      # --tls CERT KEY serves HTTPS
    i = args.index("--tls"); tls = (args[i + 1], args[i + 2]); del args[i:i + 3]
root = args[0]; port = int(args[1]); host = args[2] if len(args) > 2 else "127.0.0.1"
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=root, **k)
    def end_headers(self):
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()
    def log_message(self, *a): pass
class S(socketserver.ThreadingTCPServer): allow_reuse_address = True
server = S((host, port), H)
if tls:
    import ssl
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(*tls)
    server.socket = ctx.wrap_socket(server.socket, server_side=True)
server.serve_forever()
