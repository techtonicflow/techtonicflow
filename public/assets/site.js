(() => {
  const year = document.getElementById("year");
  if (year) year.textContent = new Date().getFullYear();

  // Respect reduced-motion for the SVG token animation.
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    document.querySelector(".flow svg")?.pauseAnimations?.();
  }

  const form = document.getElementById("request");
  if (!form) return;
  const status = document.getElementById("status");
  const button = form.querySelector("button[type=submit]");
  document.getElementById("f-started").value = Date.now();

  const showErrors = (fields = {}) => {
    for (const key of ["name", "email", "message"]) {
      const input = form.elements[key];
      const msg = document.getElementById("e-" + key);
      const text = fields[key] || "";
      msg.textContent = text;
      input.classList.toggle("invalid", Boolean(text));
      input.setAttribute("aria-invalid", text ? "true" : "false");
      if (text) input.setAttribute("aria-describedby", "e-" + key);
      else input.removeAttribute("aria-describedby");
    }
  };

  const checkLocally = () => {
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

    const local = checkLocally();
    showErrors(local);
    if (Object.keys(local).length) {
      form.elements[Object.keys(local)[0]].focus();
      return;
    }

    button.disabled = true;
    button.textContent = "Sending…";
    try {
      const res = await fetch(form.action, {
        method: "POST",
        headers: { "content-type": "application/json", accept: "application/json" },
        body: JSON.stringify(Object.fromEntries(new FormData(form).entries())),
      });
      const data = await res.json().catch(() => ({}));
      if (res.ok && data.ok) {
        const email = form.elements.email.value.trim();
        form.reset();
        document.getElementById("f-started").value = Date.now();
        status.className = "status ok";
        status.textContent = `Request sent. I'll reply to ${email}.`;
      } else {
        showErrors(data.fields);
        status.className = "status bad";
        status.textContent = data.error || "Your request didn't go through. Email stephen@techtonicflow.onmicrosoft.com instead.";
      }
    } catch {
      status.className = "status bad";
      status.textContent = "You appear to be offline. Check your connection and send again.";
    } finally {
      button.disabled = false;
      button.textContent = "Send request";
    }
  });
})();
