using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.DependencyInjection;
using Sdlc.Security.Domain;

namespace Sdlc.Security.AspNetCore;

public static class ProtectedEndpoints
{
    // The loader uses the application's existing repository and trusted operation metadata.
    public static RouteHandlerBuilder RequireSdlcAccess(this RouteHandlerBuilder endpoint,
        string scheme, string ratePolicy, Func<HttpContext, ValueTask<ResourceScope>> loadScope)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(scheme);
        ArgumentException.ThrowIfNullOrWhiteSpace(ratePolicy);
        ArgumentNullException.ThrowIfNull(loadScope);
        endpoint.RequireAuthorization(policy =>
            policy.AddAuthenticationSchemes(scheme).RequireAuthenticatedUser());
        endpoint.RequireRateLimiting(ratePolicy);
        return endpoint.AddEndpointFilter(async (invocation, next) =>
        {
            var http = invocation.HttpContext;
            var gate = http.RequestServices.GetRequiredService<SecurityGate>();
            var scope = await loadScope(http);
            var result = await gate.CheckAsync(http, scheme, scope, http.RequestAborted);
            return result switch
            {
                Outcome.Granted => await next(invocation),
                Outcome.Challenge => Results.Challenge(authenticationSchemes: [scheme]),
                Outcome.Forbidden => Results.Forbid(authenticationSchemes: [scheme]),
                _ => throw new InvalidOperationException("Unresolved authorization decision")
            };
        });
    }

    public static RouteHandlerBuilder RequireFormProtection(this RouteHandlerBuilder endpoint,
        long maxBytes)
    {
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(maxBytes);
        endpoint.WithMetadata(new Microsoft.AspNetCore.Mvc.RequestSizeLimitAttribute(maxBytes));
        return endpoint.AddEndpointFilter(async (invocation, next) =>
        {
            var http = invocation.HttpContext;
            var antiforgery = http.RequestServices.GetRequiredService<Microsoft.AspNetCore.Antiforgery.IAntiforgery>();
            await antiforgery.ValidateRequestAsync(http);
            return await next(invocation);
        });
    }
}
