// webrun: starts the site locally, opens a Cloudflare Tunnel to it, and opens the public link in your browser.
//   npm run webrun              -> local site + Cloudflare Tunnel (opens the https://...trycloudflare.com link)
//   npm run webrun -- --local   -> local site only (opens http://localhost:8787)
import { spawn, execSync } from "node:child_process";
import { existsSync } from "node:fs";

const win = process.platform === "win32";
const localOnly = process.argv.includes("--local");
const port = 8787;
const local = `http://localhost:${port}`;
const children = [];

if (!existsSync("node_modules")) {
  console.log("Installing packages (first run only)...");
  execSync(win ? "npm.cmd install" : "npm install", { stdio: "inherit" });
}

const openBrowser = (url) => {
  const cmd = win ? `start "" "${url}"` : process.platform === "darwin" ? `open "${url}"` : `xdg-open "${url}"`;
  try { execSync(cmd, { stdio: "ignore" }); } catch {}
};

const stopAll = () => { children.forEach((c) => { try { c.kill(); } catch {} }); process.exit(0); };
process.on("SIGINT", stopAll);
process.on("SIGTERM", stopAll);

// 1. Local Worker
const dev = spawn(win ? "npx.cmd" : "npx", ["wrangler", "dev", "--port", String(port)], { stdio: "inherit", shell: win });
children.push(dev);
dev.on("exit", (code) => { children.forEach((c) => c !== dev && c.kill()); process.exit(code ?? 0); });

const waitForSite = async () => {
  for (let i = 0; i < 90; i++) {
    try { if ((await fetch(local + "/api/health")).ok) return true; } catch {}
    await new Promise((r) => setTimeout(r, 1000));
  }
  return false;
};

// 2. Cloudflare Tunnel (uses cloudflared from your PATH if the extension installed it, otherwise downloads it once)
const findCloudflared = async () => {
  try {
    execSync(win ? "where cloudflared" : "command -v cloudflared", { stdio: "ignore" });
    return "cloudflared";
  } catch {}
  const { bin, install } = await import("cloudflared");
  if (!existsSync(bin)) {
    console.log("Downloading cloudflared (first run only)...");
    await install(bin);
  }
  return bin;
};

const startTunnel = async () => {
  const exe = await findCloudflared();
  return new Promise((resolve) => {
    const t = spawn(exe, ["tunnel", "--no-autoupdate", "--url", local], { stdio: ["ignore", "pipe", "pipe"] });
    children.push(t);
    let found = false;
    const scan = (buf) => {
      if (found) return;
      const urls = buf.toString().match(/https:\/\/[a-z0-9-]+\.trycloudflare\.com/g) || [];
      const hit = urls.find((u) => !u.startsWith("https://api."));
      if (hit) { found = true; resolve(hit); }
    };
    t.stdout.on("data", scan);
    t.stderr.on("data", scan);
    t.on("exit", () => { if (!found) resolve(null); });
    setTimeout(() => { if (!found) resolve(null); }, 45000);
  });
};

(async () => {
  if (!(await waitForSite())) return;
  if (localOnly) {
    console.log(`\n  Site running at ${local}  (Ctrl+C to stop)\n`);
    return openBrowser(local);
  }
  console.log("\nStarting Cloudflare Tunnel...");
  const publicUrl = await startTunnel();
  if (!publicUrl) {
    console.log(`\n  Tunnel didn't start, opening the local site instead: ${local}\n`);
    return openBrowser(local);
  }
  // Give the tunnel a moment to register before opening it.
  await new Promise((r) => setTimeout(r, 2500));
  console.log(`\n  Local:   ${local}\n  Tunnel:  ${publicUrl}   (shareable while this is running)\n  Press Ctrl+C to stop both.\n`);
  openBrowser(publicUrl);
})();
