// Sage frontend wired to api.py (FastAPI + PostgreSQL)
const API_URL = "http://localhost:8000";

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
    showError(err.message || `Could not reach the Sage server at ${API_URL}.`);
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
    btn.classList.toggle("on", Boolean(currentChat.id) && String(chat.id) === String(currentChat.id));
    btn.addEventListener("click", async () => {
      await openSavedChat(chat.id, chat.title);
      setDrawerOpen(false);
    });
    li.appendChild(btn);
    list.appendChild(li);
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
    el.textContent = part;
    body.appendChild(el);
  });
  wrapper.appendChild(body);
  return wrapper;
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
  renderRecentList();
  $("thread").scrollTop = $("thread").scrollHeight;
}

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
    $("temp").checked = false;
    renderThread();
  } catch (err) {
    console.error("Failed to load chat:", err);
  }
}

/* ---------- Messaging ---------- */
async function sendMessage(presetText) {
  const text = (presetText ?? $("input").value).trim();
  if (!text) return;

  $("input").value = "";
  autosizeInput();

  const isTemp = $("temp").checked;
  currentChat.temp = isTemp;

  currentChat.msgs.push({ role: "user", text });
  renderThread();

  const thinking = document.createElement("p");
  thinking.className = "thinking";
  thinking.textContent = "Sage is checking your documents…";
  $("msgs").appendChild(thinking);
  $("thread").scrollTop = $("thread").scrollHeight;
  $("send").disabled = true;

  let reply;
  try {
    const data = await apiFetch("/api/chat", {
      method: "POST",
      body: JSON.stringify({
        message: text,
        chat_id: currentChat.id,
        temporary: isTemp,
      }),
    });
    reply = data.answer;
    if (!isTemp && data.chat_id) {
      currentChat.id = String(data.chat_id);
      currentChat.title = data.title || currentChat.title;
      await loadRecentChats();
    }
  } catch (err) {
    if (err.status === 401) {
      reply = "Your session expired. Please log out and log in again.";
    } else if (err.message && err.message !== `HTTP ${err.status}`) {
      reply = err.message;
    } else {
      reply = `I can't reach the Sage server at ${API_URL}. Start the Python backend, then send your question again.`;
    }
  } finally {
    $("send").disabled = false;
  }

  currentChat.msgs.push({ role: "bot", text: reply });
  renderThread();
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