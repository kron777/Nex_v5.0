async function apiFetch(url, options = {}) {
  const r = await fetch(url, options);
  if (!r.ok) throw new Error(`${url} → ${r.status}`);
  return r.json();
}

function esc(s) {
  // Escapes for BOTH HTML body and quoted-attribute contexts. Many sinks
  // interpolate esc(...) inside title="..."/data-*="..." attributes, where an
  // unescaped " would break out and inject an event handler; escaping quotes
  // too closes that with no visible change in body text (C4 hardening).
  return String(s ?? "")
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

function appendChat(role, text, meta) {
  const log = document.getElementById("chat-log");
  const div = document.createElement("div");
  div.className = "chat-msg " + (role === "user" ? "user-msg" : "nex-msg");
  div.innerHTML = `<div class="who">${role === "user" ? "you" : "nex"}</div>`
    + `<div class="text">${esc(text)}</div>`
    + (meta ? `<div class="chat-meta">${esc(meta)}</div>` : "");
  log.appendChild(div);
  log.scrollTop = log.scrollHeight;
}

let lastChatTs = Math.floor(Date.now() / 1000) - 60;  // start 1 min ago
async function refreshChatRecent() {
  try {
    const data = await apiFetch(`/api/chat/recent?since=${lastChatTs}`);
    if (!data || !data.messages) return;
    for (const m of data.messages) {
      if (m.timestamp > lastChatTs) lastChatTs = m.timestamp;
      // Skip messages from session_id we already rendered via sendChat
      // (those came from a direct user prompt; auto-pulled ones come from
      // session_id 'internal_focus_loop' or similar daemon-written rows)
      if (m.session_id && m.session_id.startsWith("internal_")) {
        appendChat(m.role, m.content, "(unprompted: " + (m.register || "") + ")");
      }
    }
  } catch (e) { /* silent */ }
}
setInterval(refreshChatRecent, 15000);  // every 15s

