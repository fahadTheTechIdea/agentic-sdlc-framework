using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Logging;
using Sdlc.Security.Data;
using Sdlc.Security.Domain;
using Sdlc.Security.Logic;

namespace Sdlc.Security.AspNetCore;

public static class SecurityRegistration
{
    public static IServiceCollection AddSdlcSecurity<TAudit, TNotify>(this IServiceCollection services)
        where TAudit : class, IAuditSink
        where TNotify : class, INotificationSink
    {
        services.AddScoped<IAuditSink, TAudit>();
        services.AddScoped<INotificationSink, TNotify>();
        services.AddScoped<ISecretEnvelope, SecretEnvelope>();
        services.AddScoped<SecurityGate>();
        return services;
    }
}

public sealed class SecurityGate(IAuditSink audit, INotificationSink notifications, ILogger<SecurityGate> log)
{
    public async Task<Outcome> CheckAsync(HttpContext context, string scheme, ResourceScope resource,
        CancellationToken cancellation)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(scheme);
        var entry = new SecurityEvent(context.TraceIdentifier, resource.Permission, Outcome.Error);
        try
        {
            var result = await context.AuthenticateAsync(scheme);
            if (result.Failure is not null)
                log.LogWarning("Authentication rejected {Correlation} {FailureType}",
                    entry.CorrelationId, result.Failure.GetType().Name);
            var outcome = !result.Succeeded ? Outcome.Challenge
                : AccessRules.Allows(result.Principal!, resource) ? Outcome.Granted : Outcome.Forbidden;
            entry = entry with { Result = outcome };
        }
        catch (Exception error)
        {
            log.LogError("Security evaluation failed {Correlation} {ErrorType}",
                entry.CorrelationId, error.GetType().Name);
            try
            {
                await RecordAsync(entry, cancellation);
            }
            catch (Exception reporting)
            {
                throw new AggregateException(error, reporting);
            }
            throw;
        }

        await RecordAsync(entry, cancellation);
        return entry.Result;
    }

    private async Task RecordAsync(SecurityEvent entry, CancellationToken cancellation)
    {
        try
        {
            await audit.RecordAsync(entry, cancellation);
            log.LogInformation("Authorization {Result} {Permission} {Correlation}",
                entry.Result, entry.Permission, entry.CorrelationId);
            if (entry.Result != Outcome.Granted)
                await notifications.NotifyAsync(entry, cancellation);
        }
        catch (Exception error)
        {
            log.LogError("Security reporting failed {Correlation} {ErrorType}",
                entry.CorrelationId, error.GetType().Name);
            throw;
        }
    }
}
