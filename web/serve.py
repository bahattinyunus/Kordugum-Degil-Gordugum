#!/usr/bin/env python3
"""
Gönül Portalı Yerel Sunucusu ve REST API Motoru (Local Web Server & REST API).
Tek bir komutla web portalını ve Python Logic-of-Unity arka uç API'sini başlatır.
Kullanım: python web/serve.py [port]
"""

import http.server
import socketserver
import webbrowser
import os
import sys
import json
import urllib.parse
from typing import Tuple

# Windows terminali için UTF-8 ayarla
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
WEB_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(WEB_DIR)

# Logic-of-Unity modüllerini import et
LOGIC_DIR = os.path.join(REPO_ROOT, "Logic-of-Unity")
if LOGIC_DIR not in sys.path:
    sys.path.insert(0, LOGIC_DIR)

try:
    from bias_detector import detect_bias
    from empathy_generator import generate_empathy
    from unity_analyzer import analyze_unity
    from wisdom_recommender import (
        recommend_wisdom,
        get_all_sages_detailed,
        get_quote_of_the_day,
        search_wisdom
    )
    from nvc_transformer import transform_to_nvc
except ImportError as e:
    print(f"Uyarı: Logic-of-Unity modülleri yüklenemedi ({e}). Yalnızca statik dosyalar sunulacak.")


class GonulRequestHandler(http.server.SimpleHTTPRequestHandler):
    """
    Statik dosyaları sunan ve /api/* isteklerini Logic-of-Unity modülleriyle işleyen
    özel HTTP istek işleyicisi.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_DIR, **kwargs)

    def end_headers(self):
        # CORS ve önbellek başlıkları
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        query = urllib.parse.parse_qs(parsed_url.query)

        # Assets klasöründen dosya isteme desteği (/assets/...)
        if path.startswith("/assets/"):
            asset_rel = path.lstrip("/")
            asset_full = os.path.join(REPO_ROOT, asset_rel)
            if os.path.exists(asset_full) and os.path.isfile(asset_full):
                self.send_response(200)
                if path.endswith(".png"):
                    self.send_header("Content-Type", "image/png")
                elif path.endswith(".jpg") or path.endswith(".jpeg"):
                    self.send_header("Content-Type", "image/jpeg")
                elif path.endswith(".svg"):
                    self.send_header("Content-Type", "image/svg+xml")
                self.end_headers()
                with open(asset_full, "rb") as f:
                    self.wfile.write(f.read())
                return

        # API: /api/health
        if path == "/api/health":
            self._send_json({
                "status": "healthy",
                "version": "2.2.0",
                "project": "Kördüğüm Değil Gördüğüm",
                "motto": "Aşk gelicek cümle eksikler biter."
            })
            return

        # API: /api/sages
        if path == "/api/sages":
            sages = get_all_sages_detailed()
            self._send_json({"count": len(sages), "sages": sages})
            return

        # API: /api/quote-of-the-day
        if path == "/api/quote-of-the-day":
            quote = get_quote_of_the_day()
            self._send_json(quote)
            return

        # API: /api/wisdom
        if path == "/api/wisdom":
            tag = query.get("tag", [None])[0]
            text = query.get("text", [""])[0]
            w = recommend_wisdom(text=text, tag=tag)
            self._send_json(w)
            return

        # API: /api/search
        if path == "/api/search":
            q = query.get("q", [""])[0]
            results = search_wisdom(q)
            self._send_json({"query": q, "results": results})
            return

        # Statik dosya sunumu (index.html vb.)
        super().do_GET()

    def do_POST(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)

        try:
            data = json.loads(body.decode("utf-8")) if body else {}
        except Exception:
            data = {}

        text = data.get("text", "").strip()

        # API: /api/analyze
        if path == "/api/analyze":
            bias = detect_bias(text)
            empathy = generate_empathy(text)
            unity = analyze_unity(text)
            nvc = transform_to_nvc(text)
            wisdom = recommend_wisdom(text=text)

            self._send_json({
                "input_text": text,
                "bias": bias,
                "empathy": empathy,
                "unity": unity,
                "nvc": nvc,
                "wisdom": wisdom
            })
            return

        # API: /api/nvc
        if path == "/api/nvc":
            nvc_res = transform_to_nvc(text)
            self._send_json(nvc_res)
            return

        self.send_error(404, "Endpoint bulunamadı.")

    def _send_json(self, payload: dict, status: int = 200):
        response_bytes = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response_bytes)))
        self.end_headers()
        self.wfile.write(response_bytes)

    def log_message(self, format, *args):
        # Sade ve temiz log
        sys.stderr.write(f"[{self.log_date_time_string()}] {format % args}\n")


def find_free_port(start_port: int = 8080) -> int:
    import socket
    port = start_port
    while port < start_port + 20:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("localhost", port)) != 0:
                return port
            port += 1
    return start_port


if __name__ == "__main__":
    active_port = find_free_port(PORT)

    print(f"\n🕊️  Kördüğüm Değil Gördüğüm — Web Portalı & REST API Başlatılıyor...")
    print(f"👉 Yerel Adres : http://localhost:{active_port}")
    print(f"🔌 REST API    : http://localhost:{active_port}/api/health")
    print(f"               : http://localhost:{active_port}/api/sages")
    print(f"               : http://localhost:{active_port}/api/analyze (POST)")
    print("Durdurmak için CTRL+C tuşlarına basabilirsiniz.\n")

    try:
        with socketserver.TCPServer(("", active_port), GonulRequestHandler) as httpd:
            try:
                # Otomatik tarayıcı açmayı dene
                if "--no-browser" not in sys.argv:
                    webbrowser.open(f"http://localhost:{active_port}")
            except Exception:
                pass
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu kapatıldı. Sevgiyle ve barışla kalın! 🕊️")
