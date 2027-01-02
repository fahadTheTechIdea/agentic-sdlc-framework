# Validation contract

Run the three commands in README. Python 3.11+ and its standard library suffice.
The manifest `framework.json` pins the baseline version, required files and
canonical skill list. Use forward slashes and exact spelling relative to the
installation root. Manifest and profile archive checks reject empty or dot
components, Windows device names, file and directory conflicts, and names
that collide under case folding or Unicode normalization. The root file
`receipt.json` is reserved for machine installation metadata.
Validator failures exit 1 with readable diagnostics;
successful structural checks exit 0.

Checks include required nonempty files, version agreement, registered skills,
simple `name`/`description` frontmatter, generated adapter parity and local
Markdown links and images. The validator accepts inline destinations such
as `[label](relative/path)`, quoted titles, angle brackets around paths with
spaces and single-line reference definitions such as `[id]: ../README.md`.
It checks URL-encoded paths and ignores fragments. Each directory in a link
must exist with the exact spelling before a parent step can leave it.
Document links may navigate between folders inside the installation.
Manifest entries, wizard blueprints and evidence outputs require direct
relative names without empty or dot components. In installed Markdown,
Python command examples that invoke framework scripts are checked against
the release inventory, including inline and fenced examples. Use `scripts/`
from the framework root or `"KIT/scripts/..."` from an active project. It does not check HTML,
multiline definitions, undefined reference labels, remote availability or
heading anchors. Links in fenced code are ignored. In core documents and canonical skill guides, inline code that
names a framework file is checked against the managed release inventory.
Application class and model maps remain project outputs. A local link in
a managed document must also resolve within the packaged file list, even
when a matching file exists elsewhere in the source checkout.

Resolve local links from the document containing the link. Manifest entries
and wizard blueprints start at the framework directory containing
`framework.json`. Evidence outputs start at the directory containing the
record. Use forward slashes and match the spelling of each folder and file
exactly, including case. Drive paths, file URIs, network shares, home-folder
shortcuts and redirected files fail validation. Relative links such as
`../README.md` are valid when their destination stays inside the installation.
HTTP, HTTPS and mail links are external and are never fetched by this check.

## Optional records

Relative `--evidence` and `--raci` arguments start at the selected framework
root, which defaults to the installation containing the validator. Use
`--root` to select another installation or project pin. For a project record
outside that root, pass its absolute path at invocation time. The validator
does not save that path or search the caller's working directory.

```text
python scripts/validate_framework.py --evidence templates/EVIDENCE.json --raci templates/RACI.json
```

Evidence JSON: object with `framework_version` and nonempty `checks` array.
Each check needs unique `id`, nonempty `claim`, `status`, and string-list
`limitations`. Executed checks require full 40-character revision SHA, zoned
ISO timestamp, nonempty environment/scope/command, integer exit code and an
existing output file relative to the record's directory. `verified` requires
zero; `failed` requires nonzero. `not_run` requires a limitation. Commands are
data and are never executed by this validator. Output paths cannot escape the
record directory. Store the JSON at the intended project evidence root.

RACI JSON: `roles` is a nonempty map from role ID to `{kind, name}`; kind is
`human`, `role`, or `agent`. `assignments` is a nonempty list with unique `id`,
nonempty `deliverable`, and `R`, `A`, `C`, `I` arrays of registered role IDs.
Each row requires at least one R and exactly one A; the A cannot be an agent.
One person/role can have multiple responsibility types. No real identity,
organizational authority, consent or approval is authenticated by this check.

The regression suite mutates disposable copies to exercise rejection behavior.
It also checks installer preview, preservation, collision handling and generated
adapter drift. Static and local checks do not prove live host discovery, model
behavior, application quality, production safety or elimination of hallucinations.

The validator also checks [the agent case inventory](../evals/cases.json): unique
case IDs, safe relative fixture paths, protected tests, editable-file scope, expected
outcomes and human rubric presence. [The evaluation guide](../evals/README.md)
explains prepare/grade commands. The regression suite tests both accepted and
rejected synthetic submissions, including deleted/weakened tests, changed user
work, untrusted-payload artifacts, false completion and cancellation behavior.
This validates evaluation tooling, not live agent compliance. No models are
launched by the grader or CI. Application scans, access tests, recovery drills,
browser/device/provider checks and operational objectives must be verified in
their actual projects through [assurance records](../templates/ASSURANCE.md).

Publishing profiles are dated research documents, not executable compliance tests.
The framework validates their presence/links and skill/template integration only;
it does not query live store policy, accounts, signing, testers, native-library
compatibility, review approvals or release state. Apply
[publishing policy](../core/PUBLISHING_REQUIREMENTS.md) and record actual evidence
in [publishing readiness](../templates/PUBLISHING_READINESS.md). Static checks or
author wording scenarios cannot establish live agent/store behavior.

The [setup conversation](PROJECT_SETUP.md) and
[technology verification policy](../core/TECHNOLOGY_FRESHNESS.md) are maintained
procedures. Presence and link checks do not execute a setup conversation or inspect
live version support. The validator now also checks the wizard catalog's profile
identities, layer coverage, references/cycles, conditions and output bindings.
The technology review template records scoped evidence; it is not an automated
all-stack compatibility check. Per-machine host discovery must be recorded
separately from actual agent behavior and project acceptance.

The validator also checks that the four [review-cycle starter records](../templates/review-cycle/cycle.json)
match the field contract in `scripts/review_cycle.py`. Review-cycle tests drive the
real gate and CLI with synthetic records: waiting for every lane, the round cap,
approver limits, human decisions, no overwrite and record tampering. They do not
establish that a live agent followed the procedure or that reviewers were
independent. See [the guide](REVIEW_CYCLE.md).

Wizard regression tests execute the actual engine/CLI for preview, persistence,
resume, conditional branches, invalidation, profile changes, conflicts, export and
failure paths. They do not establish live model behavior, current version support,
every possible tree, application builds or actual device/store acceptance.
See [runtime behavior and limits](WIZARD.md).
