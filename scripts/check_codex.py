"""Check real Codex CLI skill discovery in a disposable profile without starting a turn."""
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
import tempfile
import threading
import time

from adopt import install, plan
from install_orch import register

ROOT = Path(__file__).resolve().parents[1]


def inventory(executable, home, projects):
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), CODEX_HOME=str(home / ".codex"))
    replies = queue.Queue()

    def read():
        try:
            for line in process.stdout:
                replies.put(json.loads(line))
        finally:
            replies.put(None)

    def request(method, params, number=None):
        message = dict(method=method, params=params)
        if number:
            message["id"] = number
        process.stdin.write(json.dumps(message) + "\n")
        process.stdin.flush()
        if number:
            while True:
                response = replies.get(timeout=20)
                if response is None:
                    raise RuntimeError("Codex stopped before replying")
                if response.get("id") == number:
                    if "error" in response:
                        raise RuntimeError(response["error"])
                    return response["result"]

    with subprocess.Popen([executable, "app-server", "--stdio"], cwd=projects[0], env=env,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          encoding="utf-8") as process:
        thread = threading.Thread(target=read, daemon=True)
        thread.start()
        try:
            info = request("initialize", {"clientInfo": {"name": "sdlc_check", "version": "1"}}, 1)
            if Path(info["codexHome"]).resolve() != (home / ".codex").resolve():
                raise RuntimeError("CLI did not select the temporary profile")
            request("initialized", {})
            result = request("skills/list", {"cwds": list(map(str, projects)), "forceReload": True}, 2)
            return {Path(row["cwd"]).resolve(): row["skills"] for row in result["data"]}
        finally:
            process.stdin.close()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            thread.join(timeout=2)


def main():
    executable = shutil.which("codex")
    if not executable:
        raise SystemExit("Codex CLI is unavailable")
    print(subprocess.check_output([executable, "--version"], text=True, stderr=subprocess.DEVNULL).strip())
    profile = tempfile.TemporaryDirectory(prefix="orch-check-")
    try:
        home = Path(profile.name).resolve()
        plain, pinned = home / "plain", home / "pinned"
        for project in (plain, pinned):
            (project / ".git").mkdir(parents=True)
        install(pinned, plan(ROOT, pinned, "both"))
        source = home / "standalone"
        only = source / "skills/sdlc-orch/SKILL.md"
        only.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / "skills/sdlc-orch/SKILL.md", only)
        entry, = register(source, home, True, ("codex",))
        only.unlink()
        if list(entry.parent.iterdir()) != [entry]:
            raise SystemExit("Unexpected standalone support files")
        rows = inventory(executable, home, [plain, pinned])
        if any(s["name"].startswith("sdlc-") and s["name"] != "sdlc-orch"
               for s in rows[plain]):
            raise SystemExit("Unexpected SDLC skill in isolated project")
        for project, scope, path in ((plain, "user", entry),
                                     (pinned, "repo", pinned / ".agents/skills/sdlc-orch/SKILL.md")):
            if not any(s["enabled"] and s["name"] == "sdlc-orch" and s["scope"] == scope
                       and Path(s["path"]).resolve() == path.resolve() for s in rows[project]):
                raise SystemExit(f"Missing enabled {scope} entry in {project.name}")
            print(f"PASS {scope} discovery in {project.name}")
        register(ROOT, home, True, ("codex",), "uninstall")
        if any(Path(s["path"]).resolve() == entry for s in inventory(executable, home, [plain])[plain]):
            raise SystemExit("Removed registration still discovered")
        print("PASS removal. Discovery only. No model turns started.")
    finally:
        for attempt in range(10):
            try:
                profile.cleanup()
                break
            except PermissionError:
                if attempt == 9:
                    raise
                time.sleep(0.5)


if __name__ == "__main__":
    main()
