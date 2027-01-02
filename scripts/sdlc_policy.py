"""Offline request routing and policy checks. Never execute project content."""
import ast
import hashlib
import json
import posixpath
import unicodedata
from urllib.parse import unquote
from collections import Counter, defaultdict
from pathlib import Path
import re
import os

from code_map import python_symbols
from wizard_core import portable_asset_path, redirected, require

RULES = (
    "verify actual environment", "separate environment rules and reuse resources",
    "class and function map", "SOLID", "replaceable components", "shared Domain Logic Data",
    "localization", "exceptions and operational services", "bounded log and audit retention",
    "minimal real tests", "impact-based checks", "fix root cause without fallbacks and delete obsolete code, documents and guidelines",
    "local testing and GitHub permissions", "online research for new features",
    "plan first and maintain one master tracker",
    "review specification and design against plan and map before code",
)
MODEL_FILES = ('.blend', '.glb', '.gltf', '.fbx')
MODEL_PAYLOADS = ('.bin', '.png', '.jpg', '.jpeg', '.webp', '.ktx2', '.avif')
MODEL_IMPORTS = tuple(ext + '.import' for ext in MODEL_FILES)
TEXTURE_FILES = ('.bmp', '.dds', '.ktx', '.exr', '.hdr', '.jpg', '.jpeg', '.png', '.tga', '.webp', '.svg')
TEXTURE_IMPORTS = tuple(ext + '.import' for ext in TEXTURE_FILES)
ASSET_PAYLOADS = frozenset(MODEL_PAYLOADS + TEXTURE_FILES)
GODOT_SIDECARS = MODEL_IMPORTS + TEXTURE_IMPORTS
TEXTURE_REVIEW = 'verify texture import settings and consuming materials or UI'
GODOT_UID_FILES = ('.gd.uid', '.cs.uid', '.gdshader.uid', '.gdshaderinc.uid')
FILE_END = r'\b(?![/\\]|\.[\w-])'
GODOT_RESOURCES = ('.gd', '.scn', '.tscn', '.tres', '.gdshader', '.gdshaderinc', '.gdextension')
GODOT_SUFFIXES = GODOT_SIDECARS + GODOT_UID_FILES + GODOT_RESOURCES
# Preserve the routing suffix, but never interpret an asset name as a direction.
ASSET_REFERENCE = re.compile(
    r"""(?<!\S)(?:"[^"]*|'[^']*|\x60[^\x60]*|[^\s"'\x60][^\s"\x60]*)("""
    + '|'.join(map(re.escape, GODOT_SUFFIXES + MODEL_FILES + TEXTURE_FILES))
    + r")" + FILE_END + r"""["'\x60]?""")
GODOT_UID_REVIEW = 'verify Godot UID sidecars, source pairing and dependent scenes'
MODEL_REVIEW = 'review model map, export revision, import settings and scene consumers'
SOURCE = {'.py', '.cs', '.fs', '.js', '.ts', '.tsx', '.jsx', '.vue', '.go', '.java', '.kt',
          '.swift', '.gd', '.cpp', '.h', '.rs', '.rb', '.php', '.dart', '.razor', '.cshtml',
          '.css', '.html', '.xaml', '.sh', '.ps1', '.csproj', '.sql', '.resx',
          '.c', '.cc', '.cxx', '.hpp', '.m', '.mm', '.kts', '.scala', '.lua', '.vb', '.vbproj',
          '.fsproj', '.mjs', '.cjs', '.mts', '.cts', '.svelte', '.scss', '.bash', '.psm1',
          '.ex', '.exs', '.r', '.zig', *MODEL_FILES, '.scn', '.tscn', '.tres', '.gdshader', '.gdshaderinc', '.gdextension'}
SKIP = {'.git', '.sdlc', '.agentic-framework', '.venv', 'venv', 'node_modules', 'bin', 'obj',
        'dist', 'build', '.next', '.nuxt', '.angular', 'coverage', 'vendor', '.vs', '.godot', '__pycache__', '.claude', '.codex', '.agents', '.idea'}
SIGNALS = {
    'identity': r'beep[. _-]?identity|login|log[ -]?out|sign[ -]?(in|up|out)|identityserver|oauth|oidc|registration|password|mfa|تسجيل الدخول',
    'security': r'security|authoriz|permission|authenticat|session|tenant|asp\.?net|\.csproj|حماية',
    'publishing': r'publish|submission|app store|play store|google play|release readiness|متجر',
    'localization': r'locale|translat|locali[sz]|language|\.resx|ترجم',
    'operations': r'audit|notification|logging|retention|exception',
    'architecture': r'domain|architecture|database|migration|refactor|shared contract|schema',
    'game': r'\bgames?\b|لعبة',
    'model_map': (r'\b3d model (?:map|catalog|inventory)\b|(?:\bmodel_map\.md|\.(?:glb|gltf|fbx))' + FILE_END),
    'blender': (r'\bblender\b(?![/\\])|\bblender(?=[/\\](?:godot\b|[^\s]*\.py\b(?!\.\w)))|'
                r'\b(?:bpy|bmesh|geometry[ _-]nodes)\b|بلندر|\.blend' + FILE_END),
    'godot': (r'(?<!\.)\bgodot4?\b(?![/\\])|\bgodot(?=[/\\](?:c#|blender\b|[^\s]*\.cs\b(?!\.\w)))|'
              r'\b(?:multimeshinstance3d|physicalskymaterial|twoboneik3d|standardmaterial3d|'
              r'gdscript|gdextension|animationtree|packedscene|(?:area|characterbody|rigidbody|'
              r'collisionshape)[23]d|move_?and_?slide|_physics_?process|_integrate_?forces|await\s+tosignal|'
              r'(?:body|area)_?(?:entered|exited))\b|غودوت|جودوت|'
              r'(?:\bproject\.godot|\bexport_presets\.cfg|'
              + '|'.join(map(re.escape, GODOT_SUFFIXES)) + ')' + FILE_END),
}


def source_path(path):
    path = Path(path)
    name = path.name.lower()
    return path.suffix.lower() in SOURCE or name.endswith(GODOT_SIDECARS + GODOT_UID_FILES) or name in ('project.godot', 'export_presets.cfg')


def godot_project(root):
    project = root / 'project.godot'
    return not redirected(project) and project.is_file()


def specialist_skills(areas):
    return [skill for area, skill in (('blender', 'sdlc-blender'), ('godot', 'sdlc-godot'),
                                     ('identity', 'sdlc-beep-identity'))
            if area in areas]


def signals(text):
    return {key for key, pattern in SIGNALS.items() if re.search(pattern, text, re.I)}


# Labels match the shared guide. Only these labels may enter hook context.
GRAPHICS_GOALS = {
    'Instancing': (r'instancing|multimesh(?:instance3d)?',
        r'forests?|scatter(?:ing)? (?:rocks|trees|grass|props|pebbles)|grove of (?:\w+ )?trees|(?:hundreds|thousands|lots) of (?:\w+ ){0,2}(?:trees|rocks|props|meshes)|repeated (?:props|meshes|trees)'),
    'PBR materials': (r'pbr(?:[ _-]materials?)?|standardmaterial3d',
        r'(?:brushed|rusty|polished|realistic) (?:steel|metal|wood|leather)|(?:metal|wood|stone) looks (?:flat|like plastic)|roughness maps?|(?:armou?r|blade|sword|surface|mesh|material) (?:look |feel )?metallic'),
    'Ray tracing': (r'ray[ _-]trac(?:ing|ed)|path[ _-]tracing',
        r'(?:mirror|realistic|off[ -]?screen) reflections?|reflections? (?:vanish|disappear)|indirect lighting|(?:missing |flickering )?reflections? in (?:the |a )?mirrors?'),
    'Subdivision surface': (r'subdivision[ _-]surfaces?|subsurf',
        r'(?:faceted|blocky|jagged) (?:silhouette|curves?|outline|edges?)|smooth (?:the )?(?:silhouette|mesh)'),
    'Feather groom': (r'feather[ _-]groom(?:ing)?',
        r'feathers?|plumage|flock of (?:birds|geese|ducks)|(?:eagle|bird|owl|parrot) (?:wings?|model)|(?:model|rig|create|animate) (?:a |an |the )?(?:bird|eagle|owl|parrot)'),
    'Inverse kinematics': (r'inverse[ _-]kinematics|ik|twoboneik3d',
        r'foot[ -]?slid(?:e|ing)|feet (?:(?:are|from|keep) )?(?:slid(?:e|ing)|slip(?:ping)?)|plant(?:ed)? (?:the )?feet|hand (?:grip|contact)|knee flips?'),
    'Rayleigh scattering': (r'rayleigh[ _-]scattering|physicalskymaterial',
        r'sunsets?|sunrises?|sky (?:\w+ ){0,2}at (?:dawn|dusk)|(?:clear|blue|realistic|dusk) sky|sky colou?r'),
    'Emission': (r'(?<!carbon )(?<!co2 )emissi(?:on|ve)',
        r'glowing (?:\w+ ){0,2}(?:swords?|signs?|runes?|eyes|lamps?|crystals?)|neon signs?|make (?:the )?(?:\w+ )?\w+ glow'),
    'Volumetric light': (r'volumetric[ _-](?:light(?:ing|s)?|fog)',
        r'sun[ -]?beams?|rays of sunlight|god rays?|light shafts?|shafts of light|(?:visible|foggy) light beams?'),
    'Motion blur': (r'motion[ _-]blur',
        r'shutter (?:angle|speed)|speed streaks? (?:on|to|behind) (?:a |the )?(?:racing )?(?:cars?|vehicles?|wheels?)|(?:fast|spinning) wheels?|(?:fast|rapid) camera pans?|blur (?:during|when) moving'),
    'Quaternion rotation': (r'quaternions?(?:[ _-]rotations?)?|slerp',
        r'gimbal lock|(?:camera|bone|rotation) (?:flips?|flipping|snaps?|snapping)|smooth (?:3d )?rotation|rotate smoothly'),
    'ACES tone mapping': (r'aces(?:[ _-]tone[ _-]?mapping)?',
        r'tone[ _-]?mapping|(?:blown[ -]?out|clipped|overexposed|washed[ -]?out) highlights?|hdr highlights?'),
}


def graphics_choices(text):
    """Separate visual clues from explicit on/off directions, including coordinated lists."""
    hints, controls, mentions = set(), {}, []
    for name, (effect, visual) in GRAPHICS_GOALS.items():
        if re.search(r'\b(?:' + visual + r')\b', text):
            hints.add(name)
        for match in re.finditer(r'\b(?:' + effect + r')\b', text):
            mentions.append((match.start(), match.end(), name))
            hints.add(name)
    end, mode, group, negated = 0, None, [], False
    for start, stop, name in sorted(mentions):
        gap = text[end:start]
        if not re.fullmatch(r'\s*(?:,\s*(?:(?:and|or) )?|(?:and|or|nor|&|/)\s+)(?:the )?', gap):
            group.clear()
            mode = None
            negated = bool(re.search(r"\b(?:do not|don['’]?t|never) (?:turn|switch) "
                                     r"(?:(?:back )?(?:on|off) )?(?:the |any )?$", gap))
        if re.search(r"\b(?:no|skip|exclude|without|disable|remove|avoid|(?:turn|switch) (?:back )?off|"
                     r"(?:do not|don['’]?t|never) (?:use|add|enable|apply)) (?:the |any )?$", gap):
            mode = False
        elif re.search(r'\b(?:enable|add|apply|use|restore|(?:turn|switch) (?:back )?on) (?:the )?$', gap):
            mode = True
        group.append(name)
        suffix = re.match(r' (?:back )?(off|disabled|enabled|on(?=$|[.,!?]| (?:and|but|or)\b))\b', text[stop:])
        if suffix:
            mode = suffix[1] in ('enabled', 'on')
            controls.update(dict.fromkeys(group, mode != negated))
            group.clear()
            mode = None
        elif mode is not None:
            controls[name] = mode != negated
        end = stop
    return ([name for name in GRAPHICS_GOALS if name in hints and controls.get(name, True)],
            [name for name in GRAPHICS_GOALS if controls.get(name) is False],
            {name for name in controls if controls[name]})


def asset_topics(text, context, prior, graphics, transfer):
    """Resolve project and prior asset context before deciding whether a request is actionable."""
    detected = signals(text)
    excluded = set()
    tools = {'blender', 'godot'}
    unrelated = re.search(r'\b(?:language models?|data models?|database models?|machine learning models?|'
                          r'model map for (?:a |the )?database|css|website|web page|financial assets|'
                          r'(?:ui|website|web page|dashboard) (?:mock[ -]?ups?|screenshots?))\b', text)
    if unrelated and not detected & tools:
        detected.discard('model_map')
        return detected, excluded, False, False
    evidence = (set(context) | prior | detected) & tools
    if ('model_map' in detected or ('model_map' in prior and re.search(r'\bmodels?\b', text))
            or (evidence and re.search(r'\bmodel (?:map|catalog|inventory)\b', text))):
        detected.add('model_map')
        detected.update(evidence)
    for topic, other in (('godot', 'blender'), ('blender', 'godot')):
        target = rf'(?:(?:the|my|our) )?{topic}\b'
        restricted = re.search(
            rf"\b(?:no|exclude|skip|without(?: (?:using|changing|editing|modifying|touching))?|"
            rf"(?:do not|don['’]?t|never) (?:use|change|edit|modify|touch)) {target}|"
            rf"\bleave {target}(?: (?:files?|sources?|scenes?|assets?|project|model))? (?:alone|unchanged|untouched)|"
            rf"\b(?:use|using) {target}(?: (?:file|source|scene|model))? (?:only )?as (?:a )?reference\b", text)
        if restricted:
            excluded.add(topic)
        elif (re.search(rf'\b(?:only (?:use )?{target}|{topic}[ -]only)\b', text)
                and not re.search(rf'\b(?:{topic} (?:and|or|&) {other}|{other} (?:and|or|&) {topic})\b', text)):
            excluded.add(other)
    if re.search(r"\b(?:do not|don['’]?t|never) (?:edit|modify|touch|change) (?:either )?"
                 r"(?:blender (?:or|and) godot|godot (?:or|and) blender)\b", text):
        excluded.update(tools)
    visual_work = re.search(
        r'\b(?:3d|scenes?|renders?|lighting|lights?|shadows?|sunlight|sky|camera|environment art|landscapes?|characters?|'
        r'forest|creatures?|props?|visuals?|shad(?:ing|ers?)|cinematics?|castles?|dragons?|'
        r'waterfalls?|trees|fog|terrain|scenery|plumage|villages?|sun|atmospher(?:e|ic)|night sky|(?:look|looks) (?:more )?(?:realistic|natural|lifelike)|'
        r'(?:make (?:it|this|the scene) (?:brighter|darker)|brighten|darken)|'
        r'(?:animate|relight|render|shade|sculpt) (?:this|it))\b', text)
    visual_target = re.search(r'\b(?:3d (?:models?|assets?|characters?|mesh|props?|sculpt|game character)|'
                              r'character rig|rigged character|sculpt|retopolog\w*|image[ -]to[ -]3d)\b', text)
    visual_source = re.search(r'\b(?:mock[ -]?ups?|references?|concept art|photos?|images?|sketch(?:es)?|'
                              r'poses?|turnarounds?|character sheets?|snapshots?|drawings?|screenshots?|'
                              r'concept sheets?|image[ -]to[ -]3d)\b', text)
    pose_model = re.search(r'\b(?:model|character|rig)\b', text) and re.search(
        r'\b(?:pose (?:photos?|snapshots?|sheets?)|character turnaround|'
        r'(?:front|side|back|profile) (?:views?|references?|drawings?)|character sheets?)\b', text)
    reference_model = re.search(
        r'\b(?:model|sculpt) (?:a |the |this )?(?:character|prop|mesh|creature)\b|'
        r'\b(?:character|creature|prop) (?:from|using) (?:these |the |my )?(?:drawings?|mock[ -]?ups?|sketch(?:es)?)\b|'
        r'\bmodel (?:from|using|based on) (?:these |the |my )?mock[ -]?ups?\b', text)
    asset_work = re.search(
        r'\b(?:assets?|models?|meshes|mesh|rigs?|rigging|armature|weights|retopology|uvs?|baking|'
        r'animations?|clips?|sprites?|textures?|materials?|lods?|colliders?|root motion|pivots?|'
        r'skeletons?|retargeting|keyframes?|normal maps?|sprite sheets?|(?:glb|gltf|fbx)(?!\.\w)|'
        r'poses?|silhouettes?|sculpt\w*|deformation|weight[ -]paint(?:ing)?|skinning|unwrap|turnarounds?|reference views?|'
        r'shape[ _-]keys?|blend[ _-]shapes?|morph targets?|clay renders?|re-?import|export (?:it |this )?to godot)\b', text)
    nonvisual = re.search(r'\b(?:collisions?|colliders?|physics|signals?|gameplay|scene (?:loading|tree)|'
                          r'load(?:ing)? (?:the |this )?scene|player movement|authentication|login)\b', text)
    revision = bool((visual_work or asset_work or ASSET_REFERENCE.search(text)) and not nonvisual and re.match(
        r'^(?:please )?(?:fix|repair|adjust|correct|change|edit|update|improve|refine|polish|tweak|'
        r'brighten|darken|make|relight|shade|optimize|enhance|render)\b', text))
    if transfer:
        detected.update(evidence)
    if (graphics or (visual_work and not nonvisual) or revision) and not detected & tools:
        detected.update(set(context) & tools or prior & tools)
    if 'godot' in context:
        detected.add('godot')
    if (visual_source and (visual_target or reference_model)) or pose_model:
        detected.add('blender')
    if re.match(r'^(?:please )?(?:skin|animate|keyframe|rig|texture) (?:the |this |my )?(?:character|model|mesh|rig|walk cycle)\b', text):
        asset_work = True
    if asset_work and ('blender' in context or 'blender' in prior):
        detected.add('blender')
    gameplay_polling = re.search(r'\bpolling\b', text) and not re.search(
        r'\b(?:api|http|database|website|angular|server|network|endpoint)\b', text)
    if 'godot' in prior and (gameplay_polling or
            ('blender' in detected and asset_work) or re.search(r'\b(?:models?|meshes|mesh|(?:glb|gltf)(?!\.\w))\b', text) or re.search(
                r'\b(?:animation tree|blend space|scene tree|autoload|root motion|re-?import|gdscript|'
                r'player movement|collision (?:signals?|masks?|layers?)|impulses?|physics step|'
                r'(?:connect|disconnect|wire up) (?:the |a )?(?:\w+ ){0,3}signals?|'
                r'(?:animate|keyframe) (?:the |this |my )?(?:character|model|mesh|rig|walk cycle|player)|'
                r'animation_?finished|blend[ _-]shapes?|morph targets?|retarget(?:ing)?|animation clips?)\b', text)):
        detected.add('godot')
    return detected - excluded, excluded, revision, bool(visual_work and not nonvisual)


def route(prompt, context=(), previous=None):
    """Return skill IDs and checks, never text from the project or prompt."""
    text = ASSET_REFERENCE.sub(r'file\1', ' '.join(prompt.lower().split()))
    no_writes = bool(re.search(
        r"\b(?:read[ -]only|no (?:file )?(?:edits|writes|changes)|(?:do not|don['’]?t|never) (?:edit|write|modify|change) (?:any |the )?(?:files|anything|code)|without (?:making (?:any )?changes|(?:editing|changing|modifying) (?:any files|files|anything)))\b", text))
    prior = set(previous.get('areas', ())) if previous else set()
    tools = {'blender', 'godot'}
    request = re.match(r'^(?:please,? )?(?:can|could|would|will) you (?:please,? )?', text)
    if request and (tools.intersection(context) or prior & tools or signals(text) & tools
                    or any(graphics_choices(text)) or re.search(r'\b(?:scene|shot|lighting|render)\b', text)):
        text = text[request.end():]
        if text.startswith('not '):
            text = 'do ' + text
            no_writes = True
    graphics, excluded_graphics, enabled_graphics = graphics_choices(text)
    additive = re.search(r'\b(?:also|as well|in addition)\b|\btoo[.!?]*$|'
                         r'^(?:please )?(?:continue and )?add\b', text)
    if graphics or excluded_graphics or prior & {'blender', 'godot'}:
        text = re.sub(r'^(?:please )?(?:also|in addition),? ', '', text)
    limit_only = excluded_graphics and re.match(
        r"^(?:please )?(?:no |without |skip |exclude |avoid |keep |do not |don['’]?t |never )", text)
    # A reference to the current visual task can be meaningful without a named effect.
    refinement = re.match(
        r'^(?:please )?(?:(?:polish|improve|optimize|light|relight|render|animate|enhance|refine|shade) '
        r'(?:(?:this|that|the|my|our) )?(?:it|this|that|scene|shot|model|environment|visuals|lighting|render)|'
        r'make (?:it|this|that|the scene) (?:look |feel )?(?:more )?(?:better|realistic|natural|lifelike|cinematic)|'
        r'bring (?:this|it|the scene) to life|give (?:it|this|the scene) a (?:more )?(?:natural|realistic|cinematic) look)'
        r'(?=$|[.,!?]| (?:and|without|with|in|for|but|using|no|only)\b)', text)
    transfer = re.match(
        r'^(?:please )?(?:(?:now|then|continue and) )?(?:'
        r'(?:export|re-?import|import|retarget) (?:to godot|into godot|'
        r'(?:it|this|that)(?=$|[.,!?]| (?:as|to|into|from|for|in|with|without|and|please)\b)|'
        r'(?:(?:the|my|our|current|this|that) ){0,2}(?:scene|model|mesh|asset|animation|rig|character|glb|gltf|fbx|file\.\w+))'
        r'|(?:bring|move|take|send) (?:it|this|the (?:model|scene|asset)) (?:to|into) (?:godot|blender))\b', text)
    new_scene = re.search(r'\b(?:new|separate|another|different) (?:\w+ ){0,2}(?:scene|project|game|shot)\b', text)
    detected, excluded, revision, visual_work = asset_topics(
        text, context, set() if new_scene else prior, graphics or excluded_graphics or refinement, transfer)
    next_round = bool(prior & {'godot', 'blender', 'model_map'}) and bool(re.fullmatch(
        r'(?:please )?(?:do (?:another|the next) (?:pass|round)(?: and fix any gaps)?|(?:another|next) (?:round|pass)|'
        r'(?:fine[ -]?tune|refine) (?:it|this)|جولة أخرى)[.!?]*', text))
    scope_reply = bool(re.match(
        r'^(?:please )?(?:only (?:use )?(?:blender|godot)|(?:blender|godot)[ -]only)(?:[.!?]*$|[,.:]\s)', text))
    pending_visual = bool(previous and not prior & tools and
                          (previous.get('graphics') or previous.get('excluded_graphics')))
    implement_visual_plan = bool((prior & tools or pending_visual) and previous.get('intent') == 'plan' and re.fullmatch(
        r'(?:please )?(?:(?:now|go ahead and|continue and) )?(?:start coding|'
        r'(?:implement|apply|build) (?:it|this|that|(?:the|this|that) (?:plan|scene)|'
        r'all (?:the )?phases(?: of (?:the|this) plan)?))'
        r'(?: (?:in|using|for) (?:blender|godot)(?: only)?)?'
        r'(?:,? (?:please|no edits|no changes|read[ -]only))?[.!?]*', text))
    continuing = implement_visual_plan or next_round or scope_reply or bool(re.match(r'^(?:please )?(?:continue|resume|keep going|go on|تابع|كمل)\b', text))
    if prior & tools:
        for topic in set(previous.get('excluded_assets', ())) & tools:
            # A path like project.godot or Blender/hero.blend is not a scope change.
            if not re.search(rf'(?<![./\\])\b{topic}\b(?![/\\]|\.\w)', text):
                if topic in detected:
                    detected.update(prior & tools)
                excluded.add(topic)
        detected.difference_update(excluded)
    lookup = re.match(
        r'^(?:please )?(?:where (?:is|are)|which scenes?|what uses|'
        r'(?:find|show|list)(?: me)? (?:all )?(?:the )?(?:uses|references|duplicates?|consumers|'
        r'models?|meshes|poses?|animations?|scenes?|assets?|rigs?|textures?|materials?))\b', text)
    if lookup and not text[lookup.end():].strip(' ?.!'):
        detected.update((prior & (tools | {'model_map'})) - excluded)
    asset_request = bool(detected & (tools | {'model_map'}))
    action = r'(?:^(?:please )?|(?:and|then) )'
    # In "review the model and rig", rig is a noun. Require an object for
    # ambiguous verbs after a conjunction, but allow "rig hero.blend".
    model_verb = r'(?:sculpt|model|rig|texture|skin|weight[ -]paint)\b'
    # A new project's first asset may establish the engine only at edit time.
    visual_request = bool(detected & tools or graphics or excluded_graphics or visual_work)
    graphics_action = (visual_request
                       and (re.match(r'^(?:please )?(?:light|relight|shade|render|sculpt|populate|scatter|polish|enhance)\b', text)
                            or ('Inverse kinematics' in graphics and re.match(r'^(?:please )?stop (?:the )?feet from ', text))
                            or (revision and re.match(r'^(?:please )?(?:adjust|correct|tweak|brighten|darken|refine)\b', text))
                            or ((graphics or excluded_graphics) and re.match(
                                r'^(?:please )?(?:apply|configure|tune|use|set up|smooth|animate|model|disable|remove|restore|turn|switch)\b', text)))
                       and not re.search(r'\b(?:as (?:a )?reference|for reference|review only)\b', text))
    authoring = (visual_request and refinement and not next_round) or graphics_action or (
        ('blender' in detected and not next_round and re.search(
            rf'^(?:please )?{model_verb}|(?:and|then) {model_verb} (?:a|an|the|this|these|my|our|it|them)\b|'
            + action + r'(?:refine|turn|convert|fine[ -]?tune|adjust|correct|retopologize|bake|unwrap)\b', text))
        or ('godot' in detected and re.search(
            action + r'(?:connect|disconnect|wire up)\b[^.!?]*\b(?:signals?|(?:body|area)_?(?:entered|exited))\b', text))
        or (detected & tools and re.search(action + r'(?:animate|keyframe)\b', text)))
    edit_requested = authoring or re.search(
        r'\b(?:and|then) (?:fix|edit|repair|adjust|implement|apply|update|rename|move|remove|delete|write|create)\b', text)
    if (asset_request and not edit_requested and previous and previous.get('no_writes')
            and re.match(r'^(?:please )?(?:compare|review|inspect|check|show|list|find)\b', text)):
        no_writes = True
    map_only = 'model_map' in detected and re.fullmatch(
        r'(?:please )?(?:create|generate|build|update|sync|refresh|reconcile) (?:the |a )?'
        r'(?:(?:docs[/\\])?model_map\.md|(?:3d )?model (?:map|catalog|inventory))[.!?]*', text)
    maintenance = map_only or (asset_request and re.search(
        r'(?:^(?:please )?|(?:and|then) )(?:rename|move|sync|reconcile|refresh)\b', text))
    polling_repair = 'godot' in detected and re.search(
        r'(?:^(?:please )?|(?:and|then) )(?:replace|remove|stop|eliminate)\b[^.!?]*\bpolling\b', text)
    review_only = re.search(r'\b(?:review|inspect|inspection|compare|comparison|audit|check)[ -]only\b|'
                            r'^(?:please )?only (?:review|inspect|compare|audit|check)\b', text)
    visual_question = re.match(
        r'^(?:please )?(?:(?:show|tell|teach) (?:me|us) how|explain how|walk (?:me|us) through|'
        r'what (?:if|would|happens)|how (?:do|can|would|should|to|will)|'
        r'(?:should|could|would|can) (?:i|we)|would (?:it|adding|using|enabling)|'
        r'is it (?:worth|possible|better)|do (?:i|we) need)\b', text)
    if visual_question and not detected & tools and re.search(r'\b(?:this|it|that)\b', text):
        detected.update(((set(context) & tools) or (prior & tools)) - excluded)
        asset_request = bool(detected & (tools | {'model_map'}))
    visual_question = bool(visual_question and (visual_request or detected & tools))
    scope_restriction = excluded and re.fullmatch(
        r"(?:please )?(?:(?:do not|don['’]?t|never) (?:use|touch|modify|edit|change)|leave|skip|exclude) "
        r"(?:(?:the|my|our) )?(?:blender|godot)(?: (?:files?|project|scene|model))?"
        r"(?: (?:alone|unchanged|untouched))?[.!?]*", text)
    resume_limit = (previous and previous.get('intent') == 'inspect' and previous.get('no_writes')
                    and previous.get('excluded_graphics') and re.fullmatch(
                        r'(?:please )?(?:continue|resume|keep going|go on)(?: in (?:blender|godot))?[.!?]*', text))
    if resume_limit or (limit_only and not edit_requested and not graphics):
        intent = 'inspect'
        no_writes = True
    elif excluded == tools or scope_restriction or visual_question or ((asset_request or visual_request) and (review_only or (lookup and not edit_requested))):
        if scope_restriction:
            detected.update((prior & tools) - excluded)
        intent = 'review'
        no_writes = True
    elif no_writes or re.search(r'\b(plan only|design only|(?:do not|don.t|dont) (?:implement|edit(?! (?:(?:the|my|our) )?(?:blender|godot)\b)|modify files|change (?:files|code|anything))|no edits|no changes|without (?:making changes|editing files))\b|خطة فقط', text):
        intent = 'plan'
    elif implement_visual_plan:
        intent = 'feature'
    elif continuing and previous and previous.get('intent') in ('plan', 'review') and not re.search(
            r'\b(?:implement|build|edit|apply|start coding)\b', text):
        intent = previous['intent']
        no_writes = previous.get('no_writes') is True
    elif re.match(r'^(?:please )?(?:plan|design|(?:create|write|make) (?:a |the )?(?:plan|roadmap))\b', text) and not re.search(
            r'\b(?:and|then) (?:implement|build|fix|code|update)\b', text):
        intent = 'plan'
    elif polling_repair:
        intent = 'fix'
    elif not authoring and detected & {'blender', 'godot'} and re.match(r'^(?:please )?compare\b', text) and not re.search(
            r'\b(?:and|then) (?:fix|update|repair|refine|adjust|correct)\b', text):
        intent = 'review'
    elif not authoring and re.match(r'^(please )?(review|inspect|audit|explain|why|assess|diagnose|راجع|اشرح)\b', text) and not re.search(
            r'\b(?:and|then) (?:fix|implement|update|build|repair)\b', text):
        intent = 'review'
    elif re.search(r'\b(fix|bug|broken|crash|debug|regression|failing|fails|error|repair)\b|doesn.t work|أصلح|اصلح|خطأ', text):
        intent = 'fix'
    elif re.search(r'\b(plan|specification|roadmap|design)\b|خطط|خطة', text) and not re.search(r'\b(implement|build|code|update|modify|change|refactor|improve|add|extend)\b', text):
        intent = 'plan'
    elif re.search(r'\b(create|build|start|scaffold|new)\b.*\b(app|application|project|game|website|service|library|api)\b|أنشئ|انشئ', text):
        intent = 'create'
    elif re.search(r'\b(implement|change|improve|update|modify|add|extend|refactor|feature|optimize|make|upgrade)\b|أضف|عدل|حدّث', text):
        intent = 'feature'
    elif asset_request and re.match(r'^(?:please )?edit\b', text):
        intent = 'feature'
    elif maintenance or (asset_request and (transfer or re.search(
            r'(?:^(?:please )?|(?:and|then) )(?:export|re-?import|import|retarget)\b', text))):
        intent = 'feature'
    elif authoring:
        intent = 'feature'
    elif continuing:
        intent = 'resume'
    else:
        intent = 'inspect'
    new_behavior = not map_only and bool(re.search(
        r'\b(?:add|introduce|enable|support|implement|integrate|build|create|extend|new features?|new capability|allow users to|let users|users can|users should|introducing|adding)\b|أضف|اضف|ميزة جديدة|دعم جديد', text))
    if intent == 'fix':
        new_behavior = not map_only and bool(re.search(
            r'\b(?:add|introduce|enable|integrate|extend|new features?|new capability|and (?:build|implement|create|support))\b|أضف|اضف|ميزة جديدة', text))
    addition = new_behavior or bool(re.search(r'\b(?:i want|we need|features?)\b', text))
    if addition and intent == 'inspect' and not no_writes:
        intent = 'feature'
    research = intent in ('create', 'feature') or (intent in ('plan', 'fix') and addition)
    if intent == 'fix':
        research = new_behavior
    if intent == 'plan' and not re.search(r'\b(?:fix|repair|bug|refactor|migration)\b', text):
        research = True
    if not addition and (maintenance or re.search(
            r'\b(?:refactor|rename|format|cleanup|clean up|typo|readme|documentation|dependencies)\b', text)):
        research = False
    if previous and continuing:
        research = research or previous.get('research') is True
    design_review = intent == 'create' or (intent in ('feature', 'fix', 'plan') and new_behavior)
    if intent == 'feature' and not maintenance and not re.search(r'\b(?:update|modify|change|improve|refactor|optimize|upgrade|existing)\b', text):
        design_review = True
    if previous and continuing:
        design_review |= previous.get('design_review') is True
    research = research or design_review
    # A new project may have a plan but no files yet. Retain recognized
    # topics for direct references to that work, never tool permissions.
    short_repair = re.fullmatch(
        r'(?:please,? )?(?:continue and )?(?:fix|repair|debug|أصلح|اصلح)'
        r'(?: (?:it|هذا|(?:this|that|these|those|the)(?: (?:bugs?|issues?|problems?|errors?))?))?'
        r'(?: (?:again|for me))?(?:,? please)?(?:,? (?:no edits|no changes|read[ -]only))?[.!?]*', text)
    direct_reference = short_repair or re.fullmatch(
        r'(?:please )?(?:continue and )?(?:implement|build|update|review) (?:this|it|that|the plan)[.!?]*|'
        r'(?:please )?(?:continue and )?(?:fix|repair|debug) the plan[.!?]*|نفذ هذا[.!?]*', text)
    if (prior & {'godot', 'blender', 'model_map'} and direct_reference) or (previous and continuing):
        detected.update(prior & SIGNALS.keys())
    if intent == 'resume' or (short_repair and (intent == 'fix' or no_writes)):
        detected.update(set(context) & SIGNALS.keys())
    detected.update(set(context) & {'game', 'security'})
    detected.difference_update(excluded)
    major = bool(re.search(r'\b(major (update|change|upgrade|release|migration)|breaking change|cross-system migration|full rewrite)\b', text))
    if re.search(r"\b(?:no|not|never|without|isn['’]?t) (?:a |any )?(?:major|breaking|full rewrite|cross-system)", text):
        major = False
    skills = ['sdlc-orch', 'sdlc-orchestrator']
    if research or intent in ('create', 'feature', 'plan'):
        skills += ['sdlc-specification', 'sdlc-architecture', 'sdlc-planning']
    elif intent == 'fix' or 'architecture' in detected:
        skills += ['sdlc-architecture']
    if intent == 'resume':
        skills += ['sdlc-handoff']
        if previous:
            omit = specialist_skills(excluded)
            skills.extend(skill for skill in previous['skills'] if skill not in omit)
    written_plan = intent in ('plan', 'create', 'feature') or research or major
    if intent == 'fix':
        written_plan |= bool(re.search(
            r'\b(?:multi[ -]?step|multiple steps|several steps|in stages|across|then|update|modify|change|feature update|and (?:fix|repair|migrate|refactor))\b|عدة خطوات', text))
        skills.append('sdlc-planning')
    if previous and continuing:
        written_plan |= previous.get('written_plan') is True
    skills.extend(specialist_skills(detected))
    if intent in ('fix', 'feature', 'create'):
        skills.append('sdlc-implementation')
    skills.append('sdlc-verification')
    if major or intent in ('create', 'review') or 'identity' in detected or ('security' in signals(text) and intent in ('fix', 'feature')):
        skills.append('sdlc-review-cycle')
    skills.append('sdlc-handoff')
    same_visual_scope = (prior & tools and detected & tools) or (pending_visual and (
        detected & tools or continuing or direct_reference or graphics or excluded_graphics or refinement))
    graphics_continuation = bool(previous and same_visual_scope and not new_scene
                                 and intent != 'create' and (continuing or refinement or revision or visual_question or excluded_graphics
                                 or transfer or graphics or direct_reference))
    # Exploring an alternative must not commit its switches to the next edit.
    if intent in ('review', 'plan') and (visual_question or review_only or re.match(
            r'^(?:please )?(?:compare|explain|why|inspect)\b', text)):
        excluded_graphics = []
        if graphics_continuation:
            graphics = list(previous.get('graphics', ()))
            excluded_graphics = list(previous.get('excluded_graphics', ()))
    elif graphics_continuation:
        for name in GRAPHICS_GOALS:
            if name in previous.get('excluded_graphics', ()) and name not in excluded_graphics:
                if name not in enabled_graphics:
                    excluded_graphics.append(name)
        if (additive and not re.search(r'\b(?:instead|replace|only use)\b', text)
                or not set(graphics).difference(excluded_graphics)):
            goals = set(graphics).union(previous.get('graphics', ()))
            graphics = [name for name in GRAPHICS_GOALS if name in goals]
    graphics = [name for name in graphics if name not in excluded_graphics]
    return dict(intent=intent, graphics=graphics, excluded_graphics=excluded_graphics,
                graphics_continuation=graphics_continuation, no_writes=no_writes, design_review=design_review, research=research, written_plan=written_plan, skills=list(dict.fromkeys(skills)), areas=sorted(detected),
                excluded_assets=sorted(excluded), scope='major' if major else 'focused', rules=list(RULES))


def landmarks(files):
    """Summarize architectural and operational filename signals without retaining file contents."""
    terms = ('domain', 'logic', 'data', 'service', 'audit', 'notification', 'localiz', 'resource',
             'identity', 'test', 'migration', 'controller', 'engine')
    return [term for term in terms if any(term in name.lower() for name in files)]


def tracker_rows(root, trackers):
    """Yield tracker row fingerprints and transient Markdown without persisting text."""
    for name in trackers:
        path = root / name
        if not path.is_file() or path.stat().st_size > 2_097_152 or redirected(path):
            continue
        for row in path.read_text(encoding='utf-8-sig').splitlines():
            if '[map checked](' in row.lower():
                yield path, hashlib.sha256(row.strip().encode()).hexdigest(), row


def tracker_links(row):
    """Read tracker destinations consistently, including angle-bracket paths with parentheses."""
    for match in re.finditer(r'\[(map checked|plan|spec|design reviewed)\]\((?:<([^<>]+)>|((?:[^<>()]|\([^()]*\))+))\)', row, re.I):
        yield match[1].lower(), match[2] or match[3]


def linked_document(root, tracker, link, pending_map=False):
    """Resolve a nonempty local Markdown document inside the active project."""
    if not link:
        return None
    link = link.partition('#')[0].replace('\\', '/')
    if re.search(r'%(?![a-fA-F0-9]{2})|%2[fF]|%5[cC]', link):
        return None
    link = unquote(link, errors='surrogateescape')
    if not link or Path(link).anchor or re.search(r'[:?\\\x00-\x1f\ud800-\udfff]', link):
        return None
    path = Path(os.path.abspath(tracker.parent / link))
    if (not path.is_relative_to(root) or path == tracker or path.suffix.lower() != '.md'
            or any(redirected(parent) for parent in (path, *path.parents) if parent.is_relative_to(root))):
        return None
    if (pending_map and path.name.lower() == 'code_map.md' and not path.exists()
            and not set(path.relative_to(root).parts) & SKIP):
        return path
    if path.is_file() and 0 < path.stat().st_size <= 4_194_304 and path.read_bytes().strip():
        return path
    return None


def reviewed_design(root, tracker, links, mapping, plan):
    """Check structural review evidence only. Semantic agreement needs agent review."""
    spec = linked_document(root, tracker, links.get('spec'))
    design = linked_document(root, tracker, links.get('design reviewed'))
    if not spec or not design:
        return False
    documents = (mapping, plan, spec, design, tracker)
    if len({(p.stat().st_dev, p.stat().st_ino) for p in documents}) != len(documents):
        return False
    if design.stat().st_mtime_ns < max(spec.stat().st_mtime_ns, plan.stat().st_mtime_ns):
        return False
    text = design.read_text(encoding='utf-8-sig')
    parts = re.split(r'^## Plan and map review[ \t]*$', text, flags=re.M)
    if len(parts) != 2 or not parts[0].strip() or not spec.read_text(encoding='utf-8-sig').strip():
        return False
    section = parts[1].split('\n## ', 1)[0].strip().splitlines()
    return (len(section) >= 2 and section[-1].strip() == 'Decision: ready'
            and not any(line.strip().startswith('Decision:') for line in section[:-1]))


def planning_check(root, baseline, current, required, design_review=False, repair_target=None):
    """Require new evidence for this work turn without executing project content."""
    for tracker, key, row in tracker_rows(root, current.get('trackers', [])):
        if key in baseline.get('row_keys', []):
            continue
        links = dict(tracker_links(row))
        mapping = linked_document(root, tracker, links.get('map checked'))
        if not mapping and repair_target and not design_review:
            proposed = linked_document(root, tracker, links.get('map checked'), pending_map=True)
            if proposed == repair_target:
                mapping = proposed
        if not mapping:
            continue
        plan = linked_document(root, tracker, links.get('plan'))
        if plan and plan != mapping:
            if design_review and not reviewed_design(root, tracker, links, mapping, plan):
                continue
            return mapping, None
        if not required and not design_review and re.search(r'\bsingle-step\b', row, re.I):
            return mapping, None
    issue = 'Update the master tracker row with [Map checked](path) and [Plan](path) before coding.'
    if design_review:
        issue += (' After planning, link distinct [Spec](path) and [Design reviewed](path) documents. '
                  'Resolve conflicts and finish the SDD Plan and map review section with Decision: ready. '
                  'Re-review after plan or specification changes.')
    elif not required:
        issue += ' For a one-step repair write single-step instead of the plan link.'
    return None, issue


def gltf_dependencies(path, relative, budget):
    """Decode external asset names without accessing any URI destination."""
    with path.open('rb') as stream:
        raw = stream.read(budget + 1)
    if len(raw) > budget:
        raise ValueError('glTF manifest grew during inventory')
    document = json.loads(raw.decode('utf-8-sig'))
    if not isinstance(document, dict):
        raise ValueError('Invalid glTF document')
    names = set()
    incomplete = False
    for group in ('buffers', 'images'):
        entries = document.get(group, [])
        if not isinstance(entries, list):
            incomplete = True
            continue
        for item in entries:
            if not isinstance(item, dict):
                incomplete = True
                continue
            if 'uri' not in item and group == 'images' and 'bufferView' in item:
                continue
            uri = item.get('uri')
            if not isinstance(uri, str) or not uri:
                incomplete = True
                continue
            if uri[:5].lower() == 'data:':
                continue
            if '?' in uri or '#' in uri or re.search(r'%(?![0-9a-fA-F]{2})', uri):
                incomplete = True
                continue
            try:
                decoded = unquote(uri, errors='strict')
            except UnicodeDecodeError:
                incomplete = True
                continue
            if decoded.startswith('/') or any(c in decoded for c in (':', '\\', '\0')):
                incomplete = True
                continue
            # Normalizing first can turn a directory URI into a matching file.
            if ('//' in decoded or decoded.endswith(('/', '/.', '/..'))
                    or decoded in ('.', '..') or decoded.count('/') != uri.count('/')
                    or any(part in ('.', '..') and part != raw_part
                           for part, raw_part in zip(decoded.split('/'), uri.split('/')))):
                incomplete = True
                continue
            name = posixpath.normpath(posixpath.join(posixpath.dirname(relative), decoded))
            if name.startswith('../') or not name.lower().endswith(MODEL_PAYLOADS):
                incomplete = True
                continue
            names.add(name)
    return names, incomplete


def asset_path_key(name):
    """Compare portable spellings for review without resolving or rewriting asset paths."""
    return unicodedata.normalize('NFC', name.casefold())


def validate_portable_paths(files, *, label, reserved=()):
    """Reject paths that change meaning or collide on another filesystem."""
    entries = {}
    for name in files:
        require(isinstance(name, str) and not name.startswith('~') and portable_asset_path(name),
                f'Invalid {label} path (nonportable or outside root): {name!r}')
        prefix = ''
        for part in name.split('/'):
            prefix = f'{prefix}/{part}' if prefix else part
            key = asset_path_key(prefix)
            entry = (prefix, prefix == name)
            require(key not in reserved and entries.setdefault(key, entry) == entry,
                    f'Conflicting {label} path: {prefix}')


def snapshot(root, *, payload_targets=()):
    """Track local file metadata and resolve split glTF references against scanned paths."""
    files, areas, markers = {}, set(), set()
    if root == Path.home() or root == root.parent:
        return dict(files={}, areas=[], markers=[], partial=True)
    # A large import or asset folder can exhaust the bounded walk first.
    if godot_project(root):
        areas.add('godot')
    trackers, maps = [], []
    for name in ('plans/enhancements/MASTER_TRACKER.md', 'MASTER_TRACKER.md', 'docs/MASTER_TRACKER.md'):
        candidate = root / name
        if not any(redirected(p) for p in (candidate, *candidate.parents) if p.is_relative_to(root)) and candidate.is_file():
            trackers.append(name)
    payloads = {}
    model_sources = set()
    model_imports = set()
    texture_sources = set()
    references = set()
    gltf_incomplete = False
    remaining = 8 * 1024 * 1024
    stack = [root]
    count = 0
    partial = False
    while stack and not partial:
        parent = stack.pop()
        with os.scandir(parent) as entries:
            for entry in entries:
                count += 1
                if count > 6000:
                    partial = True
                    break
                path = Path(entry.path)
                if entry.name in SKIP or redirected(path):
                    continue
                if entry.is_dir(follow_symlinks=False):
                    stack.append(path)
                    continue
                if not entry.is_file(follow_symlinks=False):
                    continue
                if entry.name.lower() == 'code_map.md':
                    maps.append(path.relative_to(root).as_posix())
                if len(trackers) < 16 and path.suffix.lower() == '.md':
                    name = path.relative_to(root).as_posix()
                    recognized = 'tracker' in path.stem.lower() or path.stem.lower() in ('tasks', 'backlog', 'roadmap')
                    if not recognized:
                        with path.open('rb') as document:
                            recognized = document.read(64).removeprefix(b'\xef\xbb\xbf').startswith(b'<!-- sdlc:master -->')
                    if recognized and name not in trackers:
                        trackers.append(name)
                if entry.name.lower() in ('master_tracker.md', 'handoff.md', 'code_map.md', 'model_map.md',
                                          'agents.md', 'claude.md', 'project.godot', 'package.json'):
                    markers.add(entry.name.lower())
                if path.suffix.lower() in ASSET_PAYLOADS:
                    payloads[path.relative_to(root).as_posix()] = entry
                if source_path(path):
                    areas.update(signals(entry.name))
                    stat = entry.stat(follow_symlinks=False)
                    relative = path.relative_to(root).as_posix()
                    files[relative] = [stat.st_mtime_ns, stat.st_size]
                    if entry.name.lower().endswith(MODEL_IMPORTS):
                        model_imports.add(relative[:-len('.import')])
                    elif path.suffix.lower() in MODEL_FILES:
                        model_sources.add(relative)
                    elif entry.name.lower().endswith(TEXTURE_IMPORTS):
                        texture_sources.add(relative[:-len('.import')])
                    if path.suffix.lower() == '.gltf':
                        if stat.st_size > min(remaining, 2 * 1024 * 1024):
                            gltf_incomplete = True
                            continue
                        remaining -= stat.st_size
                        try:
                            names, incomplete = gltf_dependencies(path, relative, stat.st_size)
                        except (OSError, ValueError, RecursionError):
                            gltf_incomplete = True
                            continue
                        references.update(names)
                        gltf_incomplete |= incomplete
    # Only exact relative paths establish a valid dependency. Track all spelling
    # variants for freshness, including collisions on case-sensitive volumes.
    missing_textures = texture_sources - payloads.keys()
    gltf_incomplete |= not references.issubset(payloads)
    model_keys = {asset_path_key(name) for name in references}
    texture_keys = {asset_path_key(name) for name in texture_sources}
    pending = {asset_path_key(path.as_posix()) for path in payload_targets}
    payload_match = not pending.isdisjoint(model_keys)
    texture_match = not pending.isdisjoint(texture_keys)
    expected = references | texture_sources
    keys = model_keys | texture_keys
    models = model_sources | model_imports
    conflicts = len(keys) != len(expected) or len({asset_path_key(name) for name in models}) != len(models)
    nonportable = any(not portable_asset_path(name) for name in models | expected)
    if keys:
        for name, entry in payloads.items():
            if asset_path_key(name) not in keys:
                continue
            if name not in expected:
                conflicts = True
                nonportable |= not portable_asset_path(name)
            stat = entry.stat(follow_symlinks=False)
            files[name] = [stat.st_mtime_ns, stat.st_size]
    return dict(files=files, areas=sorted(areas), markers=sorted(markers), partial=partial,
                gltf_incomplete=gltf_incomplete, payload_match=payload_match,
                texture_match=texture_match, missing_textures=len(missing_textures),
                nonportable_assets=nonportable,
                missing_models=len(model_imports - model_sources), asset_path_conflicts=conflicts,
                shared_textures=sorted(references & texture_sources),
                maps=maps, trackers=trackers, row_keys=[key for _, key, _ in tracker_rows(root, trackers)])


def requested_operations(text):
    '''Classify explicit requests separately. Never grant permissions from a file or tool result.'''
    text = text.lower().strip()
    if re.search(r"\b(?:no|not|never|don['’]?t|avoid|without)\s+(?:\w+\s+){0,2}(?:push|github|remote|actions|workflow|run)", text):
        if re.fullmatch(r'(?:ok |please )?push [^.\n;]+ without (?:running )?(?:any )?github actions[.!]?', text):
            return ['push']
        return []
    prefix = r'^(?:ok[ ,]+)?(?:please )?'
    if re.match(prefix + r'(?:git )?push\b', text) and re.search(
            r'\bgit push\b|\b(?:github|origin|branch|commits?|repo|repository|master|main|changes|updates?|this|it)\b', text) and not re.search(
            r'\bpush (?:back|(?:this |the )?button|notifications?|alerts?|messages?)\b', text):
        return ['push']
    if re.match(prefix + r'(?:run|trigger|dispatch|rerun) (?:the )?(?:github actions?|github workflow)\b', text):
        return ['actions']
    if re.match(prefix + r'(?:read|check|inspect|search|fetch|clone)\b.*(?:github|remote repo\b)', text):
        return ['read']
    if re.match(prefix + r'(?:create|update|merge|open)\b.*github (?:issue|pull request|pr)\b', text):
        return ['remote']
    return []


def tool_policy(tool, command, scope):
    """Recognize common direct tool calls. Never grant permission on the host's behalf."""
    name = tool.lower()
    shell = name in {'bash', 'powershell', 'shell', 'exec_command', 'shell_command', 'terminal'}
    cmd = command.lower() if shell else ''
    if re.search(r'[;&|\n]', cmd) and re.search(r'\bgh(?:\.exe)?\s+|github(?:usercontent)?\.com|\bgit(?:\.exe)?\b[^;&|\n]*\b(?:push|fetch|pull|clone|ls-remote)\b', cmd):
        return 'compound'
    if ('github' in name or re.search(r'\bgh(?:\.exe)?\b|github\.com', cmd)) and re.search(
            r'(?:workflow|actions/|rerun|gh(?:\.exe)? run)', name + ' ' + cmd):
        return 'actions'
    if re.search(r'\bgit(?:\.exe)?\b[^;&|\n]*\bpush\b', cmd) or ('github' in name and 'push' in name):
        return 'push'
    if 'github' in name or re.search(r'\bgh(?:\.exe)?\s+|github\.com|githubusercontent\.com|\bgit(?:\.exe)?\b[^;&|\n]*\b(push|fetch|pull|clone|ls-remote)\b', cmd):
        if re.search(r'\bgit(?:\.exe)?\s+(?:fetch|clone|ls-remote)\b|\bgh\s+(?:search|(?:repo|pr|issue) (?:view|list))\b', cmd) or (
            'github' in name and re.search(r'_(?:fetch|get|search|list)(?:_|$)', name)
        ):
            return 'read'
        return 'remote'
    if scope != 'major':
        for part in re.split(r'[;&|\n]', cmd):
            line = part.strip()
            if re.fullmatch(r'python(?:3(?:\.\d+)?)? -m unittest(?: discover)?(?: (?:-[vqfb]+|-s \S+|-t \S+))*', line):
                return 'full'
            if re.fullmatch(r'(?:(?:python3? -m )?pytest|npm (?:run )?test|go test \./\.\.\.|cargo test)(?: (?:-\S+|\.|tests?/?))*', line):
                return 'full'
            if re.match(r'dotnet test\b', line) and not re.search(r'(?:--filter|--project|--test-case-filter)(?:=|\s+)\S+|\.\w+proj\b', line):
                return 'full'
    if re.search(r'\b(?:drop\s+database|create\s+database|dotnet\s+new|createdb)\b', cmd):
        return 'resource'
    return None


def push_risk(root, command):
    """Only treat an identifiable project with manual-only local workflows as clear."""
    if re.search(r'(?:^|\s)(?:-C|--git-dir|--work-tree)(?:\s|=)|[;&|\n]', command):
        return True
    while not (root / '.git').exists():
        if root == root.parent:
            return True
        root = root.parent
    folder = root / '.github/workflows'
    if redirected(folder.parent) or redirected(folder):
        return True
    if not folder.exists():
        return False
    for path in folder.iterdir():
        if path.suffix.lower() not in ('.yaml', '.yml'):
            continue
        if redirected(path) or not path.is_file() or path.stat().st_size > 262144:
            return True
        lines = [row.rstrip() for row in path.read_text(encoding='utf-8-sig').splitlines()
                 if row.strip() and not row.lstrip().startswith('#')]
        headers = [i for i, row in enumerate(lines) if re.match(r"""^['"]?on['"]?\s*:""", row)]
        if len(headers) != 1:
            return True
        i = headers[0]
        if lines[i] in ('on: workflow_dispatch', 'on: [workflow_dispatch]'):
            continue
        if lines[i] != 'on:' or i + 1 >= len(lines) or not re.fullmatch(r' +workflow_dispatch:', lines[i + 1]):
            return True
        indent = len(lines[i + 1]) - len(lines[i + 1].lstrip())
        for row in lines[i + 2:]:
            if not row.startswith(' '):
                break
            if len(row) - len(row.lstrip()) <= indent:
                return True
    return False


def test_status(command, result):
    """Recognize completed local runner results only. Unclear results remain unverified."""
    if not re.match(r'^\s*(?:python(?:3(?:\.\d+)?)? -m (?:pytest|unittest)|pytest|dotnet test|npm (?:run )?test|go test|cargo test)\b', command, re.I):
        return None
    if re.search(r'[;&|\n]|\$\(|\x60', command):
        return 'unknown'
    output = result if isinstance(result, str) else ''
    code = None
    if isinstance(result, dict):
        code = result.get('exit_code', result.get('exitCode'))
        output = '\n'.join(str(result.get(k, '')) for k in ('stdout', 'stderr', 'output'))
        if result.get('interrupted') or result.get('is_error'):
            return 'failed'
    if code is not None and (type(code) is not int or code != 0):
        return 'failed'
    if re.search(r'(?:exit code|exit_code)[: ]+[1-9]|\b(?:failed|errors?):\s*[1-9]|[1-9]\d* (?:failed|errors?)\b|^FAIL\b', output, re.I | re.M):
        return 'failed'
    if re.search(r'\b(?:FAIL|ERROR|FAILED|FAILURES|ERRORS)\b|[1-9]\d* failed\b|Failed:\s*[1-9]|^not ok\b', output, re.M):
        return 'failed'
    if re.search(r'Ran 0 tests|no tests (?:ran|found|to run)|no test files|collected 0 items', output, re.I):
        return 'unknown'
    counts = re.search(r'Ran (\d+) tests?[\s\S]*OK \(skipped=(\d+)\)', output)
    if counts and counts[1] == counts[2]:
        return 'unknown'
    if re.search(r'\bRan [1-9]\d* tests?\b[\s\S]*\bOK\b|[1-9]\d* passed\b|Passed:\s*[1-9]\d*|Tests:\s+[1-9]\d* passed|^ok\s+\S+', output, re.M):
        return 'observed'
    return 'unknown'


def source_checks(root, changed, mapping=None, *, inventory=(), shared_textures=()):
    """Validate Python declarations and identify files needing project-specific review."""
    issues = set()
    if mapping is None:
        mapping = root / 'docs/CODE_MAP.md'
    if any(redirected(p) for p in (mapping, mapping.parent)):
        return ['linked symbol map requires review']
    body = ''
    if mapping.is_file() and mapping.stat().st_size <= 4_194_304:
        body = mapping.read_text(encoding='utf-8-sig')
    if any(name.lower().endswith('.py') for name in changed) and not body:
        issues.add('verify the project symbol map location and coverage')
    entries = defaultdict(Counter)
    for row in body.splitlines():
        fields = row.removeprefix('- ').split('|', 3)
        if len(fields) != 4:
            continue
        location, kind, symbol, description = (field.strip(' \x60') for field in fields)
        file, _, line = location.rpartition(':')
        if line.isdecimal():
            entries[file][line, kind, symbol, bool(description)] += 1
    for name in changed:
        path = root / name
        if path.name.lower().endswith(GODOT_UID_FILES):
            issues.add(GODOT_UID_REVIEW)
            continue
        sidecar = path.name.lower().endswith(TEXTURE_IMPORTS)
        image = name[:-len('.import')] if sidecar else name
        if image in shared_textures:
            issues.update((MODEL_REVIEW, TEXTURE_REVIEW))
            continue
        if sidecar or (path.suffix.lower() in TEXTURE_FILES and name + '.import' in inventory):
            issues.add(TEXTURE_REVIEW)
            continue
        if path.name.lower().endswith(MODEL_FILES + MODEL_IMPORTS + MODEL_PAYLOADS):
            issues.add(MODEL_REVIEW)
            continue
        if path.suffix.lower() != '.py':
            issues.add('review non-Python map and error handling with project tools')
            continue
        if not path.is_file():
            if name in entries:
                issues.add('removed Python file still in map')
            continue
        if path.stat().st_size > 1_048_576 or not path.resolve().is_relative_to(root):
            issues.add('large or redirected source requires review')
            continue
        try:
            code = path.read_text(encoding='utf-8-sig')
            tree = ast.parse(code)
        except (SyntaxError, UnicodeError):
            issues.add('Python syntax or encoding failure')
            continue
        if any(isinstance(n, ast.ExceptHandler) and any(
                isinstance(s, ast.Return) and isinstance(s.value, ast.Constant) for s in n.body)
                for n in ast.walk(tree)):
            issues.add('review constant return from an exception handler')
        if any(isinstance(n, ast.ExceptHandler) and all(isinstance(s, ast.Pass) for s in n.body)
               for n in ast.walk(tree)):
            issues.add('silent Python exception handler')
        expected = Counter((str(line), kind, symbol, True) for line, kind, symbol in python_symbols(code))
        if entries[name] != expected:
            issues.add('missing, stale or duplicate Python map entries')
    return sorted(issues)
