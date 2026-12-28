namespace Sdlc.Security.Domain;

// Construct from the stored resource, never from caller-supplied ownership fields.
public sealed record ResourceScope(string Tenant, string Owner, string Permission, bool OwnerOnly = true);

public enum Outcome { Challenge, Forbidden, Granted, Error }

public sealed record SecurityEvent(string CorrelationId, string Permission, Outcome Result);

public interface IAuditSink
{
    Task RecordAsync(SecurityEvent entry, CancellationToken cancellation);
}

public interface INotificationSink
{
    Task NotifyAsync(SecurityEvent entry, CancellationToken cancellation);
}

public interface ISecretEnvelope
{
    string Seal(string tenant, string purpose, string value, TimeSpan lifetime);
    string Open(string tenant, string purpose, string token);
}
