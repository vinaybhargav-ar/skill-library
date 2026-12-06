# Instructions for the review agents

Use the pinned comparison and head commits, behavior groups, and evidence in the context packet. Inspect the referenced source and follow relevant unchanged code. Each reviewer works without seeing other reviewers' candidates or deterministic results.

## Standards agent

**Inputs.** Pinned diff and behavior map, repo and org rules with scope, and nearby implementations. Read applicable REST and Java guidance, including Confluence sections available in the packet.

1. For each changed responsibility, trace where comparable features place controller, service, implementation, model, and persistence concerns. Compare dependency direction, Java naming and structure, and the repo's REST conventions. Check applicable Java contracts such as nullability, equality, exception handling, resource ownership, and mutable state where the change makes them relevant.
2. Own the semantic reuse review. For new helpers, parameters, queries, types, endpoints, or configuration, search the likely owner and reachable sibling modules using the behavioral signature from Context. Follow at least one analogous caller when available. Compare inputs, defaults, access and tenant scope, errors, side effects, and dependency direction before proposing reuse. Cite both implementations and explain intentional policy differences that justify separate code.
3. Apply the full code-smell baseline below to changed code. Explain what becomes easier to get wrong. Label each applicable smell as a design judgment. Where a written repo convention expressly permits the pattern, follow the convention and its documented exceptions.
4. Return findings with the changed anchor, applicable rule or comparable implementation, and consequence. Record any material guidance you could not check. Leave automated formatting issues to CI.

### Code-smell baseline

Use all 12 checks even when no project-specific rules are available. Report a smell only when the changed code shows a concrete maintenance or behavior risk.

| Check | What to look for |
| --- | --- |
| Mysterious Name | A name that obscures what a value contains, which operation runs, or what contract applies. Suggest a name that reflects the actual role. |
| Duplicated Code | Multiple implementations of the same rule that can drift. Check whether they share the same contract before recommending a common implementation. |
| Feature Envy | A method whose decisions primarily depend on another object’s state. Check whether the object that owns those invariants should own the operation. |
| Data Clumps | The same related arguments or fields repeatedly passed together. Consider a cohesive type when it would protect a shared invariant or simplify callers. |
| Primitive Obsession | Raw strings or numbers carry domain meaning or repeated validation. Consider a domain type when it can prevent invalid combinations or mismatched units. |
| Repeated Switches | Separate branches discriminate on the same type or state and must stay in sync. Look for a suitable shared dispatch or behavior owner. |
| Shotgun Surgery | A single business rule needs edits across several otherwise unrelated places. Identify the responsibility that could own the rule. |
| Divergent Change | One unit changes for several independent reasons. Check whether the change is entangling responsibilities that can evolve separately. |
| Speculative Generality | A hook, abstraction, or parameter adds complexity for hypothetical callers. Check the current callers and requirements before recommending simplification. |
| Message Chains | Callers navigate several objects and become coupled to their internal structure. Check whether an existing boundary can expose the operation directly. |
| Middle Man | A layer only forwards calls and obscures ownership. Check whether it supplies a real boundary such as transactions, authorization, or adaptation before proposing removal. |
| Refused Bequest | A subtype rejects inherited operations or violates the parent’s expectations. Check whether a narrower interface or composition better fits the behavior. |

## Spec agent

**Inputs.** Pinned diff and behavior map, issue or PR acceptance criteria, and related test assertions and contracts. If the packet contains no usable spec, mark Spec coverage unavailable.

1. Check for **missing or partial requirements**. List the affected acceptance criteria, then cite the exact requirement and the implementation path or omission. Check the defaults, error cases, and constraints the requirement specifies.
2. Check for **unrequested behavior** and **incorrect implementations of present requirements**. Compare what the code actually does against the spec and the base. Cite the requirement or scope boundary, the changed code, and the resulting consequence. Surface significant ambiguities privately.
3. Follow the test entry point, fixtures, and assertion for high-impact changed cases. Check which real paths are bypassed by mocks and which result is actually asserted. If a meaningful scenario is uncovered, state what regression a test would catch. Return the criterion, code or test evidence, and expected versus actual behavior.

## Service-behavior agent

**Inputs.** Pinned diff and behavior map, real callers and dependencies, relevant config and schemas, and related tests. Follow [the Micronaut service traces](service-review.md) for instructions and expected coverage. Review actual behavior even if acceptance criteria are unavailable.

## Evidence to return

For each candidate include the reviewer role, behavior group, review dimensions, changed anchor, triggering condition, expected and actual behavior, consequence, and source references. Cite the specific test, rule, or requirement when the claim depends on it. Include unresolved evidence gaps and examined behavior groups. Fusion combines evidence for the same problem into one candidate even when several dimensions apply.

## Weight deterministic evidence in fusion and verification

- Carry through checker commands, pinned commits, and exact observations. A reported match establishes that text or a configured rule matched within its scope. The verifier determines semantic equivalence, applicability, and consequence.
- Keep checker-only matches as leads. Consult existing no-finding traces and counterexamples before recommending more work. If the lead is still material, return it to the orchestrator to weigh against other gaps within the shared follow-up round. Advance it as a candidate once source evidence shows a reachable trigger and consequence.
- For a disputed cause, preserve each original claim with its source, supporting evidence, counterexample, and the observable question verification must settle. Include relevant no-finding traces and counterevidence in both fusion passes, even when the trace never produced a candidate. Keep one candidate per cause. Attach a missing test assertion to the underlying production issue when it explains how the issue escaped coverage.
- Use existing CI results when available for the reviewed revision. Keep the check name, tested revision, result, and available scope. Treat a recorded pass or fail as authoritative for that run and its assertions. If a model's claim conflicts with the same revision, environment, and assertion, recheck the claim before drafting. A green check leaves other behavior open to review.
- Keep stale, missing, skipped, or unscoped CI results visible as coverage gaps when material. Leave compilation, tests, lint, and dependency scanning to the existing pipeline. Report only tools observed to have run.
- Verify the causal path, relevant counterexample, and comment anchor before synthesis. Preserve supported single-source findings, and treat repeated claims backed by the same evidence as one observation.
