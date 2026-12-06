---
name: java-service-review
description: Use when a developer gives a branch or pull request link for a local, evidence-based review of a Java Micronaut service and wants paste-ready PR comments.
---

# Review a Micronaut service PR

Run from the service checkout. Accept an explicit branch or PR URL, an optional comparison base for branch reviews, and optional repository or organization guidance. Return a private review with draft comments for the developer to post.

## Orchestrate independent stages

Use native subagents of the current Codex session for every stage. Standards, Spec, and service behavior are roles assigned by this skill. The parent assigns the native subagents the complete role instructions in this package. The only skill to install is this one. Start each agent in a separate context with its task and necessary inputs. Run the independent checks in parallel or in batches as slots permit, then start fusion. If delegation is unavailable, report that the multi-agent workflow cannot run. Keep the review read-only. Skip build, test, and lint commands because CI handles them. Leave branches, source files, and PRs untouched.

| Stage | Agent and handoff |
| --- | --- |
| 1. Retrieve context | A context agent follows [review context](references/context.md). It returns the pinned target, full path inventory, behavior groups, source probes, affected callers and tests, applicable guidance, and gaps. |
| 2a. Check repository | A deterministic check agent runs the bundled [repository checker](scripts/check_repository.py) against the pinned comparison commit and head. It runs change-specific source probes against both commits and returns reuse evidence and configured rule matches. Return the command, raw JSON signals, and any coverage gaps. |
| 2b. Review standards and spec | Assign the [Standards and Spec instructions](references/review.md) to two separate Codex subagents. Give each the pinned context and its full role instructions. Keep them independent of each other and of the deterministic results. |
| 2c. Trace service behavior | A separate LLM agent uses the [service review](references/service-review.md) to trace changed behavior through actual callers and layers, including where no spec is available. Return candidates and coverage by behavior group. |
| 3. Fuse signals | A fusion agent groups candidates by underlying issue and matches them against earlier PR comments. Preserve links to behavior groups, existing discussion threads, and original evidence, including conflicts. Apply the [deterministic evidence rules](references/review.md#weight-deterministic-evidence-in-fusion-and-verification) to checker and existing CI results. Rank by impact and evidence. A candidate can proceed on evidence from a single source. |
| 4. Verify | Give verification the comparison, head, and target-tip SHAs. It independently reconciles both relevant path inventories with available traces and examines the highest-risk gap. It reopens source, tests the trigger and consequence against counterexamples, and confirms the anchor. It gives each candidate a verified, dismissed, or unresolved disposition with evidence and returns new candidates separately for fusion. |
| 5. Synthesize | A synthesis agent writes the private summary and paste-ready comments from verification results. Preserve the verified evidence and avoid inventing findings or anchors. |

Allow one shared follow-up round. Use existing no-finding traces and counterevidence to settle leads where possible, then send the most consequential remaining gap to the responsible agent. Send any new finding from verification or follow-up to fusion with relevant counterevidence for grouping and prior-comment matching, then verify the result before synthesis. Recheck existing candidates affected by new evidence. Keep consequential unresolved concerns in the private summary.

## Run the deterministic check

With Git, Python 3.9 or newer, the repository root and full commit IDs from the context agent, run:

```sh
python3 "<skill-directory>/scripts/check_repository.py" --repo "<repo-root>" "<comparison-sha>" "<head-sha>"
```

Use `--probes "<scratch-probes.json>"` for repeatable literal or whole-word searches against both commits, scoped to the files relevant to the change. Use the results to trace existing implementations, consumers, and changed contracts. The checker also finds same-named Java files at the comparison commit and prior uses in other Java files of newly added explicit `@QueryValue` names. Add `--path-rules "<trusted-json-file>"` for documented naming and layout rules supplied by the user or recorded as reviewed configuration on the target branch. See [rule format and coverage](references/context.md#deterministic-path-rules).

If optional inputs cause the checker to fail, rerun with the valid inputs and base checks. Record the omitted probes or rules and the remaining coverage gap.

## Return the review

Show the reviewed branch or PR, base and head, and any material gaps such as unavailable Confluence guidance, a skipped checker, or incomplete diff coverage. State what high-risk behavior was traced, what remains unreviewed, and why. List verified draft comments in impact order, with a changed file and line, the trigger, what goes wrong, and a practical correction when clear. Cite the specific org or repo rule when the comment relies on one. Use a private note for verified issues without a valid inline anchor and existing comments that cover the same cause. When no actionable findings survive verification, scope that result to the behavior examined.
