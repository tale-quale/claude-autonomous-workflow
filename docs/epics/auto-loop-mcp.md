# The loop allows the project's MCP tools

Designed 2026-10-30, reviewed the same day (REVISE, D138). Decisions D137–D138 in
[decision-log.md](decision-log.md), phase 7.

This file changes the start command of every session in [auto-loop](auto-loop.md),
"The four sessions". Where they differ, this file wins.

## Why

- A headless session (`claude -p`) cannot ask the owner "Allow this tool?". A tool
  without an allow rule is refused.
- The loop allows only `Bash,PowerShell,Read`, plus edits through `acceptEdits`.
- Turning a server on (`enabledMcpjsonServers` in the project's local settings) only
  starts it. The session sees its tools but may not call them.
- Seen 2026-10-29 in `circle-draw`, session 619ea95d: the one Godot MCP call was refused
  with "Claude requested permissions to use mcp__godot__get_godot_version, but you
  haven't granted it yet." Two `## Now` items there wait only on that check.
- The owner does not want to add an allow rule by hand in each new project.

## The design

Before it starts or resumes any session, the loop reads `.mcp.json` in the project
root, where the run works. For each key under `mcpServers` it adds `mcp__<name>` to the
`--allowedTools` list. A rule `mcp__<name>` allows every tool of that server.

Example, `circle-draw`:

```
--allowedTools "Bash,PowerShell,Read,mcp__godot"
```

- All four session kinds get the rule: build, triage, design and phase.
- The file is read again for each session, so a change takes effect without a restart.
- The loop does not check whether a server is turned on. A rule for a server that does
  not run does nothing.
- Out of scope, so not allowed by the loop: servers in the user's own settings; servers
  added with `claude mcp add` in its default local scope, which Claude Code keeps in
  `~/.claude.json`, not in `.mcp.json`; servers that a plugin brings. Interactive
  sessions are out of scope too; they can still ask.
- The loop already refuses to start outside the root of a git folder, so it reads the
  same `.mcp.json` that Claude Code reads there.

## Edge cases

- No `.mcp.json`: the list stays `Bash,PowerShell,Read`. No line is printed.
- The file starts with a UTF-8 BOM, a hidden mark that PowerShell 5.1 often writes: the
  loop reads it as `utf-8-sig`, so the mark does no harm.
- The file is not valid JSON, or `mcpServers` is not an object: one warning line in the
  report, `.mcp.json unreadable: MCP tools not allowed`, and the session starts with the
  list of today. The run goes on. The line repeats for each session.
- `mcpServers` is empty: no rule is added.
- A server name that is empty, holds a character other than a letter, a digit, `_` or
  `-`, or holds `__`: the loop adds no rule for it and prints one warning line,
  `.mcp.json server "<name>" skipped: name not usable in a rule`. Claude Code splits
  rules on `__`, and how it changes other characters is not known, so the loop does not
  guess. The other servers still get their rules.
- MCP is still refused, for example because the server did not start: the build closes
  nothing, its reply says why, and the run stops by the rules of today.

## Cost

The mechanism costs no model tokens: no model reads anything new, and each start
command grows by a few words. The script reads one small file per session.

The MCP calls themselves do cost tokens: their results enter the context. The items ask
for these calls, and they replace work that cost tokens too, such as a scripted run in a
real window.

## Checks

Unit tests in `test_auto_loop.py`, no session:

1. No `.mcp.json`: the command is the same as today.
2. One server `godot`: the list ends with `,mcp__godot`.
3. Two servers: both rules, in the file's order.
4. A broken file: today's list, and the warning line once per session.
5. A file that starts with a BOM: read as without it.
6. Names `my.srv`, `my__srv` and an empty name: each skipped with its warning line;
   a valid name beside them still gets its rule.

The live check, two parts:

1. One cheap headless call with Haiku in `circle-draw`, with the loop's new flags,
   asks for one `WebSearch` call and one `mcp__godot__get_godot_version` call. It
   passes when the session log shows a result, not an error, for both. This shows
   that `--allowedTools` adds to the project's own allow list and does not replace it.
2. One build session of the loop in `circle-draw`, on Game 2 or Game 3, which ask for
   an MCP check. It passes when the session log holds a `mcp__godot__*` tool result
   that is not an error. The model's own words do not count.

Part 1 passed 2026-10-30, session c6c7a553: the log holds a result, no error, for
`WebSearch` and for `mcp__godot__get_godot_version` (`4.7.2.stable.official`). The list
was `Bash,PowerShell,Read,mcp__godot`, so `WebSearch` came from the project's own allow
list: the rules add up, and risk 3 did not happen.

## Risks

1. **Trust.** A cloned project's `.mcp.json` could name a harmful server. A session
   could also add a server to `.mcp.json` by itself, and the next session would allow
   it. Both run with no question. But sessions already have unlimited Bash, which can
   start any program, so the loop's risk is no bigger than today.
2. **Unattended tools.** All tools of a server run without a question, including ones
   that open a window or wait a long time. The owner chose whole servers; a stuck Bash
   command has the same risk today.
3. **The flags might not add up.** If `--allowedTools` replaced the settings' allow
   list, sessions would lose `WebSearch` and `WebFetch`. Part 1 of the live check shows
   it before any build relies on it.
