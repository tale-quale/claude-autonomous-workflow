# The README gets a GitHub look and a logo

Decided 2026-12-29 (D225), reviewed the same day (D226). The owner asked for a README
that looks more like a well-kept GitHub project, and for a logo. The owner does not
approve the picture.

## Goal

A visitor of the GitHub page sees quickly what the project is. The sections of the
README and their order stay. The words stay too, except where this file names a change.
No skill, rule or shipped script changes.

## What changes

### 1. The logo: `docs/assets/logo.svg`

One hand-written SVG file, plain shapes only: no script, no outside font, no embedded
picture, no `<style>` block, no `<foreignObject>`. GitHub shows such a file from a
relative path.

The picture: a ring made of two arcs that do not touch, and a dot.

- The short arc is "decide" (`/brainstorming`), the long arc is "build" (`/goal`). The
  two gaps say: the two modes never mix.
- The dot sits in the wide gap, at the top. It is the stop line, the moment the agent
  waits for the owner.
- The ring as a whole reads as the loop.

The arcs differ in length and the dot differs in shape, so the picture does not depend
on color alone.

The geometry is fixed here. The arcs are dashed circles, so no arc flag can go wrong:

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" role="img">
  <title>claude-autonomous-workflow logo: a ring of two arcs, decide and build, and a dot where the agent waits for you</title>
  <g fill="none" stroke-width="12" stroke-linecap="round">
    <circle cx="50" cy="50" r="34" stroke="#D97757"
            stroke-dasharray="99.69 213.63" transform="rotate(-60 50 50)"/>
    <circle cx="50" cy="50" r="34" stroke="#4C8DF6"
            stroke-dasharray="56.97 213.63" transform="rotate(144 50 50)"/>
  </g>
  <circle cx="50" cy="16" r="6" fill="#2DA44E"/>
</svg>
```

- Orange `#D97757`: the build arc, 168 degrees, from the top right down around the
  bottom.
- Blue `#4C8DF6`: the decide arc, 96 degrees, on the left.
- Green `#2DA44E`: the dot.
- The gap at the top is 60 degrees and holds the dot. The gap at the lower left is 36
  degrees.

Each color must have a contrast of at least 3:1 on GitHub's light page (`#ffffff`) and
dark page (`#0d1117`). The build computes it. When a color fails, the build changes
only that color's lightness until it passes. The file is under 2 KB.

### 2. The title block

It replaces the `# claude-autonomous-workflow` line and the bold pitch under it. It is
plain HTML, because Markdown cannot center and is not drawn inside a `<div>`:

- `<div align="center">`;
- the logo: `<img src="docs/assets/logo.svg" width="160" alt="claude-autonomous-workflow logo">`;
- `<h1>claude-autonomous-workflow</h1>`;
- the pitch, the same words as today, in `<p><b>…</b></p>`, with `<code>` in place of
  the backticks;
- the badges, in one `<p>`.

### 3. Badges

Four static badges from `img.shields.io`, default style, each an `<img>` with `alt`
text, so the page still reads when that site is down:

| Text | Color | Links to |
|---|---|---|
| license: MIT | blue | `LICENSE` |
| tested on: Windows | blue | `#requirements` |
| Python 3: no dependencies | blue | `#requirements` |
| built for: Claude Code | `D97757` | `https://claude.com/claude-code` |

No "tests passing" badge: the repo has no CI that proves it. In a badge URL a space is
`%20` and a dash inside a text is `--`. The build requests each badge URL once and
checks for an answer of 200.

### 4. Alert boxes

GitHub's alert syntax (`> [!NOTE]`, `> [!TIP]`, `> [!WARNING]`). An alert is drawn only
as a block of its own: not inside a list item, not inside a `<summary>` line. So the
smallest rewording is allowed here:

- **Warning, macOS/Linux.** Today the warning is only a comment in the code block. A new
  alert stands above the folding block of section 5. The comment stays. The alert names
  its systems; the text is in "Change: the macOS/Linux warning names its systems".
- **Warning, the loop.** The paragraph "Don't work in the project while a run goes on…"
  becomes the alert, with its words.
- **Note, cache reads.** The list item "One caveat: …" leaves its list and becomes the
  alert after the list, without the words "One caveat:".
- **Tip, settings.** The lead sentence "Optional, but it saves the most: hide the
  features you do not use from the start-up text." becomes the alert. "In
  `~/.claude/settings.json`:" and the code block follow it as normal text.

### 5. Folding blocks

`<details>` for three optional parts. None of them holds a heading, and no heading
moves, so no anchor changes.

| Part | `<summary>` |
|---|---|
| macOS/Linux install: from "create the same links by hand" to "Ctrl+X works only on Windows." | `<b>macOS or Linux:</b> create the same links by hand` |
| The loop hook: from the JSON block to "Tested on Windows only." | `<b>Optional, if you use the auto loop:</b> a hook that holds your manual sessions off a project` |
| The license credits: the paragraph that starts "The `brainstorming` skill and its review roles" | `Credits for the <code>brainstorming</code> skill` |

A blank line follows each `<summary>` line and stands before each `</details>`, so the
Markdown inside is drawn. Inside the Install list nothing is folded.

### 6. Fresh numbers

"About this project" gets the counts of the build day, and the words "as of December
2026" after "it has". The build counts with commands and does not read the files:

- phases: the lines of `PLAN.md` that start with `## Phase`;
- decisions: the highest `### D<number>` in `docs/epics/decision-log.md`;
- design documents: the `.md` files in `docs/epics/`, without `decision-log.md`;
- unit tests: the sum of the "Ran N tests" lines of `python -m unittest` in each skill
  folder that has tests, and in the repo root.

### 7. Small moves

- The "Keywords" quote block moves to the very end of the file, after the license
  credits.
- The lines that hold only `---` and stand outside a code block go away. GitHub draws a
  line under each `##` heading. Table rows are not touched.
- The contents list stays. No `##` heading changes.

## Ruled out

Moving text to other files, emoji in headings, a GIF or a screenshot, a banner image, a
CI setup, a dark and a light variant of the logo, a social preview image, a small-icon
use of the logo.

## Checks

The build does them with a throw-away script, which is not committed:

- The `##` heading lines of the README are the same as before, in the same order
  (`git diff` shows no changed heading line).
- Every relative link target of the README exists as a file.
- The SVG parses as XML and holds none of the forbidden parts.
- The contrast of each logo color against both page colors is at least 3:1.
- Each badge URL answers 200.
- When a browser tool is at hand, the build opens `logo.svg` once and looks at it. When
  none is, it skips this, and says so.

Accepted limit: nobody sees the alerts and folding blocks drawn before the push. The
owner looks at the page on GitHub after the next push. Nothing waits on that look.

## Cost

The README is not loaded by any session. Tokens per use and per session: 0.

## Review, 2026-12-29

One Skeptic helper, 8 objections, about 19,000 tokens. Verdict: REVISE; the accepted
points are built into the text above. The list and the outcome: D226.

## Change: the macOS/Linux warning names its systems

Status: built 2026-12-29; decided by the model (D227). It changes one wording that D226,
point 4, fixed.

**The fault.** The built alert reads "The first command overwrites your global
`~/.claude/CLAUDE.md`. Back it up first." It stands right after the Windows steps and
does not name macOS or Linux. The commands it means are folded away below it. So a
Windows reader can take "the first command" for `.\link.ps1`. That is false:
`link.ps1` changes nothing when the file holds real rules text.

**The design.** The alert stays where it is: a block of its own, above the folding
block. Only its text changes, to:

```markdown
> [!WARNING]
> **macOS or Linux:** the first of the manual commands below overwrites your global
> `~/.claude/CLAUDE.md`. Back it up first.
```

The alert says nothing about Windows. Step 2 of "Install" already says what `link.ps1`
does, and stays the only place for it. Nothing else in `README.md` changes. The comment
in the code block stays.

**Not picked.**

- Move the alert into the folding block, next to the command. GitHub's documents say an
  alert cannot be nested in other elements, and nobody sees the page drawn before the
  push (the limit D226 accepted). A folded warning is also easier to miss.
- Leave it as it is. Then a Windows reader may back up a file for no reason, or fear to
  run `link.ps1`.

**Assumptions.**

- A warning that is seen before the reader opens the block is worth more than a
  warning that sits next to the command.
- The label "macOS or Linux:" is enough for a Windows reader to skip the alert.
- Bold text inside an alert is drawn by GitHub, as in any quote block.
- Tokens per session: 0. No session loads the README.

**Risks.**

- "The commands below" is wrong if a later edit puts another block between the two, or
  another command first. Checked against `README.md` today: the folding block follows
  the alert directly, and its first command is the `echo … > ~/.claude/CLAUDE.md` line.
  No test guards this later; the README has no test.

**Check.** `README.md` holds the new text once, the old sentence no more, and still four
alerts. The alert has an empty line before and after it. The next block after the alert
is the `<details>` block, and the first line of its code block is the `echo` line.

**Review, 2026-12-29.** One Skeptic helper, 6 objections; verdict REVISE, built in above.

1. Accepted. The Windows sentence was false for one case: `link.ps1` replaces a file
   that holds a single `@` import line. The sentence is gone.
2. Accepted. "Real rules text" was not defined for the reader. Gone with the sentence.
3. Accepted. The bold label sent the Windows reader away from the one sentence meant
   for them. Without that sentence the label does the right thing.
4. Accepted. "On Windows" named the system, not the script; a WSL reader runs the manual
   commands. Gone with the sentence.
5. Accepted in part. "The block below" could mean two things; the text now says "the
   first of the manual commands below", and the check looks at the first command.
   Rejected: the reader cannot see the command while the block is folded (the summary
   line names macOS and Linux, and the comment at the command repeats the warning).
6. Accepted in part. The claim about `link.ps1` no longer stands in two places, and the
   check covers the alert's place. Rejected: a lasting guard for the README's text (no
   test harness for the README; a new one is not worth it for one alert).
