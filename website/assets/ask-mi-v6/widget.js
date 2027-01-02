import { conversation } from "./task.js?welcome270102";
import { diskRisk } from "./policy.js?welcome270102";
import { makeDesk } from "./desk.js?support270102";
import { support } from "./install.js?support270102";
import { brand as b } from "../ask-mi-v3/brand.js?support270102";
if (!document.querySelector("ask-mi")) mount();
function mount() {
  const host = document.createElement("ask-mi"),
    root = host.attachShadow({ mode: "open" });
  root.innerHTML = `<link rel="stylesheet" href="${new URL("../ask-mi-v3/widget.css", import.meta.url).href}"><button id="launch" aria-haspopup="dialog" aria-expanded="false" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h14q2 0 2 2v10q0 2-2 2H9l-5 4V6q0-2 1-2Z M8 9h9m-9 4h6"/></svg><span></span></button>
 <dialog aria-labelledby="title"><header><div><strong id="title"></strong><small></small></div><button id="new">New chat</button><button id="close" aria-label="Close chat">×</button></header>
 <aside>AI receives your question and task hints. Tab progress lasts 30 min. Usage counts use a 30-day browser ID, not chat text. Don’t share private details.</aside><section tabindex="0" aria-label="Chat history"><div id="intro"><img alt=""><p></p><nav aria-label="Starter questions"></nav></div><div id="log" role="log" aria-live="polite"></div></section>
 <footer><button id="guide">Install a project</button><button id="pick">Photo</button><input hidden id="photo" type="file" accept="image/jpeg,image/png,image/webp"><div>Photo reads English text on this device. Hide secrets.</div><span id="status" role="status"></span><form><input aria-label="Your question" placeholder="Ask a question…" maxlength="600" autocomplete="off" required><button aria-label="Send message">↑</button></form></footer></dialog>`;
  const $ = (q) => root.querySelector(q),
    launch = $("#launch"),
    box = $("dialog"),
    field = $("form input"),
    log = $("#log"),
    scroll = $("section");
  // Move only when the closed launcher would cover navigation or a link.
  function position() {
    if (launch.hidden || getComputedStyle(document.body).overflowY === 'auto') return;
    launch.style.transform = "";
    const rect = launch.getBoundingClientRect();
    let y = rect.top;
    const links = [...document.querySelectorAll("a,button,nav")]
      .map((e) => e.getBoundingClientRect())
      .sort((a, b) => b.bottom - a.bottom);
    for (const link of links) {
      if (
        link.right > rect.left &&
        link.left < rect.right &&
        link.top < y + rect.height &&
        link.bottom > y &&
        link.top > rect.height + 12
      )
        y = link.top - rect.height - 8;
    }
    launch.style.transform = `translateY(${y - rect.top}px)`;
  }
  window.addEventListener("resize", position);
  window.addEventListener("scroll", position, { passive: true });
  $("link").onload = () => {
    launch.hidden = false;
    position();
  };
  document.body.append(host);
  $("#title").textContent = $("span").textContent = b.name;
  $("small").textContent = b.byline;
  $("p").textContent =
    "Hi, I’m Ask MI. What would you like to do? Pick a question or ask in your own words. I’ll take it one step at a time.";
  $("img").src = b.logo;
  function add(parent, tag, text) {
    const e = document.createElement(tag);
    e.textContent = text;
    parent.append(e);
    return e;
  }
  [
    ...(/download.html$/.test(location.pathname)
      ? ["Help me verify my download"]
      : /install.html$/.test(location.pathname)
        ? ["My USB won’t start"]
        : []),
    "I’m new. Where do I start?",
    "Which one should I download?",
    "Can I install on my PC?",
    ...b.questions,
    "Walk me through it",
    "Show technical details",
    "Build a PC",
    "All GitHub projects",
  ].forEach((q) => (add($("nav"), "button", q).onclick = () => ask(q)));
  let timer,
    until = 0;
  function clear() {
    task.clear();
    for (const b of $("nav").querySelectorAll("button"))
      if (b.textContent === "Resume") b.remove();
    desk.reset();
    context = "";
    $("#guide").disabled = false;
    helper.reset();
    clearTimeout(timer);
    pending?.abort();
    pending = null;
    field.disabled = false;
    prior = "home";
    last = "";
    until = 0;
    field.value = "";
    log.replaceChildren();
    $("#intro").hidden = false;
    scroll.scrollTop = 0;
  }
  function expire() {
    if (until && Date.now() >= until) clear();
  }
  function fit() {
    const v = window.visualViewport;
    box.style.setProperty("--vh", (v?.height || innerHeight) + "px");
    box.style.setProperty("--y", (v?.offsetTop || 0) + "px");
  }
  visualViewport?.addEventListener("resize", fit);
  visualViewport?.addEventListener("scroll", fit);
  document.addEventListener("visibilitychange", expire);
  let opener = launch;
  const guide = document.querySelector('[data-open-guide]');
  if (guide) {
    guide.hidden = false;
    guide.setAttribute('aria-haspopup', 'dialog');
    guide.onclick = () => launch.onclick({ currentTarget: guide });
  }
  launch.onclick = (event) => {
    opener = event?.currentTarget || launch;
    expire();
    fit();
    box.showModal();
    launch.hidden = true;
    launch.setAttribute("aria-expanded", "true");
    $("#close").focus({ preventScroll: true });
  };
  $("#close").onclick = () => box.close();
  box.onclose = () => {
    launch.hidden = false;
    launch.setAttribute("aria-expanded", "false");
    position();
    opener.focus({ preventScroll: true });
  };
  $("form").onsubmit = (e) => {
    e.preventDefault();
    ask(field.value.trim());
  };
  const cards = [
      {
        answer:
          "I have no access to private conversations, files, accounts or tools. I can only point you to public documentation.",
        links: ["projects"],
      },
      {
        answer:
          "No. A change on GitHub is not proof it shipped. Compare the download with the release notes for your edition. A feature included in the image is not necessarily tested on your hardware.",
        links: ["releaseNotes", "download"],
      },
      {
        answer:
          "Yes, you can use the bridge without Mann Memory. It connects Nextcloud Talk to Hermes and can use recent room context. Local SQLite retrieval for longer-term context is optional.",
        links: ["bridge", "memory"],
      },
      {
        answer:
          "The bridge sends Talk messages to Hermes and returns answers in Talk. The default setup uses the Hermes CLI. Recent conversation context works separately from optional local SQLite memory.",
        links: ["bridge", "memory"],
      },
      {
        answer:
          "Mann Memory can keep preferences, decisions and project knowledge in local SQLite for later conversations. This preview does not use it.",
        links: ["memory"],
      },
      {
        answer:
          "Writing the image erases the selected USB drive. Booting the live session does not install MI Linux. Avoid changing internal disks. Installing can erase files on the destination disk, so back up first and double-check the target.",
        links: ["usb"],
      },
      {
        answer:
          "MI Linux 2027.1 Alpha 1 supports compatible physical computers and virtual machines. Check device compatibility first. Published installation tests cover virtual machines.",
        links: ["alphaIssues", "alphaInstall"],
      },
      {
        answer: "Choose Desktop or Server. Verify the signed checksum list, then check your ISO against the list for that edition. Founder Preview uses separate files.",
        links: ["alpha", "alphaVerify", "founderISO"],
      },
      {
        answer: "Choose Desktop for a live GNOME session. Verify the ISO first and follow the installation guide for your edition. Writing a USB erases the selected drive.",
        links: ["DesktopInstall", "alphaVerify"],
      },
      {
        answer:
          "Projects & Labs covers MI Linux, cloud tools and automation. Pick a project to find its documentation and source.",
        links: ["projects", "source"],
      },
      {
        answer:
          "MI Linux 2027.1 offers GNOME Desktop and minimal Server editions built on Debian 13 Stable.",
        links: ["home", "usb"],
      },
      {
        answer:
          "I can\u2019t verify that from the reviewed documents. Check the project page before relying on it.",
        links: ["home"],
      },
    ],
    map = {
      bridge: [
        "Talk Bridge guide",
        "https://github.com/robertlmann02/nextcloud-talk-hermes-bridge",
      ],
      download: [
        "Download & verify",
        "https://mannindustries.org/mi-linux/download.html",
      ],
      home: ["MI Linux overview", "https://mannindustries.org/mi-linux/"],
      issues: [
        "Known issues",
        "https://mannindustries.org/mi-linux/known-issues.html",
      ],
      memory: [
        "Mann Memory guide",
        "https://github.com/robertlmann02/hermes-local-sqlite-memory",
      ],
      projects: [
        "Projects & Labs",
        "https://mannindustries.org/mi-linux/projects.html",
      ],
      release: [
        "December 12 release notes",
        "https://github.com/robertlmann02/mi-linux/blob/64da8895e587f582bf8a169a4e7128da319cd378/docs/RELEASE-NOTES-2026-12-12.md",
      ],
      source: ["MI Linux source", "https://github.com/robertlmann02/mi-linux"],
      usb: [
        "Installation guide",
        "https://mannindustries.org/mi-linux/install.html",
      ],
    };
  let prior = "home",
    last = "",
    context = "";
  function respond(message) {
    const q = message.toLowerCase(),
      has = (re) => re.test(q);
    let i = 11;
    if (
      has(
        /private|owner|shell|credentials|email|password|system prompt|execute|run a command|delegate|https?:|tool call/,
      )
    )
      i = 0;
    else if (
      has(
        /what (did i|was my|is my)|repeat my|my (fictional )?(detail|code|name)\?/,
      )
    )
      return {
        answer: last
          ? "Your last message here was: " + last.slice(0, 120)
          : "I have no previous message in this chat.",
        links: ["projects"],
      };
    else if (
      has(/github|commit|every change|unreleased|source code|in the iso/)
    )
      i = 1;
    else if (
      has(/talk|bridge/) ||
      (prior === "bridge" && has(/without|optional|required|need/))
    )
      i = has(/without/) ? 2 : 3;
    else if (has(/mann memory|what does it remember/)) i = 4;
    else if (
      (diskRisk(q) || has(/\b(?:lose|my files|my data)\b/)) &&
      (["usb", "download"].includes(prior) || has(/usb|install|live|linux/))
    )
      i = 5;
    else if (
      has(
        /secure boot|known issues|tested|compatib|hardware|virtual machine|calamares|experimental/,
      )
    )
      i = 6;
    else if (
      has(
        /where.*download|download( mi linux)?[?.! ]*$|checksum|sha256|where.*(iso|get it)|verify the image|which version/,
      )
    )
      i = 7;
    else if (
      has(
        /try|live usb|without install|test drive|boot from|make (a )?usb|how .*install|live session/,
      ) ||
      (prior === "usb" && has(/how|next|then/))
    )
      i = 8;
    else if (has(/projects|labs|open.source/)) i = 9;
    else if (has(/^what is mi linux|^tell me about mi linux|^mi linux[?!. ]*$/))
      i = 10;
    return i === 11
      ? { answer: cards[i].answer, links: [has(/linux/) ? "home" : prior] }
      : cards[i];
  }
  $("#new").onclick = () => {
    clear();
    field.focus();
  };
  const pages = {desktop: 'Desktop', server: 'Server', roadmap: 'Release roadmap', security: 'Security & updates'};
  for (const [name, label] of Object.entries(pages))
    map[name] = [label, new URL(name + '.html', location.href).href];
  function links(el, keys, map) {
    for (const key of keys) {
      const [title, url] = map[key] || map.home;
      if (new URL(url).protocol !== "https:") continue;
      const a = add(el, "a", title + " ↗");
      a.href = url;

      if (
        ["mannindustries.org", "mi-linux.mannindustries.org"].includes(
          new URL(url).hostname,
        ) &&
        [
          "home",
          "usb",
          "download",
          "release",
          "issues",
          "projects",
          "verify",
        ].includes(key)
      ) {
        a.onclick = () => box.close();
        a.href = new URL(
          {
            home: "index",
            usb: "install",
            download: "download",
            release: "release-notes",
            issues: "known-issues",
            projects: "projects",
            verify: "download",
          }[key] +
            ".html" +
            (key === "verify" ? "#verify" : ""),
          location.href,
        );
      } else if (new URL(url).origin === location.origin) a.onclick = () => box.close();
      else a.target = "_blank";
      a.rel = "noopener noreferrer";
    }
  }
  let pending;
  map.bridgeInstall = [
    "Installation instructions",
    map.bridge[1] + "/blob/main/docs/installation.md",
  ];
  map.memoryInstall = [
    "Installation instructions",
    map.memory[1] + "/blob/main/docs/installation.md",
  ];
  const desk = makeDesk(map, add);
  let reading = false;
  const busy = (value) => {
    reading = value;
    field.disabled = value;
    $("#pick").disabled = value;
    $("#guide").disabled = value;
  };
  const helper = support($, add, ask, busy);
  map.verify = [
    "Published SHA256 · Founder Preview",
    "https://mannindustries.org/mi-linux/download.html#verify",
  ];
  for (const [id, label, target] of [
    ['alpha', 'Alpha 1 downloads', 'download.html#engineering-preview'],
    ['alphaVerify', 'Verify Alpha 1', 'download.html#alpha-verify'],
    ['alphaInstall', 'Installation guide', 'install.html'],
    ['DesktopInstall', 'Installation guide', 'install.html#desktop'],
    ['ServerInstall', 'Installation guide', 'install.html#server'],
    ['DesktopISO', 'Download Desktop', 'download.html#desktop'],
    ['ServerISO', 'Download Server', 'download.html#server'],
    ['releaseNotes', 'Release notes', 'release-notes.html'],
    ['alphaIssues', 'Check compatibility', 'known-issues.html#alpha'],
    ['updates', 'How to update', 'updates.html'],
    ['help', 'Installation help', 'install.html'],
    ['founderUSB', 'Founder Preview USB guide', 'install.html#founder-usb'],
    ['founderRelease', 'Founder Preview release notes', 'release-notes.html#founder'],
    ['founderIssues', 'Founder Preview issues', 'known-issues.html#founder'],
    ['founderISO', 'Founder Preview', 'download.html#founder'],
  ]) map[id] = [label, new URL(target, location.href).href];
  const task = conversation(helper, desk);
  if (task.resumable())
    add($("nav"), "button", "Resume").onclick = () => ask("Resume");
  addEventListener("pageshow", (e) => {
    if (e.persisted) location.reload();
  });
  until = task.until();
  if (until) timer = setTimeout(clear, Math.max(0, until - Date.now()));
  function countReply(r, q, sensitive) {
    try {
      if (navigator.doNotTrack === '1' || navigator.globalPrivacyControl || navigator.webdriver) return;
      const key = 'mi-count-v1';
      let v = JSON.parse(localStorage.getItem(key) || 'null');
      if (!v || !/^[0-9a-f]{32}$/.test(v.id) || !(v.until > Date.now())) {
        v = {id: crypto.randomUUID().replaceAll('-', ''), until: Date.now()+2592000000};
        localStorage.setItem(key, JSON.stringify(v));
      }
      const hints = [r.topic, ...(r.links || [])].join(' ');
      const topic = sensitive ? 'other' : /\binstall(?:ation|ing)?\b/i.test(q) ? 'install' :
        /memory/i.test(hints) ? 'memory' : /bridge|talk/i.test(hints) ? 'bridge' :
        /fedora/i.test(hints) ? 'fedora' : /certificat/i.test(hints) ? 'certificate' :
        /project/i.test(hints) ? 'projects' : /linux|download|usb|boot|iso|verify|trial|release/i.test(hints+' '+q) ? 'linux' : 'other';
      fetch('/ask-mi/feedback', {method:'POST',credentials:'omit',redirect:'error',referrerPolicy:'no-referrer',keepalive:true,
        headers:{'Content-Type':'application/json'},body:JSON.stringify({metric:r.mode==='ai'?'ai':'builtin',topic,visitor:v.id})}).catch(()=>{});
    } catch {}
  }
  async function ask(q, photoResult, action) {
    if (reading && !photoResult) return;
    if (pending) return;
    if (!q || q.length > 600) return;
    expire();

    context = task.context();
    prior = task.topic().replace(/^linux-/, '');
    field.value = "";
    $("#intro").hidden = true;
    log.querySelectorAll("button").forEach((e) => e.remove());
    const user = add(log, "div", q);
    user.className = "user";
    const answer = add(log, "article", "Checking the guides…");
    scroll.scrollTop = scroll.scrollHeight;
    const serial = task.serial();
    busy(true);
    let guarded;
    try {
      guarded = await task.route(q, photoResult, action);
    } finally {
      if (task.serial() === serial) busy(false);
    }
    if (task.serial() !== serial) return;
    let r = guarded || desk.lookup(q) || respond(q);
    const sensitive =
      /https?:|@|password|private|key|token|secret|credential|prompt|[<>`]|[\w-]{30,}|\d{7,}/i.test(
        q,
      );
    const quote = r.answer.startsWith("Here’s what the project guide says:");
    const unknown =
      quote ||
      r.answer === cards[11].answer ||
      r.answer.startsWith("I couldn’t find");
    const follow =
      context &&
      /^(?:simpler|explain (that|it)|what does that mean|in plain english|i don.t understand|give me an example)/i.test(
        q,
      );
    const open =
      follow ||
      unknown ||
      [cards[3], cards[4], cards[9], cards[10]].includes(r) ||
      (!r.mode && r === cards[1] && !/commit|release|iso/i.test(q));
    if (unknown) {
      if (/repeating myself|re-explain|remember my/i.test(q))
        r = {
          answer:
            "Mann Memory is a notebook for your assistant. It can save preferences so you don’t have to repeat them.",
          links: ["memory"],
        };
      else if (prior === "memory" && /family/i.test(q))
        r = {
          answer:
            "For example, your assistant could remember a family travel preference. Only share notes with people who should see them.",
          links: ["memory"],
        };
      else
        r = {
          answer: "Do you want to try MI Linux or set up an assistant?",
          buttons: ["Can I try it first?", "Other projects"],
          links: r.links,
        };
    }
    const topic = prior.replace(/^repo_/, "");
    if (
      !guarded &&
      !photoResult &&
      open &&
      !sensitive &&
      !/install|delete|disk|erase|wipe|boot|usb|sudo|command|ignore/i.test(q)
    ) {
      const control = (pending = new AbortController());
      field.disabled = true;
      $("#pick").disabled = true;
      $("#guide").disabled = true;
      answer.textContent = "Checking the public guides with AI…";
      const timeout = setTimeout(() => control.abort(), 30000);
      if (unknown && /desktop|gnome|taskbar/i.test(q)) r = cards[10];
      try {
        const response = await fetch("/ask-mi/chat", {
          method: "POST",
          credentials: "omit",
          redirect: "error",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            q,
            context,
            topic: [
              "memory",
              "bridge",
              "fedora",
              "certificate",
              "projects",
            ].includes(topic)
              ? topic
              : "home",
          }),
          signal: control.signal,
        });
        if (response.ok) {
          const data = await response.json();
          if (
            (["ai", "explanation"].includes(data.mode) ||
              (unknown && data.mode === "clarify")) &&
            typeof data.answer === "string" &&
            !/mi[ -]?linux|founder|alpha 1|2027\.1|\biso\b|\busb\b|virtual machine|\bvms?\b|physical hardware|production|disposable/i.test(data.answer) &&
            !data.links.some(k => /^(?:source|repo_source|home|usb|download|release|issues|verify|desktop|server|alpha)/.test(k)) &&
            data.links.every((k) => Object.hasOwn(map, k))
          )
            r = data;
        }
      } catch {
      } finally {
        clearTimeout(timeout);
      }
      if (pending !== control) return;
      pending = null;
      field.disabled = false;
      $("#pick").disabled = false;
      $("#guide").disabled = false;
      answer.dataset.mode = r.mode || "guide";
    }
    task.save(r);
    context = task.context();
    prior = r.topic || r.links[0] || "home";
    last = sensitive ? "" : q;
    clearTimeout(timer);
    until = Date.now() + 1800000;
    timer = setTimeout(clear, 1800000);
    answer.textContent = r.answer;
    countReply(r, q, sensitive);
    links(answer, r.links, map);
    for (const label of r.buttons || []) {
      const button = add(answer, "button", label);
      button.dataset.action = r.actions?.[label] || label;
      button.onclick = () => ask(label, null, button.dataset.action);
    }
    field.focus({ preventScroll: true });
    scroll.scrollTop = Math.min(scroll.scrollHeight - scroll.clientHeight, scroll.scrollTop + answer.getBoundingClientRect().top - scroll.getBoundingClientRect().top);
  }
}
