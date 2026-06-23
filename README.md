# ShopEase Support Bot

A real, LLM-powered customer support chatbot — not rule-based. It uses the
Claude API for natural conversation, with responses grounded in actual data
(a SQLite "orders" table + FAQ facts) so it never invents order statuses or
policies.

## How it actually works

```
User message
   │
   ▼
build_context()  ──►  looks for an order ID / FAQ keywords in the message
   │                  pulls matching facts from orders.db / FAQS dict
   ▼
SupportBot.chat() ──► sends system prompt + grounding facts + full
   │                  conversation history to Claude
   ▼
Claude reasons over it, replies naturally, remembers context
   │
   ▼
Response shown in chat UI
```

This is the same general pattern real support tools (Intercom Fin, Zendesk AI)
use: an LLM for natural language understanding/generation, plus retrieval of
real business data so it stays factual.

## Setup

```bash
cd customer-support-bot
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your real Anthropic API key:

```bash
cp .env.example .env
```

```
ANTHROPIC_API_KEY=sk-ant-...
FLASK_SECRET_KEY=any-random-string
```

Get an API key at https://console.anthropic.com if you don't have one.

## Run it

```bash
python app.py
```

Open http://127.0.0.1:5000

A `orders.db` SQLite file is auto-created on first run with 4 sample orders
(IDs 1001–1004) so you can test order lookups immediately — try asking
"Where is my order 1004?"

## Project structure

```
customer-support-bot/
├── app.py              # Flask routes (/,  /chat,  /reset)
├── chatbot.py          # Claude API call + per-session conversation memory
├── knowledge_base.py   # SQLite orders + FAQ grounding (the "RAG" layer)
├── requirements.txt
├── .env.example
├── templates/
│   └── index.html      # Chat UI
└── static/
    ├── style.css
    └── chat.js
```

## What makes this "real world" vs a toy bot

- **No if/else pattern matching.** Claude actually parses intent, handles
  typos, slang, multi-turn follow-ups ("what about that other one?").
- **Grounded, not hallucinated.** The bot is instructed to only state facts
  it's been given via `context_data` — order status comes from a real DB
  query, not the model's imagination.
- **Conversation memory.** Each browser session keeps its own history
  (last 20 messages) so context carries across turns.
- **Escalation handling.** Keywords like "speak to a human" or signs of
  frustration trigger an escalation acknowledgment in the system prompt.

## Extending it for a project submission

- Swap the in-memory `sessions` dict in `chatbot.py` for Redis/a DB table
  if you want persistence across server restarts.
- Add streaming responses (Claude API supports `stream=True`) so replies
  type out live instead of arriving all at once.
- Add a `feedback` table to log thumbs up/down per response — good data
  to show in a project demo or report.
- Add simple auth so each logged-in user only sees their own orders.
