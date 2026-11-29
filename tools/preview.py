"""Serve a folder the way Cloudflare Pages does: /name -> name.html, /name.html -> 308 /name, else 404.html."""
import http.server, os, sys

root = os.path.abspath(sys.argv[1])
port = int(sys.argv[2])


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=root, **kwargs)

    def do_GET(self):
        path = self.path.split('?', 1)[0]
        if path.endswith('.html') and path not in ('/404.html',):
            target = '/' if path == '/index.html' else path[:-5]
            self.send_response(308)
            self.send_header('Location', target)
            self.end_headers()
            return
        candidate = os.path.join(root, path.lstrip('/'))
        if path != '/' and not os.path.splitext(path)[1] and os.path.isfile(candidate + '.html'):
            self.path = path + '.html'
            return super().do_GET()
        if path == '/' or os.path.isfile(candidate):
            return super().do_GET()
        with open(os.path.join(root, '404.html'), 'rb') as page:
            body = page.read()
        self.send_response(404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


http.server.ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
