// chat.js — bot avatar, timestamps, character counter

const chatWindow = document.getElementById("chat-window");
const chatForm   = document.getElementById("chat-form");
const userInput  = document.getElementById("user-input");
const resetBtn   = document.getElementById("reset-btn");
const charCounter = document.getElementById("char-counter");
const MAX_CHARS = 300;

// Set initial message timestamp
document.getElementById("init-time").textContent = getTime();

// Character counter
userInput.addEventListener("input", () => {
  const len = userInput.value.length;
  charCounter.textContent = `${len} / ${MAX_CHARS}`;
  charCounter.classList.toggle("warn", len > MAX_CHARS * 0.85);
});

function getTime() {
  return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function appendMessage(sender, text) {
  const row = document.createElement("div");
  row.className = `msg-row ${sender}`;

  if (sender === "bot") {
    const avatar = document.createElement("div");
    avatar.className = "bot-avatar";
    avatar.textContent = "🤝";
    row.appendChild(avatar);
  }

  const wrap = document.createElement("div");
  wrap.className = "msg-wrap";

  const bubble = document.createElement("div");
  bubble.className = `msg ${sender}-msg`;
  bubble.textContent = text;

  const time = document.createElement("span");
  time.className = "msg-time";
  time.textContent = getTime();

  wrap.appendChild(bubble);
  wrap.appendChild(time);
  row.appendChild(wrap);

  chatWindow.appendChild(row);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function showTyping() {
  const row = document.createElement("div");
  row.className = "msg-row bot";
  row.id = "typing-row";

  const avatar = document.createElement("div");
  avatar.className = "bot-avatar";
  avatar.textContent = "🤝";

  const wrap = document.createElement("div");
  wrap.className = "msg-wrap";
  wrap.innerHTML = `<div class="msg bot-msg typing"><span></span><span></span><span></span></div>`;

  row.appendChild(avatar);
  row.appendChild(wrap);
  chatWindow.appendChild(row);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function hideTyping() {
  const row = document.getElementById("typing-row");
  if (row) row.remove();
}

async function sendMessage(message) {
  appendMessage("user", message);
  showTyping();
  charCounter.textContent = `0 / ${MAX_CHARS}`;
  charCounter.classList.remove("warn");

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
    if (!res.ok) throw new Error("Request failed");
    const data = await res.json();
    hideTyping();
    appendMessage("bot", data.response);
  } catch (err) {
    hideTyping();
    appendMessage("bot", "Something went wrong reaching support. Please try again in a moment.");
    console.error(err);
  }
}

chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const message = userInput.value.trim();
  if (!message) return;
  userInput.value = "";
  sendMessage(message);
});

function bindChips() {
  document.querySelectorAll(".hint-chip").forEach((chip) => {
    chip.addEventListener("click", () => sendMessage(chip.dataset.msg));
  });
}
bindChips();

resetBtn.addEventListener("click", async () => {
  await fetch("/reset", { method: "POST" });
  chatWindow.innerHTML = `
    <div class="msg-row bot">
      <div class="bot-avatar">🤝</div>
      <div class="msg-wrap">
        <div class="msg bot-msg">Hi, I'm here to help with orders, returns, refunds, or anything else. What's going on?</div>
        <span class="msg-time">${getTime()}</span>
      </div>
    </div>
    <div class="hint-row">
      <button class="hint-chip" data-msg="Where is my order 1004?">📦 Track order #1004</button>
      <button class="hint-chip" data-msg="What's your refund policy?">💳 Refund policy</button>
      <button class="hint-chip" data-msg="Can I cancel an order?">❌ Cancel an order</button>
    </div>
  `;
  bindChips();
});
