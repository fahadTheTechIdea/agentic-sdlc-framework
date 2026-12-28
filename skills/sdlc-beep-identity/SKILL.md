---
name: sdlc-beep-identity
description: Integrate or review Beep IdentityServer login, user registration, logout, session handling and account deletion for ASP.NET Core websites, Blazor, APIs, MAUI, native mobile and desktop apps.
---

# Beep IdentityServer

Apply the [shared rules](../../core/GLOBAL_INSTRUCTIONS.md) and the user's current
scope. Consult [the integration guide](../../docs/BEEP_IDENTITY.md) for the
verified SDK calls and examples. Keep provider access, app registration and
store submissions outside the task unless explicitly requested.

Use the [registration wizard](../../docs/BEEP_REGISTRATION.md) automatically
when planning or changing identity. Read existing L05 decisions. Infer only
settings supported by project evidence and fill public inputs for the user.
Never ask for credential values. Produce both configuration sheets when
needed and stop before external changes. Do not rerun setup for unrelated work.

1. Identify the actual host, SDK revision, environment, existing sign-in code,
   identity directory, application registration and trusted callbacks. Distinguish
   registering a person from provisioning an OAuth client. Reuse the current
   application, account store and services. Never copy credentials or assume
   a production authority. If a required setting is unknown, name it and keep
   unrelated work moving.
2. For web, inspect AddBeepClientApp, durable back-channel state and
   UseBeepClientApp. Use the host's login and registration routes with a local
   destination. Require antiforgery on the logout POST. A GET only confirms.
3. For MAUI, use AddBeepIdentity and IBeepSignIn. Offer only available methods.
   Deliberately choose browser, supported native provider or configured first-party
   steps. Preserve confirmation and MFA steps. Never change the method after
   a failure. Distinguish local sign-out, token revocation and browser completion.
4. For other native clients use a maintained OIDC client, system browser,
   authorization code and PKCE. For browser-only clients prefer an existing
   server host. Authorize API operations server-side. Preserve tenant boundaries
   and verify actual claim mappings before connecting the ASP.NET security kit.
5. Keep presentation localized and separate from shared logic. Route safe
   correlated events through bounded logging, audit and notification services.
   Never record credentials, callback query strings, tokens or verification codes.
6. For release work check the actual providers, reviewer access and deletion
   scope against the [Apple](../../docs/publishing/APPLE_APP_STORE.md) and
   [Google](../../docs/publishing/GOOGLE_PLAY.md) profiles. Never delete a
   shared identity as a side effect of signing out.
7. Run focused local checks for the changed paths. Report each host's confirmed
   configuration, pending decisions, test results and device or provider gaps.
   Use the user's requested deliverable. A review does not authorize edits.
