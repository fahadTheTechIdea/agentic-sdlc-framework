"""Run machine policy operations in disposable directories without elevation."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from configure_hooks import EVENTS, merge
from managed_bootstrap import extract_release
from managed_hooks import active, deploy, policy_path, publish, release


class ManagedTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve() / 'policy root'
        self.base.mkdir()
        self.path = self.base / 'hooks.json'
        self.runtime = Path(sys.executable).resolve()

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
