/*
 * SCINQ chat widget.
 *
 * Add it to any page with one tag, just before </body>:
 *   <script src="https://YOUR-HOST/chat.js" data-api-url="https://YOUR-BOT-URL" defer></script>
 *
 * - data-api-url: where the bot server runs. Leave it out when the page is
 *   served by the bot server itself (like demo.html).
 * - chat.css must sit next to chat.js; it is loaded automatically.
 *
 * The widget lives inside a "shadow DOM", a private box the shop's theme
 * CSS can't reach, so the Shopify theme can't break its look (and vice versa).
 */
(function () {
  "use strict";

  // ---- Settings -----------------------------------------------------------
  var script = document.currentScript;
  var API_URL = ((script && script.dataset.apiUrl) || "").replace(/\/$/, "");
  var CSS_URL = script ? script.src.replace(/chat\.js(\?.*)?$/, "chat.css") : "chat.css";
  var SUPPORT_EMAIL = "support@scinq.in";
  var MAX_CHARS = 500;
  var STORAGE_KEY = "scinq-chat-history";
  var GREETING =
    "Hi! I'm the SCINQ assistant. Ask me about our creams, ingredients, " +
    "shipping or returns, or I can suggest a routine for you.";
  var QUICK_QUESTIONS = [
    "Suggest a routine for me",
    "How long does delivery take?",
    "Which cream helps stressed skin?",
  ];
  var SORRY = "Sorry, I couldn't answer just now. Please try again, or email " + SUPPORT_EMAIL + ".";

  // ---- State --------------------------------------------------------------
  var history = loadHistory(); // [{role: "user"|"assistant", content: "..."}]
  var busy = false;
  var ui = {};

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", buildWidget);
  } else {
    buildWidget();
  }

  // ---- Building the widget ------------------------------------------------
  function buildWidget() {
    var host = document.createElement("div");
    host.id = "scinq-chat";
    document.body.appendChild(host);
    var root = host.attachShadow({ mode: "open" });

    root.innerHTML =
      '<link rel="stylesheet" href="' + CSS_URL + '">' +
      '<button class="launcher" type="button" aria-label="Open SCINQ chat" aria-expanded="false">' +
      '  <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16v12H7l-3 3z"/></svg>' +
      "</button>" +
      '<section class="panel" role="dialog" aria-label="SCINQ chat assistant" hidden>' +
      "  <header>" +
      '    <div class="title"><strong>SCINQ Assistant</strong>' +
      "      <span>AI assistant · may make mistakes</span></div>" +
      '    <button class="icon new-chat" type="button" aria-label="Start a new chat" title="New chat">&#8635;</button>' +
      '    <button class="icon close" type="button" aria-label="Close chat" title="Close">&times;</button>' +
      "  </header>" +
      '  <div class="messages" aria-live="polite"></div>' +
      '  <div class="quick"></div>' +
      '  <form class="composer">' +
      '    <textarea rows="1" maxlength="' + MAX_CHARS + '" placeholder="Type your question…" aria-label="Your message"></textarea>' +
      '    <button class="send" type="submit" aria-label="Send">' +
      '      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 20l18-8L3 4v6l12 2-12 2z"/></svg>' +
      "    </button>" +
      "  </form>" +
      "  <footer>" +
      '    <span class="count">0/' + MAX_CHARS + "</span>" +
      '    <a href="mailto:' + SUPPORT_EMAIL + '">Talk to a human</a>' +
      "  </footer>" +
      "</section>";

    ui.launcher = root.querySelector(".launcher");
    ui.panel = root.querySelector(".panel");
    ui.messages = root.querySelector(".messages");
    ui.quick = root.querySelector(".quick");
    ui.form = root.querySelector(".composer");
    ui.input = root.querySelector("textarea");
    ui.send = root.querySelector(".send");
    ui.count = root.querySelector(".count");

    ui.launcher.addEventListener("click", togglePanel);
    root.querySelector(".close").addEventListener("click", togglePanel);
    root.querySelector(".new-chat").addEventListener("click", newChat);
    ui.form.addEventListener("submit", function (event) {
      event.preventDefault();
      sendMessage(ui.input.value);
    });
    ui.input.addEventListener("keydown", function (event) {
      // Enter sends; Shift+Enter makes a new line.
      if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage(ui.input.value);
      }
    });
    ui.input.addEventListener("input", function () {
      ui.count.textContent = ui.input.value.length + "/" + MAX_CHARS;
      autoGrow();
    });
    ui.panel.addEventListener("keydown", function (event) {
      if (event.key === "Escape") togglePanel();
    });

    showConversation();
  }

  function togglePanel() {
    var opening = ui.panel.hidden;
    ui.panel.hidden = !opening;
    ui.launcher.setAttribute("aria-expanded", String(opening));
    ui.launcher.classList.toggle("open", opening);
    if (opening) {
      ui.input.focus();
      scrollToBottom();
    } else {
      ui.launcher.focus();
    }
  }

  function newChat() {
    if (busy) return;
    history = [];
    saveHistory();
    showConversation();
    ui.input.focus();
  }

  // Draw the greeting, any saved messages, and the quick-question buttons.
  function showConversation() {
    ui.messages.replaceChildren();
    addBubble("assistant", GREETING);
    history.forEach(function (message) {
      addBubble(message.role, message.content);
    });
    showQuickQuestions(history.length === 0);
  }

  function showQuickQuestions(show) {
    ui.quick.replaceChildren();
    if (!show) return;
    QUICK_QUESTIONS.forEach(function (question) {
      var button = document.createElement("button");
      button.type = "button";
      button.textContent = question;
      button.addEventListener("click", function () {
        sendMessage(question);
      });
      ui.quick.appendChild(button);
    });
  }

  // ---- Sending a message and streaming the answer -------------------------
  async function sendMessage(text) {
    text = text.trim();
    if (!text || busy) return;

    setBusy(true);
    showQuickQuestions(false);
    ui.input.value = "";
    ui.count.textContent = "0/" + MAX_CHARS;
    autoGrow();

    history.push({ role: "user", content: text });
    addBubble("user", text);
    var bubble = addBubble("assistant", "");
    bubble.classList.add("typing");

    var answer = "";
    try {
      var response = await fetch(API_URL + "/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ messages: history }),
      });

      if (!response.ok) {
        // e.g. message too long or chat too long: the server explains why.
        var problem = await response.json().catch(function () { return {}; });
        throw new Error(typeof problem.detail === "string" ? problem.detail : SORRY);
      }

      await readEvents(response, function (event, data) {
        if (event === "text") {
          answer += data.text;
          bubble.classList.remove("typing");
          renderText(bubble, answer);
          scrollToBottom();
        } else if (event === "error") {
          throw new Error(data.message || SORRY);
        }
      });

      if (!answer) throw new Error(SORRY);
      history.push({ role: "assistant", content: answer });
    } catch (error) {
      bubble.classList.remove("typing");
      // Network problems (TypeError) or broken data (SyntaxError) get the
      // general "sorry"; messages we created ourselves are shown as they are.
      var technical = error instanceof TypeError || error instanceof SyntaxError;
      var message = !technical && error && error.message ? error.message : SORRY;
      if (answer) {
        // Part of the answer arrived before the problem: keep it.
        history.push({ role: "assistant", content: answer });
        renderText(bubble, answer + "\n\n" + message);
      } else {
        // No answer at all: forget the question so the chat stays in order.
        history.pop();
        renderText(bubble, message);
        bubble.classList.add("error");
      }
    } finally {
      saveHistory();
      setBusy(false);
      scrollToBottom();
    }
  }

  // Read a Server-Sent Events stream. Events are separated by a blank line;
  // each has an "event:" line and a "data:" line holding JSON.
  async function readEvents(response, onEvent) {
    var reader = response.body.getReader();
    var decoder = new TextDecoder();
    var buffer = "";
    while (true) {
      var chunk = await reader.read();
      if (chunk.done) break;
      buffer += decoder.decode(chunk.value, { stream: true });
      var blocks = buffer.split("\n\n");
      buffer = blocks.pop(); // the last piece may be incomplete; keep it for later
      blocks.forEach(function (block) {
        var event = "message";
        var data = "";
        block.split("\n").forEach(function (line) {
          if (line.indexOf("event:") === 0) event = line.slice(6).trim();
          if (line.indexOf("data:") === 0) data += line.slice(5).trim();
        });
        if (data) onEvent(event, JSON.parse(data));
      });
    }
  }

  // ---- Showing text safely ------------------------------------------------
  function addBubble(role, text) {
    var bubble = document.createElement("div");
    bubble.className = "msg " + role;
    renderText(bubble, text);
    ui.messages.appendChild(bubble);
    scrollToBottom();
    return bubble;
  }

  // Shows the bot's text with clickable links/emails and **bold**, without
  // ever using innerHTML, so text from the model can't inject code into the page.
  var PATTERN = /(https?:\/\/[^\s)<>]*[^\s)<>.,!?:;'"]|[\w.+-]+@[\w-]+(?:\.[\w-]+)+|\*\*[^*\n]+\*\*)/g;

  function renderText(element, text) {
    element.replaceChildren();
    text.split(PATTERN).forEach(function (part, index) {
      if (!part) return;
      var isMatch = index % 2 === 1; // split() puts the matches at odd positions
      if (!isMatch) {
        element.appendChild(document.createTextNode(part));
      } else if (part.indexOf("**") === 0) {
        var strong = document.createElement("strong");
        strong.textContent = part.slice(2, -2);
        element.appendChild(strong);
      } else {
        var link = document.createElement("a");
        link.textContent = part;
        if (part.indexOf("http") === 0) {
          link.href = part;
          link.target = "_blank";
          link.rel = "noopener noreferrer";
        } else {
          link.href = "mailto:" + part;
        }
        element.appendChild(link);
      }
    });
  }

  // ---- Small helpers ------------------------------------------------------
  function setBusy(value) {
    busy = value;
    ui.input.disabled = value;
    ui.send.disabled = value;
    if (!value) ui.input.focus();
  }

  function scrollToBottom() {
    ui.messages.scrollTop = ui.messages.scrollHeight;
  }

  function autoGrow() {
    ui.input.style.height = "auto";
    ui.input.style.height = Math.min(ui.input.scrollHeight, 120) + "px";
    // Only show a scrollbar once the box has reached its biggest size.
    ui.input.style.overflowY = ui.input.scrollHeight > 120 ? "auto" : "hidden";
  }

  // The chat is remembered while the tab is open, so it survives moving
  // between pages of the shop. Closing the tab forgets it.
  function loadHistory() {
    try {
      var saved = JSON.parse(sessionStorage.getItem(STORAGE_KEY));
      return Array.isArray(saved) ? saved : [];
    } catch (error) {
      return [];
    }
  }

  function saveHistory() {
    try {
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(history));
    } catch (error) {
      // Private browsing can block storage; the chat still works without it.
    }
  }
})();
