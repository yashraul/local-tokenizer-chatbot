# Local LLM Tokenizer Chatbot

A lightweight, zero-framework web UI built with Python's standard library and OpenAI's `tiktoken` to visualize how LLM tokenizers (BPE) split prompts into subword chunks, integer IDs, and cumulative conversation context.

## Features

- Live subword token breakdown with visible spaces (`·`) and newlines (`↵`)
- Vocabulary integer ID inspection (`o200k_base` encoding)
- Cumulative multi-turn chat history token counter
- Optional local LLM integration via [Ollama](https://ollama.com)

## Quick Start

1. **Install dependencies:**

   ```bash
   pip3 install -r requirements.txt
   ```

2. **Run the server:**

   ```bash
   python3 tokenizer_chatbot.py
   ```

3. **Open in browser:**
   Navigate to `http://127.0.0.1:8000`

# It uses only tiktoken and Python's built-in http.server to serve the exact same browser UI

# NEXT STEPS to this code connect to LLM

Option 1: Connect to a Real Local LLM via Ollama (100% Free & Offline)

1. Download and install Ollama from ollama.com, then pull a lightweight model in your terminal:bash
   ollama pull llama3.2
   Use code with caution.
2. Update the do_POST method in your tokenizer_chatbot.py file to forward your conversation history to Ollama's local API (http://localhost:11434/api/chat):

python
import urllib.request

# Inside Handler.do_POST, replace the hardcoded `reply = ...` line with:

req = urllib.request.Request(
"http://localhost:11434/api/chat",
data=json.dumps({
"model": "llama3.2",
"messages": history + [{"role": "user", "content": msg}],
"stream": False,
}).encode("utf-8"),
headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(req) as response:
result = json.loads(response.read().decode("utf-8"))
reply = result["message"]["content"]
