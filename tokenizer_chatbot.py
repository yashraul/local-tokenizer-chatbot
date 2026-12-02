import json
from http.server import BaseHTTPRequestHandler, HTTPServer
import tiktoken

encoding = tiktoken.get_encoding("o200k_base")

HTML_PAGE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Local Tokenizer Chatbot</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1rem; background: #0f172a; color: #f8fafc; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; }
  .panel { background: #1e293b; padding: 1rem; border-radius: 10px; border: 1px solid #334155; }
  #chat { height: 340px; overflow-y: auto; display: flex; flex-direction: column; gap: 0.75rem; margin-bottom: 1rem; }
  .msg { padding: 0.6rem 0.8rem; border-radius: 8px; white-space: pre-wrap; font-size: 0.9rem; }
  .user { background: #2563eb; align-self: flex-end; }
  .bot { background: #334155; align-self: flex-start; }
  textarea { width: 100%; box-sizing: border-box; background: #0f172a; color: #fff; border: 1px solid #475569; border-radius: 6px; padding: 0.6rem; font-family: monospace; }
  button { margin-top: 0.5rem; padding: 0.5rem 1rem; border: none; border-radius: 6px; cursor: pointer; font-weight: 600; }
  .send { background: #3b82f6; color: white; }
  .clear { background: #475569; color: white; margin-left: 0.5rem; }
  .token { display: inline-block; padding: 2px 5px; margin: 2px; border-radius: 4px; font-family: monospace; font-size: 0.85rem; }
  .c0 { background: #1d4ed8; } .c1 { background: #047857; } .c2 { background: #b45309; } .c3 { background: #6d28d9; }
  code { background: #0f172a; padding: 2px 4px; border-radius: 4px; word-break: break-all; }
</style>
</head>
<body>
  <h2>Local LLM Tokenizer Chatbot</h2>
  <div class="grid">
    <div class="panel">
      <div id="chat"></div>
      <textarea id="prompt" rows="3" placeholder="Type text or paste code..."></textarea>
      <div>
        <button class="send" onclick="send()">Send</button>
        <button class="clear" onclick="clearChat()">Clear</button>
      </div>
    </div>
    <div class="panel" id="inspector">
      <h3>Token Inspector</h3>
      <p>Send a message to inspect token chunks, IDs, and cumulative history usage.</p>
    </div>
  </div>
<script>
let history = [];
async function send() {
  const input = document.getElementById('prompt');
  const text = input.value.trim();
  if (!text) return;
  input.value = '';
  const res = await fetch('/tokenize', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({message: text, history})
  });
  const data = await res.json();
  history = data.history;
  renderChat();
  renderInspector(data);
}
function clearChat() {
  history = [];
  document.getElementById('chat').innerHTML = '';
  document.getElementById('inspector').innerHTML = '<h3>Token Inspector</h3><p>History cleared.</p>';
}
function renderChat() {
  const chat = document.getElementById('chat');
  chat.innerHTML = history.map(m => `<div class="msg ${m.role === 'user' ? 'user' : 'bot'}">${escapeHtml(m.content)}</div>`).join('');
  chat.scrollTop = chat.scrollHeight;
}
function renderInspector(d) {
  const pills = d.user_tokens.map((t, i) => `<span class="token c${i % 4}">${escapeHtml(t)}</span>`).join('');
  document.getElementById('inspector').innerHTML = `
    <h3>Cumulative Context: ${d.total_tokens} tokens</h3>
    <p><strong>Latest Prompt:</strong> ${d.user_tokens.length} tokens | ${d.char_count} chars (${d.ratio} chars/token)</p>
    <div>${pills}</div>
    <p><strong>Token IDs:</strong><br><code>[${d.user_ids.join(', ')}]</code></p>
  `;
}
function escapeHtml(s) {
  return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode("utf-8"))

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length))
        msg = payload["message"]
        history = payload["history"]

        reply = f"Received {len(msg)} chars.\nSample code:\ndef greet():\n    return 'Hi!'"
        history.append({"role": "user", "content": msg})
        history.append({"role": "assistant", "content": reply})

        ids = encoding.encode(msg)
        tokens = [
            encoding.decode([i]).replace(" ", "·").replace("\n", "↵") for i in ids
        ]
        total = sum(len(encoding.encode(m["content"])) + 4 for m in history)

        resp = {
            "history": history,
            "user_tokens": tokens,
            "user_ids": ids,
            "char_count": len(msg),
            "ratio": round(len(msg) / len(tokens), 2) if tokens else 0,
            "total_tokens": total,
        }
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(resp).encode("utf-8"))


if __name__ == "__main__":
    print("Running at http://127.0.0.1:8000 (Press Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
