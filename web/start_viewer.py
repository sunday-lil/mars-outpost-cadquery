#!/usr/bin/env python3
"""启动离线网页查看器（仅本机 127.0.0.1，无外部 CDN 依赖）。"""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import argparse, os, webbrowser
HERE = Path(__file__).resolve().parent
class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw): super().__init__(*a, directory=str(HERE), **kw)
    def log_message(self, *a): pass
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--port', type=int, default=8765); ap.add_argument('--no-browser', action='store_true'); a = ap.parse_args()
    for port in range(a.port, a.port + 10):
        try:
            srv = ThreadingHTTPServer(('127.0.0.1', port), Handler); break
        except OSError:
            continue
    else:
        raise SystemExit('端口 8765-8774 均被占用，请用 --port 指定其他端口')
    url = f'http://127.0.0.1:{port}/3D_Viewer.html'
    print(f'查看器地址：{url}\n按 Ctrl+C 停止。'); 
    if not a.no_browser: webbrowser.open(url)
    try: srv.serve_forever()
    except KeyboardInterrupt: print('已停止')
if __name__ == '__main__': main()
