from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from calculate import calculate
import json, os, threading
lock=threading.Lock()
class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        u=urlparse(self.path)
        if u.path!='/api/calculate': return super().do_GET()
        try:
            with lock: result=calculate(parse_qs(u.query)['date'][0])
            status=200
        except Exception as e: result={'error':str(e)}; status=400
        self.send_response(status); self.send_header('Content-Type','application/json'); self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(json.dumps(result).encode())
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8000'))),Handler).serve_forever()
