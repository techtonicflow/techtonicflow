(() => {
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const icon = (id) => `<svg class="i"><use href="#i-${id}"/></svg>`;

  const year = $("#year");
  if (year) year.textContent = new Date().getFullYear();

  /* Scroll progress bar + active nav link */
  const bar = $("#progress-bar");
  const onScroll = () => {
    const h = document.documentElement;
    const p = h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight);
    if (bar) bar.style.transform = `scaleX(${p})`;
  };
  document.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  const links = $$("nav a[href^='#']");
  const spy = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      links.forEach((a) => a.classList.toggle("is-active", a.getAttribute("href") === "#" + e.target.id));
    });
  }, { rootMargin: "-45% 0px -50% 0px" });
  $$("main section[id]").forEach((s) => spy.observe(s));

  /* Live flow player */
  const scenarios = [
    { outcome: "No re-keying, and every invoice is tracked.", steps: [
      ["pp", "mail", "Invoice arrives in shared mailbox", "Outlook"],
      ["ai", "scan", "Read supplier, totals and PO lines", "AI Builder"],
      ["data", "db", "Match against open orders", "Azure SQL"],
      ["pp", "users", "Over £5,000? Approve in Teams", "Approvals"],
      ["ui", "pointer", "Key into the finance system", "UiPath"],
      ["pp", "check", "File and log the result", "SharePoint"],
    ]},
    { outcome: "Everyday IT requests sorted inside the chat.", steps: [
      ["ai", "chat", "Employee asks for help in Teams", "Copilot Studio"],
      ["ai", "search", "Answer from your IT policies", "SharePoint"],
      ["pp", "zap", "Access request runs an agent flow", "Agent flow"],
      ["api", "users", "Add the user to the right group", "Graph API"],
      ["api", "plug", "Raise and close the ticket", "ITSM API"],
      ["ai", "check", "Confirm back in the chat", "Teams"],
    ]},
    { outcome: "Reports are ready before anyone logs in.", steps: [
      ["az", "clock", "Starts at 02:00 every night", "Azure Function"],
      ["api", "plug", "Pull new records page by page", "REST API"],
      ["az", "key", "Credentials from Key Vault", "Key Vault"],
      ["data", "db", "Load and merge into tables", "Azure SQL"],
      ["data", "chart", "Refresh the dashboards", "Power BI"],
      ["pp", "mail", "Email a summary of the run", "Outlook"],
    ]},
    { outcome: "The portal with no API, handled every day.", steps: [
      ["ui", "queue", "Work items added to a queue", "Orchestrator"],
      ["ui", "globe", "Log in to the supplier portal", "Browser"],
      ["ui", "pointer", "Search and download statements", "UI automation"],
      ["ai", "doc", "Read the PDFs", "Document Understanding"],
      ["ui", "users", "Send exceptions to a person", "Action Center"],
      ["data", "table", "Write results to Excel and SQL", "SQL"],
    ]},
  ];

  const list = $("#steps-live");
  const outcome = $("#outcome");
  const tabs = $$(".tabs button");
  let current = 0, step = -1, timer = null, userPicked = false, visible = true;

  const render = (i) => {
    const s = scenarios[i];
    list.innerHTML = s.steps.map(([d, ic, lbl, tool]) =>
      `<li data-d="${d}"><span class="ico">${icon(ic)}</span><span class="lbl">${lbl}</span><span class="tool">${tool}</span></li>`).join("");
    outcome.querySelector("span").textContent = s.outcome;
    outcome.classList.remove("show");
    tabs.forEach((t, n) => t.setAttribute("aria-selected", String(n === i)));
  };

  const tick = () => {
    const items = $$("li", list);
    step++;
    if (step < items.length) {
      items.forEach((li, n) => { li.classList.toggle("on", n === step); li.classList.toggle("done", n < step); });
      timer = setTimeout(tick, 1100);
    } else if (step === items.length) {
      items.forEach((li) => { li.classList.remove("on"); li.classList.add("done"); });
      outcome.classList.add("show");
      timer = setTimeout(tick, 2600);
    } else {
      if (!userPicked) current = (current + 1) % scenarios.length;
      start(current);
    }
  };

  const start = (i) => {
    clearTimeout(timer);
    current = i; step = -1;
    render(i);
    if (reduce) {
      $$("li", list).forEach((li) => li.classList.add("done"));
      outcome.classList.add("show");
      return;
    }
    if (visible) timer = setTimeout(tick, 400);
  };

  if (list) {
    tabs.forEach((t) => t.addEventListener("click", () => { userPicked = true; start(Number(t.dataset.s)); }));
    new IntersectionObserver(([e]) => {
      visible = e.isIntersecting;
      if (!visible) clearTimeout(timer);
      else if (!reduce) { clearTimeout(timer); timer = setTimeout(tick, 300); }
    }).observe($("#player"));
    start(0);
  }

  /* Capability filter + spotlight */
  const cards = $$("#cap-grid .cap");
  const chips = $$("#capabilities .filters .chip");
  const glow = $$(".cap");
  chips.forEach((c) => {
    const f = c.dataset.f;
    c.querySelector(".n").textContent = f === "all" ? cards.length : cards.filter((k) => k.dataset.d === f).length;
    c.addEventListener("click", () => {
      chips.forEach((x) => { x.classList.toggle("is-on", x === c); x.setAttribute("aria-pressed", String(x === c)); });
      cards.forEach((k) => k.classList.toggle("hide", f !== "all" && k.dataset.d !== f));
    });
  });
  glow.forEach((k) => k.addEventListener("pointermove", (e) => {
    const r = k.getBoundingClientRect();
    k.style.setProperty("--mx", `${e.clientX - r.left}px`);
    k.style.setProperty("--my", `${e.clientY - r.top}px`);
  }));

  /* Timeline progress */
  const tl = $("#timeline");
  if (tl) new IntersectionObserver(([e], o) => {
    if (e.isIntersecting) { tl.style.setProperty("--p", 1); o.disconnect(); }
  }, { threshold: 0.4 }).observe(tl);

  /* Savings calculator */
  const gbp = (n) => "£" + Math.round(n).toLocaleString("en-GB");
  const hours = $("#c-hours"), rate = $("#c-rate"), cover = $("#c-cover");
  let estimateText = "";
  const calc = () => {
    if (!hours) return;
    const h = +hours.value, r = +rate.value, c = +cover.value / 100;
    const saved = h * 52 * c;
    $("#o-hours").textContent = h;
    $("#o-rate").textContent = "£" + r;
    $("#o-cover").textContent = Math.round(c * 100) + "%";
    $("#r-hours").textContent = Math.round(saved).toLocaleString("en-GB");
    $("#r-cost").textContent = gbp(saved * r);
    [hours, rate, cover].forEach((el) => {
      const pct = ((el.value - el.min) / (el.max - el.min)) * 100;
      el.style.setProperty("--fill", pct + "%");
    });
    estimateText = `${h} hrs/week at £${r}/hr, ${Math.round(c * 100)}% automatable: about ${Math.round(saved)} hrs and ${gbp(saved * r)} a year`;
  };
  [hours, rate, cover].forEach((el) => el && el.addEventListener("input", calc));
  calc();

  /* Contact form */
  const form = $("#request");
  if (!form) return;
  const status = $("#status");
  const button = form.querySelector("button[type=submit]");
  const label = button.querySelector(".btn-label");
  const started = $("#f-started");
  started.value = Date.now();

  $("#use-estimate")?.addEventListener("click", () => {
    $("#f-estimate").value = estimateText;
    const msg = form.elements.message;
    if (!msg.value.includes("Estimate:")) msg.value = `Estimate: ${estimateText}\n\n` + msg.value;
    $("#contact").scrollIntoView({ behavior: reduce ? "auto" : "smooth" });
    setTimeout(() => msg.focus({ preventScroll: true }), reduce ? 0 : 600);
  });

  const showErrors = (fields = {}) => {
    ["name", "email", "message"].forEach((key) => {
      const input = form.elements[key];
      const text = fields[key] || "";
      $("#e-" + key).textContent = text;
      input.classList.toggle("invalid", Boolean(text));
      input.setAttribute("aria-invalid", text ? "true" : "false");
      text ? input.setAttribute("aria-describedby", "e-" + key) : input.removeAttribute("aria-describedby");
    });
  };

  const check = () => {
    const f = {};
    if (!form.elements.name.value.trim()) f.name = "Enter your name.";
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(form.elements.email.value.trim())) f.email = "Enter an email address like name@company.com.";
    if (form.elements.message.value.trim().length < 10) f.message = "Tell me a little about what you want to automate (at least 10 characters).";
    return f;
  };

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    status.className = "status";
    status.textContent = "";
    const local = check();
    showErrors(local);
    if (Object.keys(local).length) { form.elements[Object.keys(local)[0]].focus(); return; }

    const fd = new FormData(form);
    const body = Object.fromEntries(fd.entries());
    body.area = fd.getAll("area");

    button.disabled = true;
    label.textContent = "Sending…";
    try {
      const res = await fetch(form.action, {
        method: "POST",
        headers: { "content-type": "application/json", accept: "application/json" },
        body: JSON.stringify(body),
      });
      const data = await res.json().catch(() => ({}));
      if (res.ok && data.ok) {
        const email = form.elements.email.value.trim();
        form.reset();
        started.value = Date.now();
        status.className = "status ok";
        status.textContent = `Thanks, your request has been sent. I'll be in touch at ${email}.`;
      } else {
        showErrors(data.fields);
        status.className = "status bad";
        status.textContent = data.error || "Your request didn't go through. Email stephen@techtonicflow.com instead.";
      }
    } catch {
      status.className = "status bad";
      status.textContent = "You appear to be offline. Check your connection and send again.";
    } finally {
      button.disabled = false;
      label.textContent = "Send request";
    }
  });
})();
