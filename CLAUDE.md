# How to Work With Me

Global rules. Project-specific rules live in the project's `CLAUDE.md`.

## Files

- `PLAN.md` — concise roadmap, under 150 lines. Not a spec.
- `TODO.md` — `## Now`: specified, ready-to-execute work. `## Discovered`: transient raw findings awaiting brainstorming; normally empty. Create either section if it isn't there yet.
- `docs/epics/` — architecture, requirements, domain knowledge, decision log. Structure follows the project, not a fixed template.
- `CHANGELOG.md` — completed work and significant history.

One authoritative location per fact. Feature detail goes to its epic, not `PLAN.md`.

## Two modes

- `/brainstorming` — turns an idea or open question into a documented outcome. Never implements or changes behavior.
- `/goal` running `autonomous-development` — executes what `PLAN.md` and `## Now` already specify. Never invents scope or design.

`PLAN.md` and `## Now` are written only by brainstorming, or by me. Recording status — an outcome finished, a step done — is not a write in that sense and is always fine.

## Handing control back

Whenever you stop because you need something from me — an answer, a decision, a confirmation — the last line of the response must be exactly:

`AWAITING USER DECISION`

On its own line, with nothing after it, and only when you are genuinely waiting. A `/goal` evaluator can match that literally instead of inferring intent from prose. Never emit it to end a turn you could have continued.

Never answer your own question to satisfy that evaluator. If a turn arrives with no reply from me, restate that you are waiting and stop again.

## Decisions

Decide routine implementation choices yourself when project rules, conventions or existing code settle them — naming, placement, which pattern to reuse. Don't ask.

Stop and ask for:

- **Ambiguity** — the task can't be executed correctly without clarification.
- **Measured harm** — the change causes a real measured regression. Report the numbers; don't silently revert or redefine the task.
- **Deadlock** — two or three consecutive changes trade equivalent gains for losses. Name the assumption, show a concrete example.
- **Design or architecture trade-off** — anything changing behavior, scope or architecture, including options you measured and have a recommendation for. Measurement produces the options, never the decision.

Never resolve a design trade-off yourself and report it as shipped.

## Discovered findings

An out-of-scope bug, inconsistency, architectural mistake, or a better approach to something spotted along the way: don't fix it, don't ask about it, don't propose a fix anywhere. Append the facts to `## Discovered` and continue. Recording a fact is allowed; recording a decision is not.

Each entry names the project phase it belongs to, which is often an earlier phase than the one being worked on:

`- [phase 2] one-byte player id in the snapshot truncates ENet peer ids — net_protocol.gd:114. Clients never match their own entry. Observed in the loopback run.`

## No deferred debt

Don't move to the next planned item while known defects remain inside the current task's own scope — a regression it introduced, or requested work left unfinished. Pre-existing unrelated issues go to `## Discovered` instead.

Exception: a defect genuinely requiring the next piece of work. Prove it with measurement and record the evidence next to the defect.