from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import io,json,os
import pandas as pd
from engine import run,sample_data,validate
ROOT=Path(__file__).parent
class Handler(BaseHTTPRequestHandler):
    def reply(self,status,body,mime):
        self.send_response(status); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        files={'/':('static/index.html','text/html; charset=utf-8'),'/demo.csv':('data/demo_history.csv','text/csv'),'/app.js':('static/app.js','application/javascript'),'/style.css':('static/style.css','text/css')}
        if self.path not in files: return self.reply(404,b'Not found','text/plain')
        path,mime=files[self.path]; self.reply(200,(ROOT/path).read_bytes(),mime)
    def do_POST(self):
        if self.path!='/api/forecast': return self.reply(404,b'Not found','text/plain')
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=5_000_000: raise ValueError('Payload limit: 5 MB')
            payload=json.loads(self.rfile.read(size)); csv=payload.get('csv'); raw_df=pd.read_csv(io.StringIO(csv)) if csv else sample_data(); history=validate(raw_df)
            result=run(history,payload.get('settings')); result['history']=[dict(date=d.strftime('%Y-%m-%d'),occupancy=float(s/a*100)) for d,s,a in zip(history.date,history.rooms_sold,history.rooms_available)]; result['source']='Uploaded daily history (user supplied)' if csv else 'Synthetic demonstration history'
            self.reply(200,json.dumps(result,allow_nan=False).encode(),'application/json')
        except (ValueError,TypeError,KeyError,AttributeError) as err: self.reply(400,json.dumps({'error':str(err)}).encode(),'application/json')
        except Exception as err:
            print(repr(err)); self.reply(500,b'{"error":"Processing failed"}','application/json')
if __name__=='__main__':
    port=int(os.environ.get('PORT','8000')); print(f'Open http://127.0.0.1:{port}'); ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
