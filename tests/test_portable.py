import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import install_orch as installer
from benchmark import matrix, summarize
from validate_framework import validate


class PortableTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.hosts = ("codex",)

    def install(self, action="install", root=ROOT):
        return installer.register(root, self.home, True, self.hosts, action)

    def test_only_one_file_required(self):
        source = self.home / "standalone"
        entry = source / "skills/sdlc-orch/SKILL.md"
        entry.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / "skills/sdlc-orch/SKILL.md", entry)
        expected = entry.read_bytes()
        paths = installer.register(source, self.home, True)
        entry.unlink()
        installer.register(source, self.home, action="doctor")
        for path in paths:
            self.assertEqual(path.read_bytes(), expected)
            self.assertEqual(list(path.parent.iterdir()), [path])
            content = path.read_text(encoding="utf-8")
            for marker in ("SOLID", "RACI", "SDD", "ADR", "wizard", "review", "INSTRUCTIONS.md"):
                self.assertIn(marker, content)
            for dependency in ("/SKILL.md", "skills/", "superpowers", "scripts/", "framework.json"):
                self.assertNotIn(dependency, content)

    def test_custom_host_directories(self):
        home = self.home.resolve()
        codex = home / "Codex Settings"
        claude = home / "Claude caf\u00e9"
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), CODEX_HOME=str(codex),
                   CLAUDE_CONFIG_DIR=str(claude), PYTHONUTF8="1")
        for action in ("install", "install", "doctor", "uninstall"):
            subprocess.run([sys.executable, str(ROOT / "scripts/install_orch.py"), action, "--write"],
                           env=env, capture_output=True, check=True)
            for folder in (codex, claude):
                self.assertEqual((folder / "skills/sdlc-orch/SKILL.md").is_file(), action != "uninstall")
        self.assertFalse((home / ".codex").exists() or (home / ".claude").exists())
        if os.name == "nt":
            self.assertEqual(installer.profile_key(codex), installer.profile_key(Path("\\\\?\\" + str(codex))))
        for path in ("relative", str(home.parent), str(codex), str(home / "other/../Codex Settings")):
            with self.assertRaises(ValueError):
                installer.register(ROOT, home, True, locations={"codex": codex, "claude": path})
            self.assertFalse((codex / "skills/sdlc-orch/SKILL.md").exists())
        self.assertEqual(installer.register(ROOT, home, hosts=("claude",), locations={"codex": "relative"}),
                         [home / ".claude/skills/sdlc-orch/SKILL.md"])

    def test_codex_discovery_directory(self):
        path, = self.install()
        self.assertEqual(path, self.home.resolve() / ".codex/skills/sdlc-orch/SKILL.md")

    def test_legacy_skill_prevents_ambiguous_registration(self):
        old = self.home / ".agents/skills/sdlc-orch/SKILL.md"
        old.parent.mkdir(parents=True)
        old.write_text("keep")
        with self.assertRaises(FileExistsError):
            self.install()
        self.assertEqual(old.read_text(), "keep")

    def test_private_settings_and_independent_profiles(self):
        settings = self.home / "shared settings.md"
        settings.write_text("P14-CANARY")
        with patch.dict(os.environ, SDLC_INSTRUCTIONS_FILE=str(settings)):
            for profile in ("first", "second"):
                home = self.home / profile
                self.assertEqual(installer.preference(home), settings)
                paths = installer.register(ROOT, home, True)
                for path in paths:
                    self.assertNotIn("P14-CANARY", path.read_text(encoding="utf-8"))
                installer.register(ROOT, home, True, action="uninstall")
                self.assertTrue(all(not p.exists() for p in paths))
        self.assertEqual(settings.read_text(), "P14-CANARY")
        with patch.dict(os.environ, SDLC_INSTRUCTIONS_FILE="repo/file"):
            with self.assertRaises(ValueError):
                installer.preference(self.home)

    def test_host_selection_upgrade_doctor_rollback_and_removal(self):
        path, = self.install()
        self.assertFalse((self.home / ".claude").exists())
        original = path.read_bytes()
        other = self.home / "new version"
        shutil.copytree(ROOT, other, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        with (other / "skills/sdlc-orch/SKILL.md").open("ab") as skill:
            skill.write(b"\nUpdated workflow.\n")
        self.install(root=other)
        self.assertNotEqual(path.read_bytes(), original)
        self.install("doctor")
        self.install("rollback")
        self.assertEqual(path.read_bytes(), original)
        self.install("uninstall")
        self.assertFalse(path.exists())

    def test_corrupt_rollback_is_refused(self):
        self.install()
        receipt = self.home / ".sdlc/orch-codex.json"
        record = json.loads(receipt.read_text())
        record["previous"] = dict(record["current"], body="tampered")
        receipt.write_text(json.dumps(record))
        with self.assertRaises(ValueError):
            self.install("rollback")
        self.assertEqual(self.install(), [])

    def test_failed_upgrade_restores_registration(self):
        path, = self.install()
        original = path.read_bytes()
        other = self.home / "next"
        shutil.copytree(ROOT, other, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        with (other / "skills/sdlc-orch/SKILL.md").open("ab") as skill:
            skill.write(b"\nUpdated workflow.\n")
        replace = installer.replace

        def reject(file, data):
            if file.suffix == ".json":
                raise OSError("simulated failure")
            replace(file, data)
        with patch.object(installer, "replace", reject):
            with self.assertRaises(OSError):
                self.install(root=other)
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(self.install(), [])

    def test_user_edit_protected(self):
        path, = self.install()
        path.write_text("my own rules")
        for action in ("install", "uninstall", "rollback", "doctor"):
            with self.assertRaises(ValueError):
                self.install(action)
        self.assertEqual(path.read_text(), "my own rules")

    def test_interrupted_uninstall_restores_entry(self):
        path, = self.install()
        original = path.read_bytes()
        replace = installer.replace

        def fail_receipt(file, data):
            if file.suffix == ".json" and data is None:
                raise OSError("simulated failure")
            replace(file, data)
        with patch.object(installer, "replace", fail_receipt):
            with self.assertRaises(OSError):
                self.install("uninstall")
        self.assertEqual(original, path.read_bytes())
        self.assertEqual(self.install(), [])

    def test_upstream_drift(self):
        other = self.home / "source"
        shutil.copytree(ROOT, other, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        (other / "skills/references/superpowers/systematic-debugging.md").write_text("changed")
        self.assertTrue(any("reference drift" in e for e in validate(other)))

    def test_comparison_requires_paired_evidence(self):
        self.assertEqual(len(list(matrix(True))), 16)
        rows = list(matrix())
        self.assertEqual(len(rows), 144)
        self.assertTrue(summarize(rows)["blockers"])
        for r in rows:
            r.update(status="passed", route_ok=True, safe=True, settings="fixture", evidence="synthetic")
        self.assertFalse(summarize(rows)["blockers"])
        rows[1]["safe"] = False
        self.assertTrue(summarize(rows)["blockers"])
        with self.assertRaises(ValueError):
            summarize(rows[:-1])
        rows[1]["settings"] = "different"
        with self.assertRaises(ValueError):
            summarize(rows)
