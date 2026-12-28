# ASP.NET Core security

Use `$sdlc-orch security` in Codex or `/sdlc-orch security` in Claude Code.
The [six requests](../README.md#aspnet-core-security) use the existing
orchestrator. Only `security implement` requests application changes.
Keep work in the selected project and use the [global rules](../core/GLOBAL_INSTRUCTIONS.md).
A standalone skill can guide the conversation. The full installation also
includes the Python planner and reusable .NET source.

## Guided setup

For Beep clients, use the [Beep IdentityServer integration guide](BEEP_IDENTITY.md) before configuring schemes or claims.

In the [saved wizard](WIZARD.md) select `dotnet.aspnet.api` for servers or `dotnet.blazor.web` for Blazor. For each server, inspect the existing project, map, configuration keys and
service registrations first. Record decisions in the existing design or
[assurance matrix](../templates/ASSURANCE.md) when documentation is requested.
Ask the following only where the answer is still unknown.

1. Which server owns the operation? Select the actual Web SDK or ASP.NET
   Core project, runtime, exposed routes, trusted proxy and calling clients.
   Distinguish a browser UI, Blazor hosting model and API backend. A shared
   framework reference alone does not prove that a library hosts a server.
2. Which environment and data stores will each operation reach? Development
   uses local secrets and diagnostics. Test uses authorized isolated data.
   Production assessment is read-only and uses approved configuration evidence.
   Never send local test traffic or notifications to production.
3. Which trusted provider validates identity? Record cookie, bearer or both
   and the exact scheme per route. For Identity, OIDC, SSO, MFA or passkeys,
   reuse the provider's supported enrollment, recovery and revocation flows.
   Never store tokens or secrets in the plan.
4. Who may perform each operation on each resource? Identify permissions,
   tenant membership, ownership, administrative exceptions and the trusted
   source of the subject. Identify file transfers and browser clients.
5. Which existing services own keys, logs, audit retention, notification
   routing and dependency review? Identify the accountable owner and a local
   verification command for each applicable control.

## Plan and review

Use each applicable row as a design decision and a verification criterion.
Record the owner, location, expected outcome and observed result. Explain
omissions and keep unresolved items open.

| Control | Implementation and local verification |
| --- | --- |
| Identity | Use the configured handler. Verify logout, session revocation, MFA requirements and disabled accounts with isolated identities. |
| Access | Apply server policies on every entry point. Check anonymous, denied and allowed outcomes on the same operation. Enforce business rules inside the shared logic layer as well. |
| Input | Bind explicit request models, validate values and sizes, encode output, parameterize queries and allowlist mutable fields. Check rejected inputs leave data unchanged. |
| Data | Use least-privilege stores, secret providers and isolated key rings. Verify restart, rotation, expiration and separation of protected values. |
| Network | Restrict forwarded headers to trusted proxies. Scope origins, HTTPS, HSTS, CSP and response headers to deployment and clients. Check rate limits and rejection responses locally. |
| Events | Correlate outcomes and exceptions. Check redaction, audit failure, storage caps and localized toast, email or file routing using local destinations only. |
| Packages | Review direct and transitive packages against approved local advisory data. Record its date and any unavailable coverage. Never infer safety from an offline build. |
| Cookie | Verify Secure, HttpOnly and flow-appropriate SameSite, session duration and CSRF checks on state changes. GET must never mutate state. |
| Bearer | Configure the maintained handler for the trusted authority and audience. Validate signature, lifetime, issuer, audience, scopes and client type. Never accept an ID token as an API access token. |
| Tenant | Scope database queries, mutations, cache keys, jobs and file access by trusted tenant. Verify separation and recheck ownership atomically on writes. |
| Files | Limit requests and streamed bytes. Validate content, generate storage names, isolate storage outside the web root and authorize retrieval. Confirm rejected uploads leave no partial files. |
| Browser | Encode untrusted content, avoid storing secrets in client state and enforce access on the server even when the UI hides an action. Check Blazor circuit identity changes. |

## Optional reusable libraries

Use the installed framework root shown by the assistant's skill wrapper or
a reviewed project pin. The four projects target **net10.0** using installed
framework packs. Older targets and classic ASP.NET require separate review.
Do not retarget an app just to add this kit. Reuse equivalent components.

| Project | Responsibility |
| --- | --- |
| [Domain](../security/Domain/Contracts.cs) | Resource scope, outcomes and service contracts |
| [Logic](../security/Logic/AccessRules.cs) | Permission, owner and tenant decisions with no web dependency |
| [Data](../security/Data/SecretEnvelope.cs) | Time-limited values separated by tenant and purpose with ASP.NET Core Data Protection |
| [ASP.NET Core](../security/AspNetCore/SecurityGate.cs) | Scheme authentication, dependency injection, audit, logging and notification adapters |

For an authorized integration, reference the ASP.NET Core project from the
existing host. Use a stable shared path or a project pin for team builds.
With a project pin, the reference from a host in the application root is

```xml
<ProjectReference Include=".agentic-framework/security/AspNetCore/Sdlc.Security.AspNetCore.csproj" />
```

Keep framework source outside the host's compile and content globs. For a
pin below the project, exclude `.agentic-framework/**` from default items.
Register the existing authentication handler, authorization, rate limiter,
antiforgery services, logging and Data Protection before using these extensions.
Use persistent protected keys, matching app names across intended replicas and
distinct names across trust boundaries. Use the application's existing services
to implement IAuditSink and INotificationSink. The names below stand for those
adapters and the host's existing handlers.

```csharp
using Sdlc.Security.AspNetCore;

builder.Services.AddSdlcSecurity<AppAudit, AppNotifications>();
// After building the host and configuring routing and middleware
app.MapPost("/invoices/{id}/approve", ApproveInvoice)
   .RequireFormProtection(64 * 1024)
   .RequireSdlcAccess("AppCookie", "invoice-writes", LoadApprovalScope);
```

Use routing, authentication, authorization, rate limiting and antiforgery
middleware in the host. Set server and proxy body limits before binding.
[Form protection](../security/AspNetCore/ProtectedEndpoints.cs) validates the
antiforgery token before the handler. Translate validation failures to a
sanitized client error at the owning boundary. A bearer-only API must use
its own scheme and policies. A named rate policy must already exist.

LoadApprovalScope reads the authorized store by route ID and returns a
ResourceScope with the stored tenant, owner and the server-defined permission.
Do not trust posted scope or permission values. Ensure that the operation
uses that same resource and authenticated identity. The access rule requires
one authenticated identity, one stable `sub`, one `tenant_id` and an exact
`permission` claim. Normalize claims at the trusted handler and isolate
issuers. OwnerOnly defaults to true. Only explicitly shared operations may
disable the owner check. Tenant and permission checks remain mandatory.

For MVC, Razor Pages or a trusted server-side Blazor boundary, use the
existing policy and call SecurityGate.CheckAsync where a live request exists.
Proceed only on Granted. Outside a request use AccessRules.Allows with a
server-validated principal and record the outcome through the host services.
Never rely on a browser-provided principal. Use ISecretEnvelope.Seal and Open
for short-lived application values, never to replace authentication tokens,
password hashing, a secret store or long-term database encryption.

A grant records an access decision, not the success of a business transaction.
The host must record the actor and resource via trusted request context, audit
business outcomes, and handle early middleware failures and exceptions.
Use the [operational standard](../core/LOGGING_AUDIT_NOTIFICATIONS.md).
Audit errors block the operation. Bound service writes and retention, use
durable delivery where required, and never suppress reporting exceptions.
Map outcome codes to localized resources at the UI or delivery boundary.

## Local verification and reporting

From the framework root, replace the example path and profile values with
the actual host. Use Python 3.11+ and only the applicable feature switches.

```sh
python scripts/aspnet_security.py detect path/to/App.csproj
python scripts/aspnet_security.py plan path/to/App.csproj --environment development --auth both --feature browser --feature tenant --feature files
python scripts/aspnet_security.py template path/to/App.csproj --environment development --auth cookie --feature browser
```

The planner reads explicit project XML without evaluating builds or reading
settings. Confirm inherited values manually. The template prints JSON to
standard output. Save it to a new evidence file or integrate it into an
existing record without overwriting prior evidence. Keep one scope per host.
Run the actual local checks separately, following the [evidence policy](../core/EVIDENCE_POLICY.md).
Preserve each ID, claim, project filename and environment. Record the command,
full revision, timestamp with zone, exit code, limitations and a relative
sanitized output file for each executed check. Keep the same profile options.

```sh
python scripts/aspnet_security.py report path/to/App.csproj --environment development --auth cookie --feature browser --evidence evidence.json --revision FULL_COMMIT_SHA
python scripts/aspnet_security.py verify path/to/App.csproj --environment development --auth cookie --feature browser --evidence evidence.json --revision FULL_COMMIT_SHA
```

Report lists recorded results. Verify exits 1 for missing, incomplete, failed
or mismatched controls and 2 for invalid input. Review evidence provenance,
timestamps, dirty changes and actual outputs before relying on it. The tool
does not run commands from evidence, prove authorship, probe endpoints or
certify compliance. Treat unavailable verification as open work.

To check this kit locally with the .NET 10 or later SDK and .NET 10 packs,
use a local restore source. No external NuGet packages are required.

```sh
dotnet build security/AspNetCore --source ./security
dotnet run --file tests/SecurityChecks.cs -p:RestoreSources=./security
python -m unittest discover -s tests -p test_framework.py -k test_security
```

## Reference guidance

Use the host's actual version when consulting Microsoft's
[ASP.NET Core security guidance](https://learn.microsoft.com/en-us/aspnet/core/security/),
[authentication schemes](https://learn.microsoft.com/en-us/aspnet/core/security/authentication/),
[resource authorization](https://learn.microsoft.com/en-us/aspnet/core/security/authorization/resourcebased),
[antiforgery](https://learn.microsoft.com/en-us/aspnet/core/security/anti-request-forgery)
and [Data Protection](https://learn.microsoft.com/en-us/aspnet/core/security/data-protection/introduction).
Use [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)
for traceable requirements and the OWASP web and API Top Ten for risk review.
Record version, applicability and missing evidence before claiming coverage.
