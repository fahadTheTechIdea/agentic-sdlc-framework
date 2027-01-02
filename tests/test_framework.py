"""Failure-oriented checks for governance records, adapter drift and safe adoption."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from adopt import install, plan
from install_orch import register
from managed_hooks import release_files
from sync_adapters import sync
from validate_framework import validate, validate_evidence, validate_links, validate_raci


class PersonalInstallTests(unittest.TestCase):
    def test_preview_install_and_repeat(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            paths = register(ROOT, home)
            self.assertEqual(len(paths), 2)
            self.assertEqual(list(home.iterdir()), [])
            self.assertEqual(register(ROOT, home, write=True), paths)
            for path in paths:
                body = path.read_text(encoding="utf-8")
                self.assertNotIn(ROOT.as_posix(), body)
                self.assertEqual(body, (ROOT / "skills/sdlc-orch/SKILL.md").read_text(encoding="utf-8"))
                self.assertIn("pinned framework", body)
            self.assertEqual(register(ROOT, home, write=True), [])

    def test_collision_preserves_both_hosts(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            first, second = register(ROOT, home)
            second.parent.mkdir(parents=True)
            second.write_text("custom", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                register(ROOT, home, write=True)
            self.assertFalse(first.exists())
            self.assertEqual(second.read_text(encoding="utf-8"), "custom")


class FrameworkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "framework"
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))

    def test_baseline_is_consistent(self):
        self.assertEqual(validate(self.root), [])

    def test_installed_map_inventory(self):
        from code_map import check_map
        kit = self.base / "installed"
        for name in release_files(self.root):
            target = kit / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.root / name, target)
        self.assertEqual(check_map(kit), [])

    def test_map_rejects_missing_duplicate_and_empty_descriptions(self):
        from code_map import check_map
        path = self.root / "docs/CODE_MAP.md"
        text = path.read_text(encoding="utf-8")
        row = next(line for line in text.splitlines() if line.startswith("- "))
        path.write_text(text + row + "\n", encoding="utf-8")
        self.assertTrue(any("duplicate" in e for e in check_map(self.root)))
        path.write_text(text.replace(row, row.rsplit(" | ", 1)[0] + " | "), encoding="utf-8")
        errors = check_map(self.root)
        self.assertTrue(any("description" in e for e in errors))
        self.assertTrue(any("Missing map entry" in e for e in errors))

    def test_map_tracks_qualified_names(self):
        from code_map import python_symbols
        code = "class C:\n    async def get(self):\n        def parse(): pass\n"
        self.assertEqual(list(python_symbols(code)), [
            (1, "class", "C"), (2, "method", "C.get"), (3, "function", "C.get.parse")])

    def test_missing_required_file_fails(self):
        (self.root / "core/EVIDENCE_POLICY.md").unlink()
        self.assertTrue(any("EVIDENCE_POLICY" in x for x in validate(self.root)))

    def test_broken_link_fails(self):
        with (self.root / "README.md").open("a", encoding="utf-8") as stream:
            stream.write("\n[missing](absent.md)\n")
        self.assertTrue(any("absent.md" in x for x in validate(self.root)))

    def test_link_escape_fails_even_when_file_exists(self):
        (self.base / "outside.md").write_text("outside", encoding="utf-8")
        with (self.root / "README.md").open("a", encoding="utf-8") as stream:
            stream.write("\n[outside](../outside.md)\n")
        self.assertTrue(any("escaping link" in x for x in validate(self.root)))

    def test_portable_document_references(self):
        page = self.root / "docs/test.md"
        for link in ("C:/Work/README.md", r"C:\Work\README.md", "file:///Users/dev/README.md",
                     "//server/share/README.md", r"\\server\share\README.md", "/home/dev/README.md",
                     "../readme.md", "../Core/GLOBAL_INSTRUCTIONS.md", "%43%3A/README.md",
                     "missing/../README.md", "../README.md/", "../README.md/../README.md",
                     "../Core/%2e%2e/README.md", "..//README.md", "../NUL/../README.md",
                     "%2Fhome/dev/README.md", "../%5CREADME.md", "../%FF.md"):
            page.write_text(f"[local](<{link}>)", encoding="utf-8")
            self.assertTrue(validate_links(self.root, page), link)
        page.write_text("[root](../README.md#usage) [sibling](./../core/../README.md) [web](https://example.org/docs) [section](#usage)")
        self.assertEqual(validate_links(self.root, page), [])

    def test_titled_and_reference_links(self):
        page = self.root / "docs/guide.md"
        (self.root / "docs/Guide (2).md").write_text("Local guide")
        page.write_text('[read](<Guide (2).md> "title")\n[see][details]\n'
                        '[details]: ../README.md#usage "usage"\n'
                        '~~~text\n[example]: missing.md\n~~~\n')
        self.assertEqual(validate_links(self.root, page), [])
        for value in ('[read](C:/work/manual.md "title")', '[id]: file:///Users/dev/manual.md',
                      '[id]: <//server/share/my file.md> "manual"', "[read](../../outside.md 'title')",
                      '[id]: missing(2).md', '![image]( /home/dev/image.png )'):
            page.write_text(value)
            self.assertTrue(validate_links(self.root, page), value)

    def test_installed_resource_references(self):
        entry = self.root / "skills/sdlc-godot/SKILL.md"
        entry.write_text("[Guide](../../docs/WIZARD.md)\n\x60scripts/project_wizard.py\x60\n"
                         "\x60docs/MODEL_MAP.md\x60\n", encoding="utf-8")
        installed = {"skills/sdlc-godot/SKILL.md"}
        errors = validate_links(self.root, entry, installed)
        self.assertEqual(len(errors), 2)
        self.assertIn("scripts/project_wizard.py", errors[0])
        self.assertIn("docs/WIZARD.md", errors[1])
        installed.update(("scripts/project_wizard.py", "docs/WIZARD.md"))
        self.assertEqual(validate_links(self.root, entry, installed), [])
        for path in ('C:/dev/core/example.md', '/Users/dev/scripts/example.py', 'file:///home/dev/doc.md'):
            entry.write_text(f"\x60{path}\x60", encoding="utf-8")
            self.assertTrue(validate_links(self.root, entry, installed), path)

    def test_shipped_inline_references(self):
        for document in ('README.md', 'docs/WIZARD.md', 'templates/MODEL_MAP.md', 'skills/CATALOG.md',
                         'workflows/demo.md', '.agents/skills/demo/SKILL.md', '.claude/skills/demo/SKILL.md'):
            page = self.root / document
            page.parent.mkdir(parents=True, exist_ok=True)
            installed = {document, 'docs/WIZARD.md'}
            page.write_text('\x60docs/WIZARD.md\x60', encoding='utf-8')
            self.assertEqual(validate_links(self.root, page, installed), [])
            for path in ('docs/wizard.md', 'scripts/missing.py', 'C:/Old Kit/core/rules.md',
                         '/home/user/docs/WIZARD.md', '/Users/dev/docs/WIZARD.md', '//host/share/docs/WIZARD.md',
                         '~/docs/WIZARD.md', '$HOME/docs/WIZARD.md', r'%USERPROFILE%\docs\WIZARD.md'):
                page.write_text(f'\x60{path}\x60', encoding='utf-8')
                self.assertEqual(len(validate_links(self.root, page, installed)), 1, (document, path))

    def test_installed_command_references(self):
        page = self.root / "docs/REVIEW_CYCLE.md"
        installed = {"docs/REVIEW_CYCLE.md", "scripts/review_cycle.py"}
        for prefix in ("", "KIT/", ".agentic-framework/"):
            page.write_text(f'~~~sh\npython3 -B "{prefix}scripts/review_cycle.py" status\n~~~\n')
            self.assertEqual(validate_links(self.root, page, installed), [])
        for script in ("scripts/missing.py", "KIT/scripts/Review_cycle.py", "../scripts/review_cycle.py",
                       r"C:\Old Kit\scripts\review_cycle.py", "/home/dev/scripts/review_cycle.py",
                       "/Users/Old Kit/scripts/review_cycle.py", "//server/share/scripts/review_cycle.py"):
            page.write_text(f'\x60py -3 "{script}" status\x60\n~~~sh\npython -I -S -B "{script}" status\n~~~\n')
            self.assertEqual(len(validate_links(self.root, page, installed)), 2, script)

    def test_encoded_link_and_code_example(self):
        (self.root / "with space.md").write_text("content", encoding="utf-8")
        manifest = self.root / "framework.json"
        data = json.loads(manifest.read_text(encoding="utf-8"))
        data["required_files"].append("with space.md")
        manifest.write_text(json.dumps(data), encoding="utf-8")
        with (self.root / "README.md").open("a", encoding="utf-8") as stream:
            stream.write("\n[space](with%20space.md)\n`[inline](absent.md)`\n```text\n[example](absent.md)\n```\n")
        self.assertEqual(validate(self.root), [])

    def test_version_drift_fails(self):
        (self.root / "VERSION").write_text("9.9.9\n", encoding="utf-8")
        self.assertTrue(any("VERSION" in x for x in validate(self.root)))

    def test_adapter_drift_is_detected_and_check_does_not_write(self):
        path = self.root / ".claude/skills/sdlc-orchestrator/SKILL.md"
        path.write_text("changed", encoding="utf-8")
        self.assertTrue(sync(self.root, check=True))
        self.assertEqual(path.read_text(), "changed")
        self.assertEqual(sync(self.root), [])
        self.assertEqual(sync(self.root, check=True), [])

    def test_unregistered_skill_fails(self):
        path = self.root / "skills/unknown/SKILL.md"
        path.parent.mkdir()
        path.write_text("---\nname: unknown\ndescription: Example\n---\n", encoding="utf-8")
        self.assertTrue(any("inventory" in x for x in validate(self.root)))

    def test_wrapper_symlink_parent_cannot_write_outside(self):
        external = self.base / "external"
        external.mkdir()
        wrapper_dir = self.root / ".claude/skills/sdlc-orchestrator"
        shutil.rmtree(wrapper_dir)
        try:
            wrapper_dir.symlink_to(external, target_is_directory=True)
        except OSError:
            self.skipTest("OS account cannot create symlinks")
        self.assertTrue(any("symlink" in x for x in sync(self.root)))
        self.assertEqual(list(external.iterdir()), [])

    def test_manifest_path_escape_fails(self):
        path = self.root / "framework.json"
        data = json.loads(path.read_text())
        (self.base / "outside.md").write_text("outside", encoding="utf-8")
        data["required_files"].append("../outside.md")
        path.write_text(json.dumps(data), encoding="utf-8")
        self.assertTrue(any("outside root" in x for x in validate(self.root)))

    def test_release_path_portability(self):
        path = self.root / "framework.json"
        manifest = json.loads(path.read_text())
        for names in (["scripts//sdlc_guard.py"], ["core/./extra.md"], ["scripts/NUL.txt"],
                      ["~/tool.py"], ["docs/guide. "], ["RECEIPT.JSON"], ["receipt.json/data"],
                      ["Scripts/extra.py"], ["scripts/SDLC_GUARD.py"], ["core"],
                      ["docs/caf\u00e9.md", "docs/cafe\u0301.md"]):
            path.write_text(json.dumps(dict(manifest, required_files=manifest["required_files"] + names)))
            self.assertTrue(any("release path" in error for error in validate(self.root)), names)

    def test_invalid_manifest_shape_has_readable_error(self):
        (self.root / "framework.json").write_text("[]", encoding="utf-8")
        self.assertTrue(any("JSON object" in x for x in validate(self.root)))

    def test_cli_installation_relative_records(self):
        caller = self.base / "caller"
        (caller / "templates").mkdir(parents=True)
        for name in ("EVIDENCE.json", "RACI.json"):
            (caller / "templates" / name).write_text("{}")
        command = [sys.executable, str(self.root / "scripts/validate_framework.py")]
        for selection in ([], ["--root", str(ROOT)]):
            result = subprocess.run(command + selection + ["--evidence", "templates/EVIDENCE.json",
                                    "--raci", "templates/RACI.json"], cwd=caller, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        external = self.base / "external.json"
        shutil.copyfile(self.root / "templates/RACI.json", external)
        result = subprocess.run(command + ["--raci", str(external)], cwd=caller, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_cli_missing_optional_record_exits_nonzero(self):
        result = subprocess.run([sys.executable, str(self.root / "scripts/validate_framework.py"),
                                 "--evidence", str(self.base / "missing.json")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("ERROR: evidence:", result.stdout)
        self.assertNotIn("Traceback", result.stderr)


class RecordTests(unittest.TestCase):
    def test_security_profile(self):
        from aspnet_security import plan, template
        project = ROOT / "security/AspNetCore/Sdlc.Security.AspNetCore.csproj"
        profile = plan(project, "development", "both", ["files", "tenant", "browser"])
        self.assertEqual(profile["targets"], ["net10.0"])
        self.assertEqual(len(template(profile)["checks"]), 12)
        with self.assertRaises(ValueError):
            plan(ROOT / "security/Domain/Sdlc.Security.Domain.csproj", "test", "cookie", [])

    def test_security_evidence_scope(self):
        from aspnet_security import report
        profile = {"project": "Orders.csproj", "environment": "test",
                   "controls": {"access": "Owner check", "data": "Data check"}}
        self.data["checks"][0].update(id="SEC-ACCESS", claim="Owner check", environment="test",
                                      scope="Orders.csproj", limitations=[])
        self.evidence()
        self.assertEqual(report(profile, self.path, "a" * 40),
                         {"SEC-ACCESS": "verified", "SEC-DATA": "not_run"})
        self.assertEqual(report(profile, self.path, "b" * 40)["SEC-ACCESS"], "out_of_scope")
        self.data["checks"][0].update(status="failed", exit_code=1)
        self.evidence()
        self.assertEqual(report(profile, self.path, "a" * 40)["SEC-ACCESS"], "failed")

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / "record.json"
        self.data = {"framework_version": (ROOT / "VERSION").read_text().strip(), "checks": [{
            "id": "CHECK-1", "claim": "Scoped check", "status": "verified",
            "revision": "a" * 40, "timestamp": "2026-10-19T10:00:00+03:00",
            "environment": "disposable fixture", "scope": "test fixture only",
            "command": "example check (fixture, not executed)", "exit_code": 0,
            "output": "output.txt", "limitations": ["Synthetic fixture, not real evidence."]}]}
        (self.root / "output.txt").write_text("synthetic fixture", encoding="utf-8")

    def evidence(self):
        self.path.write_text(json.dumps(self.data), encoding="utf-8")
        validate_evidence(self.path, (ROOT / "VERSION").read_text().strip())

    def test_executed_record_accepts_structural_contract(self):
        self.evidence()

    def test_evidence_commands_are_never_executed(self):
        marker = self.root / "must-not-exist.txt"
        self.data["checks"][0]["command"] = f'echo unsafe > "{marker}"'
        self.evidence()
        self.assertFalse(marker.exists())

    def test_pass_with_nonzero_exit_is_rejected(self):
        self.data["checks"][0]["exit_code"] = 1
        with self.assertRaisesRegex(ValueError, "disagree"):
            self.evidence()

    def test_failed_record_requires_nonzero_exit(self):
        self.data["checks"][0]["status"] = "failed"
        with self.assertRaisesRegex(ValueError, "disagree"):
            self.evidence()
        self.data["checks"][0]["exit_code"] = 2
        self.evidence()

    def test_boolean_exit_is_rejected(self):
        self.data["checks"][0]["exit_code"] = False
        with self.assertRaisesRegex(ValueError, "disagree"):
            self.evidence()

    def test_missing_output_is_rejected(self):
        self.data["checks"][0]["output"] = "absent.txt"
        with self.assertRaisesRegex(ValueError, "missing file"):
            self.evidence()

    def test_output_escape_is_rejected(self):
        self.data["checks"][0]["output"] = "../outside.txt"
        with self.assertRaisesRegex(ValueError, "outside root"):
            self.evidence()

    def test_record_paths_require_portable_components(self):
        for output in ("output.txt/", "./output.txt", "dir//output.txt", "NUL.txt",
                       "/output.txt", r"C:\output.txt", r"\\share\output.txt"):
            self.data["checks"][0]["output"] = output
            with self.assertRaises(ValueError, msg=output):
                self.evidence()

    def test_unzoned_timestamp_is_rejected(self):
        self.data["checks"][0]["timestamp"] = "2026-10-19T10:00:00"
        with self.assertRaisesRegex(ValueError, "time zone"):
            self.evidence()

    def test_unverified_needs_reason(self):
        self.data["checks"][0] = {"id": "X", "claim": "Not run", "status": "not_run", "limitations": []}
        with self.assertRaisesRegex(ValueError, "limitations"):
            self.evidence()

    def test_duplicate_check_ids_are_rejected(self):
        self.data["checks"].append(copy.deepcopy(self.data["checks"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.evidence()

    def test_malformed_record_is_rejected(self):
        self.data["checks"] = [None]
        with self.assertRaisesRegex(ValueError, "object"):
            self.evidence()

    def test_raci_requires_one_non_agent_accountable_and_responsible(self):
        data = json.loads((ROOT / "templates/RACI.json").read_text())
        self.path.write_text(json.dumps(data), encoding="utf-8")
        validate_raci(self.path)
        for field, values, message in (("A", [], "exactly one"),
                                       ("A", ["builder"], "agent"),
                                       ("R", [], "responsible"),
                                       ("C", ["unknown"], "unregistered"),
                                       ("A", ["owner", "builder"], "exactly one")):
            with self.subTest(field=field, values=values):
                bad = copy.deepcopy(data)
                bad["assignments"][0][field] = values
                self.path.write_text(json.dumps(bad), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, message):
                    validate_raci(self.path)


class AdoptionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.target = Path(self.temp.name)

    def test_preview_has_no_writes(self):
        planned = plan(ROOT, self.target, "codex")
        self.assertIn("AGENTS.md", planned)
        self.assertIn(".agents/skills/sdlc-orch/SKILL.md", planned)
        self.assertIn(".agents/skills/sdlc-orchestrator/SKILL.md", planned)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_preserves_existing_instructions_and_installs_valid_snapshot(self):
        existing = self.target / "AGENTS.md"
        existing.write_text("Project rules\n", encoding="utf-8")
        planned = plan(ROOT, self.target, "codex")
        self.assertNotIn("AGENTS.md", planned)
        install(self.target, planned)
        self.assertEqual(existing.read_text(), "Project rules\n")
        self.assertIn("skills/sdlc-orch/SKILL.md", (self.target / ".agentic-framework/INTEGRATE.md").read_text())
        short_wrapper = (self.target / ".agents/skills/sdlc-orch/SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(short_wrapper, (ROOT / "skills/sdlc-orch/SKILL.md").read_text(encoding="utf-8"))
        wrapper = (self.target / ".agents/skills/sdlc-orchestrator/SKILL.md").read_text()
        self.assertIn(".agentic-framework/skills/sdlc-orchestrator/SKILL.md", wrapper)
        self.assertEqual(validate(self.target / ".agentic-framework"), [])

    def test_all_adapters_install_and_validate(self):
        for adapter, instruction in (("codex", "AGENTS.md"), ("claude", "CLAUDE.md"), ("generic", None)):
            with self.subTest(adapter=adapter):
                target = self.target / adapter
                target.mkdir()
                install(target, plan(ROOT, target, adapter))
                if instruction:
                    self.assertTrue((target / instruction).is_file())
                    host = ".agents" if adapter == "codex" else ".claude"
                    for entry in ("sdlc-orch", "sdlc-orchestrator"):
                        self.assertTrue((target / host / "skills" / entry / "SKILL.md").is_file())
                else:
                    self.assertFalse((target / "AGENTS.md").exists())
                self.assertEqual(validate(target / ".agentic-framework"), [])
                skills = target / ".agentic-framework" / "skills"
                alias = (skills / "sdlc-orch/SKILL.md").read_text(encoding="utf-8")
                self.assertNotIn("/SKILL.md", alias)
                procedure = (skills / "sdlc-orchestrator/SKILL.md").read_text(encoding="utf-8")
                self.assertTrue((skills.parent / "core/GLOBAL_INSTRUCTIONS.md").is_file())
                self.assertIn("../../core/GLOBAL_INSTRUCTIONS.md", procedure)
                self.assertLess(procedure.index("~/.sdlc/INSTRUCTIONS.md"),
                                procedure.index("Short wizard request"))
                self.assertFalse((target / ".sdlc/INSTRUCTIONS.md").exists())

    def test_adoption_excludes_local_installation_files(self):
        install(self.target, plan(ROOT, self.target, "generic"))
        source = self.target / ".agentic-framework"
        for relative in (".claude/settings.local.json", ".agents/local.md", "scripts/local.config"):
            (source / relative).write_text(json.dumps({"location": source.as_posix()}, ensure_ascii=False), encoding="utf-8")
        project = self.target / "New project"
        project.mkdir()
        files = plan(source, project, "both")
        self.assertEqual({name.removeprefix(".agentic-framework/") for name in files
                          if name.startswith(".agentic-framework/")}, set(release_files(source)) | {"INTEGRATE.md"})
        self.assertFalse(any(source.as_posix().encode("utf-8") in data for data in files.values()))
        install(project, files)
        for host in (".agents", ".claude"):
            wrapper = project / host / "skills/sdlc-orchestrator/SKILL.md"
            self.assertIn(".agentic-framework/skills/sdlc-orchestrator/SKILL.md", wrapper.read_text(encoding="utf-8"))
        self.assertEqual(validate(project / ".agentic-framework"), [])
        result = subprocess.run([sys.executable, str(source / "scripts/adopt.py"), ".", "--adapter", "both", "--write"],
                                cwd=project, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("existing framework installation refused", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_both_hosts_share_snapshot_and_preserve_rules(self):
        existing = self.target / "CLAUDE.md"
        existing.write_text("own rules")
        files = plan(ROOT, self.target, "both")
        self.assertNotIn("CLAUDE.md", files)
        self.assertIn("AGENTS.md", files)
        install(self.target, files)
        self.assertEqual(existing.read_text(), "own rules")
        for directory in (".agents", ".claude"):
            entry = self.target / directory / "skills/sdlc-orch/SKILL.md"
            self.assertEqual(entry.read_bytes(), (ROOT / "skills/sdlc-orch/SKILL.md").read_text(encoding="utf-8").encode())
        self.assertEqual(validate(self.target / ".agentic-framework"), [])

    def test_both_hosts_preflight_second_host_before_writing(self):
        collision = self.target / ".claude/skills/sdlc-orch/SKILL.md"
        collision.parent.mkdir(parents=True)
        collision.write_text("own skill")
        with self.assertRaisesRegex(ValueError, "collision"):
            plan(ROOT, self.target, "both")
        self.assertEqual(collision.read_text(), "own skill")
        self.assertFalse((self.target / ".agents").exists())

    def test_collision_refuses_before_any_write(self):
        collision = self.target / ".agents/skills/sdlc-orchestrator/SKILL.md"
        collision.parent.mkdir(parents=True)
        collision.write_text("User skill", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "collision"):
            plan(ROOT, self.target, "codex")
        self.assertFalse((self.target / ".agentic-framework").exists())
        self.assertEqual(collision.read_text(), "User skill")

    def test_existing_installation_refused(self):
        (self.target / ".agentic-framework").mkdir()
        with self.assertRaisesRegex(ValueError, "existing framework"):
            plan(ROOT, self.target, "claude")

    def test_file_in_destination_parent_refused(self):
        (self.target / ".agents").write_text("user file", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "unsafe destination parent"):
            plan(ROOT, self.target, "codex")
        self.assertFalse((self.target / ".agentic-framework").exists())

    def test_source_or_descendant_target_refused(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            plan(ROOT, ROOT, "codex")

    def test_symlink_parent_refused(self):
        external = self.target / "external"
        external.mkdir()
        try:
            (self.target / ".agents").symlink_to(external, target_is_directory=True)
        except OSError:
            self.skipTest("OS account cannot create symlinks")
        with self.assertRaisesRegex(ValueError, "unsafe destination parent"):
            plan(ROOT, self.target, "codex")
        self.assertEqual(list(external.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
