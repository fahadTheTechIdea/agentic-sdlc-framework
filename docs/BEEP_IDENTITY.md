# Beep IdentityServer integration

Start from the app folder. Ask `$sdlc-beep-identity` in Codex or
`/sdlc-beep-identity` in Claude Code, then describe the platform and task.
The full framework includes instructions. The app must reference its approved
Beep SDK or maintained OIDC library separately. No identity service, client
registration, database or user account is created by installing this skill.

The [registration wizard](BEEP_REGISTRATION.md) maps client IDs, callback
addresses and protected configuration references to both sides for each host.

## Select the client

| Host | Use | Session owner |
| --- | --- | --- |
| ASP.NET Core website, MVC, Razor Pages or server-side Blazor | Beep.Foundation.IdentityServer.Shared | Server cookie and the host's protected session services |
| .NET MAUI Android or iOS | Beep.IdentityServer.Shared.Mobile.Maui | SDK session and platform protected storage |
| Standalone Blazor WebAssembly or JavaScript | Existing server-backed session, or a registered public OIDC client with code and PKCE | Server or browser OIDC library according to the chosen design |
| Desktop or other native client | Registered native client, system browser and code with PKCE | Native OIDC library and OS credential storage |
| API or game backend | Configured access token validation and server policies | Resource server, no interactive sign-in redirect |

Check which user directory the registration actually uses. Separate app
registrations do not prove separate accounts or shared SSO. Verify the
issuer, existing client ID, redirect and post-logout URIs, permitted scopes,
API audience, account directory and allowed providers per environment.
Keep secrets on the confidential server only. Registering an OAuth client is
an administrative task. Registering a person creates an account in a directory.

## Website and server-side Blazor

Reuse the host's configuration and existing database. With the shared SDK
installed, use this pattern in the existing composition root. Replace
AppDbContext with the existing mapped context. Configure the SDK's required
revocation entities using the matching [web SDK guide](https://github.com/The-Tech-Idea/Beep.IdentityServer/blob/e81b8886c32e03364ad3bbd9976d4e2198ad7602/Beep.Foundation.IdentityServer.Shared/README.md).
Use the approved shared distributed cache if that is already the chosen store.

```csharp
builder.AddBeepClientApp(options =>
{
    options.CookieName = ".Orders.Auth";
    options.RequiredConfigurationKeys = ["IdentityServer:ClientSecret"];
});
builder.Services.AddBeepBackchannelLogoutStore<AppDbContext>();
// After builder.Build(), at the host's authentication middleware position
app.UseBeepClientApp();
```

Set the authority and client ID through environment-specific configuration.
Provide the confidential client's secret from the approved secret store.
Do not register duplicate cookie schemes, authentication middleware or
account routes. Do not grant access when the provider is unavailable.
Review signed notice handling through AddBeepIdentityNotices if local user
data or sessions must respond to central deletion and revocation.

| User action | App endpoint | Expected behavior |
| --- | --- | --- |
| Log in | GET `/account/login?returnUrl=%2Forders` | Start the server challenge and return to the local orders page after successful authentication. |
| Register | GET `/account/register?returnUrl=%2Forders` | Request hosted registration with `prompt=create`. Honor confirmation, MFA and cancellation before treating the person as signed in. |
| Confirm logout | GET `/account/logout` | Render the confirmation screen without changing session state. |
| Log out | POST `/account/logout` | Submit a valid antiforgery token and let the SDK clear the session, request revocation and end browser sign-in. |

For example, a Razor view can bind its existing localized labels like this.

```cshtml
<a href="/account/login?returnUrl=%2Forders">@Localizer["Login"]</a>
<a href="/account/register?returnUrl=%2Forders">@Localizer["Register"]</a>
<form method="post" action="/account/logout">
    @Html.AntiForgeryToken()
    <button type="submit">@Localizer["Logout"]</button>
</form>
```

In a Blazor component use a full document navigation for a challenge and
the component antiforgery token for the POST. Never put tokens in a link.
Validate and encode variable return destinations as local paths only.
Register the app's exact HTTPS callbacks. The default sign-in callback is
`/signin-oidc`, post-logout is `/signout-callback-oidc` and the server-to-server
logout receiver is `/account/backchannel-logout`. Confirm any customized paths.
Check circuit revalidation separately from cookie termination.

## .NET MAUI mobile apps

Use the mobile SDK, not the web host package. Confirm the native application
registration and platform link handlers. Register the exact callback for
both successful sign-in and post-logout. Use a distinct client and callback
for each app and environment. The variables below denote validated settings.

```csharp
builder.Services.AddBeepIdentity(options =>
{
    options.Authority = issuer;
    options.ClientId = mobileClientId;
    options.RedirectUri = registeredCallback;
    options.Scopes = ["openid", "profile"];
});
builder.Services.AddHttpClient<OrdersApi>(client => client.BaseAddress = ordersApi)
    .AddBeepIdentityAuthentication();
```

Add the API's required delegated scopes and only the additional approved
scopes the app needs. Use offline_access only for approved refresh behavior.
Attach the handler only to the intended API. Do not pass the bearer to
third-party services. Inject IBeepSignIn into the existing view model.

| Separate UI actions | Call on the injected signIn service |
| --- | --- |
| Browser login | `await signIn.WithBrowserAsync(ct)` |
| Hosted registration | `await signIn.WithRegistrationAsync(ct)` |
| Apple sign-in | Show only when `CanUseApple` is true, then call `await signIn.WithAppleAsync(ct)` |
| Google sign-in | Show only when `CanUseGoogle` is true, then call `await signIn.WithGoogleAsync(ct)` |
| Approved first-party registration | `await signIn.StartRegistrationAsync(email, acceptedTerms, ct)` with the user's actual choice |
| Continue a challenge | `await signIn.ContinueAsync(step, answer, ct)` with the exact pending step and requested answer |
| Logout | `await signIn.SignOutAsync(ct)` |

Check AuthResult.NextStep and continue only the requested journey. Confirm
Succeeded and an adopted session before loading private data. Distinguish
cancellation, refusal, unavailability and reauthentication. Never switch
to another login method silently. Only use first-party steps where the
installed client implements them and the directory permits them.

For Apple confirm the app capability, bundle ID and entitlement. For Google
confirm signing identities and the web OAuth client ID expected as the
server audience in GoogleServerClientId. Let the SDK handle the challenge,
nonce and exchange. Keep verification codes and tokens out of view models,
analytics, URLs generated by the app and logs.

On logout, clear account-specific UI and cached private data. Inspect both
SignOutResult.Browser and Revocation.Succeeded. BrowserSignOut.NotEnded
means browser SSO may still be active. NotNeeded means no browser sign-out
was required. Report unsuccessful revocation independently. Calling only
IBeepIdentitySession.SignOutAsync does not close the browser session.

## Desktop, browser clients and APIs

1. Use the trusted issuer's OIDC metadata and a maintained client. Open
   native authentication in the system browser. Use an approved claimed
   HTTPS callback or registered native redirect. For supported desktop
   loopback callbacks bind only to loopback and use the registered path.
2. Use authorization code with PKCE S256 and library-managed state, nonce,
   issuer and callback checks. For hosted registration use `prompt=create`
   only on a confirmed compatible registration. Never embed a client secret
   or use a web host SDK in a standalone browser client.
3. On logout clear local session state, request applicable revocation and
   initiate provider logout using its advertised end-session endpoint and
   registered return address. Verify each result. An access token may
   remain valid until expiry. See [native apps](https://www.rfc-editor.org/rfc/rfc8252.html),
   [registration](https://openid.net/specs/openid-connect-prompt-create-1_0.html)
   and [OIDC logout](https://openid.net/specs/openid-connect-rpinitiated-1_0.html).
4. APIs validate the access token's issuer, intended audience, lifetime,
   signature and delegated permissions. Never accept an ID token as API
   authorization. Use the configured Beep resource validation or existing
   handler. Verify the application's actual tenant and permission mapping
   before applying [the optional .NET gate](ASPNET_SECURITY.md).
   Return the appropriate 401 or 403. Do not redirect API callers into HTML.

## Deletion, stores and local verification

Describe the difference between removing app data, disconnecting a provider,
signing out and deleting a shared identity. Show affected apps before asking
for confirmation. Confirm the account.delete permission and required recent
sign-in. Use the existing account client, handle reauthentication and surface
ProviderRevocationPending or ProviderConnectionLeft separately from deletion.
Do not delete a shared account to test logout.

Check [Apple](publishing/APPLE_APP_STORE.md) and [Google Play](publishing/GOOGLE_PLAY.md)
for account creation, deletion, equivalent login choices and reviewer access.
Use isolated review accounts and never commit review credentials.

Run only relevant local checks against existing fixtures. Verify a successful
return to the intended page, cancellation, pending registration, a rejected
return destination, denied access, expired sessions, incomplete revocation,
back-channel logout, and switching accounts without stale private data.
Verify localized errors and redacted audit events. Mark device callbacks,
provider configuration and real store acceptance as unverified until observed.

## Beep source baseline

Reviewed revision e81b8886 on 2026-12-28 UTC. These references may require
repository access. Reconcile the installed SDK before implementing.

- [Web endpoints](https://github.com/The-Tech-Idea/Beep.IdentityServer/blob/e81b8886c32e03364ad3bbd9976d4e2198ad7602/Beep.Foundation.IdentityServer.Shared/Extensions/BeepClientEndpoints.cs)
- [MAUI setup](https://github.com/The-Tech-Idea/Beep.IdentityServer/blob/e81b8886c32e03364ad3bbd9976d4e2198ad7602/Beep.IdentityServer.Shared.Mobile.Maui/README.md)
- [Sign-in contract](https://github.com/The-Tech-Idea/Beep.IdentityServer/blob/e81b8886c32e03364ad3bbd9976d4e2198ad7602/Beep.IdentityServer.Shared.Mobile.Maui/SignIn/IBeepSignIn.cs)
- [Native registration and SSO](https://github.com/The-Tech-Idea/Beep.IdentityServer/blob/e81b8886c32e03364ad3bbd9976d4e2198ad7602/docs/mobile-and-sso-integration.md)
