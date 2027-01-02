"""Run machine policy operations in disposable directories without elevation."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from configure_hooks import EVENTS, hook_argument, merge, refresh, render_command
from managed_bootstrap import extract_release
from managed_hooks import active, deploy, policy_path, publish, release, require_windows_runtime, verify_start


class ManagedTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve() / 'policy root'
        self.base.mkdir()
        self.path = self.base / 'hooks.json'
        self.runtime = Path(sys.executable).resolve()

    def test_hook_path_quoting(self):
        import shlex
        for name in ("/Users/O'Brien/Game Art", "/home/dev/O'Brien/\u0645\u0644\u0641", "/opt/Work (2)/tools"):
            self.assertEqual(shlex.split(hook_argument(name, False)), [name])
        self.assertEqual(hook_argument("C:/O'Brien/Art", True), "'C:/O''Brien/Art'")
        for bad in ('C:/bad"quote', 'C:/bad\nline', 'C:/bad$var', 'C:/bad\u2019quote'):
            with self.assertRaises(ValueError):
                hook_argument(bad, True)

    def test_managed_startup(self):
        self.base = self.base / "O'Brien"
        self.base.mkdir()
        key = deploy(self.base, 'install', ROOT, self.runtime)
        self.assertEqual(active(self.base), key)
        kit = self.base / 'agentic-sdlc' / key
        validation = subprocess.run([sys.executable, '-B', str(kit / 'scripts/validate_framework.py')],
                                    cwd=self.base, capture_output=True, text=True, timeout=60)
        self.assertEqual(validation.returncode, 0, validation.stdout + validation.stderr)
        verify_start('codex', kit, self.runtime)
        config = merge({}, 'claude', kit, True, self.runtime)
        settings = self.base / 'settings.json'
        settings.write_text(json.dumps(config))
        verify_start('claude', kit, self.runtime, settings)
        settings.write_text(json.dumps(dict(config, disableAllHooks=True)))
        with self.assertRaisesRegex(ValueError, 'disabled'):
            verify_start('claude', kit, self.runtime, settings)
        extra = config['hooks'].pop('Stop')
        settings.write_text(json.dumps(config))
        with self.assertRaisesRegex(ValueError, 'Unexpected Claude'):
            verify_start('claude', kit, self.runtime, settings)
        config['hooks']['Stop'] = extra
        extra.append({'hooks': [{'command': r'C:\old\SCRIPTS\SDLC_GUARD.PY'}]})
        settings.write_text(json.dumps(config))
        with self.assertRaisesRegex(ValueError, 'Unexpected Claude'):
            verify_start('claude', kit, self.runtime, settings)
        with self.assertRaises(ValueError):
            merge({'hooks': {'Stop': extra[1:]}}, 'claude', kit)
        (kit / 'skills/sdlc-beep-identity/SKILL.md').unlink()
        with self.assertRaisesRegex(ValueError, 'Incomplete hook'):
            verify_start('codex', kit, self.runtime)

    def test_elevation_snapshot(self):
        archive = self.base / 'kit.zip'
        with zipfile.ZipFile(archive, 'w') as bundle:
            bundle.write(ROOT / 'scripts/managed_hooks.py', 'release/scripts/managed_hooks.py')
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        script = extract_release(archive, digest, self.base / 'stage')
        self.assertEqual(script.read_bytes(), (ROOT / 'scripts/managed_hooks.py').read_bytes())
        archive.write_bytes(b'changed')
        with self.assertRaises(ValueError):
            extract_release(archive, digest, self.base / 'reject')

    def test_relocated_hook_paths(self):
        kit = self.base / '.sdlc/framework/1234567890abcdef'
        for profile, runtime, shell in (
            (PureWindowsPath("D:/Old O'Brien"), PureWindowsPath("D:/Old Python/python.exe"),
             "C:/Windows/System32/WindowsPowerShell/v1.0/powershell.exe"),
            (PurePosixPath("/home/O'Brien"), PurePosixPath("/usr/bin/python3"), None),
            (PurePosixPath("/Users/caf\u00e9 dev"), PurePosixPath("/opt/homebrew/bin/python3.13"), None),
        ):
            for host in ('codex', 'claude'):
                prior = render_command(host, profile / '.sdlc/framework/0123456789abcdef', runtime, shell)
                config = {'hooks': {event: [{'hooks': [{'type': 'command', 'command': prior, 'timeout': 15}]}]
                                    for event in EVENTS}}
                for changed in (prior + ' --extra', prior.replace('guard-v1', 'elsewhere'),
                                prior.replace(runtime.name, 'other'), prior.replace('0123456789abcdef', 'a' * 16)):
                    config['hooks']['Stop'][0]['hooks'][0]['command'] = changed
                    before = json.dumps(config)
                    with self.assertRaises(ValueError):
                        merge(config, host, kit)
                    self.assertEqual(json.dumps(config), before)
                stop = config['hooks'].pop('Stop')
                with self.assertRaisesRegex(ValueError, 'incomplete'):
                    merge(config, host, kit)
                stop[0]['hooks'][0]['command'] = prior
                config['hooks']['Stop'] = stop
                self.assertEqual(merge(config, host, kit), merge({}, host, kit))

    def test_paths_and_migration(self):
        self.assertEqual(policy_path('linux'), Path('/etc/codex'))
        self.assertEqual(policy_path('darwin'), Path('/private/etc/codex'))
        self.assertEqual(policy_path('win32', self.base), self.base / 'OpenAI/Codex')
        kit = self.base / 'framework/0123456789ABCDEF'
        original = {'hooks': {'SessionStart': [{'hooks': [{'command': 'another'}]}]}}
        user = merge(original, 'codex', kit)
        self.assertEqual(len(merge(user, 'codex', kit)['hooks']['Stop']), 1)
        migrated = merge(user, 'codex', kit, True)
        self.assertEqual(sum(map(len, migrated['hooks'].values())), 1)
        self.assertEqual(migrated['hooks']['SessionStart'][0]['hooks'][0]['command'], 'another')
        self.assertEqual(len(merge({}, 'claude', kit, True)['hooks']), 5)

    @unittest.skipUnless(os.name == 'nt', 'Windows release permissions')
    def test_windows_inherited_access(self):
        subprocess.run(['icacls.exe', str(self.base), '/grant', '*S-1-5-32-545:(OI)(CI)(RX)'],
                       check=True, capture_output=True)
        key = deploy(self.base, 'install', ROOT, self.runtime)
        release_path = self.base / 'agentic-sdlc' / key
        subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', """
            $ErrorActionPreference = 'Stop'
            foreach ($relative in '.', 'receipt.json', 'scripts/sdlc_guard.py') {
                $acl = Get-Acl -LiteralPath (Join-Path $env:SDLC_RELEASE $relative)
                $entries = $acl.GetAccessRules($false,$true,[Security.Principal.SecurityIdentifier])
                $users = @($entries | Where-Object { $_.IdentityReference.Value -eq 'S-1-5-32-545' })
                if (!$users.Count -or $users[0].AccessControlType -ne 'Allow' -or
                    [int]$users[0].FileSystemRights -ne 0x1200a9) { throw "Unexpected ACL on $relative" }
            }
        """], env=dict(os.environ, SDLC_RELEASE=str(release_path),
                       PSModulePath=str(Path(os.environ['SystemRoot']) / 'System32/WindowsPowerShell/v1.0/Modules')),
                       check=True)

    @unittest.skipUnless(os.name == 'nt', 'Windows runtime migration')
    def test_windows_command_upgrade(self):
        kit = self.base / 'framework/0123456789ABCDEF'
        old = self.base / "O'Brien/Vendor App/python.exe"
        new = self.base / 'AgenticSDLC-Python-3.14.8-amd64/python.exe'
        with self.assertRaisesRegex(ValueError, 'dedicated framework runtime'):
            require_windows_runtime(old)
        for host in ('claude', 'codex'):
            settings = merge({}, host, kit, user_runtime=old)
            for event in EVENTS:
                handler = settings['hooks'][event][0]['hooks'][0]
                self.assertTrue(Path(handler['command'].split(' ')[0]).is_absolute())
                handler['command'] = 'powershell.exe ' + handler['command'].split(' ', 1)[1]
            hooks = merge(settings, host, kit, managed=True, user_runtime=new)['hooks']
            for event in EVENTS:
                if host == 'codex':
                    self.assertEqual(hooks[event], [])
                else:
                    self.assertEqual(len(hooks[event]), 1)
                    self.assertIn(new.as_posix(), hooks[event][0]['hooks'][0]['command'])

    @unittest.skipUnless(os.name == 'nt', 'Private Windows runtime')
    def test_runtime_integrity_and_profile_refresh(self):
        runtime = self.base / 'AgenticSDLC-Python-3.14.8-amd64/python.exe'
        runtime.parent.mkdir()
        shutil.copyfile(self.runtime, runtime)
        paths = runtime.parent / 'python314._pth'
        paths.write_text('python314.zip\n.')
        key = deploy(self.base, 'install', ROOT, runtime)
        kit = self.base / 'framework/0123456789ABCDEF'
        settings = merge({}, 'claude', kit, True, runtime)
        refreshed = refresh(settings, 'claude', kit, self.base)
        for event in EVENTS:
            commands = refreshed['hooks'][event]
            self.assertEqual(len(commands), 1)
            self.assertIn(runtime.as_posix(), commands[0]['hooks'][0]['command'])
        policy = self.path.read_bytes()
        paths.write_text('changed')
        with self.assertRaisesRegex(ValueError, 'Managed runtime changed'):
            active(self.base)
        with self.assertRaisesRegex(ValueError, 'Managed runtime changed'):
            deploy(self.base, 'install', ROOT, runtime)
        self.assertEqual(self.path.read_bytes(), policy)
        paths.write_text('python314.zip\n.')
        self.assertEqual(active(self.base), key)
        (runtime.parent / 'surplus.dll').touch()
        with self.assertRaisesRegex(ValueError, 'Managed runtime changed'):
            active(self.base)
        deploy(self.base, 'remove')
        self.assertFalse(self.path.exists())

    def test_claude_ignores_unrelated_codex_configuration(self):
        self.path.write_text('unrelated invalid Codex settings')
        kit = self.base / 'framework/0123456789ABCDEF'
        self.assertEqual(refresh({}, 'claude', kit, self.base), merge({}, 'claude', kit))

    @unittest.skipUnless(os.name == 'nt', 'Windows system permissions')
    def test_windows_runtime_access(self):
        subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', """
            $ErrorActionPreference = 'Stop'
            $installer = [Management.Automation.Language.Parser]::ParseFile(
                (Resolve-Path 'install.ps1').Path, [ref]$null, [ref]$null)
            $definition = $installer.Find({param($node)
                $node -is [Management.Automation.Language.FunctionDefinitionAst] -and
                $node.Name -eq 'Assert-SdlcRuntimeAccess'
            }, $true)
            . ([scriptblock]::Create($definition.Extent.Text))
            Assert-SdlcRuntimeAccess ([Environment]::GetFolderPath('ProgramFiles'))
        """], cwd=ROOT, env=dict(os.environ, PSModulePath=str(
            Path(os.environ['SystemRoot']) / 'System32/WindowsPowerShell/v1.0/Modules')), check=True)

    def test_policy_lifecycle(self):
        existing = {'hooks': {'SessionStart': [], 'Stop': [
            {'hooks': [{'type': 'command', 'command': '/tools/agentic-sdlc/other'}]}]}}
        self.path.write_text(json.dumps(existing))
        key = deploy(self.base, 'install', ROOT, self.runtime)
        first = self.path.read_bytes()
        self.assertEqual(key, deploy(self.base, 'install', ROOT, self.runtime))
        self.assertEqual(self.path.read_bytes(), first)
        hooks = json.loads(first)['hooks']
        self.assertEqual(set(hooks), set(EVENTS))
        self.assertEqual(len(EVENTS), 5)
        cmd = release(self.base, key)[1]['hooks'][0]['command']
        self.assertNotIn('--data', cmd)
        for event in EVENTS:
            self.assertEqual(hooks[event][-1]['hooks'][0]['command'], cmd)
            result = subprocess.run(cmd if os.name == 'nt' else ['/bin/sh', '-c', cmd],
                                    input=json.dumps(dict(hook_event_name=event, cwd=str(self.base),
                                                          session_id='test', prompt='hello')),
                                    text=True, cwd=self.base, capture_output=True,
                                    env=dict(os.environ, HOME=str(self.base), USERPROFILE=str(self.base)))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIsInstance(json.loads(result.stdout), dict)
        updated = self.base / 'update'
        shutil.copytree(self.base / 'agentic-sdlc' / key, updated)
        with (updated / 'core/GLOBAL_INSTRUCTIONS.md').open('a') as stream:
            stream.write('Updated release')
        self.assertNotEqual(key, deploy(self.base, 'install', updated, self.runtime))
        self.assertEqual(deploy(self.base, 'rollback'), key)
        self.assertEqual(self.path.read_bytes(), first)
        deploy(self.base, 'remove')
        self.assertIsNone(active(self.base))
        self.assertFalse((self.base / "agentic-sdlc").exists())
        self.assertEqual(json.loads(self.path.read_bytes()), existing)

    def test_missing_runtime_recovery(self):
        previous = self.base / self.runtime.name
        shutil.copyfile(self.runtime, previous)
        obsolete = deploy(self.base, 'install', ROOT, previous)
        previous.unlink()
        with self.assertRaisesRegex(ValueError, 'Missing managed interpreter'):
            active(self.base)
        current = deploy(self.base, 'install', ROOT, self.runtime)
        self.assertNotEqual(current, obsolete)
        with self.assertRaisesRegex(ValueError, 'Missing managed interpreter'):
            deploy(self.base, 'rollback')
        self.assertEqual(active(self.base), current)
        deploy(self.base, 'remove')
        self.assertFalse(self.path.exists())
        self.assertFalse((self.base / 'agentic-sdlc').exists())

    def test_reject_incomplete_release(self):
        with self.assertRaisesRegex(ValueError, 'Missing managed interpreter'):
            deploy(self.base, 'install', ROOT, self.base / 'missing')
        self.assertFalse((self.base / 'agentic-sdlc').exists())
        key = deploy(self.base, 'install', ROOT, self.runtime)
        extra = self.base / 'agentic-sdlc' / key / 'scripts/unlisted.py'
        extra.touch()
        before = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, 'Unexpected release entry'):
            active(self.base)
        with self.assertRaises(ValueError):
            deploy(self.base, 'remove')
        self.assertEqual(self.path.read_bytes(), before)
        self.assertTrue(extra.exists())

    def test_preserve_conflicts(self):
        key = deploy(self.base, 'install', ROOT, self.runtime)
        before = self.path.read_bytes()
        with self.assertRaises(ValueError):
            publish(self.path, b'changed', None)
        with self.assertRaises(ValueError):
            deploy(self.base, 'rollback')
        self.assertEqual(self.path.read_bytes(), before)
        changed = before.replace(b'"timeout": 15', b'"timeout": 12', 1)
        self.path.write_bytes(changed)
        with self.assertRaises(ValueError):
            deploy(self.base, 'remove')
        self.assertEqual(self.path.read_bytes(), changed)
        self.path.write_bytes(before)
        (self.base / 'agentic-sdlc' / key / 'VERSION').write_text('changed')
        with self.assertRaises(ValueError):
            active(self.base)
