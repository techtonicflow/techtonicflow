// Starts the site locally and opens it in your browser once it's ready.
import { spawn, execSync } from "node:child_process";
import { existsSync } from "node:fs";

const win = process.platform === "win32";
if (!existsSync("node_modules")) {
  console.log("Installing packages (first run only)...");
  execSync(win ? "npm.cmd install" : "npm install", { stdio: "inherit" });
}

const url = "http://localhost:8787";
const dev = spawn(win ? "npx.cmd" : "npx", ["wrangler", "dev", "--port", "8787"], { stdio: "inherit", shell: win });

const open = () => {
  const cmd = win ? `start "" "${url}"` : process.platform === "darwin" ? `open ${url}` : `xdg-open ${url}`;
  try { execSync(cmd, { stdio: "ignore" }); } catch {}
};

let tries = 0;
const wait = setInterval(async () => {
  tries++;
  try {
    const res = await fetch(url + "/api/health");
    if (res.ok) { clearInterval(wait); console.log(`\nSite running at ${url} (press Ctrl+C to stop)\n`); open(); }
  } catch {}
  if (tries > 60) clearInterval(wait);
}, 1000);

dev.on("exit", (code) => process.exit(code ?? 0));
