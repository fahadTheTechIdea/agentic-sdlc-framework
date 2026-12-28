#:project ../security/AspNetCore/Sdlc.Security.AspNetCore.csproj
#:sdk Microsoft.NET.Sdk.Web
#:property PublishAot=false
#:property TargetFramework=net10.0
using System.Security.Claims;
using System.Security.Cryptography;
using Microsoft.AspNetCore.DataProtection;
using Sdlc.Security.Data;
using Sdlc.Security.Domain;
using Sdlc.Security.Logic;

var scope = new ResourceScope("east", "42", "invoice.view");
Claim[] claims = [new("sub", "42"), new("tenant_id", "east"), new("permission", "invoice.view")];
var user = new ClaimsPrincipal(new ClaimsIdentity(claims, "app"));
if (!AccessRules.Allows(user, scope)) throw new Exception("Expected grant");
if (AccessRules.Allows(new ClaimsPrincipal(new ClaimsIdentity(claims)), scope)) throw new Exception("Anonymous");
if (AccessRules.Allows(user, scope with { Tenant = "west" })) throw new Exception("Tenant");
if (AccessRules.Allows(user, scope with { Owner = "7" })) throw new Exception("Owner");
if (AccessRules.Allows(user, scope with { Permission = "invoice.edit" })) throw new Exception("Permission");
if (!AccessRules.Allows(user, scope with { OwnerOnly = false, Owner = "7" })) throw new Exception("Shared");
var ambiguous = new ClaimsPrincipal(new ClaimsIdentity([.. claims, new Claim("tenant_id", "west")], "app"));
if (AccessRules.Allows(ambiguous, scope)) throw new Exception("Ambiguous tenant");

var envelope = new SecretEnvelope(new EphemeralDataProtectionProvider());
var token = envelope.Seal("east", "invoice", "value", TimeSpan.FromMinutes(1));
if (envelope.Open("east", "invoice", token) != "value") throw new Exception("Round trip");
foreach (var (tenant, purpose) in new[] { ("west", "invoice"), ("east", "other") })
{
    try
    {
        envelope.Open(tenant, purpose, token);
        throw new Exception("Expected rejection outside original scope");
    }
    catch (CryptographicException)
    {
        Console.WriteLine($"Rejected mismatched {tenant}/{purpose}");
    }
}
