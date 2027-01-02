# Beep application registration

The agent considers identity automatically when planning, creating, fixing
or updating any app or game. Reuse project decisions before asking questions.
Do not interrupt unrelated edits. The normal project wizard includes this
decision at L05 in all profiles. Choose Beep, preserve an existing provider,
or explicitly record no identity. Revisit only affected decisions.

## Steps for the agent

1. Inspect the current clients, SDK references and non-secret settings.
   Verify environment per target. Do not fetch a console or read secret
   values as part of discovery. Use a sanitized existing inventory or
   ask the owner to confirm the registration if evidence is missing.
2. Match each deployment to an existing directory, issuer, registration
   and resource audience. Choose reuse where possible. Propose a new
   registration only after checking duplicates. A proposal never provisions
   a client or permits a live change. Do not create another identity database.
3. Record one entry per independently registered client or resource. A
   game can have website, mobile and desktop clients sharing a backend.
   Keep different environments and different client IDs separate. Share
   a registration through its owning deliverable instead of copying it.
4. Compare the generated identity_server and application sections with
   the actual console and SDK version. These are mapping sheets, not
   directly importable console records or complete runtime settings.
   Use [Beep integration](BEEP_IDENTITY.md) for actual SDK calls.
5. Bind secrets outside source control, verify both sides, then run only
   relevant local checks. Record unverified external requirements.

## Registration matrix

| Wizard kind | IdentityServer or provider side | Application side |
| --- | --- | --- |
| website, blazor-server | Confidential client, code with PKCE, login, redirect, post-logout and back-channel addresses. Optional security notices | Authority, ClientId, AccountScopes, ApiScopes, protected ClientSecret and separate WebhookSecret when needed |
| spa, blazor-wasm | Public client, exact origin, sign-in and sign-out redirects | Public client ID, authority, scopes and PKCE. Keep secrets out of browser assets |
| android | Native client and callback. For Google, verify the package, signing certificate fingerprint, Android OAuth ID and web audience | Public ID, callback, scopes and GoogleServerClientId. Use the Play signing fingerprint for Play-signed builds |
| ios | Native client, bundle ID and callback. For Apple, configure the team, signing key ID and protected provider key on the server | Public ID, callback, bundle and entitlement. Never copy the Apple private key to a device |
| desktop, cli | Public native code flow with registered callback and logout return | OS browser, PKCE and protected OS session storage. A noninteractive trusted worker uses service instead |
| api | Publish a resource audience and allowed scopes. Verify trusted issuer and public signing keys | Validate tokens, audience and permissions. No client secret for local JWT validation |
| service | Confidential machine registration, client credentials and limited API scopes | Inject the client secret only into the trusted service. No browser, user session or interactive scopes |

For websites using social login, configure provider credentials with the
authorized Beep administrator. Check provider-specific client IDs and return
addresses against that environment. Never distribute upstream client secrets,
provider signing keys or the issuer's signing and encryption keys to apps.
The wizard models native Google and Apple registrations directly. Custom
grant types, issuer-specific overrides and provider console provisioning
require review against the installed Beep revision.

## Protected configuration and rotation

For a confidential client, have the authorized owner issue a credential
in the existing Beep registration. Transfer it directly into the approved
protected store under the generated reference or the project's established
equivalent. Map the reference to the application's configuration key using
its existing secret provider. For example, IdentityServer__ClientSecret
represents IdentityServer:ClientSecret in ASP.NET environment configuration.
The reference string is never the secret value. The service mapping must
match its actual options binding. Keep the notice signing secret separate.

Use local user secrets in development, isolated test credentials in test
and the approved managed secret store in production. Record issue and
expiry dates, owner and version in the existing credential inventory.
For rotation, confirm provider support for overlapping credentials, stage
the new version, validate authorized consumers, revoke the previous version
and record completion. If overlap is unavailable, arrange coordinated
cutover. Do not silently retry the retired key. Rotate provider keys at
their owner. Verify issuer key rollover through trusted discovery. Never
store a real secret, password, token or private key in answers, output,
logs or command arguments.

## Optional terminal interface

Run the commands below from the selected framework directory containing
`framework.json`. Replace the example state and JSON arguments with quoted
paths to files in the active project. Use the existing wizard session. Without --write the identity command
previews only. The normal interactive wizard also opens these questions
at the identity step. Agents can supply a reviewed public JSON file via
--input instead of --interactive. A write replaces that deliverable's
identity decision, preserving prior decisions in the local session history.

```sh
python scripts/project_wizard.py identity path/to/.sdlc/wizard.json --interactive
python scripts/project_wizard.py identity path/to/.sdlc/wizard.json --input decisions.json --write
python scripts/project_wizard.py identity path/to/.sdlc/wizard.json
python scripts/project_wizard.py identity path/to/.sdlc/wizard.json --compare reviewed-settings.json
```

Select another deliverable with --deliverable ID. Example decisions.json
for two existing client registrations in development follows.

```json
{
  "mode": "beep",
  "registrations": [
    {
      "kind": "website", "environment": "development", "action": "reuse",
      "issuer": "https://identity.example", "directory": "orders",
      "client_id": "orders_web_dev", "origin": "https://localhost:4501",
      "scopes": ["openid", "orders.read"], "notices": "yes", "credential_version": "1"
    },
    {
      "kind": "android", "environment": "development", "action": "reuse",
      "issuer": "https://identity.example", "directory": "orders",
      "client_id": "orders_android_dev", "callback": "com.example.orders:/auth",
      "scopes": ["openid", "orders.read"], "application_id": "com.example.orders",
      "provider": "none"
    }
  ]
}
```

For comparison use the same output structure with public settings independently
transcribed from both sides and the expected references. Never supply an actual
settings dump. Equality checks the supplied fields only. It does not verify
credential contents, app ownership, console permissions or successful login.
A mismatch returns a nonzero exit. Changes to environment or access decisions
require review before the saved settings can be used again.
