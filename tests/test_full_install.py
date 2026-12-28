"""Exercise the full per-user installer with local archives and disposable profiles."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from profile_install import rollback_profile, write_profile_file
from managed_hooks import check_profile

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
        self.env.pop("CLAUDE_CONFIG_DIR", None)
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
            command = ["sh", str(ROOT / "install.sh"), "--profile-root", str(self.home),
                       "--archive", str(archive), "--target", target]
        result = subprocess.run(command, env=self.env, cwd=self.home, capture_output=True,
                                text=True, timeout=120)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result

    def test_profile_release_integrity(self):
        archive = self.archive("source")
        shutil.unpack_archive(archive, self.base)
        source = self.base / "source"
        installed = self.home / "installed"
        shutil.copytree(source, installed)
        check_profile(source, installed)
        version = installed / "VERSION"
        version.write_bytes(b"x" * version.stat().st_size)
        with self.assertRaisesRegex(ValueError, "Modified release file"):
            check_profile(source, installed)
        version.unlink()
        with self.assertRaisesRegex(ValueError, "Missing release entries"):
            check_profile(source, installed)
        version.hardlink_to(source / "VERSION")
        with self.assertRaisesRegex(ValueError, "Unexpected release entry"):
            check_profile(source, installed)
        version.unlink()
        (source / "core/GLOBAL_INSTRUCTIONS.md").unlink()
        with self.assertRaisesRegex(ValueError, "Incomplete framework archive"):
            check_profile(source, installed)

    def test_reuse_rejects_extra_files(self):
        archive = self.archive("reuse")
        self.launch(archive, "codex")
        settings = self.home / ".codex/hooks.json"
        before = settings.read_bytes()
        kit, = (self.home / ".sdlc/framework").iterdir()
        extra = kit / "scripts/unexpected.py"
        extra.write_text("# local edit")
        result = self.launch(archive, success=False)
        self.assertIn("Unexpected release entry", result.stderr)
        self.assertEqual(extra.read_text(), "# local edit")
        self.assertEqual(settings.read_bytes(), before)
        self.assertFalse((self.home / ".claude/settings.json").exists())
        extra.unlink()
        self.launch(archive)
        self.assertTrue((self.home / ".claude/settings.json").is_file())

    def test_install_reinstall_upgrade_and_preserve_edits(self):
        first, second = self.archive("first"), self.archive("second")
        preferences = self.home / ".sdlc/INSTRUCTIONS.md"
        preferences.parent.mkdir()
        preferences.write_text("my preferences")
        guide = self.home / ".codex/AGENTS.md"
        guide.parent.mkdir()
        guide.write_text("Existing instructions", encoding="utf-8")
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
                self.assertTrue((root / "scripts/aspnet_security.py").is_file())
                self.assertTrue((root / "security/AspNetCore/Sdlc.Security.AspNetCore.csproj").is_file())
                self.assertIn("AnimationTree", (root / "skills/sdlc-godot/SKILL.md").read_text(encoding="utf-8"))
                self.assertIn("security verify", (root / "skills/sdlc-orchestrator/SKILL.md").read_text(encoding="utf-8"))
        for config in (self.home / ".codex/hooks.json", self.home / ".claude/settings.json"):
            hooks = json.loads(config.read_text(encoding="utf-8"))["hooks"]
            for name in ("SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse", "Stop"):
                self.assertEqual(len(hooks[name]), 1)
                self.assertIn("sdlc_guard.py", hooks[name][0]["hooks"][0]["command"])
        self.assertTrue(guide.read_text(encoding="utf-8").startswith("Existing instructions"))
        for entry in (guide, self.home / ".claude/CLAUDE.md"):
            body = entry.read_text(encoding="utf-8")
            self.assertEqual(body.count("<!-- agentic-sdlc:begin -->"), 1)
            self.assertIn("skills/sdlc-orch/SKILL.md", body)
            self.assertIn("core/GLOBAL_INSTRUCTIONS.md", body)
        modified = self.home / ".claude/skills/sdlc-review-cycle/SKILL.md"
        modified.write_text("local changes")
        self.launch(first, success=False)
        self.assertEqual(modified.read_text(), "local changes")
        self.assertEqual((self.home / ".codex/skills/sdlc-orch/SKILL.md").read_bytes(), current)
        self.assertEqual(preferences.read_text(), "my preferences")

    @unittest.skipUnless(WINDOWS, "PowerShell profile rollback")
    def test_failed_second_host_is_retryable(self):
        archive = self.archive("retry")
        guide = self.home / ".codex/AGENTS.md"
        guide.parent.mkdir()
        guide.write_bytes(b"personal notes\r\n")
        conflict = self.home / ".claude/skills"
        conflict.parent.mkdir()
        conflict.write_text("preserve")
        self.launch(archive, success=False)
        self.assertEqual(guide.read_bytes(), b"personal notes\r\n")
        self.assertEqual(conflict.read_text(), "preserve")
        self.assertFalse((self.home / ".codex/hooks.json").exists())
        self.assertFalse((self.home / ".sdlc/full-codex.json").exists())
        self.assertEqual(list((self.home / ".codex/skills").glob("sdlc-*")), [])
        conflict.rename(conflict.with_name("original"))
        self.launch(archive)
        self.assertTrue((self.home / ".claude/skills/sdlc-orch/SKILL.md").is_file())

    def test_profile_lock_and_legacy_empty_folder(self):
        archive = self.archive("restart")
        lock = self.home / ".sdlc/.install-lock"
        lock.parent.mkdir()
        lock.write_text("another installation")
        self.launch(archive, success=False)
        self.assertEqual(lock.read_text(), "another installation")
        self.assertFalse((self.home / ".codex").exists())
        lock.unlink()
        skill = self.home / ".codex/skills/sdlc-orch"
        skill.mkdir(parents=True)
        custom = skill / ".notes"
        custom.write_text("keep")
        self.launch(archive, "codex", success=False)
        self.assertEqual(custom.read_text(), "keep")
        custom.rename(self.home / ".notes")
        self.launch(archive, "codex")
        self.assertTrue((skill / "SKILL.md").is_file())
        self.assertFalse(lock.exists())

    def test_shell_rollback_preserves_late_edits(self):
        settings = self.home / "settings.json"
        before = self.base / "original"
        staged = self.base / "new"
        before.write_text("original")
        settings.write_text("original")
        staged.write_text("installed")
        old = (settings, before, staged, self.base / "settings-done")
        skill = (self.home / "skills/sdlc-orch/SKILL.md", self.base / "missing", staged,
                 self.base / "skill-done")
        write_profile_file(*skill)
        write_profile_file(*old)
        settings.write_text("changed by user")
        with self.assertRaisesRegex(ValueError, "Rollback incomplete"):
            rollback_profile([skill, old])
        self.assertEqual(settings.read_text(), "changed by user")
        self.assertEqual(before.read_text(), "original")
        self.assertFalse(skill[0].parent.exists())

    @unittest.skipIf(WINDOWS, "POSIX shell profile recovery")
    def test_shell_second_host_failure_and_retry(self):
        archive = self.archive("recovery")
        guide = self.home / ".codex/AGENTS.md"
        guide.parent.mkdir()
        guide.write_text("personal")
        lock = self.home / ".claude/settings.json.lock"
        lock.parent.mkdir()
        lock.write_text("another writer")
        self.launch(archive, success=False)
        self.assertEqual(lock.read_text(), "another writer")
        self.assertEqual(guide.read_text(), "personal")
        self.assertFalse((self.home / ".sdlc/managed/codex/sdlc-orch").exists())
        self.assertFalse((self.home / ".codex/skills/sdlc-orch").exists())
        lock.unlink()
        self.launch(archive)
        self.assertTrue((self.home / ".claude/skills/sdlc-orch/SKILL.md").is_file())

    def test_codex_override_and_preserved_custom_routing(self):
        override = self.home / ".codex/AGENTS.override.md"
        override.parent.mkdir()
        override.write_text("Project preferences", encoding="utf-8")
        archive = self.archive("automatic")
        self.launch(archive, "codex")
        self.assertIn("Project preferences", override.read_text(encoding="utf-8"))
        self.assertFalse((self.home / ".codex/AGENTS.md").exists())
        self.assertIn("agentic-sdlc:begin", override.read_text(encoding="utf-8"))
        override.write_text("<!-- agentic-sdlc:begin --> custom", encoding="utf-8")
        self.launch(archive, "codex", success=False)
        self.assertEqual(override.read_text(encoding="utf-8"), "<!-- agentic-sdlc:begin --> custom")

    @unittest.skipIf(WINDOWS, "Unix shell safeguard")
    def test_refuse_linked_destination(self):
        outside = self.base / "other"
        outside.mkdir()
        (self.home / ".claude").symlink_to(outside, target_is_directory=True)
        self.launch(self.archive("sample"), success=False)
        self.assertFalse((self.home / ".codex").exists())
        self.assertEqual(list(outside.iterdir()), [])
