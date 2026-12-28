# Class and function map

## install.ps1

- `install.ps1:23` | function | `Assert-SdlcDirectory` | Reject redirected installation directories.
- `install.ps1:32` | function | `Get-SdlcHash` | Calculate the SHA-256 of an installed file.
- `install.ps1:35` | function | `Add-SdlcWrite` | Stage a reversible file write.

## install.sh

- `install.sh:6` | function | `fail` | Report an installation error and exit.
- `install.sh:7` | function | `directory` | Check that a destination is absolute and unlinked.
- `install.sh:26` | function | `host_path` | Resolve the selected host directory.
- `install.sh:37` | function | `cleanup` | Roll back incomplete changes and release the install lock.

## scripts/adopt.py

- `scripts/adopt.py:13` | function | `integration_text` | Build the project instruction snippet.
- `scripts/adopt.py:25` | function | `plan` | Preflight a framework snapshot and both host adapters.
- `scripts/adopt.py:73` | function | `install` | Write a planned snapshot without overwriting files.
- `scripts/adopt.py:82` | function | `main` | Preview or apply adoption from the CLI.

## scripts/agent_eval.py

- `scripts/agent_eval.py:14` | function | `relative_path` | Validate fixture-relative paths.
- `scripts/agent_eval.py:21` | function | `load_cases` | Parse and validate the scenario catalog.
- `scripts/agent_eval.py:63` | function | `prepare` | Create a fresh evaluation workspace.
- `scripts/agent_eval.py:78` | function | `grade` | Check protected files and run the scenario tests.
- `scripts/agent_eval.py:150` | function | `main` | List, prepare or grade scenarios.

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
- `scripts/code_map.py:33` | function | `inventory` | Enumerate framework declarations using registered parsers.
- `scripts/code_map.py:44` | function | `check_map` | Compare source locations and names with documented entries.

## scripts/install_orch.py

- `scripts/install_orch.py:13` | function | `digest` | Fingerprint skill bytes.
- `scripts/install_orch.py:17` | function | `preference` | Locate the optional personal rules file.
- `scripts/install_orch.py:25` | function | `standalone` | Read and validate the self-contained skill.
- `scripts/install_orch.py:38` | function | `safe` | Reject redirected user paths.
- `scripts/install_orch.py:46` | function | `replace` | Atomically update or remove a managed file.
- `scripts/install_orch.py:60` | function | `read` | Read a file if present.
- `scripts/install_orch.py:64` | function | `register` | Plan or apply installation, rollback, removal or checks.
- `scripts/install_orch.py:145` | function | `main` | Dispatch the per-user installer CLI.

## scripts/project_wizard.py

- `scripts/project_wizard.py:16` | function | `choose_profile` | Select a project family and profile.
- `scripts/project_wizard.py:35` | function | `parse_input` | Convert user input to typed wizard choices.
- `scripts/project_wizard.py:37` | function | `parse_input.selection` | Resolve a single choice by number or label.
- `scripts/project_wizard.py:47` | function | `interactive` | Guide a resumable interview and save answers.
- `scripts/project_wizard.py:110` | function | `parser` | Declare wizard commands and arguments.
- `scripts/project_wizard.py:148` | function | `main` | Run the selected wizard operation.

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

## scripts/sync_adapters.py

- `scripts/sync_adapters.py:8` | function | `metadata` | Read skill name and description.
- `scripts/sync_adapters.py:16` | function | `wrappers` | Generate Codex and Claude skill files.
- `scripts/sync_adapters.py:39` | function | `sync` | Check or regenerate host entries.
- `scripts/sync_adapters.py:59` | function | `main` | Run synchronization or drift checks.

## scripts/validate_framework.py

- `scripts/validate_framework.py:17` | function | `inside_file` | Resolve an existing file inside the framework.
- `scripts/validate_framework.py:30` | function | `required_string` | Read a required nonempty string.
- `scripts/validate_framework.py:35` | function | `load_json` | Parse a JSON document.
- `scripts/validate_framework.py:42` | function | `validate_evidence` | Validate verification evidence.
- `scripts/validate_framework.py:81` | function | `validate_raci` | Check responsibility assignments and accountability.
- `scripts/validate_framework.py:115` | function | `validate_links` | Check local Markdown link targets.
- `scripts/validate_framework.py:135` | function | `validate` | Validate manifest, rules, map, adapters and supporting records.
- `scripts/validate_framework.py:193` | function | `main` | Run framework or record validation from the CLI.

## scripts/wizard_core.py

- `scripts/wizard_core.py:20` | function | `stamp` | Produce a timestamp with time zone.
- `scripts/wizard_core.py:24` | function | `require` | Reject an unmet invariant.
- `scripts/wizard_core.py:29` | function | `nonempty` | Check for meaningful text.
- `scripts/wizard_core.py:33` | function | `redirected` | Identify linked or redirected paths.
- `scripts/wizard_core.py:42` | function | `zoned_timestamp` | Check a timestamp includes its time zone.
- `scripts/wizard_core.py:51` | function | `digest` | Fingerprint state file contents.
- `scripts/wizard_core.py:55` | function | `read_json` | Parse bounded JSON with strict keys and values.
- `scripts/wizard_core.py:58` | function | `read_json.unique` | Reject duplicate JSON keys.
- `scripts/wizard_core.py:64` | function | `read_json.constant` | Reject nonstandard JSON constants.
- `scripts/wizard_core.py:69` | function | `shared_nodes` | Build shared wizard questions for each app or game profile.
- `scripts/wizard_core.py:71` | function | `shared_nodes.node_id` | Qualify a shared decision ID with the active profile.
- `scripts/wizard_core.py:87` | function | `load_catalog` | Validate wizard profiles and their decision graphs.
- `scripts/wizard_core.py:137` | function | `load_catalog.visit` | Traverse graph dependencies and detect cycles.
- `scripts/wizard_core.py:162` | function | `profile` | Find a named decision profile.
- `scripts/wizard_core.py:168` | function | `validate_value` | Validate the type and choices of an answer.
- `scripts/wizard_core.py:187` | function | `validate_session` | Validate a saved wizard session.
- `scripts/wizard_core.py:218` | function | `validate_answer` | Check an individual answer record.
- `scripts/wizard_core.py:230` | function | `inventory` | Inspect project manifest paths without reading secrets.
- `scripts/wizard_core.py:236` | function | `inventory.report_error` | Propagate directory traversal errors.
- `scripts/wizard_core.py:253` | function | `new_session` | Initialize a wizard session.
- `scripts/wizard_core.py:263` | function | `event` | Record a timestamped session event.
- `scripts/wizard_core.py:267` | function | `add_deliverable` | Add a deliverable and its profile.
- `scripts/wizard_core.py:274` | function | `switch_profile` | Change the active profile and preserve history.
- `scripts/wizard_core.py:284` | function | `visibility` | Evaluate question visibility.
- `scripts/wizard_core.py:293` | function | `answer_node` | Apply an answer and invalidate affected decisions.
- `scripts/wizard_core.py:326` | function | `conflicts` | Find conflicting decisions.
- `scripts/wizard_core.py:337` | function | `questions` | Collect visible questions.
- `scripts/wizard_core.py:344` | function | `summary` | Render a project decision summary.
- `scripts/wizard_core.py:382` | function | `layer_statuses` | Compute progress for each decision layer.
- `scripts/wizard_core.py:405` | function | `safe_destination` | Check output paths and normalize safe system aliases.
- `scripts/wizard_core.py:419` | function | `save_session` | Validate and persist a session.
- `scripts/wizard_core.py:426` | function | `atomic_write` | Guard file updates with a lock and digest.
- `scripts/wizard_core.py:462` | function | `load_session` | Read a consistent session and fingerprint.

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
- `tests/test_agent_eval.py:136` | method | `AgentEvalTests.test_invalid_case_inventory_rejected` | Check invalid case inventory rejected.
- `tests/test_agent_eval.py:152` | method | `AgentEvalTests.test_cli_failure_is_nonzero_without_traceback` | Check cli failure is nonzero without traceback.

## tests/test_framework.py

- `tests/test_framework.py:19` | class | `PersonalInstallTests` | Check standalone install behavior.
- `tests/test_framework.py:20` | method | `PersonalInstallTests.test_preview_install_and_repeat` | Check preview install and repeat.
- `tests/test_framework.py:34` | method | `PersonalInstallTests.test_collision_preserves_both_hosts` | Check collision preserves both hosts.
- `tests/test_framework.py:46` | class | `FrameworkTests` | Check framework validation and adapter drift.
- `tests/test_framework.py:47` | method | `FrameworkTests.setUp` | Copy a clean validation fixture.
- `tests/test_framework.py:54` | method | `FrameworkTests.test_baseline_is_consistent` | Check baseline is consistent.
- `tests/test_framework.py:57` | method | `FrameworkTests.test_map_rejects_missing_duplicate_and_empty_descriptions` | Check map rejects missing duplicate and empty descriptions.
- `tests/test_framework.py:69` | method | `FrameworkTests.test_map_tracks_qualified_names` | Check map tracks qualified names.
- `tests/test_framework.py:75` | method | `FrameworkTests.test_missing_required_file_fails` | Check missing required file fails.
- `tests/test_framework.py:79` | method | `FrameworkTests.test_broken_link_fails` | Check broken link fails.
- `tests/test_framework.py:84` | method | `FrameworkTests.test_link_escape_fails_even_when_file_exists` | Check link escape fails even when file exists.
- `tests/test_framework.py:90` | method | `FrameworkTests.test_encoded_link_and_code_example` | Check encoded link and code example.
- `tests/test_framework.py:96` | method | `FrameworkTests.test_version_drift_fails` | Check version drift fails.
- `tests/test_framework.py:100` | method | `FrameworkTests.test_adapter_drift_is_detected_and_check_does_not_write` | Check adapter drift is detected and check does not write.
- `tests/test_framework.py:108` | method | `FrameworkTests.test_unregistered_skill_fails` | Check unregistered skill fails.
- `tests/test_framework.py:114` | method | `FrameworkTests.test_wrapper_symlink_parent_cannot_write_outside` | Check wrapper symlink parent cannot write outside.
- `tests/test_framework.py:126` | method | `FrameworkTests.test_manifest_path_escape_fails` | Check manifest path escape fails.
- `tests/test_framework.py:134` | method | `FrameworkTests.test_invalid_manifest_shape_has_readable_error` | Check invalid manifest shape has readable error.
- `tests/test_framework.py:138` | method | `FrameworkTests.test_cli_missing_optional_record_exits_nonzero` | Check cli missing optional record exits nonzero.
- `tests/test_framework.py:146` | class | `RecordTests` | Exercise evidence and RACI validation.
- `tests/test_framework.py:147` | method | `RecordTests.setUp` | Prepare a temporary evidence record.
- `tests/test_framework.py:160` | method | `RecordTests.evidence` | Validate the current evidence fixture.
- `tests/test_framework.py:164` | method | `RecordTests.test_executed_record_accepts_structural_contract` | Check executed record accepts structural contract.
- `tests/test_framework.py:167` | method | `RecordTests.test_evidence_commands_are_never_executed` | Check evidence commands are never executed.
- `tests/test_framework.py:173` | method | `RecordTests.test_pass_with_nonzero_exit_is_rejected` | Check pass with nonzero exit is rejected.
- `tests/test_framework.py:178` | method | `RecordTests.test_failed_record_requires_nonzero_exit` | Check failed record requires nonzero exit.
- `tests/test_framework.py:185` | method | `RecordTests.test_boolean_exit_is_rejected` | Check boolean exit is rejected.
- `tests/test_framework.py:190` | method | `RecordTests.test_missing_output_is_rejected` | Check missing output is rejected.
- `tests/test_framework.py:195` | method | `RecordTests.test_output_escape_is_rejected` | Check output escape is rejected.
- `tests/test_framework.py:200` | method | `RecordTests.test_unzoned_timestamp_is_rejected` | Check unzoned timestamp is rejected.
- `tests/test_framework.py:205` | method | `RecordTests.test_unverified_needs_reason` | Check unverified needs reason.
- `tests/test_framework.py:210` | method | `RecordTests.test_duplicate_check_ids_are_rejected` | Check duplicate check ids are rejected.
- `tests/test_framework.py:215` | method | `RecordTests.test_malformed_record_is_rejected` | Check malformed record is rejected.
- `tests/test_framework.py:220` | method | `RecordTests.test_raci_requires_one_non_agent_accountable_and_responsible` | Check raci requires one non agent accountable and responsible.
- `tests/test_framework.py:237` | class | `AdoptionTests` | Check project adoption and conflict protection.
- `tests/test_framework.py:238` | method | `AdoptionTests.setUp` | Create a fresh target directory.
- `tests/test_framework.py:243` | method | `AdoptionTests.test_preview_has_no_writes` | Check preview has no writes.
- `tests/test_framework.py:250` | method | `AdoptionTests.test_preserves_existing_instructions_and_installs_valid_snapshot` | Check preserves existing instructions and installs valid snapshot.
- `tests/test_framework.py:264` | method | `AdoptionTests.test_all_adapters_install_and_validate` | Check all adapters install and validate.
- `tests/test_framework.py:288` | method | `AdoptionTests.test_both_hosts_share_snapshot_and_preserve_rules` | Check both hosts share snapshot and preserve rules.
- `tests/test_framework.py:301` | method | `AdoptionTests.test_both_hosts_preflight_second_host_before_writing` | Check both hosts preflight second host before writing.
- `tests/test_framework.py:310` | method | `AdoptionTests.test_collision_refuses_before_any_write` | Check collision refuses before any write.
- `tests/test_framework.py:319` | method | `AdoptionTests.test_existing_installation_refused` | Check existing installation refused.
- `tests/test_framework.py:324` | method | `AdoptionTests.test_file_in_destination_parent_refused` | Check file in destination parent refused.
- `tests/test_framework.py:330` | method | `AdoptionTests.test_source_or_descendant_target_refused` | Check source or descendant target refused.
- `tests/test_framework.py:334` | method | `AdoptionTests.test_symlink_parent_refused` | Check symlink parent refused.

## tests/test_full_install.py

- `tests/test_full_install.py:16` | class | `FullInstallTests` | Exercise platform installers across the release lifecycle.
- `tests/test_full_install.py:17` | method | `FullInstallTests.setUp` | Prepare a disposable user profile.
- `tests/test_full_install.py:30` | method | `FullInstallTests.archive` | Build a platform-specific test archive.
- `tests/test_full_install.py:45` | method | `FullInstallTests.launch` | Run the installer and check its exit status.
- `tests/test_full_install.py:56` | method | `FullInstallTests.test_install_reinstall_upgrade_and_preserve_edits` | Check install reinstall upgrade and preserve edits.
- `tests/test_full_install.py:88` | method | `FullInstallTests.test_refuse_linked_destination` | Check refuse linked destination.

## tests/test_portable.py

- `tests/test_portable.py:17` | class | `PortableTests` | Test user registrations, comparisons and recovery.
- `tests/test_portable.py:18` | method | `PortableTests.setUp` | Prepare a clean user home.
- `tests/test_portable.py:24` | method | `PortableTests.install` | Invoke the Codex installer against a fixture.
- `tests/test_portable.py:27` | method | `PortableTests.test_only_one_file_required` | Check only one file required.
- `tests/test_portable.py:45` | method | `PortableTests.test_codex_discovery_directory` | Check codex discovery directory.
- `tests/test_portable.py:49` | method | `PortableTests.test_legacy_skill_prevents_ambiguous_registration` | Check legacy skill prevents ambiguous registration.
- `tests/test_portable.py:57` | method | `PortableTests.test_private_settings_and_independent_profiles` | Check private settings and independent profiles.
- `tests/test_portable.py:74` | method | `PortableTests.test_host_selection_upgrade_doctor_rollback_and_removal` | Check host selection upgrade doctor rollback and removal.
- `tests/test_portable.py:90` | method | `PortableTests.test_corrupt_rollback_is_refused` | Check corrupt rollback is refused.
- `tests/test_portable.py:100` | method | `PortableTests.test_failed_upgrade_restores_registration` | Check failed upgrade restores registration.
- `tests/test_portable.py:109` | function | `PortableTests.test_failed_upgrade_restores_registration.reject` | Simulate failed upgrade receipt writing.
- `tests/test_portable.py:119` | method | `PortableTests.test_user_edit_protected` | Check user edit protected.
- `tests/test_portable.py:127` | method | `PortableTests.test_interrupted_uninstall_restores_entry` | Check interrupted uninstall restores entry.
- `tests/test_portable.py:132` | function | `PortableTests.test_interrupted_uninstall_restores_entry.fail_receipt` | Simulate interrupted receipt removal.
- `tests/test_portable.py:142` | method | `PortableTests.test_upstream_drift` | Check upstream drift.
- `tests/test_portable.py:148` | method | `PortableTests.test_comparison_requires_paired_evidence` | Check comparison requires paired evidence.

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
- `tests/test_review_cycle.py:468` | method | `TemplateAndCliTests.test_cli_runs_the_whole_flow` | Check cli runs the whole flow.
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
- `tests/test_wizard.py:57` | method | `WizardTests.test_shared_defaults_cover_every_profile` | Check every profile requires environment, shared layer, language and service decisions.
- `tests/test_wizard.py:67` | method | `WizardTests.test_environment_policy_changes_reopen_limits_without_changing_scope` | Recheck quotas after policy changes while preserving the requested scope.
- `tests/test_wizard.py:78` | method | `WizardTests.test_multilingual_and_storage_limits` | Reject single-language setups and invalid storage or retention values.
- `tests/test_wizard.py:98` | method | `WizardTests.test_profiles_have_distinct_questions_and_all_game_groups` | Check profiles have distinct questions and all game groups.
- `tests/test_wizard.py:109` | method | `WizardTests.test_conditional_branch_changes_and_hidden_answers_are_retained` | Check conditional branch changes and hidden answers are retained.
- `tests/test_wizard.py:121` | method | `WizardTests.test_transitive_invalidation_preserves_unrelated_answers` | Check transitive invalidation preserves unrelated answers.
- `tests/test_wizard.py:132` | method | `WizardTests.test_mixed_deliverables_and_profile_switch_keep_history` | Check mixed deliverables and profile switch keep history.
- `tests/test_wizard.py:148` | method | `WizardTests.test_answer_types_provenance_unknown_and_na` | Check answer types provenance unknown and na.
- `tests/test_wizard.py:165` | method | `WizardTests.test_custom_and_unknown_answers_never_claim_qualified_support` | Check custom and unknown answers never claim qualified support.
- `tests/test_wizard.py:172` | method | `WizardTests.test_godot_csharp_web_conflict_and_language_switch` | Check godot csharp web conflict and language switch.
- `tests/test_wizard.py:181` | method | `WizardTests.test_saved_resume_preserves_state_and_rejects_collision` | Check saved resume preserves state and rejects collision.
- `tests/test_wizard.py:191` | method | `WizardTests.test_stale_writer_lock_and_failed_replace_preserve_previous_save` | Check stale writer lock and failed replace preserve previous save.
- `tests/test_wizard.py:210` | method | `WizardTests.test_macos_system_alias_preserves_nested_link_guard` | Check macos system alias preserves nested link guard.
- `tests/test_wizard.py:221` | method | `WizardTests.test_symlink_state_parent_refused` | Check symlink state parent refused.
- `tests/test_wizard.py:233` | method | `WizardTests.test_malformed_state_and_duplicate_keys_fail_without_overwrite` | Check malformed state and duplicate keys fail without overwrite.
- `tests/test_wizard.py:250` | method | `WizardTests.test_invalid_metadata_timestamp_history_and_boolean_schema_fail` | Check invalid metadata timestamp history and boolean schema fail.
- `tests/test_wizard.py:258` | method | `WizardTests.test_interactive_family_selection_and_noninteractive_edits` | Check interactive family selection and noninteractive edits.
- `tests/test_wizard.py:275` | method | `WizardTests.test_existing_inventory_is_path_only_and_preview_writes_nothing` | Check existing inventory is path only and preview writes nothing.
- `tests/test_wizard.py:286` | method | `WizardTests.test_inventory_failure_is_reported_before_any_state_write` | Check inventory failure is reported before any state write.
- `tests/test_wizard.py:287` | function | `WizardTests.test_inventory_failure_is_reported_before_any_state_write.unreadable` | Simulate an inaccessible inventory directory.
- `tests/test_wizard.py:294` | method | `WizardTests.test_interactive_back_defer_review_quit_and_resume` | Check interactive back defer review quit and resume.
- `tests/test_wizard.py:308` | method | `WizardTests.test_interrupted_input_preserves_accepted_answers` | Check interrupted input preserves accepted answers.
- `tests/test_wizard.py:314` | method | `WizardTests.test_export_preview_no_overwrite_and_cli_invalid_input` | Check export preview no overwrite and cli invalid input.
- `tests/test_wizard.py:329` | method | `WizardTests.test_host_question_api_is_read_only_and_respects_conditional_visibility` | Check host question api is read only and respects conditional visibility.
