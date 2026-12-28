"""Exercise the full per-user installer with local archives and disposable profiles."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = os.name == "nt"


class FullInstallTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name).resolve()
        self.home = self.base / "test profile"
        self.home.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        self.env.pop("CODEX_HOME", None)
        self.manifest = json.loads((ROOT / "framework.json").read_text(encoding="utf-8"))
        self.names = self.manifest["skills"]
        if WINDOWS and not shutil.which("pwsh"):
            self.skipTest("PowerShell 7 unavailable")

    def archive(self, label):
        # Only include known framework resources. Do not package local settings or build output.
        files = set(self.manifest["required_files"]) | {"framework.json", "VERSION"}
        files.update("skills/" + name + "/SKILL.md" for name in self.names)
        path = self.base / (label + (".zip" if WINDOWS else ".tar.gz"))
        if WINDOWS:
            with zipfile.ZipFile(path, "w") as bundle:
                for item in sorted(files):
                    bundle.write(ROOT / item, label + "/" + item)
        else:
            with tarfile.open(path, "w:gz") as bundle:
                for item in sorted(files):
                    bundle.add(ROOT / item, arcname=label + "/" + item)
        return path

    def launch(self, archive, target="both", success=True):
        if WINDOWS:
            command = ["pwsh", "-NoProfile", "-File", str(ROOT / "install.ps1"),
                       "-ProfileRoot", str(self.home), "-Archive", str(archive), "-Target", target]
        else:
            command = ["sh", str(ROOT / "install.sh"), "--archive", str(archive), "--target", target]
        result = subprocess.run(command, env=self.env, cwd=self.home, capture_output=True,
                                text=True, timeout=120)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result

    def test_install_reinstall_upgrade_and_preserve_edits(self):
        first, second = self.archive("first"), self.archive("second")
        preferences = self.home / ".sdlc/INSTRUCTIONS.md"
        preferences.parent.mkdir()
        preferences.write_text("my preferences")
        self.launch(first, "codex")
        self.assertFalse((self.home / ".claude").exists())
        self.launch(first)
        self.launch(first)
        old = (self.home / ".codex/skills/sdlc-orch/SKILL.md").read_bytes()
        self.launch(second)
        current = (self.home / ".codex/skills/sdlc-orch/SKILL.md").read_bytes()
        self.assertNotEqual(current, old)
        for host in (".codex", ".claude"):
            directory = self.home / host / "skills"
            self.assertEqual(sorted(p.name for p in directory.iterdir()), sorted(self.names))
            for name in self.names:
                body = (directory / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn("name: " + name + "\n", body)
                procedure = "sdlc-orchestrator" if name == "sdlc-orch" else name
                self.assertIn("skills/" + procedure + "/SKILL.md", body)
                root = Path(next(line for line in body.splitlines() if "/.sdlc/framework/" in line))
                self.assertTrue((root / "skills" / procedure / "SKILL.md").is_file())
                self.assertTrue((root / "core/GLOBAL_INSTRUCTIONS.md").is_file())
        modified = self.home / ".claude/skills/sdlc-review-cycle/SKILL.md"
        modified.write_text("local changes")
        self.launch(first, success=False)
        self.assertEqual(modified.read_text(), "local changes")
        self.assertEqual((self.home / ".codex/skills/sdlc-orch/SKILL.md").read_bytes(), current)
        self.assertEqual(preferences.read_text(), "my preferences")

    @unittest.skipIf(WINDOWS, "Unix shell safeguard")
    def test_refuse_linked_destination(self):
        outside = self.base / "other"
        outside.mkdir()
        (self.home / ".claude").symlink_to(outside, target_is_directory=True)
        self.launch(self.archive("sample"), success=False)
        self.assertFalse((self.home / ".codex").exists())
        self.assertEqual(list(outside.iterdir()), [])
