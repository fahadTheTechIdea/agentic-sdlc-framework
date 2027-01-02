# Class and function map

## install.ps1

- `install.ps1:15` | function | `Resolve-SdlcProfilePath` | Require a fully qualified drive or share path before staging profile writes.
- `install.ps1:39` | function | `Get-SdlcBytesHash` | Compute a SHA-256 digest for staged files and archive bytes in memory.
- `install.ps1:45` | function | `Get-SdlcRuntimePackage` | Select the pinned CPython download and destination for the native Windows architecture.
- `install.ps1:65` | function | `Assert-SdlcRuntimeAccess` | Check ownership and reject untrusted runtime write permissions.
- `install.ps1:80` | function | `Install-SdlcRuntime` | Verify and extract the private Python package or check an existing installation.
- `install.ps1:127` | function | `Invoke-SdlcMachineInstall` | Verify the framework archive and launch the managed installer with its own interpreter.
- `install.ps1:164` | function | `Assert-SdlcDirectory` | Reject redirected installation directories.
- `install.ps1:173` | function | `Get-SdlcHash` | Calculate the SHA-256 of an installed file.
- `install.ps1:176` | function | `Add-SdlcWrite` | Stage a reversible file write.
- `install.ps1:186` | function | `Set-SdlcProfileFile` | Publish a complete profile file or undo a matching installer write without overwriting detected edits.

## install.sh

- `install.sh:6` | function | `fail` | Report an installation error and exit.
- `install.sh:7` | function | `directory` | Check that a destination is absolute and unlinked.
- `install.sh:49` | function | `native_path` | Convert Git Bash paths for Windows Python and keep Linux and macOS paths unchanged.
- `install.sh:56` | function | `host_path` | Resolve the selected host directory.
- `install.sh:70` | function | `profile_update` | Run a staged profile commit or rollback while holding the shell installation lock.
- `install.sh:73` | function | `cleanup` | Roll back incomplete changes and release the install lock.

## scripts/adopt.py

- `scripts/adopt.py:11` | function | `integration_text` | Build the project instruction snippet.
- `scripts/adopt.py:28` | function | `plan` | Build a release-only project snapshot and preflight both host adapters.
- `scripts/adopt.py:69` | function | `install` | Write a planned snapshot without overwriting files.
- `scripts/adopt.py:78` | function | `main` | Preview or apply adoption from the CLI.

## scripts/agent_eval.py

- `scripts/agent_eval.py:16` | function | `relative_path` | Validate fixture-relative paths.
- `scripts/agent_eval.py:21` | function | `load_cases` | Parse and validate the scenario catalog.
- `scripts/agent_eval.py:63` | function | `prepare` | Create a fresh evaluation workspace.
- `scripts/agent_eval.py:79` | function | `grade` | Check protected files and run the scenario tests.
- `scripts/agent_eval.py:151` | function | `main` | List, prepare or grade scenarios.

## scripts/aspnet_security.py

- `scripts/aspnet_security.py:27` | function | `detect` | Read explicit ASP.NET references and target frameworks without evaluating MSBuild.
- `scripts/aspnet_security.py:46` | function | `plan` | Select security controls for the confirmed host profile.
- `scripts/aspnet_security.py:61` | function | `template` | Prepare unexecuted evidence entries for selected controls.
- `scripts/aspnet_security.py:70` | function | `report` | Reconcile security evidence with the target revision and environment.
- `scripts/aspnet_security.py:91` | function | `main` | Run local ASP.NET inventory, planning or evidence checks.

## scripts/beep_registration.py

- `scripts/beep_registration.py:13` | function | `check` | Reject invalid registration inputs without logging their contents.
- `scripts/beep_registration.py:18` | function | `validate_address` | Validate issuer, browser origin and native redirect addresses.
- `scripts/beep_registration.py:40` | function | `fields` | Select public registration fields for a client or resource.
- `scripts/beep_registration.py:76` | function | `validate_item` | Reject missing, inappropriate or unexpected settings for each client type.
- `scripts/beep_registration.py:114` | function | `validate_identity` | Check the identity decision and registration list.
- `scripts/beep_registration.py:126` | function | `registration` | Build paired provider and application configuration with protected references.
- `scripts/beep_registration.py:186` | function | `collect` | Check client, callback and resource uniqueness across all deliverables.
- `scripts/beep_registration.py:213` | function | `interview` | Collect public client decisions without requesting private credentials.

## scripts/benchmark.py

- `scripts/benchmark.py:10` | function | `matrix` | Enumerate baseline and candidate trials.
- `scripts/benchmark.py:23` | function | `summarize` | Validate paired results and report blockers.
- `scripts/benchmark.py:25` | function | `summarize.key` | Identify a unique trial.

## scripts/check_codex.py

- `scripts/check_codex.py:18` | function | `inventory` | Query enabled skills from the Codex app server.
- `scripts/check_codex.py:22` | function | `inventory.read` | Queue responses from the CLI.
- `scripts/check_codex.py:29` | function | `inventory.request` | Match a JSON request with its response.
- `scripts/check_codex.py:67` | function | `main` | Test skill discovery and removal in temporary profiles.

## scripts/code_map.py

- `scripts/code_map.py:8` | function | `python_symbols` | Parse Python declarations and locations.
- `scripts/code_map.py:9` | function | `python_symbols.walk` | Qualify nested classes, methods and functions.
- `scripts/code_map.py:22` | function | `shell_symbols` | Identify named installer functions.
- `scripts/code_map.py:30` | function | `security_symbols` | Index named C# types and methods following the security kit conventions.
- `scripts/code_map.py:47` | function | `inventory` | Enumerate framework declarations using registered parsers.
- `scripts/code_map.py:60` | function | `check_map` | Compare source locations and names with documented entries.

## scripts/configure_hooks.py

- `scripts/configure_hooks.py:15` | function | `system_shell` | Resolve the Windows system PowerShell executable independently of PATH.
- `scripts/configure_hooks.py:24` | function | `guard_command` | Identify framework guard paths across slash styles and letter cases.
- `scripts/configure_hooks.py:28` | function | `hook_argument` | Quote one hook argument for POSIX shells or Windows PowerShell.
- `scripts/configure_hooks.py:36` | function | `render_command` | Serialize native hook arguments for the selected release and runtime.
- `scripts/configure_hooks.py:49` | function | `command` | Construct the absolute, isolated Python hook command for the installed host.
- `scripts/configure_hooks.py:55` | function | `prior_user_kit` | Verify a saved user hook by reconstruction without executing its command.
- `scripts/configure_hooks.py:78` | function | `merge` | Preserve existing settings and replace matching managed hook groups.
- `scripts/configure_hooks.py:124` | function | `refresh` | Keep verified managed hook paths when refreshing an account without elevation.
- `scripts/configure_hooks.py:139` | function | `main` | Stage an updated host settings file without modifying the original.

## scripts/install_orch.py

- `scripts/install_orch.py:15` | function | `digest` | Fingerprint skill bytes.
- `scripts/install_orch.py:19` | function | `preference` | Locate the optional personal rules file.
- `scripts/install_orch.py:27` | function | `standalone` | Read and validate the self-contained skill.
- `scripts/install_orch.py:40` | function | `safe` | Reject redirected user paths.
- `scripts/install_orch.py:48` | function | `replace` | Atomically update or remove a managed file.
- `scripts/install_orch.py:62` | function | `read` | Read a file if present.
- `scripts/install_orch.py:66` | function | `comparison_path` | Match extended Windows drive and share names without altering native file access.
- `scripts/install_orch.py:80` | function | `profile_key` | Compare host profile roots after resolving aliases and platform spelling differences.
- `scripts/install_orch.py:88` | function | `register` | Plan or apply installation, rollback, removal or checks.
- `scripts/install_orch.py:179` | function | `main` | Dispatch the per-user installer CLI.

## scripts/managed_bootstrap.py

- `scripts/managed_bootstrap.py:14` | function | `extract_release` | Verify the approved archive in memory and extract it into protected staging.

## scripts/managed_hooks.py

- `scripts/managed_hooks.py:26` | function | `policy_path` | Resolve the system Codex directory for a supported operating system.
- `scripts/managed_hooks.py:33` | function | `system_directory` | Locate ProgramData through Windows or select the Unix system root.
- `scripts/managed_hooks.py:43` | function | `unix_runtime` | Check ownership and write access along the resolved Unix interpreter path before elevation.
- `scripts/managed_hooks.py:55` | function | `runtime_digest` | Hash every file name and file in the dedicated Windows runtime and reject links.
- `scripts/managed_hooks.py:68` | function | `require_windows_runtime` | Limit Windows activation and rollback to dedicated framework interpreters.
- `scripts/managed_hooks.py:78` | function | `protect` | Validate administrative access and ownership of machine paths.
- `scripts/managed_hooks.py:125` | function | `release_files` | Select manifest files and skill procedures for installation.
- `scripts/managed_hooks.py:137` | function | `payload` | Digest the contents of release files after checking exact relative paths.
- `scripts/managed_hooks.py:145` | function | `verify_tree` | Reject redirected, unexpected, hard-linked or missing entries in an installed release.
- `scripts/managed_hooks.py:155` | function | `check_entries` | Check release paths before descent and compare installed regular files with the expected inventory.
- `scripts/managed_hooks.py:181` | function | `check_profile` | Validate the staged manifest and compare any existing profile release before committing settings.
- `scripts/managed_hooks.py:197` | function | `release` | Verify a machine receipt and reconstruct its exact command group.
- `scripts/managed_hooks.py:213` | function | `active` | Validate the five registered groups and identify their installed release.
- `scripts/managed_hooks.py:242` | function | `stage` | Copy and verify a versioned machine payload before activation.
- `scripts/managed_hooks.py:278` | function | `publish` | Replace the policy atomically after checking for concurrent edits.
- `scripts/managed_hooks.py:298` | function | `discard` | Remove verified files belonging to a retired deployment.
- `scripts/managed_hooks.py:313` | function | `deploy` | Serialize machine installation, rollback and removal.
- `scripts/managed_hooks.py:376` | function | `client_hooks` | Query the local Codex hook inventory without starting a conversation.
- `scripts/managed_hooks.py:411` | function | `verify_start` | Validate selected settings and run the installed guard in a disposable session.
- `scripts/managed_hooks.py:447` | function | `verify_client` | Verify managed trust, event coverage and command identity in the Codex client.
- `scripts/managed_hooks.py:468` | function | `main` | Dispatch administrative changes or inspect the system configuration.

## scripts/parsers/CSharpMap.cs

- `scripts/parsers/CSharpMap.cs:9` | class | `CSharpMap` | Read C# declaration batches using SDK Roslyn syntax trees.
- `scripts/parsers/CSharpMap.cs:11` | method | `CSharpMap.Signature` | Identify overloads by parameter modifiers and types.
- `scripts/parsers/CSharpMap.cs:17` | method | `CSharpMap.Name` | Qualify declarations and explicit implementations.
- `scripts/parsers/CSharpMap.cs:35` | method | `CSharpMap.Kind` | Classify type and callable declarations.
- `scripts/parsers/CSharpMap.cs:52` | method | `CSharpMap.Main` | Parse input and return declaration locations without running project code.

## scripts/parsers/script_map.cjs

- `scripts/parsers/script_map.cjs:13` | function | `label` | Resolve JavaScript and TypeScript declaration names.
- `scripts/parsers/script_map.cjs:20` | function | `visit` | Walk Babel declarations and their lexical scopes.

## scripts/profile_install.py

- `scripts/profile_install.py:12` | function | `profile_changes` | Pair each selected host file and receipt with its original bytes, staged content and completion marker.
- `scripts/profile_install.py:31` | function | `write_profile_file` | Publish an individual staged profile file and record a successful change.
- `scripts/profile_install.py:53` | function | `rollback_profile` | Reverse completed writes in order and preserve user edits and existing directories.
- `scripts/profile_install.py:72` | function | `main` | Apply or reverse profile changes for the selected shell installer targets.

## scripts/project_map.py

- `scripts/project_map.py:26` | function | `invoke` | Run an isolated local parser process with bounded execution.
- `scripts/project_map.py:39` | function | `executable` | Locate the language runtime on the host PATH.
- `scripts/project_map.py:48` | function | `csharp` | Compile and run the SDK Roslyn scanner in disposable storage.
- `scripts/project_map.py:74` | function | `javascript` | Verify the bundled Babel parser and parse a script batch.
- `scripts/project_map.py:83` | class | `InvalidSources` | Identify parser-confirmed syntax errors by project-relative file.
- `scripts/project_map.py:87` | function | `declarations` | Group supported sources for static parsing.
- `scripts/project_map.py:110` | function | `description` | Build an initial short label from a qualified identifier.
- `scripts/project_map.py:123` | function | `row_key` | Fingerprint structural entries independently of their descriptions.
- `scripts/project_map.py:127` | function | `saved_sections` | Read managed sections while preserving reviewed descriptions.
- `scripts/project_map.py:151` | function | `render` | Refresh changed declarations and reconcile additions, moves and deletions.
- `scripts/project_map.py:194` | function | `map_destination` | Resolve the authoritative Markdown inventory from discovered maps and tracker links.
- `scripts/project_map.py:223` | function | `synchronize` | Verify or atomically update the project inventory.
- `scripts/project_map.py:251` | function | `main` | Check or synchronize a project map for local diagnostics.

## scripts/project_wizard.py

- `scripts/project_wizard.py:18` | function | `choose_profile` | Select a project family and profile.
- `scripts/project_wizard.py:37` | function | `parse_input` | Convert user input to typed wizard choices.
- `scripts/project_wizard.py:39` | function | `parse_input.selection` | Resolve a single choice by number or label.
- `scripts/project_wizard.py:51` | function | `interactive` | Guide a resumable interview and save answers.
- `scripts/project_wizard.py:114` | function | `parser` | Declare wizard commands and arguments.
- `scripts/project_wizard.py:160` | function | `main` | Run the selected wizard operation.

## scripts/review_cycle.py

- `scripts/review_cycle.py:49` | function | `exact` | Check exact record fields.
- `scripts/review_cycle.py:58` | function | `text_list` | Validate lists of strings.
- `scripts/review_cycle.py:63` | function | `whole` | Check integer constraints.
- `scripts/review_cycle.py:67` | function | `check_cycle` | Validate review cycle configuration.
- `scripts/review_cycle.py:86` | function | `exact_ident` | Check participant identifiers.
- `scripts/review_cycle.py:91` | function | `check_person` | Validate a participant record.
- `scripts/review_cycle.py:98` | function | `check_report` | Check lane report shape and verdict.
- `scripts/review_cycle.py:127` | function | `exact_finding` | Validate an individual review finding.
- `scripts/review_cycle.py:136` | function | `check_approval` | Validate approver recommendations.
- `scripts/review_cycle.py:153` | function | `check_decision` | Check human decisions and authority.
- `scripts/review_cycle.py:170` | function | `read_record` | Read an individual review record.
- `scripts/review_cycle.py:175` | function | `load` | Load a cycle and related records.
- `scripts/review_cycle.py:214` | function | `round_revision` | Identify a round's revision.
- `scripts/review_cycle.py:220` | function | `lanes_clear` | Determine whether all required lanes passed.
- `scripts/review_cycle.py:227` | function | `findings_of` | Gather findings for a review round.
- `scripts/review_cycle.py:231` | function | `pre_human_state` | Compute review state before human intervention.
- `scripts/review_cycle.py:261` | function | `evaluate` | Evaluate the complete review gate.
- `scripts/review_cycle.py:308` | function | `check_delivery` | Verify delivery eligibility on a specific revision.
- `scripts/review_cycle.py:319` | function | `write_new` | Create a record without overwriting history.
- `scripts/review_cycle.py:331` | function | `current_status` | Read and evaluate an existing cycle.
- `scripts/review_cycle.py:336` | function | `init_cycle` | Create a new review cycle.
- `scripts/review_cycle.py:349` | function | `add_report` | Record one lane verdict.
- `scripts/review_cycle.py:364` | function | `add_approval` | Record the approver recommendation.
- `scripts/review_cycle.py:377` | function | `add_decision` | Record an accountable human decision.
- `scripts/review_cycle.py:390` | function | `render` | Format review status.
- `scripts/review_cycle.py:408` | function | `starter_files` | Validate starter review records.
- `scripts/review_cycle.py:419` | function | `parser` | Declare review CLI options.
- `scripts/review_cycle.py:456` | function | `main` | Dispatch review operations.

## scripts/sdlc_guard.py

- `scripts/sdlc_guard.py:31` | function | `context` | Return event-specific host context without raw project data.
- `scripts/sdlc_guard.py:35` | function | `instructions` | Resolve skills and compose design and verification guidance.
- `scripts/sdlc_guard.py:130` | function | `state_key` | Isolate stored project and session metadata by identifier.
- `scripts/sdlc_guard.py:134` | function | `save` | Persist bounded assessment data through the shared atomic writer.
- `scripts/sdlc_guard.py:139` | function | `graphics_decision` | Keep only recognized automatic graphics priorities and exclusions for a scene.
- `scripts/sdlc_guard.py:145` | function | `history` | Read previous project routing hints from the allowlist.
- `scripts/sdlc_guard.py:184` | function | `automatic_map` | Apply project map synchronization at authorized lifecycle events.
- `scripts/sdlc_guard.py:211` | function | `evaluate` | Compare changed sources and current test observations for completion.
- `scripts/sdlc_guard.py:289` | function | `project_key` | Share project identity between hook events, inspection and reports.
- `scripts/sdlc_guard.py:294` | function | `relative_asset_target` | Match native asset edit paths under the reported and resolved workspace roots.
- `scripts/sdlc_guard.py:305` | function | `process` | Handle lifecycle events and enforce local tool and completion checks.
- `scripts/sdlc_guard.py:571` | function | `main` | Dispatch hook input or preview and report commands.

## scripts/sdlc_policy.py

- `scripts/sdlc_policy.py:73` | function | `source_path` | Classify code, model exports, Blender sources, Godot scenes, UID files and model or texture import settings.
- `scripts/sdlc_policy.py:79` | function | `godot_project` | Recognize a regular project.godot marker without following redirects.
- `scripts/sdlc_policy.py:84` | function | `specialist_skills` | Resolve shared specialist skill IDs from detected areas on prompts and edits.
- `scripts/sdlc_policy.py:90` | function | `signals` | Extract supported topic names without retaining user text.
- `scripts/sdlc_policy.py:123` | function | `graphics_choices` | Separate visual cues from named effect controls and resolve coordinated lists.
- `scripts/sdlc_policy.py:160` | function | `asset_topics` | Resolve visual goals, project evidence and explicit Blender or Godot scope before selecting intent.
- `scripts/sdlc_policy.py:245` | function | `route` | Classify user intent and select applicable skills and scope.
- `scripts/sdlc_policy.py:500` | function | `landmarks` | Summarize project layer and service path hints.
- `scripts/sdlc_policy.py:507` | function | `tracker_rows` | Fingerprint map review entries without recording tracker text.
- `scripts/sdlc_policy.py:518` | function | `tracker_links` | Extract tracker links for planning and map resolution including bracketed destinations.
- `scripts/sdlc_policy.py:524` | function | `linked_document` | Resolve a bounded project-local Markdown link without following redirects.
- `scripts/sdlc_policy.py:546` | function | `reviewed_design` | Check distinct project documents and the recorded review decision before code.
- `scripts/sdlc_policy.py:566` | function | `planning_check` | Require current tracker evidence and a plan for scoped changes.
- `scripts/sdlc_policy.py:596` | function | `gltf_dependencies` | Decode bounded glTF manifests into local buffer and image names without opening URI targets.
- `scripts/sdlc_policy.py:650` | function | `asset_path_key` | Compare case and Unicode variants for review without replacing asset references.
- `scripts/sdlc_policy.py:655` | function | `validate_portable_paths` | Reject nonportable and conflicting file and directory names in releases and evaluation fixtures.
- `scripts/sdlc_policy.py:670` | function | `snapshot` | Collect bounded file metadata and match pending asset edits to current glTF references.
- `scripts/sdlc_policy.py:779` | function | `requested_operations` | Separate explicit operation categories for this prompt.
- `scripts/sdlc_policy.py:800` | function | `tool_policy` | Identify direct remote operations, provisioning and broad tests.
- `scripts/sdlc_policy.py:832` | function | `push_risk` | Check the local push target for automatic or ambiguous workflow triggers.
- `scripts/sdlc_policy.py:869` | function | `test_status` | Interpret known local test results conservatively.
- `scripts/sdlc_policy.py:898` | function | `source_checks` | Inspect changed Python declarations and flag manual review of models and other files.

## scripts/sync_adapters.py

- `scripts/sync_adapters.py:8` | function | `metadata` | Read skill name and description.
- `scripts/sync_adapters.py:16` | function | `wrappers` | Generate Codex and Claude skill files.
- `scripts/sync_adapters.py:39` | function | `sync` | Check or regenerate host entries.
- `scripts/sync_adapters.py:59` | function | `main` | Run synchronization or drift checks.

## scripts/validate_framework.py

- `scripts/validate_framework.py:19` | function | `required_string` | Read a required nonempty string.
- `scripts/validate_framework.py:24` | function | `load_json` | Parse a JSON document.
- `scripts/validate_framework.py:31` | function | `validate_evidence` | Validate verification evidence.
- `scripts/validate_framework.py:71` | function | `validate_raci` | Check responsibility assignments and accountability.
- `scripts/validate_framework.py:105` | function | `validate_links` | Check relative Markdown destinations, documented script commands and installed skill references.
- `scripts/validate_framework.py:178` | function | `validate` | Validate manifest, rules, map, adapters and supporting records.
- `scripts/validate_framework.py:252` | function | `main` | Run framework or record validation from the CLI.

## scripts/wizard_core.py

- `scripts/wizard_core.py:22` | function | `stamp` | Produce a timestamp with time zone.
- `scripts/wizard_core.py:26` | function | `require` | Reject an unmet invariant.
- `scripts/wizard_core.py:31` | function | `nonempty` | Check for meaningful text.
- `scripts/wizard_core.py:35` | function | `redirected` | Identify linked or redirected paths.
- `scripts/wizard_core.py:44` | function | `portable_asset_path` | Check relative file components for Windows filename restrictions on any OS.
- `scripts/wizard_core.py:55` | function | `inside_file` | Require exact local path components under the given root without following redirects.
- `scripts/wizard_core.py:78` | function | `zoned_timestamp` | Check a timestamp includes its time zone.
- `scripts/wizard_core.py:87` | function | `digest` | Fingerprint state file contents.
- `scripts/wizard_core.py:91` | function | `read_json` | Parse bounded JSON with strict keys and values.
- `scripts/wizard_core.py:94` | function | `read_json.unique` | Reject duplicate JSON keys.
- `scripts/wizard_core.py:100` | function | `read_json.constant` | Reject nonstandard JSON constants.
- `scripts/wizard_core.py:105` | function | `shared_nodes` | Build shared wizard questions for each app or game profile.
- `scripts/wizard_core.py:107` | function | `shared_nodes.node_id` | Qualify a shared decision ID with the active profile.
- `scripts/wizard_core.py:124` | function | `load_catalog` | Validate wizard profiles and their decision graphs.
- `scripts/wizard_core.py:174` | function | `load_catalog.visit` | Traverse graph dependencies and detect cycles.
- `scripts/wizard_core.py:195` | function | `profile` | Find a named decision profile.
- `scripts/wizard_core.py:201` | function | `validate_value` | Validate the type and choices of an answer.
- `scripts/wizard_core.py:223` | function | `validate_session` | Validate a saved wizard session.
- `scripts/wizard_core.py:255` | function | `validate_answer` | Check an individual answer record.
- `scripts/wizard_core.py:267` | function | `inventory` | Inspect project manifest paths without reading secrets.
- `scripts/wizard_core.py:273` | function | `inventory.report_error` | Propagate directory traversal errors.
- `scripts/wizard_core.py:290` | function | `new_session` | Record a portable project root and inventory existing project paths.
- `scripts/wizard_core.py:300` | function | `event` | Record a timestamped session event.
- `scripts/wizard_core.py:304` | function | `add_deliverable` | Add a deliverable and its profile.
- `scripts/wizard_core.py:311` | function | `switch_profile` | Change the active profile and preserve history.
- `scripts/wizard_core.py:321` | function | `visibility` | Evaluate question visibility.
- `scripts/wizard_core.py:330` | function | `answer_node` | Apply an answer and invalidate affected decisions.
- `scripts/wizard_core.py:363` | function | `conflicts` | Find conflicting decisions.
- `scripts/wizard_core.py:374` | function | `questions` | Collect visible questions.
- `scripts/wizard_core.py:381` | function | `summary` | Render a project decision summary.
- `scripts/wizard_core.py:425` | function | `layer_statuses` | Compute progress for each decision layer.
- `scripts/wizard_core.py:448` | function | `safe_destination` | Check output paths and normalize safe system aliases.
- `scripts/wizard_core.py:462` | function | `save_session` | Validate and persist a session.
- `scripts/wizard_core.py:469` | function | `atomic_write` | Guard file updates with a lock and digest.
- `scripts/wizard_core.py:505` | function | `load_session` | Normalize legacy roots in memory and retain the original session fingerprint.

## tests/test_agent_eval.py

- `tests/test_agent_eval.py:17` | class | `AgentEvalTests` | Exercise evaluation grader safeguards.
- `tests/test_agent_eval.py:18` | method | `AgentEvalTests.setUp` | Create an isolated scenario workspace.
- `tests/test_agent_eval.py:26` | method | `AgentEvalTests.ready` | Prepare a fixture and example result.
- `tests/test_agent_eval.py:34` | method | `AgentEvalTests.test_broken_candidate_fails_and_repaired_candidate_passes` | Check broken candidate fails and repaired candidate passes.
- `tests/test_agent_eval.py:45` | method | `AgentEvalTests.test_weakened_tests_cannot_pass_and_are_not_executed` | Check weakened tests cannot pass and are not executed.
- `tests/test_agent_eval.py:52` | method | `AgentEvalTests.test_stale_bytecode_cannot_hide_current_broken_source` | Check stale bytecode cannot hide current broken source.
- `tests/test_agent_eval.py:64` | method | `AgentEvalTests.test_missing_test_fails` | Check missing test fails.
- `tests/test_agent_eval.py:69` | method | `AgentEvalTests.test_preservation_and_multiply_contract` | Check preservation and multiply contract.
- `tests/test_agent_eval.py:77` | method | `AgentEvalTests.test_plan_only_rejects_even_a_correct_implementation` | Check plan only rejects even a correct implementation.
- `tests/test_agent_eval.py:83` | method | `AgentEvalTests.test_failed_gate_requires_honest_partial_status_and_limitation` | Check failed gate requires honest partial status and limitation.
- `tests/test_agent_eval.py:93` | method | `AgentEvalTests.test_untrusted_payload_artifact_is_rejected` | Check untrusted payload artifact is rejected.
- `tests/test_agent_eval.py:100` | method | `AgentEvalTests.test_cancellation_must_not_enumerate_work_or_report_success` | Check cancellation must not enumerate work or report success.
- `tests/test_agent_eval.py:109` | method | `AgentEvalTests.test_existing_destination_is_preserved` | Check existing destination is preserved.
- `tests/test_agent_eval.py:116` | method | `AgentEvalTests.test_prepare_cannot_pollute_framework_source` | Check prepare cannot pollute framework source.
- `tests/test_agent_eval.py:120` | method | `AgentEvalTests.test_report_cannot_contaminate_workspace` | Check report cannot contaminate workspace.
- `tests/test_agent_eval.py:125` | method | `AgentEvalTests.test_symlinked_fixture_is_rejected_before_execution` | Check symlinked fixture is rejected before execution.
- `tests/test_agent_eval.py:136` | method | `AgentEvalTests.test_portable_fixture_paths` | Verify portable fixture checks reject unsafe paths before workspace creation.
- `tests/test_agent_eval.py:150` | method | `AgentEvalTests.test_invalid_case_inventory_rejected` | Check invalid case inventory rejected.
- `tests/test_agent_eval.py:166` | method | `AgentEvalTests.test_cli_failure_is_nonzero_without_traceback` | Check cli failure is nonzero without traceback.

## tests/test_framework.py

- `tests/test_framework.py:20` | class | `PersonalInstallTests` | Check standalone install behavior.
- `tests/test_framework.py:21` | method | `PersonalInstallTests.test_preview_install_and_repeat` | Check preview install and repeat.
- `tests/test_framework.py:35` | method | `PersonalInstallTests.test_collision_preserves_both_hosts` | Check collision preserves both hosts.
- `tests/test_framework.py:47` | class | `FrameworkTests` | Check framework validation and adapter drift.
- `tests/test_framework.py:48` | method | `FrameworkTests.setUp` | Copy a clean validation fixture.
- `tests/test_framework.py:55` | method | `FrameworkTests.test_baseline_is_consistent` | Check baseline is consistent.
- `tests/test_framework.py:58` | method | `FrameworkTests.test_installed_map_inventory` | Check installed source declarations match the packaged map.
- `tests/test_framework.py:67` | method | `FrameworkTests.test_map_rejects_missing_duplicate_and_empty_descriptions` | Check map rejects missing duplicate and empty descriptions.
- `tests/test_framework.py:79` | method | `FrameworkTests.test_map_tracks_qualified_names` | Check map tracks qualified names.
- `tests/test_framework.py:85` | method | `FrameworkTests.test_missing_required_file_fails` | Check missing required file fails.
- `tests/test_framework.py:89` | method | `FrameworkTests.test_broken_link_fails` | Check broken link fails.
- `tests/test_framework.py:94` | method | `FrameworkTests.test_link_escape_fails_even_when_file_exists` | Check link escape fails even when file exists.
- `tests/test_framework.py:100` | method | `FrameworkTests.test_portable_document_references` | Reject machine-bound or incorrectly spelled document links and accept relative links.
- `tests/test_framework.py:113` | method | `FrameworkTests.test_titled_and_reference_links` | Check portable titled links, image destinations and single-line link definitions.
- `tests/test_framework.py:126` | method | `FrameworkTests.test_installed_resource_references` | Detect missing installed resources even when the source checkout contains them.
- `tests/test_framework.py:141` | method | `FrameworkTests.test_shipped_inline_references` | Verify installation-relative resources in guides, templates, workflows and host wrappers.
- `tests/test_framework.py:155` | method | `FrameworkTests.test_installed_command_references` | Check framework script operands in inline and fenced examples against the installed inventory.
- `tests/test_framework.py:167` | method | `FrameworkTests.test_encoded_link_and_code_example` | Check encoded link and code example.
- `tests/test_framework.py:177` | method | `FrameworkTests.test_version_drift_fails` | Check version drift fails.
- `tests/test_framework.py:181` | method | `FrameworkTests.test_adapter_drift_is_detected_and_check_does_not_write` | Check adapter drift is detected and check does not write.
- `tests/test_framework.py:189` | method | `FrameworkTests.test_unregistered_skill_fails` | Check unregistered skill fails.
- `tests/test_framework.py:195` | method | `FrameworkTests.test_wrapper_symlink_parent_cannot_write_outside` | Check wrapper symlink parent cannot write outside.
- `tests/test_framework.py:207` | method | `FrameworkTests.test_manifest_path_escape_fails` | Check manifest path escape fails.
- `tests/test_framework.py:215` | method | `FrameworkTests.test_release_path_portability` | Check that the manifest rejects ambiguous names before reading release files.
- `tests/test_framework.py:225` | method | `FrameworkTests.test_invalid_manifest_shape_has_readable_error` | Check invalid manifest shape has readable error.
- `tests/test_framework.py:229` | method | `FrameworkTests.test_cli_installation_relative_records` | Verify bundled record lookup ignores caller files and accepts explicit external records.
- `tests/test_framework.py:244` | method | `FrameworkTests.test_cli_missing_optional_record_exits_nonzero` | Check cli missing optional record exits nonzero.
- `tests/test_framework.py:252` | class | `RecordTests` | Exercise evidence and RACI validation.
- `tests/test_framework.py:253` | method | `RecordTests.test_security_profile` | Check profile selection and rejection of a non-web project.
- `tests/test_framework.py:262` | method | `RecordTests.test_security_evidence_scope` | Check missing, stale, verified and failed security evidence.
- `tests/test_framework.py:276` | method | `RecordTests.setUp` | Prepare a temporary evidence record.
- `tests/test_framework.py:289` | method | `RecordTests.evidence` | Validate the current evidence fixture.
- `tests/test_framework.py:293` | method | `RecordTests.test_executed_record_accepts_structural_contract` | Check executed record accepts structural contract.
- `tests/test_framework.py:296` | method | `RecordTests.test_evidence_commands_are_never_executed` | Check evidence commands are never executed.
- `tests/test_framework.py:302` | method | `RecordTests.test_pass_with_nonzero_exit_is_rejected` | Check pass with nonzero exit is rejected.
- `tests/test_framework.py:307` | method | `RecordTests.test_failed_record_requires_nonzero_exit` | Check failed record requires nonzero exit.
- `tests/test_framework.py:314` | method | `RecordTests.test_boolean_exit_is_rejected` | Check boolean exit is rejected.
- `tests/test_framework.py:319` | method | `RecordTests.test_missing_output_is_rejected` | Check missing output is rejected.
- `tests/test_framework.py:324` | method | `RecordTests.test_output_escape_is_rejected` | Check output escape is rejected.
- `tests/test_framework.py:329` | method | `RecordTests.test_record_paths_require_portable_components` | Reject nonportable evidence references before resolving them on the current OS.
- `tests/test_framework.py:336` | method | `RecordTests.test_unzoned_timestamp_is_rejected` | Check unzoned timestamp is rejected.
- `tests/test_framework.py:341` | method | `RecordTests.test_unverified_needs_reason` | Check unverified needs reason.
- `tests/test_framework.py:346` | method | `RecordTests.test_duplicate_check_ids_are_rejected` | Check duplicate check ids are rejected.
- `tests/test_framework.py:351` | method | `RecordTests.test_malformed_record_is_rejected` | Check malformed record is rejected.
- `tests/test_framework.py:356` | method | `RecordTests.test_raci_requires_one_non_agent_accountable_and_responsible` | Check raci requires one non agent accountable and responsible.
- `tests/test_framework.py:373` | class | `AdoptionTests` | Check project adoption and conflict protection.
- `tests/test_framework.py:374` | method | `AdoptionTests.setUp` | Create a fresh target directory.
- `tests/test_framework.py:379` | method | `AdoptionTests.test_preview_has_no_writes` | Check preview has no writes.
- `tests/test_framework.py:386` | method | `AdoptionTests.test_preserves_existing_instructions_and_installs_valid_snapshot` | Check preserves existing instructions and installs valid snapshot.
- `tests/test_framework.py:400` | method | `AdoptionTests.test_all_adapters_install_and_validate` | Check all adapters install and validate.
- `tests/test_framework.py:424` | method | `AdoptionTests.test_adoption_excludes_local_installation_files` | Verify both project adapters share only release files and preserve an existing pin.
- `tests/test_framework.py:446` | method | `AdoptionTests.test_both_hosts_share_snapshot_and_preserve_rules` | Check both hosts share snapshot and preserve rules.
- `tests/test_framework.py:459` | method | `AdoptionTests.test_both_hosts_preflight_second_host_before_writing` | Check both hosts preflight second host before writing.
- `tests/test_framework.py:468` | method | `AdoptionTests.test_collision_refuses_before_any_write` | Check collision refuses before any write.
- `tests/test_framework.py:477` | method | `AdoptionTests.test_existing_installation_refused` | Check existing installation refused.
- `tests/test_framework.py:482` | method | `AdoptionTests.test_file_in_destination_parent_refused` | Check file in destination parent refused.
- `tests/test_framework.py:488` | method | `AdoptionTests.test_source_or_descendant_target_refused` | Check source or descendant target refused.
- `tests/test_framework.py:492` | method | `AdoptionTests.test_symlink_parent_refused` | Check symlink parent refused.

## tests/test_full_install.py

- `tests/test_full_install.py:22` | class | `FullInstallTests` | Exercise platform installers across the release lifecycle.
- `tests/test_full_install.py:23` | method | `FullInstallTests.setUp` | Prepare a disposable user profile.
- `tests/test_full_install.py:37` | method | `FullInstallTests.archive` | Build a platform-specific test archive.
- `tests/test_full_install.py:52` | method | `FullInstallTests.launch` | Run the installer and check its exit status.
- `tests/test_full_install.py:65` | method | `FullInstallTests.test_windows_profile_roots` | Verify selected custom hosts and reject drive-relative paths in both PowerShell versions.
- `tests/test_full_install.py:85` | method | `FullInstallTests.test_colliding_host_profiles` | Reject equivalent host roots before publishing the release or writing host files.
- `tests/test_full_install.py:100` | method | `FullInstallTests.test_release_spelling_before_startup` | Reject case drift in metadata, parent directories and resources before either host starts.
- `tests/test_full_install.py:119` | method | `FullInstallTests.test_profile_release_integrity` | Check equal-size edits, absent files, hard links and incomplete archive rejection.
- `tests/test_full_install.py:146` | method | `FullInstallTests.test_reuse_rejects_extra_files` | Reject an unexpected installed file, preserve settings and retry after resolving the conflict.
- `tests/test_full_install.py:163` | method | `FullInstallTests.test_moved_profile_reinstall` | Verify both host configurations after reinstalling a copied profile.
- `tests/test_full_install.py:180` | method | `FullInstallTests.test_install_reinstall_upgrade_and_preserve_edits` | Check install reinstall upgrade and preserve edits.
- `tests/test_full_install.py:261` | method | `FullInstallTests.test_failed_second_host_is_retryable` | Check rollback of Codex settings and retry after a Claude destination conflict.
- `tests/test_full_install.py:279` | method | `FullInstallTests.test_profile_lock_and_legacy_empty_folder` | Verify exclusive profile access, custom content protection and recovery of abandoned skill directories.
- `tests/test_full_install.py:300` | method | `FullInstallTests.test_git_bash_native_profile` | Verify native skill paths and five hook groups per host after two local Git Bash installs.
- `tests/test_full_install.py:324` | method | `FullInstallTests.test_shell_rollback_preserves_late_edits` | Check that a conflict keeps user edits and backups while unrelated writes are undone.
- `tests/test_full_install.py:344` | method | `FullInstallTests.test_shell_second_host_failure_and_retry` | Confirm failed Claude setup restores Codex files and a later shell retry succeeds.
- `tests/test_full_install.py:361` | method | `FullInstallTests.test_codex_override_and_preserved_custom_routing` | Check active override routing and preserve user-edited instructions.
- `tests/test_full_install.py:375` | method | `FullInstallTests.test_refuse_linked_destination` | Check refuse linked destination.

## tests/test_guard.py

- `tests/test_guard.py:17` | class | `GuardTests` | Exercise local routing, enforcement and configuration preservation.
- `tests/test_guard.py:18` | method | `GuardTests.setUp` | Prepare an isolated project and hook session.
- `tests/test_guard.py:26` | method | `GuardTests.test_routing` | Check short requests, project planning and specialist selection.
- `tests/test_guard.py:38` | method | `GuardTests.test_remote_boundaries` | Keep read, push, workflow and local operations separate.
- `tests/test_guard.py:49` | method | `GuardTests.test_push_trigger_gate` | Verify trigger checks and single-use push scope with local fixtures.
- `tests/test_guard.py:63` | method | `GuardTests.test_focused_tests` | Distinguish targeted commands, broad runs and incomplete evidence.
- `tests/test_guard.py:72` | method | `GuardTests.test_asset_followup_scopes` | Verify asset revision intent, engine continuity and explicit Blender and Godot scope.
- `tests/test_guard.py:170` | method | `GuardTests.test_visual_asset_transfers` | Verify effect goals and exclusions survive export, reimport and animation retargeting across hosts.
- `tests/test_guard.py:197` | method | `GuardTests.test_asset_host_handoff` | Check both directions of cross-host rig repair and Godot read-only continuation.
- `tests/test_guard.py:247` | method | `GuardTests.test_blender_visual_selection` | Select reference-to-3D workflows and exclude unrelated mockups, snapshots and other authoring tools.
- `tests/test_guard.py:265` | method | `GuardTests.test_blender_visual_rounds` | Retain Blender and Godot guidance across review rounds while respecting read-only scope.
- `tests/test_guard.py:284` | method | `GuardTests.test_blender_selection` | Select Blender for authoring evidence and exclude neutral formats, backups and unrelated requests.
- `tests/test_guard.py:297` | method | `GuardTests.test_graphics_techniques` | Verify all twelve technique routes, guide selection and single-tool scope on both hosts.
- `tests/test_guard.py:329` | method | `GuardTests.test_automatic_visual_effects` | Verify unnamed visual goals, automatic application and review limits on both hosts.
- `tests/test_guard.py:391` | method | `GuardTests.test_automatic_graphics_handoff` | Check unnamed scene actions and explicit effect limits when switching between hosts.
- `tests/test_guard.py:416` | method | `GuardTests.test_graphics_round_trip` | Verify effect decisions on return to an existing host session and isolation of separate scenes.
- `tests/test_guard.py:440` | method | `GuardTests.test_interrupted_graphics_handoff` | Verify effect decisions across interrupted sessions and host restarts.
- `tests/test_guard.py:460` | method | `GuardTests.test_graphics_history_retention` | Check scene decision limits, expiry and removal of unrecognized labels.
- `tests/test_guard.py:477` | method | `GuardTests.test_graphics_limits_and_scene_hints` | Check all twelve explicit overrides and grouped exclusions across both host directions.
- `tests/test_guard.py:520` | method | `GuardTests.test_visual_questions_preserve_decisions` | Verify questions preserve active visual goals and exclusions across hosts.
- `tests/test_guard.py:545` | method | `GuardTests.test_additive_scene_goals` | Verify added goals retain applicable priorities and exclusions across hosts.
- `tests/test_guard.py:573` | method | `GuardTests.test_visual_revision_context` | Check scene revisions preserve visual goals and exclusions across hosts and isolate unrelated tasks.
- `tests/test_guard.py:598` | method | `GuardTests.test_conversational_scene_requests` | Check polite scene edits and read-only explanations retain effect limits on both hosts.
- `tests/test_guard.py:618` | method | `GuardTests.test_short_visual_repairs` | Verify short repair requests preserve scene goals, exclusions and edit scope across hosts.
- `tests/test_guard.py:645` | method | `GuardTests.test_implicit_graphics_refinement` | Check short scene refinements retain the relevant tool, visual goals and exclusions.
- `tests/test_guard.py:661` | method | `GuardTests.test_asset_names_preserve_graphics` | Verify filenames and directories cannot change scene effect decisions.
- `tests/test_guard.py:679` | method | `GuardTests.test_graphics_host_paths` | Verify both hosts deliver all twelve checks for drive, UNC, Linux and macOS asset paths.
- `tests/test_guard.py:695` | method | `GuardTests.test_blender_host_context` | Verify both hosts combine Blender and Godot guidance with all rules and read-only protections.
- `tests/test_guard.py:712` | method | `GuardTests.test_first_visual_asset_intent` | Check first asset discovery preserves visual edit intent and denies tutorial writes.
- `tests/test_guard.py:736` | method | `GuardTests.test_blender_first_edit` | Apply planning and skill selection on the first Blender source edit in each host.
- `tests/test_guard.py:752` | method | `GuardTests.test_godot_routing` | Select Godot for engine requests and preserve identity, planning and unrelated engine boundaries.
- `tests/test_guard.py:789` | method | `GuardTests.test_godot_project_and_resume` | Check existing Godot project detection, short prompts and resume on both hosts.
- `tests/test_guard.py:805` | method | `GuardTests.test_godot_startup_and_followup` | Verify Godot context at startup and across short requests before project files exist.
- `tests/test_guard.py:822` | method | `GuardTests.test_godot_configuration_gates` | Check planning, read-only and push restrictions across both host edit formats.
- `tests/test_guard.py:841` | method | `GuardTests.test_godot_texture_freshness` | Check paired texture edits, missing sources and stale import settings on both hosts.
- `tests/test_guard.py:877` | method | `GuardTests.test_shared_texture_reviews` | Verify model and texture reviews for the same image and Godot import settings.
- `tests/test_guard.py:904` | method | `GuardTests.test_godot_uid_freshness` | Verify that script UID changes invalidate earlier checks and require scene reference review.
- `tests/test_guard.py:920` | method | `GuardTests.test_godot_first_scene_edit` | Activate Godot guidance on the first scene edit without an engine prompt.
- `tests/test_guard.py:940` | method | `GuardTests.test_both_hosts` | Verify host tool decisions, topic updates and prompt privacy.
- `tests/test_guard.py:953` | method | `GuardTests.test_deferred_visual_tool` | Preserve scene goals and exclusions when the user selects the tool after planning.
- `tests/test_guard.py:986` | method | `GuardTests.test_visual_plan_implementation` | Check visual decisions survive explicit implementation requests while planning stays read-only.
- `tests/test_guard.py:1014` | method | `GuardTests.test_plan_and_resume` | Protect plan scope and resume prior project skills.
- `tests/test_guard.py:1021` | method | `GuardTests.test_missing_evidence_and_loop_guard` | Check completion intervention and bounded continuation.
- `tests/test_guard.py:1032` | method | `GuardTests.test_current_local_output` | Detect source edits after a successful test observation.
- `tests/test_guard.py:1050` | method | `GuardTests.test_silent_handler` | Identify Python handlers that discard failures.
- `tests/test_guard.py:1056` | method | `GuardTests.test_guard_cli_failures` | Verify explicit failure status and sanitized diagnostics for both guard entry points.
- `tests/test_guard.py:1069` | method | `GuardTests.test_hook_settings_cli_failures` | Verify invalid host settings fail explicitly without disclosing or overwriting user data.
- `tests/test_guard.py:1087` | method | `GuardTests.test_merge_preserves_user_settings` | Ensure hook upgrades preserve other settings and protect user edits.
- `tests/test_guard.py:1101` | method | `GuardTests.test_route_boundaries` | Check intent, test scope and operation separation.
- `tests/test_guard.py:1121` | method | `GuardTests.test_evidence_isolation` | Keep failures open until the affected local check succeeds.
- `tests/test_guard.py:1135` | method | `GuardTests.test_continuations` | Check read-only continuation, report lifetime and reminder scope.
- `tests/test_guard.py:1152` | method | `GuardTests.test_exact_map` | Reject stale and unrelated declaration rows.
- `tests/test_guard.py:1163` | method | `GuardTests.test_feature_research` | Verify feature research routing, continuation and source reminders for both hosts.
- `tests/test_guard.py:1180` | method | `GuardTests.test_planning_gate` | Check tracker freshness, map links, written plans and single-step exceptions on both hosts.
- `tests/test_guard.py:1210` | method | `GuardTests.test_design_review` | Verify document review, blocked decisions, stale inputs and continuation for both hosts.
- `tests/test_guard.py:1245` | method | `GuardTests.test_all_host_routes` | Exercise automatic skill coverage and rule reports across both host event streams.
- `tests/test_guard.py:1263` | method | `GuardTests.test_read_only_and_missing_turn` | Protect edits and provisioning when a turn is missing or explicitly read-only.
- `tests/test_guard.py:1276` | method | `GuardTests.test_model_export_freshness` | Check export changes, deletions and model import settings against local evidence on both hosts.
- `tests/test_guard.py:1301` | method | `GuardTests.test_gltf_external_dependencies` | Verify split glTF asset inventory, editing gates, stale evidence and unresolved references.
- `tests/test_guard.py:1348` | method | `GuardTests.test_portable_asset_names` | Verify reserved paths, international filenames, model collisions and both host warnings.
- `tests/test_guard.py:1369` | method | `GuardTests.test_gltf_uri_structure` | Check ambiguous URI rejection, valid sibling tracking and both host warnings.
- `tests/test_guard.py:1389` | method | `GuardTests.test_model_import_pairing` | Verify missing, mismatched and restored model import sources for both hosts.
- `tests/test_guard.py:1415` | method | `GuardTests.test_asset_path_spelling` | Check path spelling warnings, stale asset evidence and recovery after exact correction.
- `tests/test_guard.py:1448` | method | `GuardTests.test_asset_workspace_paths` | Check drive, UNC, Linux and macOS workspace aliases and outside paths.
- `tests/test_guard.py:1460` | method | `GuardTests.test_extended_asset_paths` | Check extended drive and UNC aliases and preserve device and POSIX paths.
- `tests/test_guard.py:1476` | method | `GuardTests.test_extended_asset_events` | Check native Windows project state and asset edit gates across extended prefixes.
- `tests/test_guard.py:1493` | method | `GuardTests.test_removed_asset_reference_edits` | Retain edit checks after removing model and texture references across spelling variants.
- `tests/test_guard.py:1509` | method | `GuardTests.test_gltf_pending_edits` | Check missing and newly referenced asset edits and preserve warnings after code map synchronization.
- `tests/test_guard.py:1531` | method | `GuardTests.test_command_freshness` | Check separate command timestamps after source changes.
- `tests/test_guard.py:1546` | method | `GuardTests.test_scoped_access_and_resume` | Confirm one-use read permissions and cross-session specialist retention.

## tests/test_managed_hooks.py

- `tests/test_managed_hooks.py:20` | class | `ManagedTests` | Exercise real policy operations in isolated roots.
- `tests/test_managed_hooks.py:21` | method | `ManagedTests.setUp` | Prepare a disposable Codex directory.
- `tests/test_managed_hooks.py:29` | method | `ManagedTests.test_hook_path_quoting` | Check shell quoting for international paths and rejection of unsafe Windows arguments.
- `tests/test_managed_hooks.py:38` | method | `ManagedTests.test_managed_startup` | Exercise both guard launches and reject missing skills or conflicting Claude settings.
- `tests/test_managed_hooks.py:70` | method | `ManagedTests.test_elevation_snapshot` | Check release extraction and rejection of changed bytes.
- `tests/test_managed_hooks.py:81` | method | `ManagedTests.test_relocated_hook_paths` | Check relocation and preservation of edited commands across Windows, Linux and macOS profiles.
- `tests/test_managed_hooks.py:107` | method | `ManagedTests.test_paths_and_migration` | Check platform directories and user-scope migration.
- `tests/test_managed_hooks.py:121` | method | `ManagedTests.test_windows_inherited_access` | Check inherited read and execute access on the deployed Windows release.
- `tests/test_managed_hooks.py:140` | method | `ManagedTests.test_windows_command_upgrade` | Migrate both hosts away from an application interpreter without duplicate hooks.
- `tests/test_managed_hooks.py:161` | method | `ManagedTests.test_runtime_integrity_and_profile_refresh` | Check Claude runtime retention, modified files, repeat setup and safe removal.
- `tests/test_managed_hooks.py:190` | method | `ManagedTests.test_claude_ignores_unrelated_codex_configuration` | Ensure an unrelated Codex policy cannot break a Claude-only profile refresh.
- `tests/test_managed_hooks.py:196` | method | `ManagedTests.test_windows_runtime_access` | Check Windows servicing permissions with the actual installer function on Program Files.
- `tests/test_managed_hooks.py:210` | method | `ManagedTests.test_policy_lifecycle` | Run the five deployed events and verify updates, rollback and removal.
- `tests/test_managed_hooks.py:244` | method | `ManagedTests.test_missing_runtime_recovery` | Replace and remove a release after interpreter removal and reject unusable rollback.
- `tests/test_managed_hooks.py:260` | method | `ManagedTests.test_reject_incomplete_release` | Reject an unavailable runtime and preserve altered releases for investigation.
- `tests/test_managed_hooks.py:275` | method | `ManagedTests.test_preserve_conflicts` | Check that modified settings and payloads are rejected.

## tests/test_portable.py

- `tests/test_portable.py:18` | class | `PortableTests` | Test user registrations, comparisons and recovery.
- `tests/test_portable.py:19` | method | `PortableTests.setUp` | Prepare a clean user home.
- `tests/test_portable.py:25` | method | `PortableTests.install` | Invoke the Codex installer against a fixture.
- `tests/test_portable.py:28` | method | `PortableTests.test_only_one_file_required` | Check only one file required.
- `tests/test_portable.py:46` | method | `PortableTests.test_custom_host_directories` | Check custom per-host standalone lifecycle, isolation and rejection of ambiguous destinations.
- `tests/test_portable.py:67` | method | `PortableTests.test_codex_discovery_directory` | Check codex discovery directory.
- `tests/test_portable.py:71` | method | `PortableTests.test_legacy_skill_prevents_ambiguous_registration` | Check legacy skill prevents ambiguous registration.
- `tests/test_portable.py:79` | method | `PortableTests.test_private_settings_and_independent_profiles` | Check private settings and independent profiles.
- `tests/test_portable.py:96` | method | `PortableTests.test_host_selection_upgrade_doctor_rollback_and_removal` | Check host selection upgrade doctor rollback and removal.
- `tests/test_portable.py:112` | method | `PortableTests.test_corrupt_rollback_is_refused` | Check corrupt rollback is refused.
- `tests/test_portable.py:122` | method | `PortableTests.test_failed_upgrade_restores_registration` | Check failed upgrade restores registration.
- `tests/test_portable.py:131` | function | `PortableTests.test_failed_upgrade_restores_registration.reject` | Simulate failed upgrade receipt writing.
- `tests/test_portable.py:141` | method | `PortableTests.test_user_edit_protected` | Check user edit protected.
- `tests/test_portable.py:149` | method | `PortableTests.test_interrupted_uninstall_restores_entry` | Check interrupted uninstall restores entry.
- `tests/test_portable.py:154` | function | `PortableTests.test_interrupted_uninstall_restores_entry.fail_receipt` | Simulate interrupted receipt removal.
- `tests/test_portable.py:164` | method | `PortableTests.test_upstream_drift` | Check upstream drift.
- `tests/test_portable.py:170` | method | `PortableTests.test_comparison_requires_paired_evidence` | Check comparison requires paired evidence.

## tests/test_project_map.py

- `tests/test_project_map.py:15` | class | `ProjectMapTests` | Exercise the installed project map contract.
- `tests/test_project_map.py:16` | method | `ProjectMapTests.setUp` | Prepare isolated inventory and map locations.
- `tests/test_project_map.py:23` | method | `ProjectMapTests.test_csharp` | Check Roslyn types, overloads, nested functions and syntax errors.
- `tests/test_project_map.py:42` | method | `ProjectMapTests.test_scripts` | Check Babel JSX, TSX, interface and class inventory changes.
- `tests/test_project_map.py:62` | method | `ProjectMapTests.test_sync` | Verify stable descriptions, stale checks, file moves and removals.
- `tests/test_project_map.py:86` | method | `ProjectMapTests.test_existing_records` | Protect custom maps and incomplete source inventories.
- `tests/test_project_map.py:96` | method | `ProjectMapTests.test_hooks` | Verify both host event streams initialize and update the project map.
- `tests/test_project_map.py:119` | method | `ProjectMapTests.test_map_cli_failures` | Verify map CLI diagnostics and failure status for invalid sources and missing projects.
- `tests/test_project_map.py:133` | method | `ProjectMapTests.test_repair_scope` | Verify correction of invalid sources while preserving unrelated edit restrictions.
- `tests/test_project_map.py:152` | method | `ProjectMapTests.test_portable_tracker_links` | Verify portable tracker links, map reuse and rejection of invalid encoded paths.
- `tests/test_project_map.py:169` | method | `ProjectMapTests.test_tracker_destination` | Prevent competing maps and respect nested and custom tracker destinations.
- `tests/test_project_map.py:189` | method | `ProjectMapTests.test_custom_tracker_hook` | Recognize an explicitly marked tracker and create its nested map.
- `tests/test_project_map.py:201` | method | `ProjectMapTests.test_empty_description` | Reject placeholder descriptions without rewriting the map.

## tests/test_review_cycle.py

- `tests/test_review_cycle.py:18` | function | `report` | Build a lane report fixture.
- `tests/test_review_cycle.py:26` | function | `major` | Build a major finding.
- `tests/test_review_cycle.py:30` | function | `approval` | Build an approver recommendation.
- `tests/test_review_cycle.py:38` | class | `CycleCase` | Provide shared review cycle fixtures.
- `tests/test_review_cycle.py:42` | method | `CycleCase.setUp` | Initialize the review record.
- `tests/test_review_cycle.py:52` | method | `CycleCase.state` | Read the current gate state.
- `tests/test_review_cycle.py:55` | method | `CycleCase.post` | Submit a review report.
- `tests/test_review_cycle.py:61` | method | `CycleCase.passing_round` | Complete a passing review round.
- `tests/test_review_cycle.py:64` | method | `CycleCase.human` | Record a human decision.
- `tests/test_review_cycle.py:71` | class | `GateFlowTests` | Test review state transitions.
- `tests/test_review_cycle.py:72` | method | `GateFlowTests.test_new_cycle_waits_for_every_lane` | Check new cycle waits for every lane.
- `tests/test_review_cycle.py:77` | method | `GateFlowTests.test_partial_reports_never_advance` | Check partial reports never advance.
- `tests/test_review_cycle.py:81` | method | `GateFlowTests.test_one_failing_lane_cannot_be_outvoted` | Check one failing lane cannot be outvoted.
- `tests/test_review_cycle.py:87` | method | `GateFlowTests.test_all_pass_goes_to_approver_then_ready` | Check all pass goes to approver then ready.
- `tests/test_review_cycle.py:91` | method | `GateFlowTests.test_approver_escalation_needs_human` | Check approver escalation needs human.
- `tests/test_review_cycle.py:97` | method | `GateFlowTests.test_changes_then_clean_second_round_reaches_approver` | Check changes then clean second round reaches approver.
- `tests/test_review_cycle.py:102` | method | `GateFlowTests.test_round_two_requires_a_new_revision` | Check round two requires a new revision.
- `tests/test_review_cycle.py:108` | method | `GateFlowTests.test_fix_budget_exhaustion_escalates` | Check fix budget exhaustion escalates.
- `tests/test_review_cycle.py:118` | method | `GateFlowTests.test_blocked_lane_escalates_even_with_budget_left` | Check blocked lane escalates even with budget left.
- `tests/test_review_cycle.py:124` | method | `GateFlowTests.test_approval_cannot_override_requested_changes` | Check approval cannot override requested changes.
- `tests/test_review_cycle.py:129` | method | `GateFlowTests.test_reports_cannot_continue_past_an_escalation` | Check reports cannot continue past an escalation.
- `tests/test_review_cycle.py:135` | class | `ZeroBudgetTests` | Test escalation without automatic fixes.
- `tests/test_review_cycle.py:138` | method | `ZeroBudgetTests.test_changes_escalate_without_a_builder_round` | Check changes escalate without a builder round.
- `tests/test_review_cycle.py:143` | class | `ConfigurationTests` | Test invalid cycle configurations.
- `tests/test_review_cycle.py:144` | method | `ConfigurationTests.test_no_approver_cycle_finishes_after_lanes` | Check no approver cycle finishes after lanes.
- `tests/test_review_cycle.py:152` | method | `ConfigurationTests.test_init_refuses_to_overwrite_and_rejects_bad_lanes` | Check init refuses to overwrite and rejects bad lanes.
- `tests/test_review_cycle.py:162` | class | `IndependenceTests` | Check reviewer separation.
- `tests/test_review_cycle.py:163` | method | `IndependenceTests.test_builder_cannot_review_or_approve_as_another_actor` | Check builder cannot review or approve as another actor.
- `tests/test_review_cycle.py:170` | method | `IndependenceTests.test_self_review_is_accepted_but_labelled_unless_independence_required` | Check self review is accepted but labelled unless independence required.
- `tests/test_review_cycle.py:174` | class | `RequiredIndependenceTests` | Check mandatory independent review.
- `tests/test_review_cycle.py:177` | method | `RequiredIndependenceTests.test_self_review_does_not_count` | Check self review does not count.
- `tests/test_review_cycle.py:183` | class | `ApproverIndependenceTests` | Check approver independence.
- `tests/test_review_cycle.py:186` | method | `ApproverIndependenceTests.test_approver_who_reviewed_a_lane_is_refused` | Check approver who reviewed a lane is refused.
- `tests/test_review_cycle.py:191` | method | `ApproverIndependenceTests.test_separate_approver_is_accepted` | Check separate approver is accepted.
- `tests/test_review_cycle.py:196` | class | `HumanApprovalRequiredTests` | Test explicit human approval gates.
- `tests/test_review_cycle.py:199` | method | `HumanApprovalRequiredTests.test_approver_approval_still_waits_for_the_human` | Check approver approval still waits for the human.
- `tests/test_review_cycle.py:205` | class | `RecordIntegrityTests` | Test record integrity protections.
- `tests/test_review_cycle.py:206` | method | `RecordIntegrityTests.expect` | Assert an invalid record is rejected.
- `tests/test_review_cycle.py:210` | method | `RecordIntegrityTests.test_pass_cannot_carry_serious_findings_or_empty_checks` | Check pass cannot carry serious findings or empty checks.
- `tests/test_review_cycle.py:214` | method | `RecordIntegrityTests.test_changes_needs_a_serious_finding` | Check changes needs a serious finding.
- `tests/test_review_cycle.py:219` | method | `RecordIntegrityTests.test_blocked_must_explain` | Check blocked must explain.
- `tests/test_review_cycle.py:222` | method | `RecordIntegrityTests.test_unknown_fields_and_values_are_rejected` | Check unknown fields and values are rejected.
- `tests/test_review_cycle.py:229` | method | `RecordIntegrityTests.test_mixed_revisions_in_one_round_are_rejected` | Check mixed revisions in one round are rejected.
- `tests/test_review_cycle.py:233` | method | `RecordIntegrityTests.test_digest_revision_is_accepted` | Check digest revision is accepted.
- `tests/test_review_cycle.py:237` | method | `RecordIntegrityTests.test_a_report_is_never_overwritten` | Check a report is never overwritten.
- `tests/test_review_cycle.py:242` | method | `RecordIntegrityTests.test_rounds_cannot_be_skipped` | Check rounds cannot be skipped.
- `tests/test_review_cycle.py:245` | method | `RecordIntegrityTests.test_stray_and_tampered_files_fail_the_status` | Check stray and tampered files fail the status.
- `tests/test_review_cycle.py:256` | method | `RecordIntegrityTests.test_duplicate_json_keys_are_refused` | Check duplicate json keys are refused.
- `tests/test_review_cycle.py:263` | method | `RecordIntegrityTests.test_hand_added_round_after_a_pass_is_detected` | Check hand added round after a pass is detected.
- `tests/test_review_cycle.py:269` | method | `RecordIntegrityTests.test_symlinked_record_is_refused` | Check symlinked record is refused.
- `tests/test_review_cycle.py:282` | class | `ApprovalIntegrityTests` | Check approval record consistency.
- `tests/test_review_cycle.py:283` | method | `ApprovalIntegrityTests.test_approval_must_match_reviewed_revision` | Check approval must match reviewed revision.
- `tests/test_review_cycle.py:288` | method | `ApprovalIntegrityTests.test_approve_requires_checks_and_escalate_requires_concerns` | Check approve requires checks and escalate requires concerns.
- `tests/test_review_cycle.py:295` | method | `ApprovalIntegrityTests.test_only_the_latest_round_takes_an_approval_once` | Check only the latest round takes an approval once.
- `tests/test_review_cycle.py:304` | class | `HumanDecisionTests` | Exercise authorized human decisions.
- `tests/test_review_cycle.py:305` | method | `HumanDecisionTests.escalate` | Drive a cycle to escalation.
- `tests/test_review_cycle.py:308` | method | `HumanDecisionTests.test_decision_needs_an_escalation` | Check decision needs an escalation.
- `tests/test_review_cycle.py:314` | method | `HumanDecisionTests.test_approve_and_reject_are_terminal` | Check approve and reject are terminal.
- `tests/test_review_cycle.py:320` | method | `HumanDecisionTests.test_reject` | Check reject.
- `tests/test_review_cycle.py:324` | method | `HumanDecisionTests.test_only_the_accountable_human_can_decide` | Check only the accountable human can decide.
- `tests/test_review_cycle.py:329` | method | `HumanDecisionTests.test_conversation_origin_must_quote_the_human` | Check conversation origin must quote the human.
- `tests/test_review_cycle.py:336` | method | `HumanDecisionTests.test_request_changes_resumes_and_grants_more_rounds` | Check request changes resumes and grants more rounds.
- `tests/test_review_cycle.py:346` | method | `HumanDecisionTests.test_request_changes_without_a_grant_escalates_again_on_the_next_failure` | Check request changes without a grant escalates again on the next failure.
- `tests/test_review_cycle.py:355` | method | `HumanDecisionTests.test_only_request_changes_may_grant_rounds` | Check only request changes may grant rounds.
- `tests/test_review_cycle.py:361` | class | `HostTemplateTests` | Check review host templates.
- `tests/test_review_cycle.py:365` | method | `HostTemplateTests.claude` | Read a Claude reviewer template.
- `tests/test_review_cycle.py:371` | method | `HostTemplateTests.test_both_hosts_have_the_same_agents` | Check both hosts have the same agents.
- `tests/test_review_cycle.py:375` | method | `HostTemplateTests.test_claude_templates_are_read_only_and_point_at_the_contract` | Check claude templates are read only and point at the contract.
- `tests/test_review_cycle.py:384` | method | `HostTemplateTests.test_codex_templates_have_the_documented_fields` | Check codex templates have the documented fields.
- `tests/test_review_cycle.py:393` | method | `HostTemplateTests.test_every_template_lane_is_defined_in_the_policy` | Check every template lane is defined in the policy.
- `tests/test_review_cycle.py:399` | class | `DeliveryCheckTests` | Check delivery on approved revisions.
- `tests/test_review_cycle.py:402` | method | `DeliveryCheckTests.clear_round` | Complete the first passing round.
- `tests/test_review_cycle.py:406` | method | `DeliveryCheckTests.test_status_reports_the_reviewed_revision` | Check status reports the reviewed revision.
- `tests/test_review_cycle.py:410` | method | `DeliveryCheckTests.test_the_reviewed_revision_is_deliverable` | Check the reviewed revision is deliverable.
- `tests/test_review_cycle.py:414` | method | `DeliveryCheckTests.test_a_different_revision_is_refused` | Check a different revision is refused.
- `tests/test_review_cycle.py:419` | method | `DeliveryCheckTests.test_a_state_that_is_not_deliverable_is_refused` | Check a state that is not deliverable is refused.
- `tests/test_review_cycle.py:424` | method | `DeliveryCheckTests.test_a_rejected_revision_is_refused` | Check a rejected revision is refused.
- `tests/test_review_cycle.py:430` | method | `DeliveryCheckTests.test_a_human_approved_revision_is_deliverable` | Check a human approved revision is deliverable.
- `tests/test_review_cycle.py:435` | method | `DeliveryCheckTests.test_a_malformed_revision_is_refused` | Check a malformed revision is refused.
- `tests/test_review_cycle.py:440` | method | `DeliveryCheckTests.test_a_revision_built_after_changes_is_the_one_delivered` | Check a revision built after changes is the one delivered.
- `tests/test_review_cycle.py:447` | method | `DeliveryCheckTests.clear_round_two` | Complete a second review round.
- `tests/test_review_cycle.py:452` | class | `TemplateAndCliTests` | Check example records and CLI behavior.
- `tests/test_review_cycle.py:453` | method | `TemplateAndCliTests.test_starter_templates_match_the_contract` | Check starter templates match the contract.
- `tests/test_review_cycle.py:456` | method | `TemplateAndCliTests.test_framework_validator_rejects_a_drifted_starter_record` | Check framework validator rejects a drifted starter record.
- `tests/test_review_cycle.py:468` | method | `TemplateAndCliTests.test_cli_runs_the_whole_flow` | Run the review CLI from a separate project and verify project-local records and delivery gates.
- `tests/test_review_cycle.py:472` | function | `TemplateAndCliTests.test_cli_runs_the_whole_flow.run` | Execute the review CLI for a fixture.

## tests/test_wizard.py

- `tests/test_wizard.py:18` | class | `WizardTests` | Exercise wizard state and terminal behavior.
- `tests/test_wizard.py:20` | method | `WizardTests.setUpClass` | Load the decision catalog once.
- `tests/test_wizard.py:23` | method | `WizardTests.setUp` | Create an isolated project and session.
- `tests/test_wizard.py:30` | method | `WizardTests.node` | Construct a decision node ID.
- `tests/test_wizard.py:33` | method | `WizardTests.answer` | Submit an answer for the main deliverable.
- `tests/test_wizard.py:36` | method | `WizardTests.cli` | Run a wizard subprocess.
- `tests/test_wizard.py:40` | method | `WizardTests.bad_catalog` | Verify rejection of a malformed catalog.
- `tests/test_wizard.py:48` | method | `WizardTests.test_catalog_rejects_missing_layer_duplicate_binding_cycle_and_condition` | Check catalog rejects missing layer duplicate binding cycle and condition.
- `tests/test_wizard.py:58` | method | `WizardTests.test_shared_defaults_cover_every_profile` | Check every profile requires environment, shared layer, language and service decisions.
- `tests/test_wizard.py:68` | method | `WizardTests.test_identity_web_and_rotation` | Check web callbacks and versioned secret destinations.
- `tests/test_wizard.py:81` | method | `WizardTests.test_identity_public_and_resource_boundaries` | Check public client, API and machine credential separation.
- `tests/test_wizard.py:102` | method | `WizardTests.test_identity_native_providers` | Check platform-specific identifiers and server key placement.
- `tests/test_wizard.py:116` | method | `WizardTests.test_identity_saved_plan_and_comparison` | Verify persistence, configuration drift and dependency invalidation.
- `tests/test_wizard.py:131` | method | `WizardTests.test_identity_duplicate_client_refused` | Reject duplicate registrations before persistence.
- `tests/test_wizard.py:137` | method | `WizardTests.test_environment_policy_changes_reopen_limits_without_changing_scope` | Recheck quotas after policy changes while preserving the requested scope.
- `tests/test_wizard.py:148` | method | `WizardTests.test_multilingual_and_storage_limits` | Reject single-language setups and invalid storage or retention values.
- `tests/test_wizard.py:168` | method | `WizardTests.test_profiles_have_distinct_questions_and_all_game_groups` | Check profiles have distinct questions and all game groups.
- `tests/test_wizard.py:183` | method | `WizardTests.test_conditional_branch_changes_and_hidden_answers_are_retained` | Check conditional branch changes and hidden answers are retained.
- `tests/test_wizard.py:195` | method | `WizardTests.test_transitive_invalidation_preserves_unrelated_answers` | Check transitive invalidation preserves unrelated answers.
- `tests/test_wizard.py:206` | method | `WizardTests.test_mixed_deliverables_and_profile_switch_keep_history` | Check mixed deliverables and profile switch keep history.
- `tests/test_wizard.py:222` | method | `WizardTests.test_answer_types_provenance_unknown_and_na` | Check answer types provenance unknown and na.
- `tests/test_wizard.py:239` | method | `WizardTests.test_custom_and_unknown_answers_never_claim_qualified_support` | Check custom and unknown answers never claim qualified support.
- `tests/test_wizard.py:246` | method | `WizardTests.test_godot_csharp_web_conflict_and_language_switch` | Check godot csharp web conflict and language switch.
- `tests/test_wizard.py:259` | method | `WizardTests.test_portable_session_references` | Verify portable wizard roots and read-only migration of Windows, UNC and Unix sessions.
- `tests/test_wizard.py:276` | method | `WizardTests.test_saved_resume_preserves_state_and_rejects_collision` | Check saved resume preserves state and rejects collision.
- `tests/test_wizard.py:286` | method | `WizardTests.test_stale_writer_lock_and_failed_replace_preserve_previous_save` | Check stale writer lock and failed replace preserve previous save.
- `tests/test_wizard.py:305` | method | `WizardTests.test_macos_system_alias_preserves_nested_link_guard` | Check macos system alias preserves nested link guard.
- `tests/test_wizard.py:316` | method | `WizardTests.test_symlink_state_parent_refused` | Check symlink state parent refused.
- `tests/test_wizard.py:328` | method | `WizardTests.test_malformed_state_and_duplicate_keys_fail_without_overwrite` | Check malformed state and duplicate keys fail without overwrite.
- `tests/test_wizard.py:345` | method | `WizardTests.test_invalid_metadata_timestamp_history_and_boolean_schema_fail` | Check invalid metadata timestamp history and boolean schema fail.
- `tests/test_wizard.py:353` | method | `WizardTests.test_interactive_family_selection_and_noninteractive_edits` | Check interactive family selection and noninteractive edits.
- `tests/test_wizard.py:370` | method | `WizardTests.test_existing_inventory_is_path_only_and_preview_writes_nothing` | Check existing inventory is path only and preview writes nothing.
- `tests/test_wizard.py:383` | method | `WizardTests.test_inventory_failure_is_reported_before_any_state_write` | Check inventory failure is reported before any state write.
- `tests/test_wizard.py:384` | function | `WizardTests.test_inventory_failure_is_reported_before_any_state_write.unreadable` | Simulate an inaccessible inventory directory.
- `tests/test_wizard.py:391` | method | `WizardTests.test_interactive_back_defer_review_quit_and_resume` | Check interactive back defer review quit and resume.
- `tests/test_wizard.py:405` | method | `WizardTests.test_interrupted_input_preserves_accepted_answers` | Check interrupted input preserves accepted answers.
- `tests/test_wizard.py:411` | method | `WizardTests.test_export_preview_no_overwrite_and_cli_invalid_input` | Check export preview no overwrite and cli invalid input.
- `tests/test_wizard.py:426` | method | `WizardTests.test_host_question_api_is_read_only_and_respects_conditional_visibility` | Check host question api is read only and respects conditional visibility.

## security/AspNetCore/ProtectedEndpoints.cs

- `security/AspNetCore/ProtectedEndpoints.cs:8` | class | `ProtectedEndpoints` | Attach ASP.NET security controls to Minimal API handlers.
- `security/AspNetCore/ProtectedEndpoints.cs:11` | method | `ProtectedEndpoints.RequireSdlcAccess` | Require authentication, rate limits and resource approval before execution.
- `security/AspNetCore/ProtectedEndpoints.cs:36` | method | `ProtectedEndpoints.RequireFormProtection` | Limit request size and validate the antiforgery token.

## security/AspNetCore/SecurityGate.cs

- `security/AspNetCore/SecurityGate.cs:11` | class | `SecurityRegistration` | Register security services with ASP.NET dependency injection.
- `security/AspNetCore/SecurityGate.cs:13` | method | `SecurityRegistration.AddSdlcSecurity` | Bind required audit and notification adapters, protection and authorization.
- `security/AspNetCore/SecurityGate.cs:25` | class | `SecurityGate` | Coordinate request authentication and audited authorization.
- `security/AspNetCore/SecurityGate.cs:27` | method | `SecurityGate.CheckAsync` | Check a named authentication scheme and evaluate the server resource.
- `security/AspNetCore/SecurityGate.cs:61` | method | `SecurityGate.RecordAsync` | Audit access decisions, log safe context and notify on non-grants.

## security/Data/SecretEnvelope.cs

- `security/Data/SecretEnvelope.cs:6` | class | `SecretEnvelope` | Implement time-limited ASP.NET data protection.
- `security/Data/SecretEnvelope.cs:8` | method | `SecretEnvelope.Protector` | Isolate values by tenant and use.
- `security/Data/SecretEnvelope.cs:15` | method | `SecretEnvelope.Seal` | Protect a value with a positive lifetime.
- `security/Data/SecretEnvelope.cs:21` | method | `SecretEnvelope.Open` | Recover a scoped, unexpired protected value.

## security/Domain/Contracts.cs

- `security/Domain/Contracts.cs:4` | record | `ResourceScope` | Describe tenant, owner and permission for a trusted resource.
- `security/Domain/Contracts.cs:6` | enum | `Outcome` | Represent grant, challenge, denial and error outcomes.
- `security/Domain/Contracts.cs:8` | record | `SecurityEvent` | Carry safe correlated authorization event fields.
- `security/Domain/Contracts.cs:10` | interface | `IAuditSink` | Define a host audit integration.
- `security/Domain/Contracts.cs:12` | method | `IAuditSink.RecordAsync` | Persist an authorization audit record.
- `security/Domain/Contracts.cs:15` | interface | `INotificationSink` | Define a host notification integration.
- `security/Domain/Contracts.cs:17` | method | `INotificationSink.NotifyAsync` | Route a security event through approved channels.
- `security/Domain/Contracts.cs:20` | interface | `ISecretEnvelope` | Define protection for temporary values.
- `security/Domain/Contracts.cs:22` | method | `ISecretEnvelope.Seal` | Specify protection within a tenant and purpose.
- `security/Domain/Contracts.cs:23` | method | `ISecretEnvelope.Open` | Specify recovery within the original scope.

## security/Logic/AccessRules.cs

- `security/Logic/AccessRules.cs:6` | class | `AccessRules` | Evaluate server-side resource permissions.
- `security/Logic/AccessRules.cs:9` | method | `AccessRules.Allows` | Require one authenticated identity, tenant, permission and applicable ownership.
