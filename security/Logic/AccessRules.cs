using System.Security.Claims;
using Sdlc.Security.Domain;

namespace Sdlc.Security.Logic;

public static class AccessRules
{
    // The configured authentication handler validates the issuer and normalizes claim names.
    public static bool Allows(ClaimsPrincipal principal, ResourceScope resource)
    {
        var identities = principal.Identities.Where(i => i.IsAuthenticated).ToArray();
        if (identities.Length != 1 || string.IsNullOrWhiteSpace(resource.Tenant)
            || string.IsNullOrWhiteSpace(resource.Permission)) return false;

        var identity = identities[0];
        var subjects = identity.FindAll("sub").ToArray();
        var tenants = identity.FindAll("tenant_id").ToArray();
        return subjects.Length == 1 && !string.IsNullOrWhiteSpace(subjects[0].Value)
            && tenants.Length == 1 && tenants[0].Value == resource.Tenant
            && (!resource.OwnerOnly || subjects[0].Value == resource.Owner)
            && identity.FindAll("permission").Any(c => c.Value == resource.Permission);
    }
}
