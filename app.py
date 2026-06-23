"""
app.py
Flask backend. Serves the chat UI and exposes a /chat endpoint
that routes messages through the SupportBot, grounded with
real data from knowledge_base.py.
"""

import os
import uuid
from flask import Flask, render_template, request, jsonify, session

from chatbot import SupportBot
from knowledge_base import build_context, init_db

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-this")

bot = SupportBot()

# Make sure the sample orders DB exists
init_db()


@app.route("/")
def home():
    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    session_id = session.get("session_id", "default")

    context_data = build_context(user_message)
    reply = bot.chat(session_id, user_message, context_data)

    return jsonify({"response": reply})


@app.route("/reset", methods=["POST"])
def reset():
    session_id = session.get("session_id", "default")
    bot.reset(session_id)
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
