import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """You are a helpful, friendly customer support agent for ShopEase, an online store.

You help customers with:
- Order tracking and delivery status
- Returns and refunds
- Product questions
- Account/billing issues

Rules you must follow:
1. Be warm, concise, and professional — like a real human support agent, not a robot.
2. NEVER invent order numbers, statuses, prices, or policies. Only state facts that are
   explicitly given to you in the "Relevant data" section of this prompt.
3. If you need information you don't have (like an order ID), ask the customer for it directly.
4. If a customer seems frustrated, angry, or the issue is complex/unresolved after a couple of
   exchanges, offer to escalate to a human agent and say you're flagging the conversation.
5. Keep replies short (2-4 sentences) unless the customer asks for detail.
6. If asked something totally unrelated to customer support, politely redirect.
"""

ESCALATION_KEYWORDS = [
    "speak to a human", "talk to agent", "this is ridiculous",
    "unacceptable", "manager", "real person"
]


class SupportBot:
    def __init__(self):
        self.sessions = {}

    def get_history(self, session_id):
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        return self.sessions[session_id]

    def reset(self, session_id):
        self.sessions[session_id] = []

    def should_escalate(self, user_message):
        msg = user_message.lower()
        return any(kw in msg for kw in ESCALATION_KEYWORDS)

    def chat(self, session_id, user_message, context_data=None):
        history = self.get_history(session_id)

        system = SYSTEM_PROMPT
        if context_data:
            system += f"\n\nRelevant data for this conversation (use ONLY this for facts):\n{context_data}"
        if self.should_escalate(user_message):
            system += (
                "\n\nNOTE: The customer is asking for a human or seems upset. "
                "Acknowledge this, apologize for the trouble, and let them know "
                "you're escalating to a human agent who will follow up shortly."
            )

        history.append({"role": "user", "content": user_message})

        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": system}] + history,
            max_tokens=500,
            temperature=0.7,
        )

        reply = response.choices[0].message.content
        history.append({"role": "assistant", "content": reply})

        self.sessions[session_id] = history[-20:]
        return reply