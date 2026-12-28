"""Local lifecycle checks against the installed guard contracts."""
from pathlib import Path
import json
import os
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from configure_hooks import merge
from sdlc_guard import EVENTS, process
from sdlc_policy import RULES, route, source_checks, test_status, tool_policy, requested_operations


class GuardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.store = self.root / '.sdlc/guard-v1'
        self.event = dict(session_id='local', cwd=str(self.root), hook_event_name='UserPromptSubmit',
                          prompt='fix this')

    def test_routing(self):
        self.assertEqual(route('fix this')['intent'], 'fix')
        self.assertEqual(len(route('fix this')['rules']), 16)
        self.assertEqual(route('أصلح هذا')['intent'], 'fix')
        self.assertIn('sdlc-implementation', route('fix this')['skills'])
        self.assertIn('sdlc-beep-identity', route('fix this', ['identity'])['skills'])
        self.assertNotIn('sdlc-implementation', route('plan only: fix login')['skills'])
        self.assertIn('sdlc-specification', route('build a new app')['skills'])
        self.assertEqual(route('add a search button')['scope'], 'focused')
        self.assertEqual(route('major update to storage')['scope'], 'major')
        self.assertIn('publishing', route('prepare an app store submission')['areas'])

    def test_remote_boundaries(self):
        self.assertEqual(tool_policy('Bash', 'git push origin master', 'focused'), 'push')
        self.assertEqual(tool_policy('Bash', 'gh workflow run validate', 'major'), 'actions')
        self.assertEqual(tool_policy('mcp__github__search', '', 'focused'), 'read')
        self.assertIsNone(tool_policy('Bash', 'git status -sb', 'focused'))
        self.assertEqual(tool_policy('Bash', 'git push && gh workflow run ci', 'major'), 'compound')
        self.assertEqual(requested_operations('fix this, do not push'), [])
        self.assertEqual(requested_operations('push this without running github actions'), ['push'])
        self.assertNotIn('actions', requested_operations('push the updated framework'))
        self.assertEqual(requested_operations('continue'), [])

    def test_push_trigger_gate(self):
        (self.root / '.git').mkdir()
        folder = self.root / '.github/workflows'
        folder.mkdir(parents=True)
        workflow = folder / 'checks.yml'
        action = dict(self.event, hook_event_name='PreToolUse', tool_name='Bash',
                      tool_input={'command': 'git push origin master'})
        process(dict(self.event, prompt='push this without running github actions'), self.store, 'codex')
        workflow.write_text('on:\n  workflow_dispatch:\n  push:\n')
        self.assertEqual(process(action, self.store, 'codex')['hookSpecificOutput']['permissionDecision'], 'deny')
        workflow.write_text('on:\n  workflow_dispatch:\n')
        self.assertNotIn('permissionDecision', process(action, self.store, 'codex')['hookSpecificOutput'])
        self.assertEqual(process(action, self.store, 'codex')['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_focused_tests(self):
        self.assertEqual(tool_policy('Bash', 'python -m unittest discover -s tests -v', 'focused'), 'full')
        self.assertIsNone(tool_policy('Bash', 'dotnet test --filter Login', 'focused'))
        self.assertIsNone(tool_policy('Bash', 'pytest', 'major'))
        self.assertEqual(test_status('pytest test.py', {'stdout': '2 passed', 'exit_code': 1}), 'failed')
        self.assertEqual(test_status('pytest test.py', {'stdout': '0 passed', 'exit_code': 0}), 'unknown')
        self.assertEqual(test_status('pytest test.py', '2 passed'), 'observed')
        self.assertIsNone(test_status('echo 2 passed', '2 passed'))

    def test_godot_routing(self):
        for prompt in ('create a Godot 4.7 game', 'plan a GDScript editor', 'fix AnimationTree',
                       'review inventory.tres', 'update water.gdshader', 'fix hero.gd'):
            self.assertIn('sdlc-godot', route(prompt)['skills'])
        plan = route('plan only a Godot app with Beep login')
        self.assertIn('sdlc-beep-identity', plan['skills'])
        self.assertIn('sdlc-godot', plan['skills'])
        self.assertNotIn('sdlc-implementation', plan['skills'])
        self.assertNotIn('game', plan['areas'])
        self.assertNotIn('sdlc-godot', route('build a Unity game')['skills'])
        self.assertNotIn('sdlc-godot', route('fix this animation in a website')['skills'])

    def test_godot_project_and_resume(self):
        (self.root / 'project.godot').write_text('config_version=5')
        for host in ('codex', 'claude'):
            for prompt in ('fix this', 'add Arabic to settings', 'continue'):
                event = dict(self.event, prompt=prompt)
                output = process(event, self.store, host)['hookSpecificOutput']['additionalContext']
                self.assertIn('skills/sdlc-godot/SKILL.md', output)
                self.assertIn('Apply all 16 rules', output)
                self.assertNotIn('docs/WIZARD.md', output)

    def test_godot_startup_and_followup(self):
        for host in ('codex', 'claude'):
            process(dict(self.event, prompt='plan a Godot app with Beep login'), self.store, host)
            for prompt in ('implement it', 'fix this'):
                output = process(dict(self.event, prompt=prompt), self.store, host)['hookSpecificOutput']
                self.assertIn('sdlc-beep-identity', output['additionalContext'])
                self.assertIn('skills/sdlc-godot/SKILL.md', output['additionalContext'])
                self.assertTrue(all(rule in output['additionalContext'] for rule in RULES))
            other = process(dict(self.event, prompt='review a Unity game'), self.store, host)
            self.assertNotIn('sdlc-godot', other['hookSpecificOutput']['additionalContext'])
        (self.root / 'project.godot').write_text('config_version=5')
        for host in ('codex', 'claude'):
            event = dict(self.event, hook_event_name='SessionStart', session_id='fresh')
            message = process(event, self.store, host)['hookSpecificOutput']['additionalContext']
            self.assertIn('skills/sdlc-godot/SKILL.md', message)
            self.assertTrue(all(rule in message for rule in RULES))

    def test_godot_configuration_gates(self):
        for host in ('codex', 'claude'):
            process(dict(self.event, prompt='add a settings panel'), self.store, host)
            for name in ('project.godot', 'export_presets.cfg', 'lighting.gdshaderinc'):
                event = dict(self.event, hook_event_name='PreToolUse', tool_name='Edit',
                             tool_input={'file_path': name})
                if host == 'codex':
                    event.update(tool_name='apply_patch', tool_input={'patch': '*** Update File: ' + name})
                result = process(event, self.store, host)['hookSpecificOutput']
                self.assertEqual(result['permissionDecision'], 'deny')
                self.assertIn('sdlc-godot', result['permissionDecisionReason'])
            process(dict(self.event, prompt='review Godot settings, no edits'), self.store, host)
            self.assertEqual(process(event, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            push = dict(event, tool_name='Bash', tool_input={'command': 'git push origin master'})
            self.assertEqual(process(push, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_godot_first_scene_edit(self):
        for host in ('codex', 'claude'):
            prompt = process(dict(self.event, prompt='fix panel spacing'), self.store, host)
            self.assertNotIn('sdlc-godot', prompt['hookSpecificOutput']['additionalContext'])
            (self.root / 'symbols.md').write_text('# No existing declarations')
            (self.root / 'MASTER_TRACKER.md').write_text(f'{host} single-step [Map checked](symbols.md)')
            edit = dict(self.event, hook_event_name='PreToolUse', tool_name='Edit',
                        tool_input={'file_path': 'ui/Login.tscn'})
            if host == 'codex':
                edit.update(tool_name='apply_patch', tool_input={'input': '*** Update File: ui/Login.tscn'})
            result = process(edit, self.store, host)['hookSpecificOutput']['additionalContext']
            self.assertIn('skills/sdlc-godot/SKILL.md', result)
            self.assertIn('sdlc-beep-identity', result)
            self.assertTrue(all(rule in result for rule in RULES))
            other = 'claude' if host == 'codex' else 'codex'
            resumed = process(dict(self.event, prompt='continue', session_id='handoff'), self.store, other)
            self.assertIn('sdlc-godot', resumed['hookSpecificOutput']['additionalContext'])
            self.assertIn('sdlc-beep-identity', resumed['hookSpecificOutput']['additionalContext'])

    def test_both_hosts(self):
        for host in ('codex', 'claude'):
            event = dict(self.event, session_id=host, prompt='fix this confidential-example')
            process(event, self.store, host)
            action = dict(event, hook_event_name='PreToolUse', tool_name='Bash',
                          tool_input={'command': 'git push origin master'})
            self.assertEqual(process(action, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            (self.root / 'symbols.md').write_text('# No existing declarations')
            (self.root / 'MASTER_TRACKER.md').write_text(f'{host} single-step [Map checked](symbols.md)')
            result = process(dict(action, tool_name='Edit', tool_input={'file_path': 'Login.cs'}), self.store, host)
            self.assertIn('sdlc-beep-identity', result['hookSpecificOutput']['additionalContext'])
            self.assertNotIn('confidential-example', ''.join(p.read_text() for p in self.store.glob('*.json')))

    def test_plan_and_resume(self):
        process(dict(self.event, prompt='plan only: update login'), self.store, 'claude')
        edit = dict(self.event, hook_event_name='PreToolUse', tool_name='Edit', tool_input={'file_path': 'app.py'})
        self.assertEqual(process(edit, self.store, 'claude')['hookSpecificOutput']['permissionDecision'], 'deny')
        result = process(dict(self.event, hook_event_name='SessionStart', session_id='next'), self.store, 'claude')
        self.assertIn('sdlc-beep-identity', result['hookSpecificOutput']['additionalContext'])

    def test_missing_evidence_and_loop_guard(self):
        process(self.event, self.store, 'codex')
        (self.root / 'app.py').write_text('def run():\n    return 1\n', encoding='utf-8')
        stop = dict(self.event, hook_event_name='Stop')
        result = process(stop, self.store, 'codex')
        self.assertEqual(result['decision'], 'block')
        self.assertIn('master tracker', result['reason'])
        self.assertIn('app.py:1', (self.root / 'docs/CODE_MAP.md').read_text())
        self.assertIn('tests not_run', result['reason'])
        self.assertNotIn('decision', process(dict(stop, stop_hook_active=True), self.store, 'codex'))

    def test_current_local_output(self):
        process(self.event, self.store, 'claude')
        (self.root / 'app.py').write_text('def run():\n    return 1\n', encoding='utf-8')
        (self.root / 'docs').mkdir()
        (self.root / 'docs/CODE_MAP.md').write_text('app.py:1 | function | run | Return one.\n')
        tracker = self.root / 'MASTER_TRACKER.md'
        tracker.write_text('T1 single-step [Map checked](docs/CODE_MAP.md)')
        check = dict(self.event, hook_event_name='PostToolUse', tool_name='Bash',
                     tool_input={'command': 'pytest test_app.py'}, tool_response={'stdout': '1 passed', 'exit_code': 0})
        process(check, self.store, 'claude')
        stop = dict(self.event, hook_event_name='Stop')
        self.assertEqual(process(stop, self.store, 'claude'), {})
        process(self.event, self.store, 'claude')
        tracker.write_text('T2 single-step [Map checked](docs/CODE_MAP.md)')
        process(check, self.store, 'claude')
        (self.root / 'app.py').write_text('def run():\n    return 22\n', encoding='utf-8')
        self.assertIn('source changed', process(stop, self.store, 'claude')['reason'])

    def test_silent_handler(self):
        (self.root / 'app.py').write_text('try:\n    run()\nexcept ValueError:\n    pass\n')
        self.assertIn('silent Python exception handler', source_checks(self.root, ['app.py']))

    def test_merge_preserves_user_settings(self):
        original = {'permissions': {'deny': ['example']}, 'hooks': {'Stop': [
            {'hooks': [{'type': 'command', 'command': 'existing'}]}]}}
        kit = self.root / 'framework/1234567890abcdef'
        merged = merge(original, 'claude', kit)
        again = merge(json.loads(json.dumps(merged)), 'claude', kit)
        self.assertEqual(merged, again)
        self.assertEqual(again['permissions']['deny'], ['example'])
        self.assertEqual(set(again['hooks']), set(EVENTS))
        self.assertEqual(len(again['hooks']['Stop']), 2)
        again['hooks']['Stop'][1]['hooks'][0]['timeout'] = 18
        with self.assertRaises(ValueError):
            merge(again, 'claude', kit)

    def test_route_boundaries(self):
        self.assertEqual(route('plan to fix login')['intent'], 'plan')
        self.assertEqual(route('fix this without changing the API')['intent'], 'fix')
        self.assertNotIn('sdlc-beep-identity', route('fix the footer', ['identity'])['skills'])
        self.assertEqual(route("diagnose the bug, don't change files")['intent'], 'plan')
        self.assertEqual(route('update the design')['intent'], 'feature')
        self.assertEqual(route('not a major update')['scope'], 'focused')
        for command in ('dotnet test App.sln --no-build', 'cargo test', 'npm run test',
                        'pytest tests/', 'python -m unittest discover -v -s tests'):
            self.assertEqual(tool_policy('Bash', command, 'focused'), 'full', command)
            self.assertIsNone(tool_policy('Bash', command, 'major'))
        self.assertEqual(requested_operations('check this repo'), [])
        self.assertEqual(requested_operations('push notifications to this app'), [])
        self.assertEqual(test_status('pytest test_a.py', '1 passed, 1 error'), 'failed')
        self.assertEqual(test_status('pytest test_a.py', dict(exit_code=1, stdout='no tests ran')), 'failed')
        process(dict(self.event, prompt='run github actions'), self.store, 'codex')
        event = dict(self.event, hook_event_name='PreToolUse', tool_name='Bash',
                     tool_input={'command': 'gh workflow run ci && git push'})
        self.assertEqual(process(event, self.store, 'codex')['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_evidence_isolation(self):
        for host in ('codex', 'claude'):
            process(self.event, self.store, host)
            test = dict(self.event, hook_event_name='PostToolUse', tool_name='Bash',
                        tool_input={'command': 'pytest test_private.py'}, tool_response='1 failed')
            stop = dict(self.event, hook_event_name='Stop')
            process(test, self.store, host)
            process(dict(test, tool_input={'command': 'pytest test_other.py'}, tool_response='1 passed'),
                    self.store, host)
            self.assertIn('tests failed', process(stop, self.store, host)['reason'])
            process(dict(test, tool_response='1 passed'), self.store, host)
            self.assertEqual(process(stop, self.store, host), {})
            self.assertNotIn('test_private.py', ''.join(p.read_text() for p in self.store.glob('*.json')))

    def test_continuations(self):
        for host in ('codex', 'claude'):
            process(dict(self.event, prompt='plan to fix this'), self.store, host)
            process(dict(self.event, prompt='continue', turn_id='1'), self.store, host)
            edit = dict(self.event, hook_event_name='PreToolUse', tool_name='apply_patch',
                        tool_input={'patch': '*** Update File: app.py'})
            self.assertEqual(process(edit, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            process(dict(self.event, hook_event_name='PostToolUse', tool_name='Bash',
                         tool_input={'command': 'pytest test_a.py'}, tool_response='1 failed'), self.store, host)
            stop = dict(self.event, hook_event_name='Stop')
            reminder = process(stop, self.store, host)['reason']
            process(dict(self.event, prompt=reminder, turn_id='2'), self.store, host)
            self.assertIn('tests failed', process(dict(stop, turn_id='2'), self.store, host)['systemMessage'])
            process(self.event, self.store, host)
            report = next(self.store.glob('*-' + host + '.json'))
            self.assertEqual(json.loads(report.read_text())['checks'], 'failed')

    def test_exact_map(self):
        (self.root / 'app.py').write_text('def run():\n    return 1\n')
        (self.root / 'docs').mkdir()
        mapping = self.root / 'docs/CODE_MAP.md'
        row = 'app.py:1 | function | run | Return one.\n'
        for invalid in ('other/' + row, row + row, row + row.replace('run', 'old'), row.replace('function', 'class')):
            mapping.write_text(invalid)
            self.assertTrue(source_checks(self.root, ['app.py']))
        mapping.write_text(row)
        self.assertEqual(source_checks(self.root, ['app.py']), [])

    def test_feature_research(self):
        for prompt in ('add CSV export', 'plan only: add filtering', 'create a new app',
                       'fix this and add alerts', 'let users save searches', 'أضف تصدير'):
            self.assertTrue(route(prompt)['research'], prompt)
        for prompt in ('fix this', 'fix the existing feature', 'review the new feature', 'refactor storage', 'update README'):
            self.assertFalse(route(prompt)['research'], prompt)
        for host in ('codex', 'claude'):
            result = process(dict(self.event, prompt='add export'), self.store, host)
            self.assertIn('search the public web', result['hookSpecificOutput']['additionalContext'])
            result = process(dict(self.event, prompt='continue'), self.store, host)
            self.assertIn('compare two similar products', result['hookSpecificOutput']['additionalContext'])
            stop = dict(self.event, hook_event_name='Stop', last_assistant_message='Done.')
            self.assertIn('research sources', process(stop, self.store, host)['reason'])
            result = process(dict(stop, last_assistant_message='See https://example.org/guide'), self.store, host)
            self.assertIn('manual review', result['systemMessage'])
            self.assertNotIn('example.org', ''.join(p.read_text() for p in self.store.glob('*.json')))

    def test_planning_gate(self):
        for request in ('create a new project', 'update the existing feature', 'add export',
                        'fix this in multiple steps', 'fix the API then migrate the client'):
            plan = route(request)
            self.assertTrue(plan['written_plan'], request)
            self.assertTrue(route('continue', previous=plan)['written_plan'])
            self.assertIn('sdlc-planning', plan['skills'])
        tracker = self.root / 'Progress.md'
        mapping = self.root / 'symbols.md'
        plan_file = self.root / 'export.md'
        action = dict(self.event, hook_event_name='PreToolUse', tool_name='Edit', tool_input={'file_path': 'app.py'})
        for host in ('codex', 'claude'):
            tracker.write_text('<!-- sdlc:master -->\n' + 'T1 [Map checked](symbols.md) [Plan](export.md)')
            process(dict(self.event, prompt='update export'), self.store, host)
            for row in ('T1 [Map checked](symbols.md) [Plan](export.md)',
                        'T2 [Map checked](symbols.md) single-step',
                        'T2 [Map checked](symbols.md) [Plan](symbols.md)',
                        'T2 [Map checked](missing.md) [Plan](export.md)',
                        'T2 [Map checked](symbols.md) [Plan](../outside.md)'):
                tracker.write_text('<!-- sdlc:master -->\n' + row)
                self.assertEqual(process(action, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            mapping.write_text('# No existing declarations')
            plan_file.write_text('# Extend export\n1. Reuse existing service\n2. Check output')
            tracker.write_text('<!-- sdlc:master -->\n' + 'T2 [Map checked](symbols.md) [Plan](export.md)')
            self.assertNotIn('permissionDecision', process(action, self.store, host)['hookSpecificOutput'])
            process(self.event, self.store, host)
            self.assertEqual(process(action, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            tracker.write_text('<!-- sdlc:master -->\n' + 'T3 single-step [Map checked](symbols.md)')
            self.assertNotIn('permissionDecision', process(action, self.store, host)['hookSpecificOutput'])

    def test_design_review(self):
        for prompt in ('create a project', 'add export', 'let users save reports',
                       'fix this and add alerts', 'أضف ميزة جديدة'):
            self.assertTrue(route(prompt)['design_review'], prompt)
        for prompt in ('fix this', 'fix the build', 'update export', 'review the new feature', 'fix this in multiple steps'):
            self.assertFalse(route(prompt)['design_review'], prompt)
        tracker = self.root / 'MASTER_TRACKER.md'
        plan = self.root / 'plan.md'
        spec = self.root / 'spec.md'
        design = self.root / 'design.md'
        (self.root / 'map.md').write_text('# Empty project')
        action = dict(self.event, hook_event_name='PreToolUse', tool_name='Edit', tool_input={'file_path': 'app.py'})
        row = ' [Map checked](map.md) [Plan](plan.md) [Spec](spec.md) [Design reviewed](design.md)'
        body = '# Export design\n## Plan and map review\nT1 uses the shared writer. No open issues.\n'
        for host in ('codex', 'claude'):
            process(dict(self.event, prompt='add export'), self.store, host)
            resume = process(dict(self.event, prompt='continue'), self.store, host)
            self.assertIn('Design reviewed', resume['hookSpecificOutput']['additionalContext'])
            plan.write_text('T1. Export rows')
            spec.write_text('R1. Export all visible rows')
            tracker.write_text(host + row)
            for content in ('', '# Unreviewed', body + 'Decision: blocked', body + 'Decision: blocked\nDecision: ready'):
                design.write_text(content)
                self.assertEqual(process(action, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            design.write_text(body + 'Decision: ready')
            self.assertNotIn('permissionDecision', process(action, self.store, host)['hookSpecificOutput'])
            tracker.write_text(host + row.replace('(spec.md)', '(plan.md)'))
            self.assertEqual(process(action, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            tracker.write_text(host + row)
            os.utime(design, (1000000000, 1000000000))
            self.assertEqual(process(action, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            process(dict(action, hook_event_name='PostToolUse'), self.store, host)
            stop = process(dict(self.event, hook_event_name='Stop'), self.store, host)
            self.assertIn('Design reviewed', stop['reason'])

    def test_all_host_routes(self):
        skills = json.loads((ROOT / 'framework.json').read_text())['skills']
        for host in ('codex', 'claude'):
            seen = set()
            for prompt in ('fix this', 'plan only: add search', 'build a new Godot game', 'add Beep Identity login',
                           'update translations', 'review ASP.NET authorization', 'continue'):
                result = process(dict(self.event, prompt=prompt), self.store, host)
                message = result['hookSpecificOutput']['additionalContext']
                for rule in RULES:
                    self.assertIn(rule, message)
                process(dict(self.event, hook_event_name='Stop'), self.store, host)
                report = json.loads(next(self.store.glob('*-' + host + '.json')).read_text())
                self.assertEqual(list(report['rules']), list(RULES))
                self.assertEqual(len(report['rules']), 16)
                self.assertEqual(len(set(report['route'])), len(report['route']))
                seen.update(report['route'])
            self.assertEqual(seen, set(skills))

    def test_read_only_and_missing_turn(self):
        for host in ('codex', 'claude'):
            edit = dict(self.event, hook_event_name='PreToolUse', tool_name='Edit', tool_input={'file_path': 'app.mjs'})
            self.assertEqual(process(edit, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            process(dict(self.event, prompt='review login, do not edit files'), self.store, host)
            process(dict(self.event, prompt='please continue the login review'), self.store, host)
            for event in (dict(edit, tool_input={'file_path': 'notes.md'}),
                          dict(edit, tool_name='Bash', tool_input={'command': 'dotnet new webapp'})):
                self.assertEqual(process(event, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            process(dict(self.event, prompt='create a new project'), self.store, host)
            self.assertIn('tracker', process(event, self.store, host)['hookSpecificOutput']['permissionDecisionReason'])
            self.assertEqual(process(edit, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_command_freshness(self):
        process(self.event, self.store, 'codex')
        check = dict(self.event, hook_event_name='PostToolUse', tool_name='exec_command',
                     tool_input={'cmd': 'pytest tests/a.py'}, tool_response={'stdout': '1 passed', 'exit_code': 0})
        process(check, self.store, 'codex')
        (self.root / 'app.py').write_text('x = 1')
        (self.root / 'symbols.md').write_text('# No functions')
        (self.root / 'MASTER_TRACKER.md').write_text('A single-step [Map checked](symbols.md)')
        process(dict(check, tool_input={'cmd': 'pytest tests/b.py'}), self.store, 'codex')
        stop = dict(self.event, hook_event_name='Stop')
        self.assertIn('source changed', process(stop, self.store, 'codex')['reason'])
        process(check, self.store, 'codex')
        self.assertEqual(process(stop, self.store, 'codex'), {})
        self.assertEqual(test_status('go test ./pkg', 'ok pkg [no tests to run]'), 'unknown')

    def test_scoped_access_and_resume(self):
        for host in ('codex', 'claude'):
            process(dict(self.event, prompt='inspect github repo'), self.store, host)
            action = dict(self.event, hook_event_name='PreToolUse', tool_name='mcp__github__get_file')
            self.assertNotIn('permissionDecision', process(action, self.store, host)['hookSpecificOutput'])
            self.assertEqual(process(action, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            process(self.event, self.store, host)
            (self.root / 'map.md').write_text('# Empty project')
            (self.root / 'MASTER_TRACKER.md').write_text(host + ' single-step [Map checked](map.md)')
            process(dict(action, tool_name='Edit', tool_input={'file_path': 'Login.cs'}), self.store, host)
            resume = process(dict(self.event, prompt='continue', session_id='new-' + host), self.store, host)
            self.assertIn('sdlc-beep-identity', resume['hookSpecificOutput']['additionalContext'])
