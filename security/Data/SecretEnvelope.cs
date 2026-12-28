using Microsoft.AspNetCore.DataProtection;
using Sdlc.Security.Domain;

namespace Sdlc.Security.Data;

public sealed class SecretEnvelope(IDataProtectionProvider provider) : ISecretEnvelope
{
    private ITimeLimitedDataProtector Protector(string tenant, string purpose)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(tenant);
        ArgumentException.ThrowIfNullOrWhiteSpace(purpose);
        return provider.CreateProtector("Sdlc.Security.v1", tenant, purpose).ToTimeLimitedDataProtector();
    }

    public string Seal(string tenant, string purpose, string value, TimeSpan lifetime)
    {
        if (lifetime <= TimeSpan.Zero) throw new ArgumentOutOfRangeException(nameof(lifetime));
        return Protector(tenant, purpose).Protect(value, lifetime);
    }

    public string Open(string tenant, string purpose, string token) =>
        Protector(tenant, purpose).Unprotect(token);
}
