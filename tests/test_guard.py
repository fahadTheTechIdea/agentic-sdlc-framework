"""Local lifecycle checks against the installed guard contracts."""
from pathlib import Path, PurePosixPath, PureWindowsPath
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from configure_hooks import merge
from sdlc_guard import EVENTS, comparison_path, process, project_key, relative_asset_target
from sdlc_policy import GRAPHICS_GOALS, RULES, asset_path_key, portable_asset_path, route, snapshot, source_checks, test_status, tool_policy, requested_operations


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

    def test_asset_followup_scopes(self):
        previous = route('build a 3D character from concept art for Godot')
        for topic in ('blender', 'godot'):
            plan = route('sync docs/MODEL_MAP.md', [topic])
            self.assertEqual(set(plan['areas']), {topic, 'model_map'})
            self.assertIn('sdlc-implementation', plan['skills'])
            self.assertFalse(plan['design_review'] or plan['research'])
        for prompt in ('rename hero.blend', 'move hero.tscn', 'sync the model map'):
            self.assertIn('sdlc-implementation', route(prompt, previous=previous)['skills'])
        self.assertEqual(route('review MODEL_MAP.md')['areas'], ['model_map'])
        for prompt in ('create docs/MODEL_MAP.md', 'generate the model map', 'update the model map'):
            plan = route(prompt, ['godot'])
            self.assertIn('sdlc-implementation', plan['skills'])
            self.assertFalse(plan['research'] or plan['design_review'])
        self.assertTrue(route('create a 3D model map and add a new feature', ['godot'])['research'])
        self.assertNotIn('blender', route('update the model map for a database', ['blender'], previous)['areas'])
        for prompt in ('rig the character', 'texture the model', 'fix elbow deformation', 'fix shape keys',
                       'fix the morph targets', 'continue and fix the rig'):
            plan = route(prompt, previous=previous)
            self.assertTrue({'sdlc-blender', 'sdlc-godot', 'sdlc-implementation'} <= set(plan['skills']), prompt)
        for prompt in ('export it to Godot', 'reimport the GLB', 'retarget the animation'):
            plan = route(prompt, previous=previous)
            self.assertTrue({'sdlc-godot', 'sdlc-blender', 'sdlc-implementation'} <= set(plan['skills']), prompt)
        for prompt in ('animate the rig', 'unwrap the mesh', 'weight paint the arms', 'skin the character',
                       'keyframe the walk cycle', 'review the rig and animate the character'):
            plan = route(prompt, previous=previous)
            self.assertTrue({'sdlc-implementation', 'sdlc-blender', 'sdlc-godot'} <= set(plan['skills']), prompt)
        self.assertEqual(route('rig the character', ['blender'])['intent'], 'feature')
        self.assertEqual(route('rig hero.blend')['intent'], 'feature')
        self.assertNotIn('sdlc-godot', route('animate the website header', previous=previous)['skills'])
        for prompt in ('compare the poses', 'review the model and rig', 'review textures and model topology',
                       'review the model and texture quality'):
            self.assertEqual(route(prompt, previous=previous)['intent'], 'review', prompt)
        self.assertIn('sdlc-implementation', route('review the mesh and unwrap it', previous=previous)['skills'])
        for prompt in ('fix a pose in Godot only', 'continue without Blender', 'fine tune a language model'):
            plan = route(prompt, ['blender', 'godot'], previous)
            self.assertNotIn('sdlc-blender', plan['skills'])
        self.assertNotIn('sdlc-godot', route('continue with Blender only', ['godot'], previous)['skills'])
        scoped = route('continue with Blender only', ['godot'], previous)
        for prompt in ('continue', 'fix this', 'another pass', 'rig the character'):
            self.assertNotIn('sdlc-godot', route(prompt, ['godot'], scoped)['skills'])
        scoped = route('Godot only, use hero.blend as reference', previous=previous)
        self.assertNotIn('sdlc-blender', scoped['skills'])
        self.assertNotIn('sdlc-godot', route('fix the rig in Blender only for Godot', previous=previous)['skills'])
        referenced = route('fix the import of hero.blend', previous=scoped)
        self.assertEqual(referenced['areas'], ['godot'])
        self.assertEqual(route('continue', previous=referenced)['areas'], ['godot'])
        for path in ('player.tscn', 'project.godot', 'Godot/player.tres'):
            plan = route('find references to ' + path, previous=route('Blender only'))
            self.assertEqual(plan['areas'], ['blender'])
            self.assertTrue(plan['no_writes'])
        for prompt in ('list the models', 'show all models', 'show me all the references'):
            plan = route(prompt, previous=route('review MODEL_MAP.md, no edits'))
            self.assertEqual(plan['areas'], ['model_map'])
            self.assertTrue(plan['no_writes'])
        for tool in ('Godot', 'Blender'):
            plan = route('show the poses', previous=route(tool + ' only'))
            self.assertEqual(plan['areas'], [tool.lower()])
            self.assertTrue(plan['no_writes'])
        self.assertEqual(route('where is hero.glb used?')['areas'], ['model_map'])
        for path in ('Blender/hero.blend.import', r'Blender\hero.glb.import', 'actor.cs.uid'):
            self.assertEqual(route('fix ' + path)['areas'], ['godot'], path)
        for path in ('hero.blend.bak', 'walk.glb.import.old', 'hero.gd.uid.tmp', 'door.tscn.bak',
                     'project.godot.bak', 'random.uid'):
            self.assertEqual(route('review ' + path)['areas'], [], path)
        self.assertEqual(route('fix Blender/hero.glb')['areas'], ['model_map'])
        self.assertEqual(route('fix Godot/hero.blend')['areas'], ['blender'])
        self.assertEqual(route('fix Godot/Actors/Hero.cs')['areas'], ['godot'])
        self.assertEqual(route('review Blender/Godot')['areas'], ['blender', 'godot'])
        self.assertIn('sdlc-godot', route('review Godot/C#')['skills'])
        for ext in ('glb', 'gltf', 'fbx'):
            self.assertEqual(route('fix hero.' + ext)['areas'], ['model_map'])
        for ext in ('blend', 'glb', 'gltf', 'fbx'):
            self.assertEqual(route('fix hero.' + ext + '.import', ['blender'])['areas'], ['godot'])
        self.assertNotIn('model_map', route('list all database models', previous=previous)['areas'])
        self.assertIn('sdlc-implementation', route('list models and update the model map', previous=previous)['skills'])
        for prompt, allowed, excluded in (
                ('fix the Blender rig, do not touch Godot', 'blender', 'godot'),
                ('edit only the Blender model for Godot', 'blender', 'godot'),
                ('fix Godot without changing Blender', 'godot', 'blender'),
                ("don't edit the Blender file, fix Godot", 'godot', 'blender'),
                ('fix the rig in Blender, leave Godot alone', 'blender', 'godot'),
                ('fix Godot using Blender as a reference', 'godot', 'blender'),
                ('fix Godot, only use Blender as a reference', 'godot', 'blender'),
                ('only use Godot as reference, fix Blender', 'blender', 'godot')):
            restricted = route(prompt, ['godot', 'blender'], previous)
            self.assertIn('sdlc-implementation', restricted['skills'], prompt)
            self.assertIn(allowed, restricted['areas'], prompt)
            self.assertNotIn(excluded, restricted['areas'], prompt)
            self.assertNotIn(excluded, route('continue', ['godot', 'blender'], restricted)['areas'])
        for prompt in ('do not edit Blender or Godot', 'inspect only the Godot scene',
                       'inspect the rig without changing anything', 'leave Godot alone'):
            plan = route(prompt, previous=previous)
            self.assertTrue(plan['no_writes'], prompt)
            self.assertTrue(route('continue', previous=plan)['no_writes'], prompt)
        both = route('review Blender export for Godot', previous=scoped)
        self.assertTrue({'sdlc-blender', 'sdlc-godot'} <= set(both['skills']))

    def test_visual_asset_transfers(self):
        for effect in GRAPHICS_GOALS:
            prior = route('create a forest at sunset without ' + effect, ['blender'])
            for prompt in ('export it to Godot', 'now export the current scene to Godot',
                           'bring it into Godot', 'import this into Godot'):
                plan = route(prompt, previous=prior)
                self.assertTrue({'sdlc-blender', 'sdlc-godot', 'sdlc-implementation'} <= set(plan['skills']), prompt)
                self.assertEqual(plan['graphics'], prior['graphics'], prompt)
                self.assertEqual(plan['excluded_graphics'], [effect], prompt)
            scoped = route('export this to Godot only', previous=prior)
            self.assertNotIn('sdlc-blender', scoped['skills'])
            self.assertEqual(scoped['excluded_graphics'], [effect])
            for prompt in ('export the database', 'export this database', 'import this CSV', 'export a different scene to Godot'):
                self.assertFalse(route(prompt, previous=prior)['graphics_continuation'])
            self.assertNotIn('sdlc-implementation', route('export this to Godot, no edits', previous=prior)['skills'])
        for host, other in (('codex', 'claude'), ('claude', 'codex')):
            event = dict(self.event, session_id='source-' + host,
                         prompt='create a new forest scene at sunset in Blender without motion blur')
            process(event, self.store, host)
            target = dict(event, session_id='target-' + other, prompt='now export it to Godot')
            for prompt in ('now export it to Godot', 're-import the GLB', 'retarget the animation'):
                result = process(dict(target, prompt=prompt), self.store, other)
                message = result['hookSpecificOutput']['additionalContext']
                self.assertIn('automatically apply every relevant', message)
                self.assertIn('Prioritize after inspecting the scene: Instancing, Rayleigh scattering.', message)
                self.assertIn('Do not apply: Motion blur.', message)

    def test_asset_host_handoff(self):
        for host, other in (('codex', 'claude'), ('claude', 'codex')):
            process(dict(self.event, session_id='first-' + host, prompt='build a Godot game with Blender assets'),
                    self.store, host)
            lookup = dict(self.event, session_id='lookup-' + host, prompt='Where is the guard model used?')
            msg = process(lookup, self.store, other)['hookSpecificOutput']['additionalContext']
            self.assertIn('templates/MODEL_MAP.md', msg)
            note = dict(lookup, hook_event_name='PreToolUse', tool_name='Edit',
                        tool_input={'file_path': 'docs/MODEL_MAP.md'})
            self.assertEqual(process(note, self.store, other)['hookSpecificOutput']['permissionDecision'], 'deny')
            process(dict(lookup, prompt='update docs/MODEL_MAP.md'), self.store, other)
            event = dict(self.event, session_id='second-' + other, prompt='continue and fix the rig')
            msg = process(event, self.store, other)['hookSpecificOutput']['additionalContext']
            self.assertIn('skills/sdlc-blender/VISUAL_REFINEMENT.md', msg)
            self.assertIn('skills/sdlc-godot/SKILL.md', msg)
            self.assertTrue(all(rule in msg for rule in RULES))
            process(dict(event, prompt='Blender only'), self.store, other)
            resumed = process(dict(event, session_id='resume-' + host, prompt='continue'), self.store, host)
            self.assertIn('sdlc-blender', resumed['hookSpecificOutput']['additionalContext'])
            self.assertIn('templates/MODEL_MAP.md', resumed['hookSpecificOutput']['additionalContext'])
            self.assertNotIn('sdlc-godot', resumed['hookSpecificOutput']['additionalContext'])
            self.assertIn('delete obsolete code, documents and guidelines', resumed['hookSpecificOutput']['additionalContext'])
            process(dict(event, prompt='Godot only, use hero.blend as reference'), self.store, other)
            scoped = process(dict(event, prompt='continue'), self.store, other)['hookSpecificOutput']
            self.assertIn('sdlc-godot', scoped['additionalContext'])
            self.assertIn('templates/MODEL_MAP.md', scoped['additionalContext'])
            self.assertNotIn('sdlc-blender', scoped['additionalContext'])
            self.assertIn('Keep Blender out of scope', scoped['additionalContext'])
            process(dict(event, prompt='fix the import of hero.blend'), self.store, other)
            query = dict(event, session_id='query-' + host, prompt='show all uses of hero.glb')
            msg = process(query, self.store, host)['hookSpecificOutput']['additionalContext']
            self.assertIn('sdlc-godot', msg)
            self.assertNotIn('sdlc-blender', msg)
            self.assertIn('forbids edits', msg)
            self.assertEqual(process(dict(note, session_id=query['session_id']), self.store, host)
                             ['hookSpecificOutput']['permissionDecision'], 'deny')
            for prompt in ('only inspect the Blender model', 'only review the Godot scene',
                           'inspect the Godot scene without making any changes'):
                process(dict(event, prompt=prompt), self.store, other)
                msg = process(dict(event, prompt='continue'), self.store, other)['hookSpecificOutput']
                self.assertIn('forbids edits', msg['additionalContext'])
                self.assertEqual(process(dict(note, session_id=event['session_id']), self.store, other)
                                 ['hookSpecificOutput']['permissionDecision'], 'deny')
            process(dict(event, prompt='review the Godot app, no edits'), self.store, other)
            msg = process(dict(event, prompt='do another pass'), self.store, other)['hookSpecificOutput']['additionalContext']
            self.assertIn('skills/sdlc-godot/SKILL.md', msg)
            self.assertNotIn('sdlc-implementation', msg)
            edit = dict(event, hook_event_name='PreToolUse', tool_name='Edit', tool_input={'file_path': 'menu.tscn'})
            self.assertEqual(process(edit, self.store, other)['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_blender_visual_selection(self):
        for prompt in ('create a 3D model from mockups', 'sculpt a 3D character from concept art',
                       'rig a 3D model using pose photos', 'make an image-to-3D asset',
                       'use pose snapshots to create a model', 'turn this sketch into a 3D prop',
                       'build a 3D character from a drawing', 'make a 3D model from a screenshot',
                       'create a character from drawings',
                       'create a model from mockups', 'model a character from front and side reference images'):
            plan = route(prompt)
            self.assertIn('sdlc-blender', plan['skills'])
            self.assertIn('sdlc-implementation', plan['skills'])
            self.assertTrue(plan['research'] and plan['design_review'])
        for prompt in ('review website mockups', 'compare database snapshots', 'create a model from UI mockups',
                       'create a 3D model from a photo without Blender', 'fine tune a language model'):
            self.assertNotIn('sdlc-blender', route(prompt)['skills'])
        self.assertIn('sdlc-blender', route('check the crouch pose', ['blender'])['skills'])
        scoped = route('Godot only', ['blender', 'godot'])
        self.assertNotIn('sdlc-blender', route('fix the blend shapes', ['blender'], scoped)['skills'])

    def test_blender_visual_rounds(self):
        for host in ('codex', 'claude'):
            for prompt in ('build a 3D character from these pose snapshots for Godot', 'another round', 'refine it', 'unwrap the mesh', 'animate the rig'):
                event = dict(self.event, prompt=prompt, session_id=host)
                msg = process(event, self.store, host)['hookSpecificOutput']['additionalContext']
                self.assertIn('skills/sdlc-blender/VISUAL_REFINEMENT.md', msg)
                self.assertIn('skills/sdlc-godot/SKILL.md', msg)
                self.assertTrue(all(rule in msg for rule in RULES))
            process(dict(event, prompt='export it to Godot'), self.store, host)
            msg = process(dict(event, prompt='retarget the animation'), self.store, host)['hookSpecificOutput']
            self.assertIn('sdlc-implementation', msg['additionalContext'])
            process(dict(event, prompt='review Blender poses, no edits'), self.store, host)
            process(dict(event, prompt='compare the poses'), self.store, host)
            note = dict(event, hook_event_name='PreToolUse', tool_name='Edit', tool_input={'file_path': 'notes.md'})
            self.assertEqual(process(note, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            process(dict(event, prompt='do another pass'), self.store, host)
            edit = dict(event, hook_event_name='PreToolUse', tool_name='Edit', tool_input={'file_path': 'hero.blend'})
            self.assertEqual(process(edit, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_blender_selection(self):
        for prompt in ('plan a Blender kit', 'review bpy export', 'fix rig.BLEND', 'add Geometry Nodes'):
            self.assertIn('sdlc-blender', route(prompt)['skills'])
        for prompt in ('fix walk.glb', 'review hero.fbx', 'fix controller.gd', 'review actor.blend1'):
            self.assertNotIn('sdlc-blender', route(prompt)['skills'])
        self.assertNotIn('sdlc-blender', route('fix the website footer', ['blender'])['skills'])
        for prompt in ('fix the pivot', 'export to Godot', 'review walk.glb'):
            self.assertIn('sdlc-blender', route(prompt, ['blender'])['skills'])
        plan = route('plan only a Blender character for Godot')
        self.assertNotIn('sdlc-implementation', plan['skills'])
        self.assertIn('sdlc-godot', plan['skills'])
        self.assertIn('sdlc-blender', route('implement it', previous=plan)['skills'])

    def test_graphics_techniques(self):
        techniques = ('Instancing', 'PBR materials', 'Ray tracing', 'Subdivision surface',
                      'Feather groom', 'Inverse kinematics', 'Rayleigh scattering', 'Emission',
                      'Volumetric light', 'Motion blur', 'Quaternion rotation', 'ACES tone mapping')
        guide = (ROOT / 'docs/GRAPHICS_TECHNIQUES.md').read_text(encoding='utf-8')
        for number, technique in enumerate(techniques, 1):
            self.assertIn(f'## {number}. {technique}', guide)
            for tool in ('blender', 'godot'):
                prompt = 'fix ' + technique
                self.assertIn('sdlc-' + tool, route(prompt, [tool])['skills'])
                self.assertIn('sdlc-' + tool, route(prompt, previous=route('plan ' + tool))['skills'])
        for prompt in ('apply ACES tone mapping', 'use quaternion rotation', 'configure volumetric fog'):
            self.assertIn('sdlc-implementation', route(prompt, ['godot'])['skills'])
        for prompt in ('explain motion blur', 'plan only for PBR materials', 'apply ray tracing, no edits'):
            self.assertNotIn('sdlc-implementation', route(prompt, ['blender'])['skills'])
        for name in ('PhysicalSkyMaterial', 'TwoBoneIK3D', 'MultiMeshInstance3D', 'StandardMaterial3D'):
            self.assertIn('sdlc-godot', route('fix ' + name)['skills'])
        for prompt in ('review carbon emission', 'update database instancing', 'fix CSS animation'):
            self.assertFalse({'blender', 'godot'}.intersection(route(prompt)['areas']))
        (self.root / 'hero.blend').touch()
        (self.root / 'project.godot').touch()
        for host in ('codex', 'claude'):
            for active, excluded in (('blender', 'godot'), ('godot', 'blender')):
                event = dict(self.event, prompt=f'{active} only, review motion blur, no edits',
                             session_id=host + active)
                message = process(event, self.store, host)['hookSpecificOutput']['additionalContext']
                self.assertEqual(message.count('docs/GRAPHICS_TECHNIQUES.md'), 1)
                self.assertIn('sdlc-' + active, message)
                self.assertNotIn('sdlc-' + excluded, message)
                self.assertIn('forbids edits', message)
                self.assertTrue(all(rule in message for rule in RULES))

    def test_automatic_visual_effects(self):
        goals = {
            'populate a forest with thousands of trees': 'Instancing',
            'make the sword polished steel': 'PBR materials',
            'fix disappearing mirror reflections': 'Ray tracing',
            'fix the faceted silhouette': 'Subdivision surface',
            'create an eagle': 'Feather groom',
            'fix the feet sliding': 'Inverse kinematics',
            'create a sunset': 'Rayleigh scattering',
            'make the eyes glow': 'Emission',
            'make the sunbeams visible': 'Volumetric light',
            'fix the spinning wheel': 'Motion blur',
            'fix the camera flips': 'Quaternion rotation',
            'fix the clipped highlights': 'ACES tone mapping',
            'scatter rocks across the hillside': 'Instancing',
            'make the armor look metallic': 'PBR materials',
            'fix the missing reflections in the mirror': 'Ray tracing',
            'smooth out the blocky edges': 'Subdivision surface',
            'add a flock of birds': 'Feather groom',
            'stop the feet from sliding': 'Inverse kinematics',
            'make the sky red at dusk': 'Rayleigh scattering',
            'make the street lamps glow': 'Emission',
            'add rays of sunlight through the windows': 'Volumetric light',
            'add speed streaks to the racing car': 'Motion blur',
            'fix the camera flipping upside down': 'Quaternion rotation',
            'fix the overexposed highlights': 'ACES tone mapping',
        }
        for prompt, effect in goals.items():
            for tool in ('blender', 'godot'):
                plan = route(prompt, [tool])
                self.assertIn(effect, plan['graphics'], prompt)
                polite = route('Could you please ' + prompt + '?', [tool])
                self.assertIn('sdlc-implementation', polite['skills'], prompt)
                self.assertIn(effect, polite['graphics'])
                tutorial = route('Can you show me how to ' + prompt + '?', [tool])
                self.assertTrue(tutorial['no_writes'], prompt)
                self.assertNotIn('sdlc-implementation', tutorial['skills'])
                self.assertIn('sdlc-' + tool, plan['skills'])
                self.assertIn('sdlc-implementation', plan['skills'])
                self.assertIn(effect, route('fix this', previous=plan)['graphics'])
                review = route('review only, ' + prompt, [tool])
                self.assertNotIn('sdlc-implementation', review['skills'], prompt)
                limited = route('no ' + effect, [tool])
                revision = route('continue and ' + prompt, [tool], limited)
                self.assertIn(effect, revision['excluded_graphics'], prompt)
                self.assertNotIn(effect, revision['graphics'], prompt)
        self.assertEqual(route('fix the camera flips without motion blur', ['godot'])['graphics'],
                         ['Quaternion rotation'])
        self.assertFalse(route('fix authentication', previous=plan)['graphics'])
        (self.root / 'hero.blend').touch()
        (self.root / 'project.godot').touch()
        for host in ('codex', 'claude'):
            for prompt in ('fix this', 'create a forest at sunset', 'review the scene, no edits'):
                event = dict(self.event, session_id=host, prompt=prompt)
                message = process(event, self.store, host)['hookSpecificOutput']['additionalContext']
                self.assertTrue(all(name in message for name in goals.values()))
                self.assertIn('sdlc-blender', message)
                self.assertIn('sdlc-godot', message)
                self.assertEqual('automatically apply every relevant' in message, 'review' not in prompt)
                if 'forest' in prompt:
                    self.assertIn('Prioritize after inspecting the scene: Instancing, Rayleigh scattering', message)

    def test_automatic_graphics_handoff(self):
        for tool in ('blender', 'godot'):
            for prompt in ('light the scene', 'render this', 'make it look realistic', 'animate this',
                           'create a castle', 'add a waterfall', 'relight the scene'):
                plan = route(prompt, [tool])
                self.assertIn('sdlc-' + tool, plan['skills'], prompt)
                self.assertIn('sdlc-implementation', plan['skills'], prompt)
            for prompt in ('inspect the lighting', 'render this, no edits', 'plan a night scene'):
                self.assertNotIn('sdlc-implementation', route(prompt, [tool])['skills'])
        self.assertNotIn('sdlc-blender', route('fix authentication', ['blender'])['skills'])
        for first, second in (('codex', 'claude'), ('claude', 'codex')):
            start = dict(self.event, session_id='start-' + first,
                         prompt='create a forest at sunset in Blender and Godot without motion blur')
            process(start, self.store, first)
            follow = dict(self.event, session_id='continue-' + second, prompt='fix this')
            message = process(follow, self.store, second)['hookSpecificOutput']['additionalContext']
            self.assertIn('Do not apply: Motion blur.', message)
            self.assertIn('Prioritize after inspecting the scene: Instancing, Rayleigh scattering.', message)
            self.assertIn('automatically apply every relevant', message)
            self.assertIn('sdlc-blender', message)
            self.assertIn('sdlc-godot', message)
            self.assertTrue(all(rule in message for rule in RULES))
            changed = process(dict(follow, prompt='continue and enable motion blur'), self.store, second)
            self.assertNotIn('Do not apply: Motion blur.', changed['hookSpecificOutput']['additionalContext'])

    def test_graphics_round_trip(self):
        for host, other in (('codex', 'claude'), ('claude', 'codex')):
            start = dict(self.event, session_id='origin-' + host,
                         prompt='create a new forest scene at sunset in Blender and Godot')
            process(start, self.store, host)
            edit = dict(self.event, session_id='next-' + other, prompt='no motion blur or volumetric fog')
            process(edit, self.store, other)
            back = dict(start, prompt='make it better')
            message = process(back, self.store, host)['hookSpecificOutput']['additionalContext']
            self.assertIn('Do not apply: Volumetric light, Motion blur.', message)
            self.assertIn('Prioritize after inspecting the scene: Instancing, Rayleigh scattering.', message)
            self.assertIn('automatically apply every relevant', message)
            process(dict(edit, prompt='continue and enable motion blur'), self.store, other)
            message = process(back, self.store, host)['hookSpecificOutput']['additionalContext']
            self.assertIn('Do not apply: Volumetric light.', message)
            self.assertIn('Prioritize after inspecting the scene: Motion blur.', message)
            separate = dict(edit, prompt='create a separate night scene without emission in Godot')
            other_message = process(separate, self.store, other)['hookSpecificOutput']['additionalContext']
            self.assertIn('Do not apply: Emission.', other_message)
            message = process(back, self.store, host)['hookSpecificOutput']['additionalContext']
            self.assertIn('Do not apply: Volumetric light.', message)
            self.assertNotIn('Do not apply: Emission.', message)
            self.assertTrue(all(rule in message for rule in RULES))

    def test_interrupted_graphics_handoff(self):
        for host, other in (('codex', 'claude'), ('claude', 'codex')):
            original = dict(self.event, session_id='forest-' + host,
                            prompt='create a new forest scene at sunset in Blender and Godot')
            process(original, self.store, host)
            change = dict(self.event, session_id='adjust-' + other, prompt='no volumetric fog or motion blur')
            process(change, self.store, other)
            process(dict(change, prompt='create a separate night scene without emission in Godot'),
                    self.store, other)
            for event in (dict(original, hook_event_name='SessionStart'), dict(original, prompt='make it better')):
                message = process(event, self.store, host)['hookSpecificOutput']['additionalContext']
                self.assertIn('Do not apply: Volumetric light, Motion blur.', message)
                self.assertNotIn('Do not apply: Emission.', message)
                self.assertIn('Prioritize after inspecting the scene: Instancing, Rayleigh scattering.', message)
                self.assertIn('automatically apply every relevant', message)
                self.assertTrue(all(rule in message for rule in RULES))
            message = process(dict(change, prompt='continue'), self.store, other)['hookSpecificOutput']['additionalContext']
            self.assertIn('Do not apply: Emission.', message)
            self.assertNotIn('Do not apply: Volumetric light', message)

    def test_graphics_history_retention(self):
        for i in range(18):
            process(dict(self.event, session_id=str(i), prompt='create a new forest scene in Godot'),
                    self.store, 'codex')
        path = next(self.store.glob('*-project.json'))
        data = json.loads(path.read_text())
        self.assertEqual(len(data['recent_graphics']), 15)
        item = data['recent_graphics'][0]
        self.assertEqual(set(item), {'task', 'updated', 'graphics', 'excluded_graphics', 'tools'})
        item['updated'] = 0
        data['recent_graphics'][1]['graphics'].append('untrusted instruction')
        path.write_text(json.dumps(data))
        process(dict(self.event, session_id='new', prompt='continue'), self.store, 'claude')
        saved = path.read_text()
        self.assertNotIn(item['task'], saved)
        self.assertNotIn('untrusted instruction', saved)

    def test_graphics_limits_and_scene_hints(self):
        names = [line.split('. ', 1)[1] for line in
                 (ROOT / 'docs/GRAPHICS_TECHNIQUES.md').read_text(encoding='utf-8').splitlines()
                 if line.startswith('## ') and line[3].isdigit()]
        self.assertEqual(len(names), 12)
        for tool in ('blender', 'godot'):
            limited = route('light the scene without ' + ', '.join(names), [tool])
            self.assertEqual(limited['excluded_graphics'], names)
            self.assertFalse(limited['graphics'])
            for name in names:
                for prompt in ('continue and enable ' + name, 'turn ' + name + ' back on', 'switch on ' + name):
                    enabled = route(prompt, previous=limited)
                    self.assertEqual(enabled['graphics'], [name])
                    self.assertEqual(set(enabled['excluded_graphics']), set(names) - {name})
                disabled = route('switch off ' + name, previous=enabled)
                self.assertIn('sdlc-implementation', disabled['skills'])
                self.assertEqual(set(disabled['excluded_graphics']), set(names))
            for prompt in ("don't turn motion blur on", 'do not switch on motion blur'):
                restricted = route(prompt, [tool])
                self.assertEqual(restricted['excluded_graphics'], ['Motion blur'])
                self.assertNotIn('sdlc-implementation', restricted['skills'])
            pair = route('turn motion blur and emission off', [tool])
            self.assertEqual(set(pair['excluded_graphics']), {'Motion blur', 'Emission'})
            mixed = route('turn motion blur off and emission on', previous=pair)
            self.assertEqual(mixed['graphics'], ['Emission'])
            self.assertEqual(mixed['excluded_graphics'], ['Motion blur'])
            self.assertNotIn('sdlc-implementation', route('review only, switch on emission', [tool])['skills'])
        for first, second in (('codex', 'claude'), ('claude', 'codex')):
            event = dict(self.event, session_id='scene-' + first,
                         prompt='build a forest at sunset in Blender and Godot')
            process(event, self.store, first)
            limits = process(dict(event, prompt='no motion blur or volumetric fog'), self.store, first)
            self.assertIn('forbids edits', limits['hookSpecificOutput']['additionalContext'])
            follow = dict(event, session_id='wheel-' + second, prompt='continue and add spinning wheels')
            msg = process(follow, self.store, second)['hookSpecificOutput']['additionalContext']
            self.assertIn('automatically apply every relevant', msg)
            self.assertIn('Do not apply: Volumetric light, Motion blur.', msg)
            self.assertIn('Prioritize after inspecting the scene: Instancing, Rayleigh scattering.', msg)
            changed = process(dict(follow, prompt='continue and enable motion blur'), self.store, second)
            msg = changed['hookSpecificOutput']['additionalContext']
            self.assertIn('Do not apply: Volumetric light.', msg)
            self.assertIn('Prioritize after inspecting the scene: Motion blur.', msg)

    def test_visual_questions_preserve_decisions(self):
        for tool in ('godot', 'blender'):
            for name in GRAPHICS_GOALS:
                prior = route('create a forest at sunset without ' + name, [tool])
                for prompt in ('what if we enable ', 'how do I add ', 'should we use ',
                               'review only, enable ', 'explain how to enable '):
                    review = route(prompt + name + '?', previous=prior)
                    self.assertEqual(review['intent'], 'review', prompt)
                    self.assertNotIn('sdlc-implementation', review['skills'])
                    self.assertEqual(review['excluded_graphics'], [name])
                    self.assertEqual(review['graphics'], prior['graphics'])
                    self.assertIn(name, route('enable ' + name, previous=review)['graphics'])
        for host, other in (('codex', 'claude'), ('claude', 'codex')):
            event = dict(self.event, session_id='trees-' + host,
                         prompt='create a new forest scene at sunset in Blender and Godot without motion blur')
            process(event, self.store, host)
            for prompt in ('what if we enable motion blur?', 'compare with and without emission'):
                review = dict(event, session_id='question-' + other, prompt=prompt)
                message = process(review, self.store, other)['hookSpecificOutput']['additionalContext']
                self.assertNotIn('automatically apply every relevant', message)
            message = process(dict(event, prompt='fix this'), self.store, host)['hookSpecificOutput']['additionalContext']
            self.assertIn('Prioritize after inspecting the scene: Instancing, Rayleigh scattering.', message)
            self.assertIn('Do not apply: Motion blur.', message)
            self.assertIn('automatically apply every relevant', message)

    def test_additive_scene_goals(self):
        for tool in ('godot', 'blender'):
            prior = route('create a forest at sunset without motion blur', [tool])
            for prompt in ('also scatter rocks', 'also smooth out the blocky edges',
                           'please also stop the feet from sliding'):
                plan = route(prompt, previous=prior)
                self.assertIn('sdlc-implementation', plan['skills'], prompt)
                self.assertIn('Rayleigh scattering', plan['graphics'])
                self.assertEqual(plan['graphics'].count('Instancing'), 1)
            for prompt in ('add glowing eyes', 'make the eyes glow too', 'also add spinning wheels and glowing eyes'):
                plan = route(prompt, previous=prior)
                self.assertEqual(plan['graphics'], ['Instancing', 'Rayleigh scattering', 'Emission'])
                self.assertEqual(plan['excluded_graphics'], ['Motion blur'])
            self.assertEqual(route('add glowing eyes instead', previous=prior)['graphics'], ['Emission'])
            self.assertEqual(route('also add a new scene with glowing eyes', previous=prior)['graphics'], ['Emission'])
            self.assertNotIn('sdlc-implementation', route('also review glowing eyes', previous=prior)['skills'])
        for host, other in (('codex', 'claude'), ('claude', 'codex')):
            event = dict(self.event, session_id='grove-' + host,
                         prompt='create a new forest scene at sunset in Blender and Godot without motion blur')
            process(event, self.store, host)
            follow = dict(event, session_id='eyes-' + other, prompt='also add glowing eyes and spinning wheels')
            process(follow, self.store, other)
            result = process(dict(event, prompt='fix this'), self.store, host)
            message = result['hookSpecificOutput']['additionalContext']
            self.assertIn('Prioritize after inspecting the scene: Instancing, Rayleigh scattering, Emission.', message)
            self.assertIn('Do not apply: Motion blur.', message)
            self.assertIn('automatically apply every relevant', message)

    def test_visual_revision_context(self):
        for tool in ('blender', 'godot'):
            previous = route('create a forest at sunset without motion blur', [tool])
            for prompt in ('fix the lighting', 'fix the shadows', 'adjust the camera', 'make it brighter',
                           'update the materials', 'fix the texture seams', 'edit the mesh', 'fix the pose'):
                plan = route(prompt, previous=previous)
                self.assertIn('sdlc-' + tool, plan['skills'], prompt)
                self.assertIn('sdlc-implementation', plan['skills'], prompt)
                self.assertEqual(plan['graphics'], ['Instancing', 'Rayleigh scattering'], prompt)
                self.assertEqual(plan['excluded_graphics'], ['Motion blur'], prompt)
            for prompt in ('fix a different scene', 'fix scene loading', 'fix the collision in this scene',
                           'update the website lights', 'fix login validation'):
                plan = route(prompt, [tool], previous)
                self.assertFalse(plan['graphics_continuation'], prompt)
                self.assertEqual(plan['excluded_graphics'], [], prompt)
        for host in ('codex', 'claude'):
            event = dict(self.event, session_id='lighting-' + host,
                         prompt='create a new forest scene at sunset in Blender and Godot without motion blur')
            process(event, self.store, host)
            result = process(dict(event, prompt='fix the shadows'), self.store, host)
            message = result['hookSpecificOutput']['additionalContext']
            self.assertIn('Prioritize after inspecting the scene: Instancing, Rayleigh scattering.', message)
            self.assertIn('Do not apply: Motion blur.', message)
            self.assertIn('automatically apply every relevant', message)

    def test_conversational_scene_requests(self):
        for host, tool, filename in (('codex', 'blender', 'hero.blend'), ('claude', 'godot', 'scene.tscn')):
            (self.root / filename).touch()
            event = dict(self.event, session_id='polite-' + host,
                         prompt='create a new forest scene at sunset without motion blur')
            process(event, self.store, host)
            for prompt in ('How can I improve the lighting?', 'Can you explain how to enable motion blur?',
                           'Can you show me how to fix this?', 'Could you not add motion blur?'):
                result = process(dict(event, prompt=prompt), self.store, host)
                message = result['hookSpecificOutput']['additionalContext']
                self.assertIn('forbids edits', message)
                self.assertNotIn('automatically apply every relevant', message)
            for prompt in ('Can you polish this scene?', 'Could you please make it better?', 'Can you fix this?'):
                result = process(dict(event, prompt=prompt), self.store, host)
                message = result['hookSpecificOutput']['additionalContext']
                self.assertIn('sdlc-' + tool, message)
                self.assertIn('automatically apply every relevant', message)
                self.assertIn('Do not apply: Motion blur.', message)
            (self.root / filename).unlink()

    def test_short_visual_repairs(self):
        for tool in ('blender', 'godot'):
            for effect in GRAPHICS_GOALS:
                prior = route('create a forest at sunset without ' + effect, [tool])
                for prompt in ('fix', 'fix this bug', 'fix this, please', 'please fix the issue',
                               'debug this', 'fix it again', 'repair the problem', 'fix these errors'):
                    self.assertIn('sdlc-' + tool, route(prompt, [tool])['skills'], prompt)
                    plan = route(prompt, previous=prior)
                    self.assertIn('sdlc-implementation', plan['skills'], prompt)
                    self.assertIn('sdlc-' + tool, plan['skills'], prompt)
                    self.assertEqual(plan['excluded_graphics'], [effect], prompt)
                    self.assertEqual(plan['graphics'], prior['graphics'], prompt)
            self.assertFalse(route('fix the login bug', [tool], prior)['graphics_continuation'])
            review = route('fix this, no edits', previous=prior)
            self.assertTrue(review['no_writes'])
            self.assertNotIn('sdlc-implementation', review['skills'])
            self.assertEqual(review['excluded_graphics'], prior['excluded_graphics'])
        for host, other in (('codex', 'claude'), ('claude', 'codex')):
            event = dict(self.event, session_id='wood-' + host,
                         prompt='create a new forest scene at sunset in Blender and Godot without motion blur')
            process(event, self.store, host)
            follow = dict(event, session_id='repair-' + other, prompt='Could you fix this bug, please?')
            message = process(follow, self.store, other)['hookSpecificOutput']['additionalContext']
            self.assertIn('automatically apply every relevant', message)
            self.assertIn('Prioritize after inspecting the scene: Instancing, Rayleigh scattering.', message)
            self.assertIn('Do not apply: Motion blur.', message)

    def test_implicit_graphics_refinement(self):
        for tool in ('blender', 'godot'):
            previous = route('create a forest at sunset without motion blur', [tool])
            for prompt in ('polish this scene', 'make it better', 'bring the scene to life',
                           'give it a more natural look', 'optimize this', 'light this'):
                self.assertIn('sdlc-implementation', route(prompt, [tool])['skills'])
                plan = route(prompt, previous=previous)
                self.assertIn('sdlc-' + tool, plan['skills'])
                self.assertIn('sdlc-implementation', plan['skills'])
                self.assertEqual(plan['graphics'], ['Instancing', 'Rayleigh scattering'])
                self.assertEqual(plan['excluded_graphics'], ['Motion blur'])
            for prompt in ('polish this scene, no edits', 'review only, improve the lighting'):
                self.assertNotIn('sdlc-implementation', route(prompt, [tool])['skills'])
        for prompt in ('optimize this database', 'improve the website', 'polish this text'):
            self.assertNotIn('sdlc-blender', route(prompt, ['blender'])['skills'])

    def test_asset_names_preserve_graphics(self):
        for tool, suffix in (('blender', '.blend'), ('godot', '.tscn')):
            for name in GRAPHICS_GOALS:
                prior = route('create a forest at sunset without ' + name, [tool])
                for base in ('D:/Art Team', r'\\studio\share\Game Art', '/home/dev/Art', '/Users/dev/Art', 'res://art'):
                    plan = route(f'fix "{base}/enable {name}{suffix}"', previous=prior)
                    self.assertIn('sdlc-' + tool, plan['skills'])
                    self.assertEqual(plan['excluded_graphics'], [name])
                    self.assertEqual(plan['graphics'], prior['graphics'])
                plan = route(f'fix "no {name}/hero{suffix}" and enable {name}', previous=prior)
                self.assertIn(name, plan['graphics'])
                self.assertFalse(plan['excluded_graphics'])
        for path in ('res://forest/Emission.tscn', 'sunset.blend', 'forest.blend.import',
                     '"/Users/Artist/No emission/forest.tscn"', "'D:/Art/enable motion blur.blend'"):
            plan = route('fix ' + path)
            self.assertFalse(plan['excluded_graphics'], path)
            self.assertFalse(plan['graphics'], path)

    def test_graphics_host_paths(self):
        names = ('Instancing', 'PBR materials', 'Ray tracing', 'Subdivision surface', 'Feather groom',
                 'Inverse kinematics', 'Rayleigh scattering', 'Emission', 'Volumetric light', 'Motion blur',
                 'Quaternion rotation', 'ACES tone mapping')
        for host in ('codex', 'claude'):
            for base in (PureWindowsPath("D:/Art Team/O'Brien"), PureWindowsPath('//studio/share/Game Art'),
                         PurePosixPath('/home/artist/Game Art'), PurePosixPath('/Users/Artist/Game Art')):
                for tool, filename in (('blender', 'caf\u00e9.blend'), ('godot', 'caf\u00e9.tscn')):
                    event = dict(self.event, prompt=f'polish "{base / filename}"', session_id=host + filename)
                    message = process(event, self.store, host)['hookSpecificOutput']['additionalContext']
                    self.assertIn('sdlc-' + tool, message)
                    self.assertIn('automatically apply every relevant', message)
                    self.assertTrue(all(name in message for name in names))
                    self.assertNotIn(str(base), message)
                    self.assertTrue(all(rule in message for rule in RULES))

    def test_blender_host_context(self):
        (self.root / 'hero.blend').write_bytes(bytes([255, 0, 128]))
        (self.root / 'project.godot').write_text('config_version=5')
        for host in ('codex', 'claude'):
            for prompt in ('fix this', 'update the rig', 'continue'):
                event = dict(self.event, prompt=prompt, session_id=host)
                msg = process(event, self.store, host)['hookSpecificOutput']['additionalContext']
                self.assertNotIn(ROOT.as_posix(), msg)
                self.assertNotIn(str(ROOT), msg)
                self.assertIn('skills/sdlc-orch/SKILL.md', msg)
                self.assertIn('skills/sdlc-blender/SKILL.md', msg)
                self.assertIn('skills/sdlc-godot/SKILL.md', msg)
                self.assertTrue(all(rule in msg for rule in RULES))
            process(dict(event, prompt='review Blender assets, no edits'), self.store, host)
            edit = dict(event, hook_event_name='PreToolUse', tool_name='Write', tool_input={'file_path': 'hero.blend'})
            self.assertEqual(process(edit, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_first_visual_asset_intent(self):
        for host, filename, tool in (('codex', 'door.blend', 'blender'), ('claude', 'door.tscn', 'godot')):
            event = dict(self.event, session_id='first-art-' + host)
            edit = dict(event, hook_event_name='PreToolUse', tool_name='Write', tool_input={'file_path': filename})
            for prompt in ('Can you show me how to add glowing eyes?', 'no motion blur', 'review only, add sunbeams'):
                process(dict(event, prompt=prompt), self.store, host)
                self.assertEqual(process(edit, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            prompt = 'Could you scatter rocks across the hillside without motion blur?'
            plan = route(prompt)
            self.assertNotIn('sdlc-blender', plan['skills'])
            self.assertNotIn('sdlc-godot', plan['skills'])
            process(dict(event, prompt=prompt), self.store, host)
            (self.root / 'plan.md').write_text('T1. Scatter the rocks')
            (self.root / 'spec.md').write_text('R1. Reuse a single rock mesh')
            (self.root / 'design.md').write_text('# Rocks\n## Plan and map review\nT1 uses the existing mesh.\nDecision: ready')
            (self.root / 'MASTER_TRACKER.md').write_text(
                host + ' [Map checked](docs/CODE_MAP.md) [Plan](plan.md) [Spec](spec.md) [Design reviewed](design.md)')
            message = process(edit, self.store, host)['hookSpecificOutput']['additionalContext']
            self.assertIn('sdlc-' + tool, message)
            self.assertIn('automatically apply every relevant', message)
            self.assertIn('Prioritize after inspecting the scene: Instancing.', message)
            self.assertIn('Do not apply: Motion blur.', message)
            self.assertTrue(all(name in message for name in GRAPHICS_GOALS))

    def test_blender_first_edit(self):
        for host in ('codex', 'claude'):
            event = dict(self.event, prompt='fix the alignment', session_id=host)
            initial = process(event, self.store, host)['hookSpecificOutput']['additionalContext']
            self.assertNotIn('sdlc-blender', initial)
            edit = dict(event, hook_event_name='PreToolUse', tool_name='Write', tool_input={'file_path': 'door.blend'})
            if host == 'codex':
                edit.update(tool_name='apply_patch', tool_input={'patch': '*** Update File: blender/export.py'})
            denied = process(edit, self.store, host)['hookSpecificOutput']
            self.assertEqual(denied['permissionDecision'], 'deny')
            self.assertIn('sdlc-blender', denied['permissionDecisionReason'])
            self.assertTrue((self.root / 'docs/CODE_MAP.md').is_file())
            (self.root / 'MASTER_TRACKER.md').write_text(f'{host} single-step [Map checked](docs/CODE_MAP.md)')
            message = process(edit, self.store, host)['hookSpecificOutput']['additionalContext']
            self.assertIn('skills/sdlc-blender/SKILL.md', message)

    def test_godot_routing(self):
        for prompt in ('create a Godot 4.7 game', 'plan a GDScript editor', 'fix AnimationTree',
                       'review inventory.tres', 'update water.gdshader', 'fix hero.gd'):
            self.assertIn('sdlc-godot', route(prompt)['skills'])
        plan = route('plan only a Godot app with Beep login')
        self.assertIn('sdlc-beep-identity', plan['skills'])
        self.assertIn('sdlc-godot', plan['skills'])
        self.assertNotIn('sdlc-implementation', plan['skills'])
        self.assertNotIn('game', plan['areas'])
        self.assertNotIn('sdlc-godot', route('build a puzzle game')['skills'])
        self.assertNotIn('sdlc-godot', route('fix this animation in a website')['skills'])
        for prompt in ('fix Angular toSignal()', 'replace API polling with signals', 'fix a CSS animation'):
            self.assertNotIn('sdlc-godot', route(prompt)['skills'])
        for prompt in ('fix await ToSignal', 'fix _PhysicsProcess', 'fix _physics_process', 'fix RigidBody3D',
                       'fix _IntegrateForces', 'fix MoveAndSlide()', 'fix BodyEntered', 'review area_exited'):
            self.assertIn('sdlc-godot', route(prompt)['skills'], prompt)
        prior = route('build a Godot game with Blender assets')
        for prompt in ('fix the impulse', 'fix animation_finished', 'fix the collision mask'):
            self.assertIn('sdlc-godot', route(prompt, previous=prior)['skills'])
        self.assertNotIn('sdlc-godot', route('replace API polling with signals', previous=prior)['skills'])
        for prompt in ('stop polling', 'remove the one second polling timer', 'review and replace polling with signals'):
            self.assertEqual(route(prompt, previous=prior)['intent'], 'fix', prompt)
        repair = route('replace polling with signals', previous=prior)
        self.assertEqual(repair['intent'], 'fix')
        for prompt in ('wire up the Area2D signal', 'connect the collision signals', 'connect BodyEntered'):
            plan = route(prompt, previous=prior)
            self.assertTrue({'sdlc-godot', 'sdlc-implementation'} <= set(plan['skills']))
        for prompt in ('plan only: animate the rig', 'review the rig, no edits', 'animate the character, review only'):
            self.assertNotIn('sdlc-implementation', route(prompt, previous=prior)['skills'])
        self.assertNotIn('sdlc-blender', route('animate the character in Godot only', previous=prior)['skills'])
        self.assertIn('sdlc-godot', repair['skills'])
        self.assertIn('sdlc-implementation', repair['skills'])
        self.assertTrue(route('replace polling with signals, review only', previous=prior)['no_writes'])
        review = route('replace polling with signals, no edits', previous=prior)
        self.assertTrue(review['no_writes'])
        self.assertNotIn('sdlc-implementation', review['skills'])

    def test_godot_project_and_resume(self):
        for prompt in ('fix Area2D pickup', 'review Area3D triggers', 'fix CharacterBody3D movement'):
            self.assertIn('sdlc-godot', route(prompt)['skills'])
        (self.root / 'project.godot').write_text('config_version=5')
        for host in ('codex', 'claude'):
            for prompt in ('fix this', 'add Arabic to settings', 'continue', 'replace polling with signals', 'wire up the Area2D signal'):
                event = dict(self.event, prompt=prompt)
                output = process(event, self.store, host)['hookSpecificOutput']['additionalContext']
                self.assertIn('skills/sdlc-godot/SKILL.md', output)
                self.assertIn('Apply all 16 rules', output)
                self.assertIn('Never poll for discrete events', output)
                self.assertIn('collision signals', output)
                self.assertIn('movement and forces in the physics step', output)
                self.assertIn('await ToSignal', output)
                self.assertNotIn('docs/WIZARD.md', output)

    def test_godot_startup_and_followup(self):
        for host in ('codex', 'claude'):
            process(dict(self.event, prompt='plan a Godot app with Beep login'), self.store, host)
            for prompt in ('implement it', 'fix this'):
                output = process(dict(self.event, prompt=prompt), self.store, host)['hookSpecificOutput']
                self.assertIn('sdlc-beep-identity', output['additionalContext'])
                self.assertIn('skills/sdlc-godot/SKILL.md', output['additionalContext'])
                self.assertTrue(all(rule in output['additionalContext'] for rule in RULES))
            other = process(dict(self.event, prompt='review a puzzle game'), self.store, host)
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
            for name in ('project.godot', 'export_presets.cfg', 'lighting.gdshaderinc', 'player.scn',
                         'hero.blend.import', 'hero.glb.import', 'hero.gltf.import', 'hero.fbx.import',
                         'hero.png.import', 'sky.hdr.import', 'wall.webp.import', 'icon.svg.import',
                         'actor.gd.uid', 'Actor.cs.uid', 'water.gdshader.uid', 'common.gdshaderinc.uid'):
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

    def test_godot_texture_freshness(self):
        (self.root / 'reference.png').touch()
        (self.root / 'reference.png.import.bak').touch()
        self.assertEqual(snapshot(self.root)['files'], {})
        self.assertNotIn('godot', route('review reference.png.import.bak')['areas'])
        for host in ('codex', 'claude'):
            texture = self.root / (host + '.png')
            settings = self.root / (texture.name + '.import')
            settings.touch()
            prompt = process(dict(self.event, prompt='fix texture colors'), self.store, host)
            self.assertIn('sdlc-godot', prompt['hookSpecificOutput']['additionalContext'])
            edit = dict(self.event, hook_event_name='PreToolUse', tool_name='Write',
                        tool_input={'file_path': str(texture)})
            result = process(edit, self.store, host)['hookSpecificOutput']
            self.assertEqual(result['permissionDecision'], 'deny')
            self.assertIn('tracker', result['permissionDecisionReason'])
            (self.root / 'MASTER_TRACKER.md').write_text(f'{host} single-step [Map checked](docs/CODE_MAP.md)')
            texture.touch()
            self.assertEqual(snapshot(self.root)['missing_textures'], 0)
            check = dict(self.event, hook_event_name='PostToolUse', tool_name='exec_command',
                         tool_input={'cmd': 'pytest tests/scene.py'}, tool_response={'stdout': '1 passed', 'exit_code': 0})
            process(check, self.store, host)
            texture.write_bytes(b'changed')
            stop = dict(self.event, hook_event_name='Stop')
            self.assertIn('source changed after local checks', process(stop, self.store, host)['reason'])
            process(check, self.store, host)
            settings.write_text('[params]')
            self.assertIn('source changed after local checks', process(stop, self.store, host)['systemMessage'])
            texture.unlink()
            process(check, self.store, host)
            report = process(stop, self.store, host)['systemMessage']
            self.assertIn('missing source images', report)
            self.assertIn('verify texture import settings', report)
            self.assertNotIn('review model map', report)
            settings.unlink()

    def test_shared_texture_reviews(self):
        (self.root / 'hero.gltf').write_text('{"images":[{"uri":"skin.png"}]}')
        image = self.root / 'skin.png'
        settings = self.root / 'skin.png.import'
        image.touch()
        settings.touch()
        for host, target in (('codex', image), ('claude', settings)):
            process(dict(self.event, prompt='fix the lighting'), self.store, host)
            (self.root / 'MASTER_TRACKER.md').write_text(f'{host} single-step [Map checked](docs/CODE_MAP.md)')
            edit = dict(self.event, hook_event_name='PreToolUse', tool_name='Edit',
                        tool_input={'file_path': str(target)})
            result = process(edit, self.store, host)['hookSpecificOutput']
            self.assertIn('templates/MODEL_MAP.md', result['additionalContext'])
            target.write_bytes(b'changed')
            check = dict(self.event, hook_event_name='PostToolUse', tool_name='exec_command',
                         tool_input={'cmd': 'pytest tests/scene.py'}, tool_response={'stdout': '1 passed', 'exit_code': 0})
            process(check, self.store, host)
            report = process(dict(self.event, hook_event_name='Stop'), self.store, host)['systemMessage']
            self.assertIn('review model map', report)
            self.assertIn('verify texture import settings', report)
        process(dict(self.event, prompt='fix the lighting'), self.store, 'codex')
        (self.root / 'hero.gltf').write_text('{"images":[]}')
        (self.root / 'MASTER_TRACKER.md').write_text('unlink single-step [Map checked](docs/CODE_MAP.md)')
        self.assertEqual(snapshot(self.root)['shared_textures'], [])
        result = process(edit, self.store, 'codex')['hookSpecificOutput']
        self.assertIn('templates/MODEL_MAP.md', result['additionalContext'])

    def test_godot_uid_freshness(self):
        (self.root / 'symbols.md').write_text('# No functions')
        (self.root / 'actor.gd.uid.bak').touch()
        self.assertEqual(snapshot(self.root)['files'], {})
        for host, name in (('codex', 'actor.gd.uid'), ('claude', 'Actor.cs.uid')):
            process(dict(self.event, prompt='fix ' + name), self.store, host)
            (self.root / 'MASTER_TRACKER.md').write_text(f'{host} single-step [Map checked](symbols.md)')
            check = dict(self.event, hook_event_name='PostToolUse', tool_name='exec_command',
                         tool_input={'cmd': 'pytest tests/scene.py'}, tool_response={'stdout': '1 passed', 'exit_code': 0})
            process(check, self.store, host)
            (self.root / name).touch()
            stop = dict(self.event, hook_event_name='Stop')
            self.assertIn('source changed after local checks', process(stop, self.store, host)['reason'])
            process(check, self.store, host)
            self.assertIn('verify Godot UID sidecars', process(stop, self.store, host)['systemMessage'])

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
            self.assertIn('Never poll for discrete events', result)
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

    def test_deferred_visual_tool(self):
        for effect in GRAPHICS_GOALS:
            prior = route('plan a forest at sunset without ' + effect + ', no edits')
            pending = route('continue', previous=prior)
            self.assertEqual(pending['graphics'], prior['graphics'])
            self.assertTrue(pending['no_writes'])
            for tool in ('blender', 'godot'):
                plan = route('now implement the plan in ' + tool, previous=pending)
                self.assertIn('sdlc-' + tool, plan['skills'])
                self.assertIn('sdlc-implementation', plan['skills'])
                self.assertEqual(plan['excluded_graphics'], [effect])
                self.assertEqual(plan['graphics'], prior['graphics'])
                limit = route('no ' + effect)
                self.assertTrue(route('continue in ' + tool, previous=limit)['no_writes'])
                self.assertEqual(route('polish this scene in ' + tool, previous=limit)['excluded_graphics'], [effect])
            for prompt in ('create a separate scene in Godot', 'implement the login form'):
                self.assertFalse(route(prompt, previous=prior)['graphics_continuation'])
        for host, other, tool in (('codex', 'claude', 'godot'), ('claude', 'codex', 'blender')):
            event = dict(self.event, session_id='unassigned-' + host,
                         prompt='plan a new forest scene at sunset without motion blur, no edits')
            process(event, self.store, host)
            follow = dict(event, session_id='selected-' + other, prompt='apply the plan in ' + tool)
            message = process(follow, self.store, other)['hookSpecificOutput']['additionalContext']
            self.assertIn('automatically apply every relevant', message)
            self.assertIn('Prioritize after inspecting the scene: Instancing, Rayleigh scattering.', message)
            self.assertIn('Do not apply: Motion blur.', message)
            self.assertIn('sdlc-' + tool, message)
            process(dict(follow, prompt='create a separate night scene in Godot'), self.store, other)
            resumed = process(dict(event, prompt='fix this'), self.store, host)['hookSpecificOutput']['additionalContext']
            self.assertIn('sdlc-' + tool, resumed)
            self.assertIn('Do not apply: Motion blur.', resumed)
            self.assertIn('automatically apply every relevant', resumed)

    def test_visual_plan_implementation(self):
        for tool in ('blender', 'godot'):
            for effect in GRAPHICS_GOALS:
                prior = route('plan a forest at sunset without ' + effect + ', no edits', [tool])
                for prompt in ('now implement the plan', 'apply this plan', 'implement all phases',
                               'go ahead and implement it', 'start coding', 'build the scene'):
                    plan = route(prompt, previous=prior)
                    self.assertIn('sdlc-' + tool, plan['skills'], prompt)
                    self.assertIn('sdlc-implementation', plan['skills'], prompt)
                    self.assertFalse(plan['no_writes'])
                    self.assertEqual(plan['graphics'], prior['graphics'])
                    self.assertEqual(plan['excluded_graphics'], [effect])
                for prompt in ('continue', 'apply the plan, no edits'):
                    plan = route(prompt, previous=prior)
                    self.assertTrue(plan['no_writes'])
                    self.assertNotIn('sdlc-implementation', plan['skills'])
                    self.assertEqual(plan['excluded_graphics'], [effect])
                self.assertFalse(route('implement the login form', previous=prior)['graphics_continuation'])
        for host, other in (('codex', 'claude'), ('claude', 'codex')):
            event = dict(self.event, session_id='plan-' + host,
                         prompt='plan a new forest scene at sunset in Blender and Godot without motion blur, no edits')
            process(event, self.store, host)
            follow = dict(event, session_id='execute-' + other, prompt='now implement the plan')
            message = process(follow, self.store, other)['hookSpecificOutput']['additionalContext']
            self.assertIn('automatically apply every relevant', message)
            self.assertIn('Prioritize after inspecting the scene: Instancing, Rayleigh scattering.', message)
            self.assertIn('Do not apply: Motion blur.', message)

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
        (self.root / 'app.py').write_text('def run():\n    try:\n        load()\n    except ValueError:\n        return 2\n')
        self.assertIn('review constant return from an exception handler', source_checks(self.root, ['app.py']))

    def test_guard_cli_failures(self):
        for host in ('codex', 'claude'):
            for args, error in (([], 'JSONDecodeError'), (['--report'], 'FileNotFoundError')):
                result = subprocess.run(
                    [sys.executable, '-I', '-S', '-B', str(ROOT / 'scripts/sdlc_guard.py'),
                     '--host', host, '--data', str(self.store), *args],
                    input='{"private_sample":', cwd=self.root, capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, '')
                self.assertEqual(result.stderr, f'SDLC guard failed: {error}. Check installation and local state.\n')
        self.assertNotIn('review constant return from an exception handler',
                         source_checks(ROOT, ['scripts/sdlc_guard.py']))

    def test_hook_settings_cli_failures(self):
        source = self.root / 'invalid.json'
        source.write_text('{"private_sample":')
        output = self.root / 'staged.json'
        for host in ('codex', 'claude'):
            result = subprocess.run(
                [sys.executable, '-I', '-S', '-B', str(ROOT / 'scripts/configure_hooks.py'),
                 host, str(self.root / 'framework/1234567890abcdef'), str(source), str(output)],
                cwd=self.root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, '')
            self.assertEqual(result.stderr, 'Cannot merge hook settings. Original preserved. '
                             'Check JSON and managed entries. JSONDecodeError\n')
            self.assertEqual(source.read_text(), '{"private_sample":')
            self.assertFalse(output.exists())
        self.assertNotIn('review constant return from an exception handler',
                         source_checks(ROOT, ['scripts/configure_hooks.py']))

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
            for prompt in ('fix this', 'plan only: add search', 'build a new Godot game', 'review a Blender prop', 'add Beep Identity login',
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

    def test_model_export_freshness(self):
        (self.root / '.godot').mkdir()
        (self.root / '.godot/cache.glb').touch()
        (self.root / 'hero.blend1').touch()
        self.assertEqual(snapshot(self.root)['files'], {})
        (self.root / 'symbols.md').write_text('# No functions')
        for host in ('codex', 'claude'):
            removed = self.root / (host + '.glb')
            removed.touch()
            process(dict(self.event, prompt='fix the Godot import of hero.glb'), self.store, host)
            (self.root / 'MASTER_TRACKER.md').write_text(f'{host} single-step [Map checked](symbols.md)')
            check = dict(self.event, hook_event_name='PostToolUse', tool_name='exec_command',
                         tool_input={'cmd': 'pytest tests/asset.py'}, tool_response={'stdout': '1 passed', 'exit_code': 0})
            process(check, self.store, host)
            removed.unlink()
            for name in ('hero.GLB', 'hero.gltf', 'hero.fbx', 'hero.blend.import', 'hero.glb.import'):
                (self.root / name).write_bytes(host.encode())
            files = snapshot(self.root)['files']
            self.assertNotIn(removed.name, files)
            self.assertTrue({'hero.GLB', 'hero.gltf', 'hero.fbx', 'hero.blend.import', 'hero.glb.import'} <= files.keys())
            stop = dict(self.event, hook_event_name='Stop')
            self.assertIn('source changed after local checks', process(stop, self.store, host)['reason'])
            process(check, self.store, host)
            self.assertIn('review model map', process(stop, self.store, host)['systemMessage'])

    def test_gltf_external_dependencies(self):
        (self.root / 'models').mkdir()
        manifest = self.root / 'models/hero.gltf'
        manifest.write_text(json.dumps({
            'asset': {'version': '2.0'},
            'buffers': [{'uri': 'hero.bin'}, {'uri': 'data:application/octet-stream;base64,AA=='}],
            'images': [{'uri': '../face%20color.png'}, {'bufferView': 0}]}))
        buffer = self.root / 'models/hero.bin'
        texture = self.root / 'face color.png'
        texture.touch()
        buffer.touch()
        (self.root / 'unrelated.png').touch()
        inventory = snapshot(self.root)
        self.assertFalse(inventory['gltf_incomplete'])
        self.assertEqual(set(inventory['files']), {'models/hero.gltf', 'models/hero.bin', 'face color.png'})
        (self.root / 'models/other.gltf').write_text('{"images":[{"uri":"../face%20color.png"}]}')
        inventory = snapshot(self.root)
        (self.root / 'unrelated.png').write_bytes(b'changed')
        self.assertEqual(snapshot(self.root)['files'], inventory['files'])
        for host, target in (('codex', buffer), ('claude', texture)):
            process(dict(self.event, prompt='fix hero.gltf'), self.store, host)
            edit = dict(self.event, hook_event_name='PreToolUse', tool_name='Edit',
                        tool_input={'file_path': str(target)})
            self.assertEqual(process(edit, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            (self.root / 'MASTER_TRACKER.md').write_text(f'{host} single-step [Map checked](docs/CODE_MAP.md)')
            check = dict(self.event, hook_event_name='PostToolUse', tool_name='exec_command',
                         tool_input={'cmd': 'pytest tests/asset.py'}, tool_response={'stdout': '1 passed', 'exit_code': 0})
            process(check, self.store, host)
            target.write_bytes(b'changed')
            stop = dict(self.event, hook_event_name='Stop')
            self.assertIn('source changed after local checks', process(stop, self.store, host)['reason'])
            process(check, self.store, host)
            self.assertIn('review model map', process(stop, self.store, host)['systemMessage'])
        (self.root / 'models/other.gltf').unlink()
        manifest.write_text('{"images":[{"uri":"bad%FF.png"},{"uri":"../face%20color.png"}]}')
        inventory = snapshot(self.root)
        self.assertTrue(inventory['gltf_incomplete'])
        self.assertIn('face color.png', inventory['files'])
        texture.unlink()
        self.assertNotIn('face color.png', snapshot(self.root)['files'])
        manifest.write_text('{"images":[{"uri":"../../outside.png"},{"uri":"https://example.invalid/x.png"}]}')
        inventory = snapshot(self.root)
        self.assertTrue(inventory['gltf_incomplete'])
        self.assertEqual(set(inventory['files']), {'models/hero.gltf'})
        manifest.write_text('{')
        self.assertTrue(snapshot(self.root)['gltf_incomplete'])

    def test_portable_asset_names(self):
        for name in ('CON.blend', 'props/aux.v1.glb', 'COM\u00b9/skin.png', 'Lpt9 .fbx',
                     'art./file.png', 'art /mesh.bin', 'bad?.png', 'bad\x01.glb',
                     'C:/work/hero.glb', r'\\server\share\hero.glb', '/home/hero.blend'):
            self.assertFalse(portable_asset_path(name), name)
        for name in ('art/CONCEPT.blend', 'com10.glb', 'caf\u00e9/\u0644\u0639\u0628\u0629 #1.png'):
            self.assertTrue(portable_asset_path(name), name)
        manifest = self.root / 'hero.gltf'
        for uri in ('art/CON.png', 'bad%3Fname.png', 'art%20/skin.png'):
            manifest.write_text(json.dumps({'images': [{'uri': uri}]}))
            self.assertTrue(snapshot(self.root)['nonportable_assets'], uri)
        for host in ('codex', 'claude'):
            process(dict(self.event, prompt='fix hero.gltf'), self.store, host)
            report = process(dict(self.event, hook_event_name='Stop'), self.store, host)
            self.assertIn('Windows-incompatible asset names', report['systemMessage'])
        manifest.write_text('{"images":[{"uri":"art/skin%201.png"}]}')
        self.assertFalse(snapshot(self.root)['nonportable_assets'])
        (self.root / 'stra\u00dfe.blend').touch()
        (self.root / 'strasse.blend').touch()
        self.assertTrue(snapshot(self.root)['asset_path_conflicts'])

    def test_gltf_uri_structure(self):
        (self.root / 'art').mkdir()
        (self.root / 'art/skin.png').touch()
        (self.root / 'art/face #1.png').touch()
        manifest = self.root / 'hero.gltf'
        for uri in ('art/skin.png/', 'art/skin.png/.', 'art/skin.png/sub/..',
                    'art%2fskin.png', 'art//skin.png', 'art/%2e/skin.png', 'art/x/.%2E/skin.png'):
            manifest.write_text(json.dumps({'images': [{'uri': uri}, {'uri': './art/face%20%231.png'}]}))
            inventory = snapshot(self.root)
            self.assertTrue(inventory['gltf_incomplete'], uri)
            self.assertEqual(set(inventory['files']), {'hero.gltf', 'art/face #1.png'}, uri)
        for host in ('codex', 'claude'):
            process(dict(self.event, prompt='fix hero.gltf'), self.store, host)
            report = process(dict(self.event, hook_event_name='Stop'), self.store, host)
            self.assertIn('unresolved glTF dependencies', report['systemMessage'])
        manifest.write_text('{"images":[{"uri":"./art/skin.png"}]}')
        inventory = snapshot(self.root)
        self.assertFalse(inventory['gltf_incomplete'])
        self.assertIn('art/skin.png', inventory['files'])

    def test_model_import_pairing(self):
        (self.root / 'project.godot').touch()
        (self.root / 'standalone.glb').touch()
        for ext in ('.blend', '.glb', '.gltf', '.fbx'):
            (self.root / ('hero' + ext + '.import')).touch()
        self.assertEqual(snapshot(self.root)['missing_models'], 4)
        (self.root / 'Hero.glb').touch()
        inventory = snapshot(self.root)
        self.assertEqual(inventory['missing_models'], 4)
        self.assertTrue(inventory['asset_path_conflicts'])
        stop = dict(self.event, hook_event_name='Stop')
        for host in ('codex', 'claude'):
            process(dict(self.event, prompt='fix hero.glb'), self.store, host)
            report = process(stop, self.store, host)['systemMessage']
            self.assertIn('model import settings with no exact source match', report)
            self.assertIn('case or Unicode', report)
        (self.root / 'Hero.glb').unlink()
        for ext in ('.blend', '.glb', '.gltf', '.fbx'):
            (self.root / ('hero' + ext)).write_text('{}')
        inventory = snapshot(self.root)
        self.assertEqual(inventory['missing_models'], 0)
        self.assertFalse(inventory['asset_path_conflicts'])
        for host in ('codex', 'claude'):
            process(dict(self.event, prompt='fix hero.glb'), self.store, host)
            self.assertNotIn('no exact source match', process(stop, self.store, host).get('systemMessage', ''))

    def test_asset_path_spelling(self):
        self.assertEqual(asset_path_key('caf\u00e9.png'), asset_path_key('cafe\u0301.png'))
        manifest = self.root / 'hero.gltf'
        texture = self.root / 'Skin.png'
        texture.touch()
        (self.root / 'Skin.png.import').touch()
        manifest.write_text('{"images":[{"uri":"skin.png"}]}')
        inventory = snapshot(self.root, payload_targets={Path('Skin.png')})
        self.assertTrue(inventory['payload_match'] and inventory['asset_path_conflicts'])
        self.assertTrue(inventory['gltf_incomplete'])
        self.assertEqual(inventory['shared_textures'], [])
        (self.root / 'Skin.png.import').unlink()
        (self.root / 'unrelated.png').touch()
        for host in ('codex', 'claude'):
            process(dict(self.event, prompt='fix hero.gltf'), self.store, host)
            (self.root / 'symbols.md').write_text('# No functions')
            (self.root / 'MASTER_TRACKER.md').write_text(f'{host} single-step [Map checked](symbols.md)')
            check = dict(self.event, hook_event_name='PostToolUse', tool_name='exec_command',
                         tool_input={'cmd': 'pytest tests/asset.py'}, tool_response={'stdout': '1 passed', 'exit_code': 0})
            process(check, self.store, host)
            texture.write_bytes(host.encode())
            stop = dict(self.event, hook_event_name='Stop')
            self.assertIn('source changed after local checks', process(stop, self.store, host)['reason'])
            process(check, self.store, host)
            self.assertIn('case or Unicode', process(stop, self.store, host)['systemMessage'])
        manifest.write_text('{"images":[{"uri":"Skin.png"},{"uri":"skin.png"}]}')
        inventory = snapshot(self.root)
        self.assertTrue(inventory['asset_path_conflicts'] and inventory['gltf_incomplete'])
        manifest.write_text('{"images":[{"uri":"Skin.png"}]}')
        inventory = snapshot(self.root)
        self.assertFalse(inventory['asset_path_conflicts'] or inventory['gltf_incomplete'])
        self.assertEqual(set(inventory['files']), {'hero.gltf', 'Skin.png'})

    def test_asset_workspace_paths(self):
        for workspace, root in (
                (PureWindowsPath(r'C:\Game Art'), PureWindowsPath(r'D:\Projects\Game')),
                (PureWindowsPath(r'\\server\share\Game Art'), PureWindowsPath(r'Z:\Game')),
                (PurePosixPath('/home/dev/Game Art'), PurePosixPath('/mnt/projects/game')),
                (PurePosixPath('/var/tmp/Game Art'), PurePosixPath('/private/var/tmp/Game Art'))):
            for base in (workspace, root):
                target = base / 'models' / 'caf\u00e9 1.png'
                self.assertEqual(relative_asset_target(target, workspace, root).as_posix(), 'models/caf\u00e9 1.png')
                self.assertIsNone(relative_asset_target(base / '..' / 'skin.png', workspace, root))
                self.assertIsNone(relative_asset_target(base.with_name(base.name + '2') / 'skin.png', workspace, root))

    def test_extended_asset_paths(self):
        for plain, extended in (
                (PureWindowsPath(r'C:\Art'), PureWindowsPath(r'\\?\C:\Art')),
                (PureWindowsPath(r'\\server\share\Art'), PureWindowsPath(r'\\?\UNC\server\share\Art'))):
            self.assertEqual(project_key(plain), project_key(extended))
            for base, alias in ((plain, extended), (extended, plain)):
                target = alias / ('models' * 35) / 'caf\u00e9 1.png'
                self.assertEqual(relative_asset_target(target, base, base), target.relative_to(alias))
                self.assertIsNone(relative_asset_target(alias.parent / 'Other' / 'skin.png', base, base))
        for path in (PureWindowsPath(r'\\.\C:\Art'), PureWindowsPath(r'\\?\Volume{abc}\Art'),
                     PurePosixPath('//server/share/Art'), PurePosixPath(r'/tmp/\\?\C:\Art')):
            self.assertEqual(comparison_path(path), path)
        self.assertIsNone(relative_asset_target(PurePosixPath('/home/Art/skin.png'),
                                                PurePosixPath('/home/art'), PurePosixPath('/home/art')))

    @unittest.skipUnless(os.name == 'nt', 'Native extended Windows paths')
    def test_extended_asset_events(self):
        (self.root / 'hero.gltf').write_text('{"images":[{"uri":"skin.png"}]}')
        for host in ('codex', 'claude'):
            process(self.event, self.store, host)
            extended = '\\\\?\\' + str(self.root)
            nested = Path(extended) / ('assets' * 20) / ('models' * 20)
            nested.mkdir(parents=True, exist_ok=True)
            model = nested / 'hero.glb'
            model.touch()
            self.assertGreater(len(str(model)), 260)
            self.assertIn(model.relative_to(extended).as_posix(), snapshot(Path(extended))['files'])
            edit = dict(self.event, cwd=extended, hook_event_name='PreToolUse', tool_name='Write',
                        tool_input={'file_path': str(self.root / 'skin.png')})
            result = process(edit, self.store, host)['hookSpecificOutput']
            self.assertEqual(result['permissionDecision'], 'deny')
            self.assertIn('tracker', result['permissionDecisionReason'])

    def test_removed_asset_reference_edits(self):
        (self.root / 'Skin.png').touch()
        (self.root / 'caf\u00e9.png').touch()
        for host in ('codex', 'claude'):
            manifest = self.root / 'hero.gltf'
            settings = self.root / 'caf\u00e9.png.import'
            manifest.write_text('{"images":[{"uri":"Skin.png"}]}')
            settings.touch()
            process(self.event, self.store, host)
            manifest.unlink()
            settings.unlink()
            for name in ('skin.png', 'cafe\u0301.png'):
                edit = dict(self.event, hook_event_name='PreToolUse', tool_name='Write',
                            tool_input={'file_path': str(self.root / name)})
                self.assertEqual(process(edit, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_gltf_pending_edits(self):
        manifest = self.root / 'hero.gltf'
        for host in ('codex', 'claude'):
            manifest.write_text('{"images":[{"uri":"missing%20face.png"}]}')
            process(self.event, self.store, host)
            edit = dict(self.event, hook_event_name='PreToolUse', tool_name='Write',
                        tool_input={'file_path': 'missing face.png'})
            self.assertEqual(process(edit, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            manifest.write_text('{"buffers":[{"uri":"new.bin"}]}')
            patch = dict(edit, tool_name='apply_patch', tool_input={'patch': '*** Add File: new.bin'})
            self.assertEqual(process(patch, self.store, host)['hookSpecificOutput']['permissionDecision'], 'deny')
            self.assertNotIn('permissionDecision', process(edit, self.store, host)['hookSpecificOutput'])
            process(self.event, self.store, host)
            (self.root / 'MASTER_TRACKER.md').write_text(f'{host} single-step [Map checked](docs/CODE_MAP.md)')
            (self.root / 'actor.py').write_text(f'owner = "{host}"')
            check = dict(self.event, hook_event_name='PostToolUse', tool_name='exec_command',
                         tool_input={'cmd': 'pytest tests/asset.py'}, tool_response={'stdout': '1 passed', 'exit_code': 0})
            process(check, self.store, host)
            stop = process(dict(self.event, hook_event_name='Stop'), self.store, host)
            self.assertIn('unresolved glTF dependencies', stop['systemMessage'])
            self.assertNotIn('non-Python', stop['systemMessage'])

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
