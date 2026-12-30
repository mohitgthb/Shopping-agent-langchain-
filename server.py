
import json
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from shopping_agent import agent
from local_search import local_search

DIST = Path(__file__).parent / "frontend" / "dist"


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args):
        super().__init__(*args, directory=str(DIST))

    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api/chat":
            return self.send_error(404)
        if self.headers.get_content_type() != "application/json":
            return self.send_error(415)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 100000:
                raise ValueError
            messages = json.loads(self.rfile.read(size))
            if not isinstance(messages, list) or not 1 <= len(messages) <= 11 or len(messages) % 2 == 0:
                raise ValueError
            for i, msg in enumerate(messages):
                if (not isinstance(msg, dict) or set(msg) != {"role", "content"}
                        or msg["role"] != ("assistant" if i % 2 else "user")
                        or not isinstance(msg["content"], str) or not msg["content"].strip()):
                    raise ValueError
        except (ValueError, TypeError):
            return self.reply(400, {"error": "Please shorten your message or start a new chat."})
        try:
            result = agent.invoke({"messages": messages})
            answer = re.sub(r"<think>.*?</think>", "", result["messages"][-1].content, flags=re.S).strip()
            if not answer:
                raise ValueError
        except Exception as exc:
            self.log_error("Agent failed: %s", type(exc).__name__)
            answer = local_search(messages[-1]["content"])
        self.reply(200, {"answer": answer})


if __name__ == "__main__":
    if not (DIST / "index.html").exists():
        raise SystemExit("Run npm run build in frontend first.")
    with ThreadingHTTPServer(("127.0.0.1", 8000), Handler) as server:
        print("Open http://127.0.0.1:8000", flush=True)
        server.serve_forever()

