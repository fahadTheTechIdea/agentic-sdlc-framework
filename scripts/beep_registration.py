"""Build paired, non-secret Beep registration instructions without accessing a provider."""
import re
from urllib.parse import urlsplit

HOSTS = ('website', 'blazor-server')
BROWSERS = ('spa', 'blazor-wasm')
NATIVE = ('android', 'ios', 'desktop', 'cli')
KINDS = HOSTS + BROWSERS + NATIVE + ('api', 'service')
ENVIRONMENTS = ('development', 'test', 'production')
IDENTIFIER = re.compile(r'[a-zA-Z0-9][a-zA-Z0-9._:-]{0,159}')


def check(condition, message):
    if not condition:
        raise ValueError(message)


def validate_address(value, environment, native=False, origin=False):
    """Accept explicit, secret-free callbacks, issuer bases and application origins."""
    check(isinstance(value, str) and re.fullmatch(r'[a-zA-Z0-9.:/_-]{4,512}', value),
          'Use a URL without credentials, wildcards, query or fragment')
    url = urlsplit(value)
    check(url.scheme and url.path.split('/').count('..') == 0 and '/./' not in value,
          'Invalid address path')
    if url.scheme not in ('http', 'https'):
        check(native and re.fullmatch(r'[a-z][a-z0-9+-]*(?:\.[a-z0-9-]+)+', url.scheme)
              and url.path.startswith('/') and not url.netloc,
              'Use a registered reverse-domain native scheme with a single slash')
        return
    check(url.hostname and not url.netloc.endswith(':') and url.port != 0
          and all(re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?', label)
                  for label in url.hostname.split('.')), 'Invalid network address')
    loopback = url.hostname in ('localhost', '127.0.0.1')
    check(url.scheme == 'https' or (loopback and (environment == 'development' or native)),
          'HTTPS required outside local development and native loopback')
    check(not loopback or native or environment == 'development', 'Unexpected local destination')
    check(not origin or not url.path, 'Enter an origin with no path or trailing slash')


def fields(item):
    """Describe the public settings for one registration, in dependency order."""
    yield 'kind', 'Application type', KINDS
    yield 'environment', 'Confirmed target', ENVIRONMENTS
    yield 'action', 'Check console inventory first', ('reuse', 'propose-new')
    yield 'issuer', 'Issuer URL', ()
    yield 'directory', 'Directory identifier', ()
    kind = item['kind']
    if kind != 'api':
        yield 'client_id', 'Client ID (public identifier only)', ()
    yield 'scopes', 'Allowed scope names separated by spaces', ()
    if kind in ('api', 'service'):
        yield 'audience', 'Resource audience identifier', ()
    if kind in HOSTS + BROWSERS:
        yield 'origin', 'Website origin without trailing slash', ()
    if kind in BROWSERS + NATIVE:
        yield 'callback', 'Registered callback URI', ()
    if kind in BROWSERS:
        yield 'signed_out', 'Registered post-logout URI', ()
    if kind in HOSTS:
        yield 'notices', 'Receive signed security notices?', ('yes', 'no')
    if kind in HOSTS + ('service',):
        yield 'credential_version', 'Secret version number in your protected store', ()
    if kind in ('android', 'ios'):
        yield 'application_id', 'Package name or bundle identifier', ()
        yield 'provider', 'Native provider alongside browser login', (
            'none', 'google' if kind == 'android' else 'apple')
        if item['provider'] == 'google':
            yield 'google_web_id', 'Google web OAuth client ID', ()
            yield 'google_android_id', 'Android OAuth client ID', ()
            yield 'signing_sha1', 'Public Android signing certificate SHA-1 fingerprint', ()
        if item['provider'] == 'apple':
            yield 'team_id', 'Apple team ID', ()
            yield 'key_id', 'Apple signing key ID (never the private key)', ()


def validate_item(item):
    check(isinstance(item, dict), 'Expected one registration object')
    allowed = set()
    for name, label, choices in fields(item):
        allowed.add(name)
        value = item.get(name)
        if choices:
            check(value in choices, 'Invalid selection for ' + name)
        elif name in ('origin', 'issuer', 'callback', 'signed_out'):
            validate_address(value, item['environment'], name == 'callback' and item['kind'] in NATIVE,
                             name == 'origin')
        elif name == 'scopes':
            check(isinstance(value, list) and value and all(isinstance(s, str) and IDENTIFIER.fullmatch(s)
                  for s in value) and len(value) == len(set(value)), 'Expected distinct scope names')
        elif name == 'credential_version':
            check(isinstance(value, str) and re.fullmatch('[1-9][0-9]{0,5}', value),
                  'Specify the positive version number only')
        else:
            check(isinstance(value, str) and IDENTIFIER.fullmatch(value), 'Invalid identifier for ' + name)
    check(set(item) == allowed, 'Unexpected input field. Never supply credentials or private keys')
    if item['kind'] in ('api', 'service'):
        check(not any(s in ('openid', 'email', 'profile', 'offline_access') or s.startswith('account.')
                      for s in item['scopes']), 'Resource and service scopes must not include user identity scopes')
    else:
        check('openid' in item['scopes'], 'Interactive login requires openid')
    if item['kind'] in BROWSERS:
        for key in ('callback', 'signed_out'):
            check(item[key].startswith(item['origin'] + '/'), 'Browser redirects must match the app origin')
    if item['kind'] in ('android', 'ios'):
        check('.' in item['application_id'], 'Use the full package or bundle identifier')
    if item.get('provider') == 'google':
        check(re.fullmatch(r'(?:[a-fA-F0-9]{2}:){19}[a-fA-F0-9]{2}|[a-fA-F0-9]{40}', item['signing_sha1']),
              'Expected the public SHA-1 signing fingerprint')
        check(item['google_web_id'] != item['google_android_id'] and
              all(item[k].endswith('.apps.googleusercontent.com') for k in ('google_web_id', 'google_android_id')),
              'Use distinct web and Android OAuth IDs')


def validate_identity(value):
    check(isinstance(value, dict) and value.get('mode') in ('beep', 'existing-provider', 'none'),
          'Choose beep, existing-provider or none')
    if value['mode'] != 'beep':
        check(set(value) == {'mode'}, 'Non-Beep decisions cannot contain registrations')
        return
    check(set(value) == {'mode', 'registrations'} and isinstance(value['registrations'], list)
          and value['registrations'], 'Select at least one registration')
    for item in value['registrations']:
        validate_item(item)


def registration(item):
    """Produce reviewable console settings and their application counterparts."""
    validate_item(item)
    kind = item['kind']
    environment = item['environment']
    issuer = item['issuer']
    scopes = item['scopes']
    server = dict(issuer=issuer, directory=item['directory'], scopes=scopes)
    app = {'Authority': issuer, 'Scopes': scopes}
    bindings = []
    if kind == 'api':
        server.update(type='resource', audience=item['audience'])
        app.update(Audience=item['audience'], Validation='issuer, signature, expiry, audience, scopes')
    else:
        client = item['client_id']
        server.update(client_id=client, type='confidential' if kind in HOSTS + ('service',) else 'public')
        app['ClientId'] = client
        if kind == 'service':
            server.update(grant='client_credentials', audience=item['audience'])
            app.update(GrantType='client_credentials', Audience=item['audience'])
        else:
            server.update(grant='authorization_code', pkce='S256', refresh='offline_access' in scopes)
            app.update(ResponseType='code', Pkce='S256')
        if kind in HOSTS:
            base = item['origin']
            server.update(login=base + '/account/login', redirect=base + '/signin-oidc',
                          post_logout=base + '/signout-callback-oidc',
                          backchannel_logout=base + '/account/backchannel-logout')
            app.update(Origin=base, RedirectUri=server['redirect'], PostLogoutRedirectUri=server['post_logout'],
                       AccountScopes=[s for s in scopes if s.startswith('account.')],
                       ApiScopes=[s for s in scopes if s not in ('openid', 'email', 'profile', 'offline_access')
                                  and not s.startswith('account.')])
            if item['notices'] == 'yes':
                server['notice_url'] = base + '/identity/security-notices'
        if kind in BROWSERS + NATIVE:
            server.update(redirect=item['callback'], post_logout=item.get('signed_out', item['callback']))
            app.update(RedirectUri=server['redirect'], PostLogoutRedirectUri=server['post_logout'])
        if kind in BROWSERS:
            server['allowed_origin'] = item['origin']
        if kind in HOSTS + ('service',):
            for key in ['ClientSecret'] + (['WebhookSecret'] if 'notice_url' in server else []):
                ref = f"beep/{environment}/{client}/{key}/v{item['credential_version']}"
                bindings.append(dict(source='Beep console', protected_ref=ref,
                                     target='IdentityServer__' + key))
        if kind in ('android', 'ios'):
            app['ApplicationId'] = server['application_id'] = item['application_id']
            server['native_provider'] = item['provider']
            if item['provider'] == 'google':
                app['GoogleServerClientId'] = server['google_audience'] = item['google_web_id']
                server['google_console'] = dict(android_client=item['google_android_id'],
                                                 package=item['application_id'], sha1=item['signing_sha1'])
            elif item['provider'] == 'apple':
                server['apple'] = dict(bundle=item['application_id'], team=item['team_id'], key_id=item['key_id'])
                app['AppleSignInEntitlement'] = True
                bindings.append(dict(source='Apple developer key', target='Beep server only',
                                     protected_ref=f"beep/{environment}/apple/{item['team_id']}/{item['key_id']}"))
    return dict(environment=environment, kind=kind, action=item['action'], identity_server=server,
                application=app, protected_bindings=bindings)


def collect(state):
    """Reconcile all deliverables and prevent accidental reuse across registrations."""
    result, clients, callbacks, resources = {}, set(), set(), set()
    for did, data in state['deliverables'].items():
        answer = data['answers'].get('L05.' + data['profile'] + '.identity')
        if not answer or answer['value'] is None:
            continue
        value = answer['value']
        validate_identity(value)
        for item in value.get('registrations', []):
            pair = registration(item)
            server = pair['identity_server']
            if 'client_id' in server:
                key = server['client_id'].casefold()
                check(key not in clients, 'Duplicate client ID. Reuse the owning registration')
                clients.add(key)
            else:
                key = (item['environment'], item['issuer'], item['audience'])
                check(key not in resources, 'Duplicate API resource. Reuse its existing audience')
                resources.add(key)
            for uri in {server.get('redirect'), server.get('post_logout')} - {None}:
                check(uri.casefold() not in callbacks, 'Callback belongs to another registration')
                callbacks.add(uri.casefold())
            result.setdefault(did, []).append(pair)
    return result


def interview(mode):
    """Ask only about the chosen clients, without accepting private credential fields."""
    value = {'mode': mode}
    if mode == 'beep':
        value['registrations'] = []
        while True:
            item = {}
            for key, label, options in fields(item):
                suffix = ' (' + ', '.join(options) + ')' if options else ''
                raw = input(label + suffix + ': ').strip()
                check(raw != ':quit', 'Registration cancelled before saving')
                if options:
                    check(raw in options, 'Invalid selection for ' + key)
                item[key] = raw.split() if key == 'scopes' else raw
            validate_item(item)
            value['registrations'].append(item)
            more = input('Add another client, environment or resource? (yes/no): ').strip()
            check(more in ('yes', 'no'), 'Expected yes or no')
            if more == 'no':
                break
    validate_identity(value)
    return value
