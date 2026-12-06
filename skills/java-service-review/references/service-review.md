# Review the change across the Micronaut service

## Map changed behavior

The context agent groups hunks by behavior or contract, including removed and renamed definitions. For each group, record the changed surface, the known entry point and consumer, relevant base and head definitions, authoritative guidance or expected behavior, and a nearest analogous feature. Mark open questions and sources the checkout cannot supply. Keep unassigned production changes visible. A group can span code, config, API specs, migrations, and tests.

Use two complementary searches for reuse and compatibility when relevant:

1. Search for exact anchors from the change, such as the route fragment, wire field, query key, config key, class or method name, table or SQL fragment, error code, mapper call, or event name. Include absent old names and still-present consumers when something was renamed or removed. Search relevant modules plus checked-in schemas, configuration, and tests.
2. Record the responsibility, likely owner, and behavioral signature for Standards to search. The service-behavior agent traces runtime consequences if overlapping implementations behave differently.

## Review service behavior independently

The service-behavior agent uses the pinned change map without seeing the Standards, Spec, or script results. Trace each relevant behavior group across layers in the base and head. Select the lenses below based on the changed surface. Follow a trace far enough to determine the actual behavior, including when effects occur in unchanged code.

| Changed surface | What to trace |
| --- | --- |
| Controller, filter, DTO, or API spec | Follow route matching, binding, validation, and serialization through existing callers and documented REST contracts. Compare omitted, empty, repeated, and invalid inputs as applicable. Check response shape, status, error mapping, pagination or ordering, and backward compatibility. |
| Service, client, bean, or configuration | Compare defaults and environment overrides, bean selection, thread execution for blocking work, timeout and retry propagation, partial failure, and return or exception handling. Verify the version and active configuration from the repo when behavior depends on them. |
| Repository, write path, migration, or event | Follow query filters, ordering, ownership or tenant constraints, writes and transaction boundaries. Check duplicate delivery, retry after partial success, old data, and overlapping deployment versions when relevant. |
| Shared helper or cross-cutting change | Locate unchanged consumers and compare behaviors they depend on. Check whether an existing owner, validator, mapper, configuration model, or query already implements the change. Compare how analogous features are wired. |

For each examined group return a concise trace and either a candidate, evidence that the apparent concern is handled, or an unresolved question. Each candidate includes the changed line, the trigger, expected versus actual behavior, concrete impact, and evidence. Treat an untested claim as a coverage gap unless the source supports a specific failure. Treat applicable written org and repository rules as evidence, and describe conflicts in the private summary. Use existing tests as source evidence.

### Trace high-risk failure paths

For each applicable boundary, record the invariant, the observed before/after execution, one concrete failure or interleaving, the closest safeguard, and any missing evidence. Prefer the scenario with the greatest plausible impact.

| Trigger | Evidence to trace |
| --- | --- |
| Changed writes, retries, or event handling | Order validation, locks, durable writes and commit, external effects, publication, acknowledgement, and durable deduplication. When retry or replay can repeat an effect, trace the failure after that effect succeeds but before acknowledgement or durable deduplication, then follow the next attempt. Cite the specific guard if the interval is unreachable and identify any missing evidence. Also trace other failure or concurrency windows when they could violate a distinct invariant. |
| Changed async work, cache, shared state, or tenant-sensitive operation | Trace which identity and tenant context the effective bean, interceptor, transaction, or executor receives across each hop. Check cache keys and downstream resource scope. For concurrent state changes, trace two operations that can overlap and identify what enforces atomicity or ordering. |
| Changed client, fan-out, database access, or retry policy | Trace the caller's deadline, each downstream timeout, retry and cancellation, and any blocking work across pools or queues. Estimate work per request or batch from available fan-out, cardinality and limits. Where plans or workload data are missing, state what remains unknown. |
| Changed migration, data representation, feature flag, or deployment config | Compare old and new binaries with relevant before, transitional, and after states. For destructive changes or changes to stored formats, explicitly trace each supported rollback pairing of executable version and schema or data state after the irreversible step or new-format write. Cite the supported rollback policy, or mark it as unknown. Inspect readiness gates, activation order, DDL lock exposure and interrupted backfills when relevant. Identify the signal that would expose a stalled rollout and check new telemetry for sensitive data or unbounded cardinality. |

## Apply all seven review dimensions

Consider every dimension for the behavior groups in scope. Follow the named owner for each. Record concrete evidence or a material gap for applicable dimensions.

| Dimension | Agent and review task |
| --- | --- |
| Correctness | **Spec and service behavior.** Trace intended and actual outcomes for validated input, boundary input, and reachable failure conditions. Check nulls, defaults, ordering, state changes, and partial failure when relevant. |
| Security | **Service behavior.** Review changed trust boundaries in source. Trace authorization and tenant scoping from entry point to resource and access checks, untrusted values to sensitive operations and their controls, and sensitive data to responses or logs. Report the affected control and remediation as a defensive code review. |
| Design | **Standards.** Verify ownership, architecture and dependency direction against the repo's comparable features. Compare behavior before recommending reuse or consolidation. |
| Readability | **Standards.** Flag misleading names, hidden side effects, or complex control flow when there is a concrete risk of maintaining the behavior incorrectly. Cite the affected code and give a local improvement. |
| Test adequacy | **Spec and service behavior.** Read the actual test assertions and setup for the affected path. Point to the specific contract or failure scenario that could regress while the current tests stay green. |
| Performance | **Service behavior.** Trace work on relevant request, batch, and data paths. Look for repeated I/O or queries per item, unbounded fetches, expensive allocations, and blocking work on the wrong executor. For index concerns, inspect the changed query, ordering and schema and describe why the existing index may be insufficient. Mark uncertain cost assumptions for verification. |
| Backward compatibility | **Service behavior and Spec.** Compare old and new callers and the API, event, data, and configuration contracts. Check legacy inputs, wire formats, existing stored data, and mixed deployment versions when affected. Cite a consumer or contract for claims about breakage. |

## Challenge the fused result

The verification agent independently opens the code at both commits. For each candidate, try to disprove it by checking the closest counterexample: an earlier guard, a framework default, a caller constraint, an environment override, a transaction boundary, or a documented exception. For reuse, verify actual equivalence. For a contract change, show a reachable caller or a contract source and the before/after behavior. Use a changed line for an inline suggestion and retain an issue privately if no reliable anchor exists.

With the comparison, head, and target-tip SHAs, independently rerun the [pinned path inventories](context.md#account-for-the-entire-pr-diff) for the PR and, when the target advanced, the target-side changes. Reconcile the PR inventory with the change map and returned traces. Check target overlaps by contract, schema, or configuration key across files. Report an unresolved interaction when pinned evidence cannot establish combined behavior. Check that high-risk traces cover the required failure windows and rollback pairings. Independently trace the highest-risk path with thin or absent evidence, even if no candidate exists yet. A finding from that trace follows the same fusion, verification, and prior-comment check as a reviewer finding. Synthesis reports which behaviors were traced and which remain unresolved, even if no comments survive.

## Measure improvement on work PRs

Compare the team's current review workflow and this skill on six historical PR heads with the same target, comparison commit, guidance, description, existing threads, and CI results. Include a green-CI regression after a committed effect, differently named reuse, an intentional lookalike, a clean PR, a mixed PR with a target-side migration or production overlay, and a missing-context PR. Keep later fixes and incident explanations out of reviewer inputs.

Have service owners judge de-identified drafts by root cause. Count postable new findings, known issues caught or missed by priority, noisy drafts, repeated comments, and unresolved coverage gaps separately. Track active human reviewer time and elapsed review time. Match a correctly suppressed finding to its original discussion. For the pilot, check that known high-impact issues with available evidence surface, the clean and intentional-lookalike cases stay free of spurious comments, and every high-risk path in the mixed PR has an explicit coverage disposition.
