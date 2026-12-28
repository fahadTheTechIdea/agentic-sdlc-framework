"""Build an ASP.NET control plan or reconcile it with local evidence. Never run project code."""
import argparse
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from validate_framework import validate_evidence

ROOT = Path(__file__).resolve().parents[1]
CONTROLS = {
    "identity": "Check the configured authentication handler, session expiry, revocation and MFA policy.",
    "access": "Verify unauthenticated, wrong permission, wrong owner and allowed operations server-side.",
    "input": "Check binding allowlists, output encoding, request limits and parameterized queries.",
    "data": "Verify least privilege, key isolation, rotation, secret sources and protected values.",
    "network": "Check trusted proxies, HTTPS, allowed origins, rate limits and response headers.",
    "events": "Check bounded logs and audit, correlation, redaction and localized failure notifications.",
    "packages": "Review resolved dependency versions using approved offline advisory data.",
    "cookie": "Verify cookie flags, logout, expiry and antiforgery for state changes.",
    "bearer": "Verify issuer, audience, signature validation, lifetime and permitted scopes.",
    "tenant": "Verify tenant scoping on queries, writes, caches, files and background work.",
    "files": "Verify upload limits, allowed content, isolated storage and authorized downloads.",
    "browser": "Verify rendering, browser storage and server authorization independently of UI state.",
}


def detect(project):
    """Inspect a selected project as XML without evaluating MSBuild or accessing secrets."""
    if project.suffix.lower() != ".csproj" or not project.is_file():
        raise ValueError("Select an existing ASP.NET Core .csproj")
    tree = ET.parse(project)
    root = tree.getroot()
    sdk = root.get("Sdk", "").split("/")[0]
    if sdk != "Microsoft.NET.Sdk.Web" and not any(
        x.get("Include") == "Microsoft.AspNetCore.App" for x in tree.iter("FrameworkReference")
    ):
        raise ValueError("No explicit ASP.NET Core SDK or framework reference. Review inherited settings manually.")
    targets = [item.strip() for node in root if node.tag == "PropertyGroup"
               for child in node if child.tag in {"TargetFramework", "TargetFrameworks"}
               for item in (child.text or "").split(";")]
    if not targets or not all(re.fullmatch(r"net[0-9]+[.][0-9]+(?:-[A-Za-z0-9.]+)?", v) for v in targets):
        raise ValueError("Review unresolved target frameworks manually")
    return targets


def plan(project, environment, authentication, features):
    targets = detect(project)
    if environment not in {"development", "test", "production"}:
        raise ValueError("Confirm the actual target environment")
    if authentication not in {"cookie", "bearer", "both"}:
        raise ValueError("Select cookie, bearer or both after inspecting the host")
    selected = {"identity", "access", "input", "data", "network", "events", "packages"}
    selected.update({"cookie", "bearer"} if authentication == "both" else {authentication})
    selected.update(features)
    if not set(features) <= {"browser", "tenant", "files"}:
        raise ValueError("Unsupported feature")
    return {"project": project.name, "targets": targets, "environment": environment,
            "controls": {k: v for k, v in CONTROLS.items() if k in selected}}


def template(profile):
    """Create one unexecuted evidence record per selected control."""
    return {"framework_version": (ROOT / "VERSION").read_text(encoding="utf-8").strip(),
            "checks": [{"id": "SEC-" + key.upper(), "claim": claim, "status": "not_run",
                        "scope": profile["project"], "environment": profile["environment"],
                        "limitations": ["No local evidence recorded yet."]}
                       for key, claim in profile["controls"].items()]}


def report(profile, evidence, revision):
    """Only credit matching records, never execute evidence commands or print their content."""
    data = validate_evidence(evidence, (ROOT / "VERSION").read_text(encoding="utf-8").strip())
    records = {item["id"]: item for item in data["checks"]}
    results = {}
    for control, claim in profile["controls"].items():
        key = "SEC-" + control.upper()
        item = records.get(key)
        if not item or item["status"] == "not_run":
            results[key] = "not_run"
        elif (item["environment"] != profile["environment"] or item["revision"] != revision
              or item["scope"] != profile["project"] or item["claim"] != claim):
            results[key] = "out_of_scope"
        elif item["status"] == "verified" and (item["limitations"] or
                not (evidence.parent / item["output"]).stat().st_size):
            results[key] = "incomplete"
        else:
            results[key] = item["status"]
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["detect", "plan", "template", "report", "verify"])
    parser.add_argument("project", type=Path)
    parser.add_argument("--environment", choices=["development", "test", "production"])
    parser.add_argument("--auth", choices=["cookie", "bearer", "both"])
    parser.add_argument("--feature", action="append", default=[], choices=["tenant", "files", "browser"])
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--revision")
    args = parser.parse_args()
    try:
        if args.mode == "detect":
            print(json.dumps({"project": args.project.name, "targets": detect(args.project)}))
            return 0
        profile = plan(args.project, args.environment, args.auth, args.feature)
        if args.mode == "template":
            print(json.dumps(template(profile), indent=2))
            return 0
        if args.mode in {"report", "verify"}:
            if not args.evidence or not re.fullmatch("[0-9a-f]{40}", args.revision or ""):
                parser.error("provide --evidence and the assessed --revision (40 lowercase hex digits)")
            profile["results"] = report(profile, args.evidence, args.revision)
        print(json.dumps(profile, indent=2))
        return int(args.mode == "verify" and any(v != "verified" for v in profile["results"].values()))
    except (OSError, ValueError, ET.ParseError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
