"""Real project map inventory, synchronization and host integration."""
import shutil
import subprocess
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from project_map import InvalidSources, synchronize
from sdlc_guard import process
from sdlc_policy import linked_document, planning_check, snapshot, source_checks


class ProjectMapTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='project map ')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.mapping = self.root / 'docs/CODE_MAP.md'

    @unittest.skipUnless(shutil.which('dotnet'), 'Requires .NET SDK')
    def test_csharp(self):
        source = self.root / 'Domain' / 'Invoice.cs'
        source.parent.mkdir()
        source.write_text('namespace Sales;\npublic record Invoice(int Id);\n'
                          'interface IStore { void Save(int id); }\n'
                          'class Store { public Store(){} class Nested { void Save(int id) { void Flush(){} } '
                          'void Save(string id) {} } }')
        synchronize(self.root, snapshot(self.root))
        body = self.mapping.read_text()
        for symbol in ('Sales.Invoice.Invoice(int)', 'Sales.IStore.Save(int)', 'Sales.Store.Store()',
                       'Sales.Store.Nested.Save(int).Flush()', 'Sales.Store.Nested.Save(string)'):
            self.assertIn(symbol, body)
        source.write_text('class Broken {')
        with self.assertRaises(InvalidSources) as problem:
            synchronize(self.root, snapshot(self.root))
        self.assertEqual(problem.exception.args, ('Domain/Invoice.cs',))
        self.assertEqual(body, self.mapping.read_text())

    @unittest.skipUnless(shutil.which('node'), 'Requires Node.js')
    def test_scripts(self):
        (self.root / 'client.jsx').write_text('export const Welcome = ({name}) => <span>{name}</span>;')
        (self.root / 'service.js').write_text('export class Api { async save(item) {} }')
        (self.root / 'schema.ts').write_text('export interface Store { save(id: string): void }')
        (self.root / 'view.tsx').write_text('function Page(): JSX.Element { return <Welcome/>; }')
        (self.root / 'node_modules').mkdir()
        (self.root / 'node_modules' / 'bad.js').write_text('not valid syntax !')
        synchronize(self.root, snapshot(self.root))
        body = self.mapping.read_text()
        for symbol in ('Welcome(_)', 'Api.save(item)', 'Store.save(string)', 'Page()'):
            self.assertIn(symbol, body)
        self.assertNotIn('bad.js', body)
        (self.root / 'service.js').write_text('export class Service {}')
        synchronize(self.root, snapshot(self.root))
        self.assertNotIn('Api.save', self.mapping.read_text())
        (self.root / 'schema.ts').write_text('interface Bad {')
        with self.assertRaises(InvalidSources) as problem:
            synchronize(self.root, snapshot(self.root))
        self.assertEqual(problem.exception.args, ('schema.ts',))

    def test_sync(self):
        source = self.root / 'tests' / 'test_price.py'
        source.parent.mkdir()
        source.write_text('class Price:\n    def calculate(self): pass\n')
        synchronize(self.root, snapshot(self.root))
        self.mapping.write_text(self.mapping.read_text().replace('Calculate.', 'Compute invoice totals.'))
        before = self.mapping.stat().st_mtime_ns
        synchronize(self.root, snapshot(self.root))
        self.assertEqual(before, self.mapping.stat().st_mtime_ns)
        source.write_text('\n' + source.read_text() + 'def new_item(): pass\n')
        with self.assertRaises(ValueError):
            synchronize(self.root, snapshot(self.root), verify=True)
        synchronize(self.root, snapshot(self.root))
        self.assertIn('test_price.py:3', self.mapping.read_text())
        self.assertIn('Compute invoice totals.', self.mapping.read_text())
        moved = self.root / 'moved.py'
        source.rename(moved)
        synchronize(self.root, snapshot(self.root))
        self.assertIn('Compute invoice totals.', self.mapping.read_text())
        self.assertIn('moved.py:3', self.mapping.read_text())
        moved.unlink()
        synchronize(self.root, snapshot(self.root))
        self.assertNotIn('Price', self.mapping.read_text())

    def test_existing_records(self):
        target = self.root / 'CODE_MAP.md'
        target.write_text('Hand-maintained project records')
        with self.assertRaises(ValueError):
            synchronize(self.root, snapshot(self.root))
        self.assertEqual(target.read_text(), 'Hand-maintained project records')
        self.assertFalse(self.mapping.exists())
        with self.assertRaises(ValueError):
            synchronize(self.root, dict(files={}, partial=True))

    def test_hooks(self):
        source = self.root / 'app.py'
        store = self.root / '.sdlc/guard-v1'
        for host in ('codex', 'claude'):
            source.write_text('def original(): pass\n')
            event = dict(session_id=host, cwd=str(self.root), hook_event_name='UserPromptSubmit')
            edit = dict(event, hook_event_name='PreToolUse', tool_name='Edit', tool_input={'file_path': 'app.py'})
            process(dict(event, prompt='review only'), store, host)
            process(edit, store, host)
            self.assertFalse(self.mapping.exists())
            process(dict(event, prompt='fix this'), store, host)
            (self.root / 'MASTER_TRACKER.md').write_text(host + ' single-step [Map checked](docs/CODE_MAP.md)')
            self.assertNotIn('permissionDecision', process(edit, store, host)['hookSpecificOutput'])
            self.assertIn('original', self.mapping.read_text())
            source.write_text('def updated(): pass\n')
            process(dict(edit, hook_event_name='PostToolUse'), store, host)
            self.assertIn('updated', self.mapping.read_text())
            self.assertNotIn('original', self.mapping.read_text())
            source.write_text('def shell_edit(): pass\n')
            process(dict(event, hook_event_name='Stop'), store, host)
            self.assertIn('shell_edit', self.mapping.read_text())
            self.mapping.unlink()

    def test_map_cli_failures(self):
        root = Path(__file__).resolve().parents[1]
        (self.root / 'broken.py').write_text('def broken(')
        for folder, diagnostic in ((self.root, 'Mapping incomplete. Correct syntax in broken.py'),
                                   (self.root / 'missing', 'Mapping incomplete: FileNotFoundError')):
            result = subprocess.run([sys.executable, '-B', str(root / 'scripts/project_map.py'), str(folder)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stderr, diagnostic + '\n')
            self.assertEqual(result.stdout, '')
        self.assertFalse(self.mapping.exists())
        self.assertNotIn('review constant return from an exception handler',
                         source_checks(root, ['scripts/project_map.py']))

    def test_repair_scope(self):
        source = self.root / 'bad.py'
        store = self.root / '.sdlc/guard-v1'
        for host in ('codex', 'claude'):
            source.write_text('def damaged(:\n')
            event = dict(session_id=host, cwd=str(self.root), hook_event_name='UserPromptSubmit', prompt='fix this')
            process(event, store, host)
            edit = dict(event, hook_event_name='PreToolUse', tool_name='Edit', tool_input={'file_path': 'bad.py'})
            self.assertEqual(process(edit, store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            (self.root / 'MASTER_TRACKER.md').write_text(host + ' single-step [Map checked](docs/CODE_MAP.md)')
            other = dict(edit, tool_input={'file_path': 'unrelated.py'})
            self.assertEqual(process(other, store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            self.assertIn('syntax', process(edit, store, host)['hookSpecificOutput']['additionalContext'])
            stop = dict(event, hook_event_name='Stop')
            self.assertIn('bad.py', process(stop, store, host)['reason'])
            source.write_text('def repaired(): pass\n')
            process(dict(edit, hook_event_name='PostToolUse'), store, host)
            self.assertIn('repaired', self.mapping.read_text())

    def test_portable_tracker_links(self):
        tracker = self.root / 'MASTER_TRACKER.md'
        folder = self.root / 'Game Art' / 'caf\u00e9 (1)'
        folder.mkdir(parents=True)
        (folder / 'Plan #1.md').write_text('Review the map')
        (self.root / 'app.py').write_text('def load(): pass\n')
        tracker.write_text('[Map checked](Game%20Art/caf%C3%A9%20%281%29/CODE_MAP.md#classes) '
                           '[Plan](<Game Art/caf\u00e9 (1)/Plan %231.md>)', encoding='utf8')
        target = synchronize(self.root, snapshot(self.root))
        self.assertEqual(target, folder / 'CODE_MAP.md')
        self.assertEqual(planning_check(self.root, {}, snapshot(self.root), True), (target, None))
        self.assertEqual(synchronize(self.root, snapshot(self.root)), target)
        self.assertFalse((self.root / 'Game%20Art').exists())
        for link in ('%2e%2e/CODE_MAP.md', 'C%3A/a/CODE_MAP.md', 'a%5Cb/CODE_MAP.md',
                     '%2Ftmp/CODE_MAP.md', 'bad%FF/CODE_MAP.md', 'bad%00/CODE_MAP.md'):
            self.assertIsNone(linked_document(self.root, tracker, link, pending_map=True), link)

    def test_tracker_destination(self):
        (self.root / 'app.py').write_text('def load(): pass\n')
        tracker = self.root / 'MASTER_TRACKER.md'
        tracker.write_text('[Map checked](missing.md)')
        with self.assertRaises(ValueError):
            synchronize(self.root, snapshot(self.root))
        self.assertFalse(self.mapping.exists())
        tracker.write_text('[Map checked](reference/CODE_MAP.md)')
        target = synchronize(self.root, snapshot(self.root))
        self.assertEqual(target, self.root / 'reference/CODE_MAP.md')
        self.assertFalse(self.mapping.exists())
        target.rename(self.root / 'approved.md')
        tracker.write_text('[Map checked](removed.md)\n[Map checked](approved.md)')
        self.assertEqual(synchronize(self.root, snapshot(self.root)), self.root / 'approved.md')
        self.assertFalse(self.mapping.exists())
        (self.root / 'approved.md').write_text('Custom hand-written notes')
        with self.assertRaises(ValueError):
            synchronize(self.root, snapshot(self.root))
        self.assertFalse(self.mapping.exists())

    def test_custom_tracker_hook(self):
        event = dict(session_id='work', cwd=str(self.root), hook_event_name='UserPromptSubmit', prompt='fix this')
        store = self.root / '.sdlc/guard-v1'
        for host, link in (('codex', 'Game%20Art%20(1)/CODE_MAP.md'), ('claude', r'Game Art (1)\CODE_MAP.md')):
            process(event, store, host)
            (self.root / 'Progress.md').write_text(f'<!-- sdlc:master -->\n{host} single-step [Map checked]({link})')
            result = process(dict(event, hook_event_name='PostToolUse', tool_name='apply_patch',
                                  tool_input={'patch': '*** Update File: Progress.md'}), store, host)
            self.assertNotIn('systemMessage', result)
            self.assertTrue((self.root / 'Game Art (1)/CODE_MAP.md').is_file())
            self.assertFalse(self.mapping.exists())

    def test_empty_description(self):
        (self.root / 'app.py').write_text('def load(): pass\n')
        synchronize(self.root, snapshot(self.root))
        content = self.mapping.read_text().replace('Load.', 'TODO')
        self.mapping.write_text(content)
        with self.assertRaises(ValueError):
            synchronize(self.root, snapshot(self.root), verify=True)
        self.assertEqual(content, self.mapping.read_text())
