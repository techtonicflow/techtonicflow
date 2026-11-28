// webrun: starts the site with Wrangler's built-in Cloudflare Tunnel and opens the tunnel link in your browser.
//   npm run webrun              -> local site + Cloudflare Tunnel (opens the https://...trycloudflare.com link)
//   npm run webrun -- --local   -> local site only (opens http://localhost:8787)
import { spawn, execSync } from "node:child_process";
import { existsSync } from "node:fs";

const win = process.platform === "win32";
const localOnly = process.argv.includes("--local");
const local = "http://localhost:8787";

if (!existsSync("node_modules")) {
  console.log("Installing packages (first run only)...");
  execSync(win ? "npm.cmd install" : "npm install", { stdio: "inherit" });
}

const openBrowser = (url) => {
  const cmd = win ? `start "" "${url}"` : process.platform === "darwin" ? `open "${url}"` : `xdg-open "${url}"`;
  try { execSync(cmd, { stdio: "ignore" }); } catch {}
};

const args = ["wrangler", "dev", "--port", "8787", ...(localOnly ? [] : ["--tunnel"])];
const dev = spawn(win ? "npx.cmd" : "npx", args, { stdio: ["inherit", "pipe", "pipe"], shell: win });

let opened = false;
const watch = (stream, out) => stream.on("data", (buf) => {
  out.write(buf);
  if (opened) return;
  const text = buf.toString();
  const tunnel = (text.match(/https:\/\/[a-z0-9-]+\.trycloudflare\.com/g) || []).find((u) => !u.startsWith("https://api."));
  if (tunnel) {
    opened = true;
    console.log(`\n  Opening ${tunnel}  (Ctrl+C to stop)\n`);
    setTimeout(() => openBrowser(tunnel), 1500); // give the tunnel a moment to register
  } else if (localOnly && /Ready on/.test(text)) {
    opened = true;
    openBrowser(local);
  }
});
watch(dev.stdout, process.stdout);
watch(dev.stderr, process.stderr);

process.on("SIGINT", () => { dev.kill("SIGINT"); });
dev.on("exit", (code) => process.exit(code ?? 0));
