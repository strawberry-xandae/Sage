// Sage frontend wired to api.py (FastAPI + PostgreSQL)
// Same origin when api.py serves the page (port 8000); otherwise call the API on 8000.
const API_URL = location.port === "8000" ? "" : "http://localhost:8000";

const $ = (id) => document.getElementById(id);

const store = {
  get(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw === null ? fallback : JSON.parse(raw);
    } catch {
      return fallback;
    }
  },
  set(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch {
      /* ignore quota errors */
    }
  },
  remove(key) {
    try {
      localStorage.removeItem(key);
    } catch {
      /* ignore quota errors */
    }
  },
};

/* ---------- State ---------- */
let authMode = "login";
let authToken = null;
let currentUser = null;
let chats = [];
let currentChat = { id: null, title: "New chat", msgs: [], temp: false };
let sending = false; // true while Sage is answering; blocks a second send (bug 3)

const SUGGESTIONS = [
  ["Write", "Draft a polite summary of my uploaded documents"],
  ["Learn", "Explain the key concepts in simple terms"],
  ["Plan", "List the important deadlines and action items"],
];

async function apiFetch(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (options.body && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }
  if (authToken) {
    headers.Authorization = `Bearer ${authToken}`;
  }

  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
  });

  let data = null;
  try {
    data = await res.json();
  } catch {
    data = null;
  }

  if (!res.ok) {
    const msg = (data && (data.detail || data.message)) || `HTTP ${res.status}`;
    const err = new Error(msg);
    err.status = res.status;
    throw err;
  }

  return data;
}

/* ---------- Auth ---------- */
function switchAuthMode(nextMode) {
  authMode = nextMode;
  $("authTabs").dataset.active = authMode;
  document.querySelectorAll("#authTabs button").forEach((btn) => {
    btn.classList.toggle("on", btn.dataset.mode === authMode);
  });
  const isSignup = authMode === "signup";
  $("nameRow").classList.toggle("hidden", !isSignup);
  $("pw2Row").classList.toggle("hidden", !isSignup);
  $("authTitle").textContent = isSignup ? "Create your account" : "Welcome back";
  $("authSub").textContent = isSignup
    ? "Sign up to start asking Sage about your documents."
    : "Log in to ask questions about your documents.";
  $("authBtn").textContent = isSignup ? "Sign up" : "Log in";
  $("pw").autocomplete = isSignup ? "new-password" : "current-password";
  $("authErr").textContent = "";
}

async function handleAuthSubmit(event) {
  event.preventDefault();
  const email = $("email").value.trim().toLowerCase();
  const password = $("pw").value;
  const showError = (msg) => {
    $("authErr").textContent = msg;
  };
  showError("");

  if (!/^\S+@\S+\.\S+$/.test(email)) return showError("Enter a valid email address.");
  if (password.length < 8) return showError("Password must be at least 8 characters.");

  let payload;
  let endpoint;
  if (authMode === "signup") {
    const name = $("name").value.trim();
    if (!name) return showError("Enter your full name.");
    if (password !== $("pw2").value) return showError("Passwords don't match.");
    endpoint = "/api/signup";
    payload = { name, email, password };
  } else {
    endpoint = "/api/login";
    payload = { email, password };
  }

  const btn = $("authBtn");
  btn.disabled = true;
  try {
    const data = await apiFetch(endpoint, {
      method: "POST",
      body: JSON.stringify(payload),
    });
    authToken = data.token;
    currentUser = data.user;
    store.set("sage_token", authToken);
    await startApp();
  } catch (err) {
    showError(err.message || `Could not reach the Sage server at ${API_URL || location.origin}.`);
  } finally {
    btn.disabled = false;
  }
}

async function handleLogout() {
  try {
    if (authToken) {
      await apiFetch("/api/logout", { method: "POST" });
    }
  } catch {
    /* ignore network error on logout */
  }
  authToken = null;
  currentUser = null;
  store.remove("sage_token");
  location.reload();
}

/* ---------- UI & Drawer ---------- */
function setDrawerOpen(isOpen) {
  $("side").classList.toggle("open", isOpen);
  $("scrim").classList.toggle("on", isOpen);
}

function initSuggestionCards() {
  $("cards").innerHTML = SUGGESTIONS.map(
    ([title, prompt]) =>
      `<button type="button" data-q="${prompt}"><b>${title}</b><span>${prompt}</span></button>`
  ).join("");
  $("cards").querySelectorAll("button").forEach((btn) => {
    btn.addEventListener("click", () => sendMessage(btn.dataset.q));
  });
}

function autosizeInput() {
  const textarea = $("input");
  textarea.style.height = "auto";
  textarea.style.height = `${Math.min(textarea.scrollHeight, 170)}px`;
}

/* ---------- Chat Rendering ---------- */
function renderRecentList() {
  const list = $("recent");
  list.innerHTML = "";
  chats.forEach((chat) => {
    const li = document.createElement("li");
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = chat.title;
    btn.classList.toggle(
      "on",
      !currentChat.temp && Boolean(currentChat.id) && String(chat.id) === String(currentChat.id)
    );
    btn.addEventListener("click", async () => {
      await openSavedChat(chat.id, chat.title);
      setDrawerOpen(false);
    });
    li.appendChild(btn);
    list.appendChild(li);
  });
}

const CITE_RE = /(\[[^\[\]]+:\d+\])/;

// Shows [file:chunk] as a small chip; everything else stays plain text.
function appendWithCitations(parent, text) {
  text.split(CITE_RE).forEach((piece) => {
    if (CITE_RE.test(piece)) {
      const chip = document.createElement("span");
      chip.className = "cite";
      chip.textContent = piece.slice(1, -1);
      chip.title = "Source: file and chunk number";
      parent.appendChild(chip);
    } else if (piece) {
      parent.appendChild(document.createTextNode(piece));
    }
  });
}

function createMessageBubble({ role, text }) {
  const wrapper = document.createElement("div");
  wrapper.className = `msg ${role}`;
  if (role === "user") {
    const bubble = document.createElement("div");
    bubble.textContent = text;
    wrapper.appendChild(bubble);
    return wrapper;
  }
  wrapper.innerHTML = `<div class="who">Sage</div>`;
  const body = document.createElement("div");
  body.className = "txt";
  text.split(/```(?:\w+)?\n?/).forEach((part, index) => {
    const el = document.createElement(index % 2 === 1 ? "pre" : "span");
    if (index % 2 === 1) el.textContent = part;
    else appendWithCitations(el, part);
    body.appendChild(el);
  });
  wrapper.appendChild(body);
  return wrapper;
}

function showThinking() {
  const thinking = document.createElement("p");
  thinking.className = "thinking";
  thinking.textContent = "Sage is checking your documents…";
  $("msgs").appendChild(thinking);
  $("thread").scrollTop = $("thread").scrollHeight;
}

function renderThread() {
  const container = $("msgs");
  container.innerHTML = "";

  const isEmpty = currentChat.msgs.length === 0;
  $("wrap").classList.toggle("is-empty", isEmpty);
  $("emptyHero").classList.toggle("hidden", !isEmpty);
  $("bottomDock").classList.toggle("hidden", isEmpty);
  $("box").classList.toggle("compact", !isEmpty);

  (isEmpty ? $("heroSlot") : $("bottomDock")).appendChild($("composerBox"));

  currentChat.msgs.forEach((msg) => container.appendChild(createMessageBubble(msg)));
  if (currentChat.pending) showThinking(); // this chat is still waiting for Sage
  renderRecentList();
  $("thread").scrollTop = $("thread").scrollHeight;
}

// The checkbox decides the mode of a NEW chat only (bug 4).
function startNewChat() {
  currentChat = { id: null, title: "New chat", msgs: [], temp: $("temp").checked };
  renderThread();
}

async function loadRecentChats() {
  try {
    const rows = await apiFetch("/api/chats");
    chats = Array.isArray(rows) ? rows : [];
  } catch (err) {
    if (err.status === 401) {
      authToken = null;
      store.remove("sage_token");
      $("app").classList.add("hidden");
      $("auth").classList.remove("hidden");
    }
    chats = [];
  }
  renderRecentList();
}

async function openSavedChat(chatId, fallbackTitle = "Chat") {
  try {
    const data = await apiFetch(`/api/chats/${chatId}`);
    const mappedMsgs = (data.messages || []).map((m) => ({
      role: m.role === "assistant" ? "bot" : "user",
      text: m.content,
    }));
    currentChat = {
      id: String(data.id),
      title: data.title || fallbackTitle,
      msgs: mappedMsgs,
      temp: false,
    };
    $("temp").checked = false; // saved chats are never temporary
    renderThread();
  } catch (err) {
    console.error("Failed to load chat:", err);
  }
}

/* ---------- Messaging ---------- */
async function sendMessage(presetText) {
  const text = (presetText ?? $("input").value).trim();
  if (!text || sending) return; // bug 3: Enter, Send and suggestion cards all stop here
  sending = true;
  $("send").disabled = true;

  $("input").value = "";
  autosizeInput();

  // Bug 2: keep a reference to the chat this message belongs to,
  // so the reply goes there even if the user opens another chat meanwhile.
  const chat = currentChat;
  chat.msgs.push({ role: "user", text });
  chat.pending = true;
  renderThread();

  let reply;
  try {
    const data = await apiFetch("/api/chat", {
      method: "POST",
      body: JSON.stringify({
        message: text,
        chat_id: chat.id, // bug 1: temporary chats now send their id too
        temporary: chat.temp, // bug 4: the chat's own mode, not the checkbox's current state
      }),
    });
    reply = data.answer;
    if (data.chat_id) chat.id = String(data.chat_id); // bug 1: store the id for temp chats as well
    if (!chat.temp) {
      chat.title = data.title || chat.title;
      await loadRecentChats();
    }
  } catch (err) {
    if (err.status === 401) {
      reply = "Your session expired. Please log out and log in again.";
    } else if (err.message && err.message !== `HTTP ${err.status}`) {
      reply = err.message;
    } else {
      reply = `I can't reach the Sage server at ${API_URL || location.origin}. Start the Python backend, then send your question again.`;
    }
  } finally {
    sending = false;
    chat.pending = false;
    $("send").disabled = false;
  }

  chat.msgs.push({ role: "bot", text: reply });
  if (chat === currentChat) renderThread(); // bug 2: only redraw if the user is still looking at it
}

/* ---------- Boot ---------- */
async function startApp() {
  $("auth").classList.add("hidden");
  $("app").classList.remove("hidden");
  $("meName").textContent = currentUser?.name || currentUser?.email || "Account";
  $("temp").checked = false;
  startNewChat();
  await loadRecentChats();
}

async function init() {
  initSuggestionCards();
  document.querySelectorAll("#authTabs button").forEach((btn) => {
    btn.addEventListener("click", () => switchAuthMode(btn.dataset.mode));
  });
  $("authForm").addEventListener("submit", handleAuthSubmit);
  $("logout").addEventListener("click", handleLogout);
  $("newChat").addEventListener("click", () => {
    startNewChat();
    setDrawerOpen(false);
  });
  // Bug 4: switching Temporary on or off always starts a fresh chat in that mode.
  $("temp").addEventListener("change", startNewChat);
  $("menu").addEventListener("click", () => setDrawerOpen(!$("side").classList.contains("open")));
  $("scrim").addEventListener("click", () => setDrawerOpen(false));
  $("send").addEventListener("click", () => sendMessage());
  $("input").addEventListener("input", autosizeInput);
  $("input").addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  });

  const savedToken = store.get("sage_token", null);
  if (savedToken) {
    authToken = savedToken;
    try {
      currentUser = await apiFetch("/api/me");
      await startApp();
    } catch {
      authToken = null;
      store.remove("sage_token");
    }
  }
}

init();