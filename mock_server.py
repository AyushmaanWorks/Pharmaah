from http.server import HTTPServer, BaseHTTPRequestHandler
import datetime

# --- SYNTHETIC DATA CONFIGURATION ---
MOCK_RSS_CONTENT = f"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0">
  <channel>
    <title>Synthetic Pharma Intelligence Feed</title>
    <link>http://localhost:8000</link>
    <description>Mock data for testing Linguistic and Market Analyzers.</description>
    <lastBuildDate>{datetime.datetime.now().strftime("%a, %d %b %Y %H:%M:%S GMT")}</lastBuildDate>
    
    <item>
      <title>Zydus Lifesciences Receives USFDA Orphan Drug Designation</title>
      <link>http://localhost:8000/news/zydus-odd-2026</link>
      <pubDate>Sun, 08 Feb 2026 09:00:00 GMT</pubDate>
      <description>The USFDA has granted Orphan Drug Designation to Desidustat for the treatment of Sickle Cell Disease.</description>
    </item>

    <item>
      <title>Competitor Alpha Reports Phase III Failure in Oncology</title>
      <link>http://localhost:8000/news/alpha-failure</link>
      <pubDate>Sun, 08 Feb 2026 08:30:00 GMT</pubDate>
      <description>Alpha Pharmaceuticals announced today that its lead candidate for lung cancer failed to meet primary endpoints.</description>
    </item>

    <item>
      <title>Regulatory Update: New Pricing Policy in EU Markets</title>
      <link>http://localhost:8000/news/eu-pricing-2026</link>
      <pubDate>Sun, 08 Feb 2026 07:00:00 GMT</pubDate>
      <description>The European Commission has proposed a new framework for drug price transparency across member states.</description>
    </item>
  </channel>
</rss>
"""

class MockRSSHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/mock_pharma.xml":
            self.send_response(200)
            self.send_header("Content-Type", "application/xml")
            self.end_headers()
            self.wfile.write(MOCK_RSS_CONTENT.encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"File not found. Use /mock_pharma.xml")

def run(server_class=HTTPServer, handler_class=MockRSSHandler):
    server_address = ('', 8000)
    httpd = server_class(server_address, handler_class)
    print("🚀 Mock RSS Server running at http://localhost:8000/mock_pharma.xml")
    print("Press Ctrl+C to stop.")
    httpd.serve_forever()

if __name__ == "__main__":
    run()