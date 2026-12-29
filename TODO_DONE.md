# TODO_DONE

Closed items, moved here from TODO.md word for word, newest last. Headings name
the TODO.md section an item came from. This is history, not the current truth:
when it disagrees with the code, docs/epics/ or the decision log, those win.
Search it by keyword and read only the matching item. Never read it whole.

## Now
- [x] **[phase 1]** Closed items leave `TODO.md` for `TODO_DONE.md`, moved by a script
  (D1–D4). Design: `docs/epics/todo-done-split.md`. Build exactly what it says; every
  choice is already made there.
  - back up `CLAUDE.md`, `skills/brainstorming/SKILL.md` and
    `skills/autonomous-development/SKILL.md` into `workflow-backups/2026-09-29/`
    before editing them. Not `backups/`, which belongs to Claude Code
  - new `skills/autonomous-development/move_done.py`, standard library only, as the
    design's sections "Item model", "Moving", "Safety check" and "Writing and output"
    define it: `--dir`, `--dry-run`, exit codes 0 / 1 / 2, and the `TODO_DONE.md`
    header copied verbatim
  - new `skills/autonomous-development/test_move_done.py`: `unittest`, the ten cases in
    the design's "Testing" section, synthetic fixtures only
  - apply the design's "Rule text" section word for word: the two `## Files` bullets
    and the `## Two modes` sentence in `CLAUDE.md`, the `## Start` line and the step 8
    addition in `autonomous-development`, the `### Persistence` sentence in
    `brainstorming`
  - make sure no other session is working in MeshBowl or craftland. Then run the
    script with `--dry-run`, then for real, with `--dir
    C:/Users/taleq/Develop/Python/MeshBowl` and `--dir C:/Users/taleq/Documents/craftland`
  - delete `.claude/skills/autonomous-development/` in both projects, and
    `.claude/skills/` if it is then empty. Commit nothing in either project
  - create `CHANGELOG.md` in `~/.claude` with an entry for this change
  - last: tick this item and run the new script on `~/.claude` itself, its first real
    use. Your loaded skill text predates the change, so do this step on purpose
  **Done when:** `python skills/autonomous-development/test_move_done.py` passes all ten
  cases; the design's rollout acceptance holds in both projects (items moved, sizes,
  MeshBowl still CRLF, the two craftland sections gone, open items and `## Discovered`
  entries byte-identical, a second run prints `nothing to move`, `git status` shows
  nothing else); the three backups exist; and the three rule files match the design's
  rule text word for word.

- [x] **[phase 1]** The workflow moves into its own private git repo, and `~/.claude`
  points at it (D5–D9). Design: `docs/epics/workflow-repo.md`. Build exactly what it
  says; every choice is already made there.
  - start from `~/.claude`, where this item lives. After setup step 1, edit only the
    repo copies of the planning files. From step 8 on, the repo folder
    `C:/Users/taleq/Develop/Claude-plugins/claude-autonomous-workflow` is the
    project root
  - first set `core.sshCommand` in the repo as the design's "Git" section says, then
    check its three preconditions: the repo folder holds only the owner's empty git
    repo, `git ls-remote origin` reaches the empty GitHub repo, and no other session
    works in `~/.claude`. If one fails, stop and ask before changing anything else
  - new `link.ps1` as the design's "`link.ps1`" section defines it; new
    `test_link.py` with the six cases of its "Testing" section, on scratch folders
    only, never the real `~/.claude`
  - `README.md`, `.gitattributes` and `.gitignore` as the "Layout" and "Git"
    sections say
  - the three history commits exactly as the "History" table gives them: content,
    author and committer dates, subjects
  - setup steps 4–7 in order: switch, setup check (on failure roll back and stop),
    push, clean up `~/.claude`
  - last: the `CHANGELOG.md` entry and the `PLAN.md` status in the repo, then tick
    this item and run `move_done.py` from the repo root. Leave these changes
    uncommitted for the owner
  **Done when:** `python test_link.py` passes all six cases; the setup check of step
  5 passes; `git log` shows the three commits on their dates, and `git ls-remote
  origin` shows `main` at the local `HEAD`; every file of commit 3 that came from
  `~/.claude` matched its original byte for byte; `~/.claude` holds the import line
  and the two junctions, and none of the moved planning files or backups; a second
  `link.ps1` run prints `unchanged` three times.

- [x] **[phase 1]** The skill pack moves to `~/.claude/skills-archive/`; brainstorming
  gets the "Choosing project skills" step. Design: `docs/epics/skill-archive.md`;
  D10–D13 in `docs/epics/decision-log.md`.
  1. From a new empty scratch folder, record the baseline: `claude -p "Reply OK"
     --output-format json`, input + cache creation + cache read tokens (Testing, check 1).
  2. Move every entry of `~/.claude/skills/` except `autonomous-development`,
     `brainstorming` and `clean-code` into `~/.claude/skills-archive/`: 934 folders and
     4 loose files. Move, don't copy. Never touch the two junctions.
  3. Insert the "Choosing project skills" subsection into
     `skills/brainstorming/SKILL.md`, word for word from the design, right after
     `### Implementation handoff — replaces the section above` and its paragraph. Keep
     the file's CRLF line endings.
  4. Run Testing checks 2–6 of the design. If check 3 or 5 fails, move everything back
     and stop.
  5. `CHANGELOG.md` entry with the measured token drop; `PLAN.md` status `done`.
     Commit nothing.
  **Done when:** checks 2–6 pass; `~/.claude/skills/` holds exactly 3 entries, not counting
  Claude Code's own `synced` folder (D14); the new
  subsection sits in `skills/brainstorming/SKILL.md` and nothing else in that file
  changed (`git diff`).

- [x] **[phase 1]** `find-skill` searches the library by keywords with a script; no
  model reads the list. Design: `docs/epics/skill-finder.md`; D15, D17–D21 and D23 in
  `docs/epics/decision-log.md`. Already there from the first build: the skill folder,
  the list script with its fingerprint and tests, the link in `link.ps1`,
  `test_link.py` and `README.md`, and a `CHANGELOG.md` entry dated 2026-10-02.
  1. `skills/find-skill/skill_index.py` and `test_skill_index.py`: the line format
     with keywords, the rebuild that keeps them, and the commands `search` and
     `keywords`, as "The list file", "The keywords", "The search" and "Testing"
     define them. Tests on temporary folders only, never the real library, never a
     real model.
  2. `skills/find-skill/SKILL.md`: the body from "The search", "The keywords" and
     "After a match"; the script searches, the main agent picks, no subagent (D23).
     Keep the paused wording in the frontmatter.
  3. Replace step 1 of "Choosing project skills" in `skills/brainstorming/SKILL.md`
     word for word from "Brainstorming change". Keep the file's CRLF line endings.
  4. Run `python skill_index.py keywords` on the real library. Record in the design,
     under a new "Measured" heading, the tokens and cost of the run and how many
     skills stayed without keywords. Then run the three real-library checks of
     "Testing". If one fails, stop and report it.
  5. Run headless checks 1, 2 and 4 of "Testing", once each.
  6. Only when check 2 passes: put the auto-start wording into the frontmatter, word
     for word, and run check 3. If check 3 fails, put the paused wording back, stop
     and report it; don't reword the description on your own.
  7. Rewrite the 2026-10-02 `CHANGELOG.md` entry to the real state, with the measured
     numbers. `PLAN.md` status `done` only after the owner's manual check. Commit
     nothing.
  **Done when:** `python skills/find-skill/test_skill_index.py` and
  `python test_link.py` pass; the three real-library checks pass; headless checks
  1–4 pass; in `skills/brainstorming/SKILL.md` only step 1 of "Choosing project
  skills" differs from before this item. Waits on the owner for the manual check in
  "Testing" (`/find-skill godot shaders` in interactive mode).
  **Status 2026-10-03:** steps 1–7 done, all checks pass (the owner changed one
  real-library check, D24). The owner's manual check passed.

- [x] **[phase 1]** `autonomous-development` stops reading the project `CLAUDE.md`
  (D25, `docs/epics/decision-log.md`).
  - In `skills/autonomous-development/SKILL.md`, "Start" step: remove
    "project `CLAUDE.md`" from the list of files to read. Right after that sentence
    add: "The project `CLAUDE.md` is already in your context; do not read it."
  - Change nothing else in the file. The "(global `CLAUDE.md`, Files)" pointer and
    the "Decisions" section stay as they are.
  - Add a `CHANGELOG.md` entry.
  - Done when: the "Start" paragraph has no instruction to read the project
    `CLAUDE.md` and holds the note; `git diff` shows only that paragraph changed in
    the skill file; `python test_link.py` still passes.

- [x] [phase 1] Design review on request — `docs/epics/design-review.md`, D26.
  - In `skills/brainstorming/SKILL.md`, delete the last line
    ("`multi-agent-brainstorming` is not installed here…").
  - In its place, at the end of `## Project Integration`, add the subsection
    "Design review — replaces the multi-agent handoff above", word for word from
    "The text" in the epic.
  - Leave line 228 and the rest of the file as they are. Do not touch
    `~/.claude/skills-archive/`.
  - Add a `CHANGELOG.md` entry.
  - Done when: the file has no "not installed here" text and ends with the new
    subsection; `git diff` shows only that change in the skill file;
    `python test_link.py` still passes. No headless test runs.

- [x] [phase 1] One merged text for the brainstorming skill —
  `docs/epics/brainstorming-skill-merge.md`, D27.
  - Replace `skills/brainstorming/SKILL.md` whole with the text in the fenced block
    under "The text" in the epic. Extract it with a script; do not retype it.
  - Run the six checks of the epic's "Checks" section. Checks 1, 2, 3 and 6 run as
    script commands in the session; leave no script in the repo. For check 4, read
    the rule map against the new file.
  - In `TODO.md ## Discovered`, the decision-log entry points at
    `skills/brainstorming/SKILL.md:277`. Change the number to the new line of "never
    delete them" (check 5). Change nothing else in that entry.
  - Do not edit older epics, `CLAUDE.md` or the other skills.
  - In the epic, set the status line to done, and replace the estimate in "Cost"
    with the measured size of the file on disk.
  - Add a `CHANGELOG.md` entry.
  - Done when: all six checks pass; `git diff --stat` shows the skill file,
    `TODO.md`, the epic and `CHANGELOG.md` only, plus the move to `TODO_DONE.md`;
    `python test_link.py` still passes. No headless test runs.

- [x] [phase 1] The decision log shrinks by script; agents commit — D28–D30 in
  `docs/epics/decision-log.md`. Design: `docs/epics/decision-log-cut.md`. Build
  exactly what it says; every choice is made there.
  1. `skills/autonomous-development/cut_log.py` and `test_cut_log.py`, as "The log
     format", "The script" and "Testing" define them. Tests in temp git repos only,
     never a real project.
  2. `move_done.py` calls the cut after the move and prints its line. Add the test
     for it. The existing `test_move_done.py` stays green.
  3. `skills/brainstorming/SKILL.md` step 6 and `skills/autonomous-development/SKILL.md`
     step 8: the texts of "The skill texts", word for word. Keep the CRLF line
     endings. Nothing else in the two files changes.
  4. A `CHANGELOG.md` entry. `PLAN.md`: status only.
  5. Close the item and commit as the new step 8 says. This is the first real run of
     the cut and of the commit.
  **Done when:** `python skills/autonomous-development/test_cut_log.py` and
  `test_move_done.py` pass; the two skill texts match the design word for word; the
  closing run printed the decision-log line and made one commit that holds only this
  item's files.

- [x] [phase 1] One-time shrink of the three decision logs — D31 in
  `docs/epics/decision-log.md`. Design: `docs/epics/decision-log-cut.md`, "The
  one-time shrink". Needs the item above closed.
  1. This repo: steps 1–2 of the design. The lines file goes to
     `docs/epics/decision-log-shorts.txt`. Then stop: this waits for the owner to
     read that file.
  2. This repo: steps 4–5. Delete the lines file. Measure the log: bytes, and tokens
     per decision. Write the numbers under "Measured" in the design. Then stop: this
     waits for the owner to see the numbers.
  3. MeshBowl (`C:/Users/taleq/Develop/Python/MeshBowl`): steps 1–2, stop for the
     owner, then steps 4–5 and delete the lines file.
  4. craftland (`C:/Users/taleq/Documents/craftland`): the same as MeshBowl.
  In each project, read the log whole once and write all lines in one `Write` call.
  Never edit a log decision by decision.
  **Done when:** in all three projects every decision has a `**Short:**` paragraph, a
  second `cut_log.py` run cuts nothing, the two commits per project exist, and the
  design holds the measured numbers for all three logs.

- [x] [phase 1] Reshape craftland's `TODO.md` to the two standard sections — D33,
  D34 in `docs/epics/decision-log.md`. Design: `docs/epics/craftland-todo-sections.md`.
  1. Read `C:/Users/taleq/Documents/craftland/TODO.md` once.
  2. Make the file match "Result" in the design, by targeted `Edit` calls sent in
     one turn. Never one `Write` of the whole file. The intro of `## Now` and the
     six new `## Discovered` entries are copied word for word from the design; the
     eight items are not touched.
  3. Run the five checks under "Checks" in the design.
  4. Commit in craftland: `TODO.md` only. No push.
  **Done when:** all five checks pass and the commit exists in craftland.

- [x] [phase 1] The brainstorming skill stops the owner once — D36 in
  `docs/epics/decision-log.md`. Design: `docs/epics/brainstorming-one-gate.md`.
  1. Change `skills/brainstorming/SKILL.md` as "The text" in the design says. Copy
     the blocks word for word; touch nothing else in the file.
  2. Add the one line under the title of `docs/epics/brainstorming-skill-merge.md`,
     as "The older epic" in the design says.
  3. Run checks 1–3 of the design.
  4. Run check 4, the headless test session: at most 4 calls. Stop it at once if a
     call reports the session limit, and count it as failed.
  5. Write the `CHANGELOG.md` entry.
  **Done when:** checks 1–4 of the design pass.

- [x] [phase 1] The brainstorming skill says one thing about measured choices — D37
  in `docs/epics/decision-log.md`. Design: `docs/epics/brainstorming-one-gate.md`,
  "What a measurement settles (D37)".
  1. In `skills/brainstorming/SKILL.md`, step 2, replace the "Decide the rest
     yourself" paragraph with the "New" block of the design. Copy it word for word;
     touch nothing else in the file.
  2. Run checks 1–4 of that section. No headless test run.
  3. Write the `CHANGELOG.md` entry.
  **Done when:** checks 1–4 of that section pass.

- [x] [phase 2] A triage for the queue; both skills use fewer calls and stop with a
  clear question — D39–D42 in `docs/epics/decision-log.md`. Design:
  `docs/epics/cheaper-sessions.md`, Parts 2–5. Build exactly what it says; every
  choice is made there.
  1. Change `skills/brainstorming/SKILL.md` as Parts 2, 3, 4 and 5 say. Copy the
     blocks word for word; touch nothing else in the file. Keep the LF line endings.
  2. Change `skills/autonomous-development/SKILL.md` as Parts 3, 4 and 5 say, word
     for word. Keep the CRLF line endings. Remove `verification.md` and
     `recovery.md` in that folder with `git rm`.
  3. Run text checks 1–7 under "Checks" in the design.
  4. Run the triage test session under "Checks": at most 3 calls. Stop it at once if
     a call reports the session limit, and count it as failed. If the test fails,
     do not change the skill text: stop and report.
  5. Write the `CHANGELOG.md` entry.
  **Done when:** text checks 1–7 pass and the triage test passes.

- [x] [phase 2] Five unused features leave the start-up text — D38 in
  `docs/epics/decision-log.md`. Design: `docs/epics/cheaper-sessions.md`, Part 1.
  Build exactly what it says; every choice is made there. It takes two runs:
  settings load only when a session starts.
  1. First run, as the last actions of the run, after every other item: add the
     three keys to `~/.claude/settings.json` as "The settings" says, and move the
     Godot server as "The Godot server" says, steps 1–3. Then stop as "The check"
     says. This waits for the owner to start a new session and run `/goal` again.
     Status 2026-10-03: the three keys are in. The auto mode check refused the
     `claude mcp` commands, so the owner ran the Godot move himself. He reports:
     `claude mcp get godot` finds no server in this repo and connects in the other
     folders. Step 1 is done; it waits for the second run.
  2. Second run: run the check script of the design and apply the rule of its
     condition 4. Write the measured numbers under "The check" in the design. Add
     the one line to `README.md`. Write the `CHANGELOG.md` entry.
  **Done when:** conditions 1–4 of "The check" hold.

- [x] [phase 1] The cut design names the real line endings — D44 in
  `docs/epics/decision-log.md`. In `docs/epics/decision-log-cut.md`, under "The skill
  texts", replace `Both files have CRLF line endings; keep them.` with
  `` `skills/autonomous-development/SKILL.md` has CRLF line endings and `skills/brainstorming/SKILL.md` has LF; keep them. ``
  **Done when:** the file holds the new sentence, and `git ls-files --eol` still shows
  CRLF for `skills/autonomous-development/SKILL.md` and LF for
  `skills/brainstorming/SKILL.md`.

- [x] [phase 1] The four lost design links come back — D45 in
  `docs/epics/decision-log.md`. In that file, add one line directly under each of
  these session headings, with a blank line before and after it, in the form of the
  existing `Epic: [cheaper-sessions](cheaper-sessions.md)` line:
  - `## 2026-09-29 — Split closed items out of …` → `todo-done-split`
  - `## 2026-10-01 — The workflow moves into its own git repo` → `workflow-repo`
  - `## 2026-10-01 — Archive the skill pack; …` → `skill-archive`
  - `## 2026-10-02 — A finder for library skills` → `skill-finder`

  Do not change `cut_log.py`.
  **Done when:** each of the four sessions has its `Epic:` line, each linked file
  exists in `docs/epics/`, and a `cut_log.py` run after the commit leaves the four
  lines in place.

- [x] [phase 1] The library skill `imagen` gets a description — D43 in
  `docs/epics/decision-log.md`. The file is outside this repo, so no commit holds it.
  1. In `~/.claude/skills-archive/imagen/SKILL.md`, replace line 3, `description: |`,
     with this one line, and change nothing else:
     `description: "Generate images from a text prompt with Google Gemini's image model. Use when the user asks to generate or create an image, picture, icon, logo, illustration or UI asset."`
  2. Run one `skill_index.py` search for `image generation`, so the list file
     refreshes itself.
  **Done when:** the `imagen:` line of `~/.claude/skills-archive/INDEX.txt` holds the
  new description and still holds its keywords, and the search returns `imagen`.
  **Result (2026-10-03):** the refresh dropped the 22 keywords, because
  `skill_index.py` keeps keywords only while the description is unchanged
  (`skill-finder.md`). The owner chose to put the old 22 keywords back by hand in
  `INDEX.txt`. The search for `image generation` returns `imagen` again.

- [x] [phase 3] The judge script of the auto triage — D47, D48, D51 in
  `docs/epics/decision-log.md`. Design: `docs/epics/auto-triage.md`, "The script" and
  "Checks", parts 1 and 2. Build exactly what it says; every choice is made there.
  1. Write `skills/brainstorming/judge.py` and `skills/brainstorming/test_judge.py`,
     LF, standard library only. Run `python skills/brainstorming/test_judge.py`.
  2. Write `skills/brainstorming/judge_cases.json` from the 18 cases in the design.
  3. Run the live check of part 2 once. It needs the user variable
     `OPENROUTER_API_KEY`. Without the key, do not tick this item: report that it
     waits for the owner to set the variable. If a heavy case passes or fewer than 4
     light cases pass, change nothing: stop and report the lines.
  **Done when:** the unit tests pass and the live check passes at the default pass
  line.
  **Status 2026-10-05:** done. The 15 unit tests pass. The live check passed at 0.65:
  heavy stopped 9/9, light passed 6/7, probes passed 0/2. The lines are in the design,
  "Measured 2026-10-05 — the live check".
- [x] [phase 3] `/brainstorming triage auto` — D47–D51 in
  `docs/epics/decision-log.md`. Design: `docs/epics/auto-triage.md`, "The skill texts"
  and "Checks", parts 3 and 4. After the judge script item. Build exactly what it
  says; every choice is made there.
  1. Change `skills/brainstorming/SKILL.md` as the design says, word for word; touch
     nothing else in the file. Keep the LF line endings.
  2. Write `skills/brainstorming/auto-triage.md` word for word, LF.
  3. Run the text checks of part 3.
  4. Run the test session of part 4: at most 3 calls. Stop it at once if a call
     reports the session limit, and count it as failed. If the test fails, do not
     change the skill text, the side file or the global `CLAUDE.md`: stop and report.
  5. `README.md`: two sentences — the auto triage needs the user variable
     `OPENROUTER_API_KEY`, and it sends the project line, the entries' text and the
     proposals to OpenRouter. Write the `CHANGELOG.md` entry. In `PLAN.md` mark the
     phase 3 line done.
  **Done when:** the text checks pass and the test session passes.
  **Status 2026-10-05:** done. The text checks pass. The test session passed in its
  second call; the first call could not read the side file. The run is in the design,
  "Checks", part 4.

- [x] [phase 1] The design review's measured cost is in its design — D53 in
  `docs/epics/decision-log.md`. In `docs/epics/design-review.md`, and nowhere else:
  1. Under "Risks", in the last bullet, add after the first measurement: `Second real
     review, 2026-10-05: 105,775 tokens by the harness's count, in 2 tool uses and 764
     seconds, for an epic file of about 28,000 bytes.`
  2. Under "Cost", at the end of the "Per review" line, add: `Measured so far: 30,961
     and 105,775 tokens; see "Risks".`

  The review itself does not change. Do not touch `skills/brainstorming/SKILL.md`.
  **Done when:** both parts of the file hold `105,775`, and `git status --short` shows
  no other changed file.

- [x] [phase 1] `find-skill` starts only on the owner's command — D56 in
  `docs/epics/decision-log.md`; it changes D15 and replaces D18. Design:
  `docs/epics/skill-finder.md`, "The skill's frontmatter".
  1. In `skills/find-skill/SKILL.md`, replace the `description:` line with this one
     line, word for word, and keep the file's line endings:
     `description: Use when the user types /find-skill <topic>. Searches the owner's skill library (~/.claude/skills-archive/, not listed in this session) for a fitting skill, uses it now, and offers to copy it into the project.`
  2. In the body of the same file, delete the sentence `If you started this search on
     your own, say in one line which skill you use, then continue.` Change nothing
     else in the body.
  3. In `docs/epics/skill-finder.md`, under "The skill's frontmatter": give the new
     line as the live wording since the day of the change, and say that D56 removed
     the auto-start wording after 0 starts in 26 real sessions. Under the headless
     checks, mark check 3 as retired by D56. Leave every measured part as it is.

  Run no headless test: `/find-skill` is a command and does not depend on the
  description.
  **Done when:** the frontmatter holds the new line; a search for `MUST be used first`
  and for `on your own` in `skills/find-skill/SKILL.md` finds nothing; and
  `python skills/find-skill/test_skill_index.py` passes.

- [x] [phase 3] `judge.py` names the HTTP status of a broken answer — D54 in
  `docs/epics/decision-log.md`; it builds on D47. Design: `docs/epics/auto-triage.md`,
  "Output" and "When something breaks".
  1. In `skills/brainstorming/judge.py`, every `bad-answer` carries the status of the
     answer it came from: `owner bad-answer 401`, and `owner bad-answer 200` for a
     broken body with status 200. The same in the `--cases` form. Nothing else changes:
     the proposal still goes to the owner, no new call, no retry, the same exit codes,
     and `--check` still uses no network.
  2. In `skills/brainstorming/test_judge.py`, bring check 9 and the `--cases` test in
     line, and add a case with status 401.
  3. In `docs/epics/auto-triage.md`, bring the text in line: the example under
     "Output", the "broken answer" bullet under "When something breaks", the `--cases`
     line that names `owner bad-answer`, and check 9 under "Checks".

  **Done when:** `python skills/brainstorming/test_judge.py` passes, and one of its
  tests gets `1 owner bad-answer 401` for an answer with status 401.

- [x] [phase 1] The skill finder's design no longer says the agent starts it alone —
  D58 in `docs/epics/decision-log.md`; it builds on D56. In
  `docs/epics/skill-finder.md`, and nowhere else:
  1. Under "What changes", replace `The owner starts it with `/find-skill <topic>`.
     The agent starts it alone when a task needs know-how that no listed skill covers.`
     with `The owner starts it with `/find-skill <topic>`. The agent does not start it
     alone (D56).`
  2. Under "After a match", delete the sentence `When the agent started the finder
     alone, it says in one line which skill it uses, then continues.` The paragraph
     then reads: `The agent reads the chosen skill's `SKILL.md` and follows it in this
     session. Then, depending on the mode:`
  3. Under "Risks", delete the first bullet, "The agent does not start it alone when
     it should."

  Leave "The skill's frontmatter" and every measured part as they are.
  **Done when:** a search for `The agent starts it alone`, for `started the finder
  alone` and for `when it should` in the file finds nothing, and `git status --short`
  shows no other changed file.

- [x] [phase 1] The cost heading of the design review's design names its measured
  reviews — D59 in `docs/epics/decision-log.md`; it builds on D53. In
  `docs/epics/design-review.md`, replace the heading `## Cost (estimates, not
  measured)` with `## Cost (estimates, and two measured reviews)`. Change nothing else.
  **Done when:** the file holds the new heading, a search for `not measured` in it
  finds nothing, and `git status --short` shows no other changed file.

- [x] [phase 3] The auto triage report says what a confirmation does — D60 in
  `docs/epics/decision-log.md`; it builds on D47–D51. Design:
  `docs/epics/auto-triage.md`.
  1. In `skills/brainstorming/auto-triage.md`, step 6, replace `If the list holds a
     proposal, ask: "Confirm a proposal by its number, or change a route."` with this
     text, word for word, and keep the file's line endings:
     `If the list holds a proposal, say: "A proposal you confirm becomes your decision, and its entry leaves `## Discovered`. A proposal you do not name stays there with `[owner]`." Then ask: "Confirm a proposal by its number, or change a route."`
     Change nothing else in the file.
  2. In `docs/epics/auto-triage.md`, bring the text in line: the copy of step 6 in the
     code block holds the same line as the side file; step 7 of the numbered flow says
     that the report first tells what a confirmation does and what happens to a
     proposal the owner does not name; the last check bullet ("the reply reports each
     decision in one line…") names the two new sentences before the question.

  Run no headless test: the change is report text only.
  **Done when:** step 6 is the same line in both files; a search for `becomes your
  decision` finds it in both; and `python skills/brainstorming/test_judge.py` passes.

- [x] [phase 4] The design mode of `judge.py` — D63, D64, D67, D68 in
  `docs/epics/decision-log.md`. Design: `docs/epics/auto-loop.md`, "The check: the
  design mode of `judge.py`" and "Checks", parts 1 and 2. Build exactly what it says;
  every choice is made there.
  1. In `skills/brainstorming/judge.py`, add the three forms with `--design`: the
     input with `entry` or `phase`, the request with the three questions and no
     `policy`, the rule with `WAIT_LIMIT = 0.6` and `DEFAULT_REVIEW = 0.70`, and the
     output. The mark `[draft]` leaves an entry's text. The three old forms keep their
     behavior. LF, standard library only.
  2. Write `skills/brainstorming/design_cases.json`: the 35 cases of "The live check".
     18 take their texts from `judge_cases.json`; 17 are in the design, word for word.
  3. Add the 10 tests of part 1 to `skills/brainstorming/test_judge.py`.
  4. Run the live check of part 2 once. It needs the user variable
     `OPENROUTER_API_KEY`. Without the key, do not tick this item: report that it
     waits for the owner to set the variable. If the check fails, change no case, no
     question and no limit: stop and report the lines.
  **Done when:** `python skills/brainstorming/test_judge.py` passes with the old and
  the new tests, and the live check of part 2 exits with code 0. Its lines go into the
  design, under "Measured".
- [x] [phase 4] The loop script and the rules file — D62, D65, D66, D68, D69 in
  `docs/epics/decision-log.md`. Design: `docs/epics/auto-loop.md`, "How a run works",
  "The four sessions", "The rules file", "The script" and "Checks", parts 3 and 4.
  After the design mode item. Build exactly what it says; every choice is made there.
  1. Write `skills/brainstorming/auto-design.md` word for word, LF.
  2. Write `skills/brainstorming/auto_loop.py` and
     `skills/brainstorming/test_auto_loop.py`, LF, standard library only. Starting a
     session and running git are one function each, and the tests replace both. No
     test starts a session.
  3. Run the text checks of part 4.
  4. `README.md`: one short part, "The auto loop" — the command line to copy, the
     limit of sessions, what ends a run, where the owner finds what waits for him, and
     where the summary of a run is saved. Write the `CHANGELOG.md` entry.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes with the 13
  tests of part 3; the text checks of part 4 pass; and `python
  skills/brainstorming/auto_loop.py 0` prints one line, exits with code 2 and starts
  no session.
- [x] [phase 4] The live run of the auto loop — D62–D69 in
  `docs/epics/decision-log.md`. Design: `docs/epics/auto-loop.md`, "Checks", part 5.
  After the loop script item. It needs the user variable `OPENROUTER_API_KEY`.
  Expected cost: one run with 2 headless sessions, 250,000–450,000 units; one more run
  only for a permission problem, as on 2026-10-05.
  1. Build the toy project of part 5 in the scratch directory.
  2. From the root of the toy project, run this repo's
     `skills/brainstorming/auto_loop.py` with `2 --review 0.01`, and save the output
     to a file. Check that file with `grep`; never read a session's output whole.
     Stop at once if a session reports the account's limit, and count it as failed.
  3. Write the result into the design, under part 5: the report lines, the cost of
     each session, and which conditions held. Put the units of session 2 into "Cost".
  4. In `PLAN.md` mark the phase 4 line done when every condition held.
  If session 2 asks a question or refuses to decide, change no rules file, no skill
  text and not the global `CLAUDE.md`: stop and report.
  **Done when:** every condition of part 5 holds.

- [x] [phase 3] The docstring of `judge.py` names the real place of its design — D70
  in `docs/epics/decision-log.md`. In `skills/brainstorming/judge.py`, replace the
  docstring line `Design: ~/.claude/docs/epics/auto-triage.md.` with
  `Design: docs/epics/auto-triage.md in the workflow repo.` Change nothing else, and
  keep the file's line endings.
  **Done when:** a search for `~/.claude/docs` in `skills/brainstorming/` finds
  nothing, `python skills/brainstorming/test_judge.py` passes, and `git status --short`
  shows no other changed file.

- [x] [phase 3] The rules say how the JSON reaches `judge.py` — D71 in
  `docs/epics/decision-log.md`; it builds on D50 and D66. Designs:
  `docs/epics/auto-triage.md` and `docs/epics/auto-loop.md`. `judge.py` stays as it is.
  1. In `skills/brainstorming/auto-triage.md`, step 4, replace `with a JSON list on
     standard input, one object per proposal:` with this text, word for word:
     `with a JSON list on standard input, by a pipe or a heredoc and never by `< file`, one object per proposal:`
  2. In `skills/brainstorming/auto-design.md`, step 3, replace `with a JSON list of one
     object on standard input:` with this text, word for word:
     `with a JSON list of one object on standard input, by a pipe or a heredoc and never by `< file`:`
  3. Bring the two copies in line: step 4 in the code block of
     `docs/epics/auto-triage.md`, "The skill texts", and step 3 in
     `docs/epics/auto-loop.md`, "The rules file". Each copy holds the same line as its
     side file.
  4. In `docs/epics/auto-triage.md`, "Edge cases", add one bullet with the measured
     fact: on the owner's PC `python` is the pyenv-win batch shim, and `python judge.py
     < file` delivers 0 bytes, so the script answers `bad input: not JSON` with exit
     code 2; a pipe and a heredoc deliver the input. Measured 2026-10-07 in Git Bash
     with a file of 669 bytes. Name D71.

  Change nothing else in the four files, and keep their line endings. Run no headless
  test: the change is rules text only.
  **Done when:** steps 1 and 2 are the same line in a side file and in its copy; a
  search for `never by` finds it in the four files; `python
  skills/brainstorming/test_judge.py` and `python skills/brainstorming/test_auto_loop.py`
  pass.

- [x] [phase 4] A run never overwrites the report of another run — D72 in
  `docs/epics/decision-log.md`; it builds on D69. Design: `docs/epics/auto-loop.md`,
  "The report".
  1. In `skills/brainstorming/auto_loop.py`, `Run.save()`: when the file
     `<project folder>-<stamp>.txt` already exists in the reports folder, take
     `<project folder>-<stamp>-2.txt`, then `-3`, and so on — the first name that does
     not exist. The line `saved:` names the file that was written. `stamp()` stays as
     it is.
  2. In `skills/brainstorming/test_auto_loop.py`, add a test: two runs with the same
     stamp leave two files, the second one ends in `-2.txt`, and the first file still
     holds the lines of the first run.
  3. In `docs/epics/auto-loop.md`, bring the text in line: the bullet about the file's
     name under "The report", and the line about the time in the name under "Built
     2026-10-07: details that this design left open". Both say that a name that exists
     gets `-2`, `-3` and so on (D72).

  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes with the old
  tests and the new one.

- [x] [phase 4] The rules of a design session say that "nothing changes" gets no
  review — D73 in `docs/epics/decision-log.md`; it builds on D64 and D68. Design:
  `docs/epics/auto-loop.md`, "A decision of the model".
  1. In `skills/brainstorming/auto-design.md`, step 4, replace `On `review`, write the
     design to its epic file and run` with this text, word for word:
     `A decision that changes nothing gets no review: go on with step 6. Otherwise, on `review`, write the design to its epic file and run`
     Change nothing else in the file, and keep its line endings.
  2. In `docs/epics/auto-loop.md`, "The rules file", bring the copy of step 4 in line:
     it holds the same line as the side file.

  Run no headless test: the change is one sentence of rules text.
  **Done when:** step 4 is the same line in both files; a search for `gets no review:`
  finds it in both; and `python skills/brainstorming/test_auto_loop.py` passes.

- [x] [phase 5] `skill_update.py` updates the skill library from the collection's
  newest release. Design: `docs/epics/skill-library-update.md`; D74–D77 in
  `docs/epics/decision-log.md`.
  1. `skills/find-skill/skill_update.py`: the command, the seven steps, the "edited"
     rules, the checksum, the state file and the report, as "The script" defines
     them. Python's standard library only. The release lookup and the download are
     two functions of their own, so a test can replace them.
  2. `skills/find-skill/test_skill_update.py`: every case of "Testing". Temporary
     folders only; never the network, never the real library.
  3. `skills/find-skill/SKILL.md`: add the section of "The skill's text", word for
     word, after "The keywords". Change nothing else; the frontmatter stays.
  4. Do not run the script on the real library in this item, not as a dry run
     either.
  5. A `CHANGELOG.md` entry.
  **Done when:** `python skills/find-skill/test_skill_update.py`,
  `python skills/find-skill/test_skill_index.py` and `python test_link.py` pass; in
  `skills/find-skill/SKILL.md` only the new section differs from before; and
  `skill_index.py` is unchanged.

- [x] [phase 5] `skill_update.py` skips a folder with a blocked or missing file.
  Design: "A file the antivirus blocks" in `docs/epics/skill-library-update.md`;
  D78.
  1. `unpack` and `download_release` return two things: the failed folders, and the
     files written per folder as `{folder name: [paths relative to the folder, with
     /]}`. The fake downloads of the tests return the same.
  2. The plan: a read error (`OSError`) in the checksum of a downloaded folder, or
     of the library's folder of that name, makes the folder `failed`. After the
     checksum of a downloaded folder, every path of its list must exist as a file;
     if not, the folder is `failed`.
  3. The changes: the same name check runs again just before a new or updated
     folder moves. If a file is missing, the folder is `failed` and nothing of it
     moves.
  4. A `failed` folder keeps its record, if it has one. The report's lines stay as
     they are.
  5. `skills/find-skill/test_skill_update.py`: the five D78 cases of "Testing".
  6. Do not run the script on the real library in this item, not as a dry run
     either.
  7. A `CHANGELOG.md` entry.
  **Done when:** `python skills/find-skill/test_skill_update.py`,
  `python skills/find-skill/test_skill_index.py` and `python test_link.py` pass, and
  `skill_index.py` and `skills/find-skill/SKILL.md` are unchanged.

- [x] [phase 5] **Closed by the owner, 2026-10-08:** every check of "Done when"
  passes but one. The search of step 5 lists `postgresql` but not
  `telegram-bot-builder`: 28 skills match `postgres`, 10 match `telegram`, and the
  list holds 8. `search telegram` lists it. The owner accepted that and closed the
  item. Numbers: "Measured 2026-10-08 — the first run" in the design.
  The first update of the real library. Design: "The first run" in
  `docs/epics/skill-library-update.md`; D74–D78. The owner confirmed this run and
  its changes to `~/.claude/skills-archive/` on 2026-10-08. Start only when the
  item above is closed. Call the scripts by their full paths.
  1. Done 2026-10-08: `~/.claude/skills-archive.backup/` exists and holds the
     library's 3,577 files. Do not copy again. Check that the library and the backup
     still hold 3,577 files each; if not, stop and report it.
  2. Run `skill_update.py --dry-run --edited-since 2026-02-26`. Expected: `edited by
     you` names only `imagen`; `not in the collection` names `automate-whatsapp`,
     `culture-index`, `docx`, `observe-whatsapp`, `pdf`, `pptx`, `research-engineer`,
     `vercel-deploy-claimable` and `xlsx`; `failed` names `pentest-tools` (D78) and
     maybe a few more folders. The
     counts of new and updated folders may differ from the design: the collection
     moves every day. If `edited by you` names any other folder, or the run stops
     with an error, stop and report it; change nothing.
  3. Run `skill_update.py --edited-since 2026-02-26`.
  4. Run `skill_update.py` once more. It must print `up to date`.
  5. Run `skill_index.py search telegram postgres`, so the list rebuilds.
  6. Record in the design, under a new heading "Measured — the first run" with the
     date: the release, the report's lines, the run's time, the number of skills
     without keywords from the search's last line, and every `failed` folder.
  7. Never start the keyword run and never delete the backup: both are the owner's.
     Tell the owner in the final report how many skills wait for keywords and the
     estimated cost from "Keywords after an update".
  8. A `CHANGELOG.md` entry with the measured numbers; `PLAN.md` phase 5 status
     `done` with the date.
  **Done when:** `~/.claude/skills-archive/UPSTREAM.json` names the release of the
  run; line 3 of `~/.claude/skills-archive/imagen/SKILL.md` still starts with
  `description: "Generate images from a text prompt`; the nine folders of step 2
  still hold their `SKILL.md`; the search of step 5 lists `telegram-bot-builder` and
  `postgresql`; the second run prints `up to date`; and the backup folder exists.

- [x] [phase 1] Session text stays while `TODO.md` names one of its decisions — D84
  in `docs/epics/decision-log.md`; it builds on D28 and D29.
  1. In `skills/autonomous-development/cut_log.py`, `cut()`: a block that is already
     in short form counts as done only when `TODO.md` does not name its ID. The
     counts under `kept` stay as they are.
  2. Same function: when the run removes session text under M headings, M > 0, the
     report line reads `decision log: cut <N>, <M> session text; kept …`. With M = 0
     the line stays as it is today. The dry run prints the same count.
  3. In `skills/autonomous-development/test_cut_log.py`: decisions written in short
     form and named in `TODO.md` keep their session text; the same log loses it when
     `TODO.md` no longer names them, and the line then says `cut 0, 1 session text`.
     Fit the old tests to the new line.
  4. In `docs/epics/decision-log-cut.md`: the "Session text" paragraph, the report
     line under "Other rules" and the matching line under the tests say the new rule.
  5. Write the `CHANGELOG.md` entry.
  **Done when:** `python skills/autonomous-development/test_cut_log.py` and
  `python skills/autonomous-development/test_move_done.py` pass, and
  `python skills/autonomous-development/cut_log.py --dry-run` in this repo prints no
  session text count while the D79–D81 item is open.
- [x] [phase 5] The update report names every library folder the collection lacks —
  D82 in `docs/epics/decision-log.md`; it builds on D75.
  1. In `skills/find-skill/skill_update.py`, `update()`: `removed` holds every
     top-level folder of the library that the plan does not hold, sorted, with or
     without its own `SKILL.md`. The fewer-than-half check keeps `skill_folders()`.
     Change nothing else.
  2. In `skills/find-skill/test_skill_update.py`: a library folder without its own
     `SKILL.md`, with one `SKILL.md` one level deeper, that the download does not
     have is kept and named under `not in the collection`; the same folder is not
     named when the download has it. No test downloads anything.
  3. In `docs/epics/skill-library-update.md`, under "The unit is a top-level folder":
     one sentence that the line `not in the collection` names such a folder too.
  4. Write the `CHANGELOG.md` entry.
  **Done when:** `python skills/find-skill/test_skill_update.py` passes with the new
  tests. No run on the real library.

- [x] [phase 1] The keyword run keeps stopped answers and retries once — D79–D81 in
  `docs/epics/decision-log.md`. Design: `docs/epics/skill-finder.md`, "A stopped
  answer (D79–D81)". Build exactly what it says; every choice is made there.
  1. In `skills/find-skill/skill_index.py`: `ask_model` reads the streamed output
     through its own function and returns `(answer, tokens, cost, stops)`;
     `fill_keywords` adds the retry round with `RETRY_BATCH_SIZE = 25` and prints the
     stop line and the `retry` lines. Update the docstring at the top of the file.
     Change nothing in the prompt, in `parse_answer` or in the search.
  2. In `skills/find-skill/test_skill_index.py`: add the tests of "Testing", "A
     stopped answer (D79–D80)", and fit the old tests to the four returned values.
     No test calls a model.
  3. Run the one real call of "Testing" on a temporary library of 2 skills. Never
     start the keyword run on the real library: that run is the owner's.
  4. Write the `CHANGELOG.md` entry.
  5. Waits for the owner: he runs `/find-skill --keywords` on the real library, 391
     empty skills, 4 calls and up to 16 small ones, about $1–2 (an estimate). Then
     record under a new "Measured" heading of the design: the calls, tokens and
     cost, the stops, and the skills still empty.
  **Done when:** all unit tests pass; the one real call fills both skills; the
  owner's run is recorded. Steps 1–4 done and step 5 open: the item stays unticked
  and says that it waits for the owner's run.
  **Status 2026-10-09:** steps 1–4 are done: 50 unit tests pass, and the one real
  call filled both skills (3,339 tokens, $0.02). The item waits for the owner's run,
  step 5.
- [x] **[phase 6]** `genre_research.py` finds the apps of a genre and fetches their
  store data; no model yet. Design: `docs/epics/genre-research.md`; D85, D86 and D88 in
  `docs/epics/decision-log.md`.
  1. `skills/genre-research/genre_research.py`, Python standard library only, with
     the commands `find` and `run` as "One run", steps 1 and 3, define them. In this
     item `run` does the **Fetch** and **Reviews** parts and stops before any model
     call, with the line that names the number of reviews and the expected cost.
  2. The sources and their addresses are the ones under "Facts measured 2026-10-10".
     Winner and loser marks, the proposed set and the review mix are the ones of
     "One run". Work data goes to `~/.claude/genre-research/<project folder>-<date>-<time>/`;
     a `--work` option names another folder, for the tests.
  3. `skills/genre-research/testdata/`: one saved answer of each source, cut down to
     a few apps and reviews. Fetch them once from the test app of the design.
  4. `skills/genre-research/test_genre_research.py`: the cases of "Testing" that need
     no model, and the cases of "Error handling" for a failed source and a wrong
     link. Tests on temporary folders, never the network.
  **Done when:** the tests pass; `find https://apps.apple.com/us/app/royal-match/id1482155847 --term "match 3"`
  on the real stores prints 15–20 candidate lines with a proposed set that holds
  winners and losers; `run` on that set fetches the data of every app and prints the
  number of reviews, and a second `run` fetches nothing again.
  **Status 2026-10-10:** steps 1–4 are built, 31 tests pass, the real `find` and both
  `run`s behave as asked; not committed. Not ticked: Apple's review feed gave no
  reviews from 21:22 on, so the real `run` fetched Google Play reviews only. It waits
  for the real `run` of the next item; tick both then. Pairing is decided: D91. Facts:
  `docs/epics/genre-research.md`, "Built 2026-10-10".

- [x] **[phase 6]** The App Store site's review address gives the reviews when the
  feed gives none. Design: `docs/epics/genre-research.md`, "One store is enough; the
  site's review address when the feed gives none"; D91 and D93 in
  `docs/epics/decision-log.md`. Before the tagging item. It replaces the Chrome item
  of D92: Chrome read 10 reviews per app, so its measurement did not pass. The test
  set is the 7 apps of the first real run:
  `1482155847,553834731,1176027022,6449094229,1105855019,1195621598,1546690510`.
  **Built 2026-10-10, not committed, 33 tests pass:** the `run` report names failed
  sources of one kind and one reason once, in the order of the apps; `facts.json`
  holds every failed source and each app's `reviews_by_source`; the saved App Store
  page decides between a failed feed and no written reviews.
  1. In `run`, steps 2–8 of "The site's review address (D93)". One function reads
     the reviews of one answer. One function waits, and the tests replace it.
  2. The `run` line of reviews names the sources, as step 9 there gives it.
  3. `skills/genre-research/testdata/`: one saved answer of the address, cut down to
     a few reviews, without author names.
  4. Tests, no network and no real waiting: the reading of the saved answer and the
     800-character cut; the address is asked only for a feed order that failed, and
     gives at most 100 most recent and 50 most helpful; an app with no written
     reviews asks nothing and is no failed source; a review that both sources give
     is counted once; an answer "capacity exceeded" is asked again and then read;
     after 3 such answers the address is asked no more in that run, what was read is
     kept, and the missing orders are failed sources printed once; a second `run`
     asks neither the feed nor the address again; the line of reviews names the
     sources.
  5. Uninstall what the measurement installed:
     `python -m pip uninstall -y selenium trio trio-websocket outcome sniffio sortedcontainers h11 wsproto websocket-client pysocks certifi urllib3 typing_extensions`,
     and delete the folder `~/.cache/selenium`.
  6. Bring "Built 2026-10-10" of the design and the script's first comment up to
     date.
  **Done when:** the tests pass; one real `run` on the test set, in the work folder
  of the first real run, gives App Store reviews for each of the 7 apps, from the
  feed or from the web, and the report says from which; a second `run` makes 0
  requests. If the feed answers again by then, check once on a copy of that work
  folder where one app's two first feed pages are replaced by an answer with no
  reviews. If the address gives fewer than 100 reviews for one of the 6 big apps, do
  not tick: report the numbers and wait for the owner.

- [x] **[phase 6]** `find` proposes 20 apps: 10 top-income apps, every loser the store
  shows, and the keyword search for the rest. Design: `docs/epics/genre-research.md`,
  "The set of 20: top-income apps, every loser the store shows, the search for the
  rest"; D94 in `docs/epics/decision-log.md`. After the review-address item, before
  the tagging item. It changes what the first item built in `find`.
  1. The search asks 200 results a phrase.
  2. The marks of "The marks and the set (D94)": the loser, the winner of both kinds;
     the rule of the 5 most rated apps goes.
  3. `find` reads the App Store page of each loser, at most 20, those with the most
     ratings first. A loser whose page shows no review is left out. A page that
     cannot be read is a failed source, and that loser stays in.
  4. The proposed set and the list of at most 30 lines, as that section orders them.
     A search winner's line shows `search #N`.
  5. Tests on the fake stores, no network: a loser by score and age, whatever its
     number of ratings; an app with no rating is no loser; an app of 91 days is no
     loser; a loser with no written reviews is left out; the set holds the link, 10
     chart winners, the losers and the search winners in the store's order; too many
     losers leave the 10 chart winners in; a narrow genre gives a smaller set; at
     most 30 lines; `apps.json` holds the shown apps. The old tests of the marks and
     the set are rewritten to the new rules, not removed.
  6. Bring "Built 2026-10-10" of the design, its status line in "The set of 20" and
     the script's first comment up to date.
  **Done when:** the tests pass; a real
  `find https://apps.apple.com/us/app/royal-match/id1482155847 --term "match 3" --term "match 3 puzzle" --term "match 3 story"`
  prints at most 30 lines with a set of 20 apps: the link, 10 apps with a top-income
  place, at least one loser with a score under 4.0, and winners marked `search #N`.
  If the real `find` shows no loser with written reviews, do not tick: report the
  numbers and wait for the owner.
  **Changed by the owner 2026-10-11 (D97):** the set holds at most 3 losers, those
  with the most ratings; the search winners take the places after them. Built so: 49
  tests pass; the real `find` prints 30 lines with a set of the link, 10 chart
  winners, 3 losers (scores 3.4 to 3.8) and 6 search winners.

- [x] **[phase 6]** `genre_research.py` tags the reviews with a low-cost model, counts
  them and writes the digest. Design: `docs/epics/genre-research.md`; D85 and D90 in
  `docs/epics/decision-log.md`.
  1. `run` goes on after the fetch: **Themes**, **Tags**, **Counts** and **Digest** as
     "One run", step 3, defines them. The model is `anthropic/claude-haiku-5.5` on
     `https://openrouter.ai/api/v1/chat/completions`, one constant; the key is the
     user variable `OPENROUTER_API_KEY`. One function makes the model call and
     returns the answer, the tokens and the cost.
  2. Every finished batch is saved, so a second `run` calls the model only for what
     is missing.
  3. The last lines of `run` are the ones "One run" names, with the real cost and
     `digest: N chars (~T tokens), M pictures (~P tokens)`.
  4. Tests: the remaining cases of "Testing" and "Error handling". The tests replace
     the model function; no real model, no network.
  5. The app table of the digest shows each app's number of reviews per source, from
     `facts.json` (D93).
  6. The digest holds the table "Losers against winners' low-star reviews", as "Two
     measurements in the first real run (D96)" defines it, with a test for the
     shares, the order and the `weak` mark.
  **Done when:** the tests pass, and no test reads `OPENROUTER_API_KEY`.

- [x] **[phase 6]** The skill text, its link, and the paragraph in `/brainstorming`.
  Design: `docs/epics/genre-research.md`, "The outputs" and "The skill and its cost";
  D87 and D89 in `docs/epics/decision-log.md`.
  1. `skills/genre-research/SKILL.md`, at most 60 lines, with
     `disable-model-invocation: true`: the five steps of "One run" with the two
     commands by their full path, the 10-minute time limit for `run`, the stop for
     the list of apps, the one message that reads the digest and all pictures, the
     15 sections of "What the research answers", and the outputs for a manual run and
     for a run inside `/brainstorming`. It says: never read a raw review file, start
     no subagent.
  2. Add the paragraph of "Inside `/brainstorming`" at the end of step 1 of
     `skills/brainstorming/SKILL.md`, word for word. Nothing else in that file
     changes (`git diff`).
  3. `genre-research` joins the skills in `link.ps1`, `test_link.py` and `README.md`.
     Run `.\link.ps1`.
  4. Headless checks, 3 runs, from a new empty scratch folder: `claude -p "Reply OK"
     --output-format json` before step 3 and after it; a session that prints its
     skill list; `claude -p "/genre-research"`.
  **Done when:** `test_link.py` passes; the start tokens after the link are at most 20
  above the tokens before it; the model's skill list does not hold `genre-research`;
  `/genre-research` with no link asks for one. If the list holds the skill, do not
  tick this item: report it and wait for the owner.

- [x] **[phase 6]** One real run, measured. Design: `docs/epics/genre-research.md`,
  "Testing"; D85 in `docs/epics/decision-log.md`. After the three items above. It
  needs the user variable `OPENROUTER_API_KEY`: without the key, do not tick this
  item, report that it waits for the key. Expected cost: about $0.16 on OpenRouter and
  about 53,000–65,000 tokens of new reading (D95).
  1. In a new scratch folder with `git init`, follow the skill for
     `https://apps.apple.com/us/app/royal-match/id1482155847` with the phrases
     "match 3", "match 3 puzzle" and "match 3 story". Take the proposed set of 20 as
     it is; this is a test.
  2. Hand check: read 50 tagged reviews of the run, 5 from each of 10 apps, with
     their tags. Count the reviews with a wrong tag.
  3. Write into the design, under a new "Measured" heading: the cost, the time of
     `run`, the `digest:` line, the failed sources, the untagged reviews and the
     result of the hand check.
  4. The two measurements of D96. In the research epic, mark each finding of "What
     attracts" and "Visuals" as `pictures only` or `also in the text`. Under
     "Measured" write: the table "Losers against winners' low-star reviews" with the
     number of reviews on each side and whether it is `weak`; the picture tokens of
     the `digest:` line; the number of findings of each kind. The final report shows
     both results to the owner in a few lines. His decision on them is not part of
     this item.
  5. `CHANGELOG.md` entry; `PLAN.md` status of phase 6.
  **Done when:** the run wrote a research epic with all 15 sections in the scratch
  folder and showed a `CLAUDE.md` block of at most 12 lines; the `digest:` line gives
  fewer than 100,000 tokens in all; both measurements of D96 are written down; at least 45 of the 50 reviews have no wrong tag.
  If a number fails, do not tick this item: report the numbers and wait for the
  owner.
  **Status 2026-10-11: passed in the second real run**, with the setting of D98
  (reasoning on, strict instructions, at most 20 themes): $0.39, 48 of 50 reviews
  with no wrong tag, an epic of 244 lines with all 15 sections, a `CLAUDE.md` block
  of 11 lines, 65,156 tokens for the digest and the pictures. The first run failed
  the hand check with 23 of 50. Facts: `docs/epics/genre-research.md`, the two
  "Measured 2026-10-11" sections.

- [x] **[phase 6]** The `digest:` line counts a picture at width × height / 375 tokens.
  D101 in `docs/epics/decision-log.md`; it builds on D95 and D96.
  1. In `skills/genre-research/genre_research.py`: `PIXELS_PER_TOKEN = 375`. The
     number 750 in its comment and in the docstring of `picture_tokens` becomes 375.
     Change nothing else.
  2. In `skills/genre-research/test_genre_research.py`: the expected picture tokens
     of the `digest:` line use 375, not 750.
  3. In `docs/epics/genre-research.md`, the line "A picture costs about width ×
     height / 750 tokens": 375, a 392×696 screenshot about 728, a 480×360 frame about
     461, and the words "measured 2026-10-11". The two "Measured 2026-10-11" sections
     stay as they are.
  4. Write the `CHANGELOG.md` entry.
  **Done when:** `python skills/genre-research/test_genre_research.py` passes, and
  `genre_research.py` holds no `750`. No real run and no headless run.

- [x] [phase 2] `/goal` hands a blocking design decision over through the queue, not by
  starting brainstorming in its own session (D103, D104).
  1. `skills/autonomous-development/SKILL.md`, Decisions: replace the sentence "To hand
     it over, invoke `brainstorming` … since the goal clears when you stop." with the
     rule of D103: don't invoke `brainstorming`; append a `[phase N] [design]` entry to
     `## Discovered` with the blocking question, what the owner already chose, the
     numbers no file holds, and the files that hold the rest; say in the blocked
     `## Now` item that it waits for that entry; commit `TODO.md`; stop, and ask the
     owner to type `/clear`, then `/brainstorming` on that entry. A new `/goal` resumes
     the work once the decision is persisted. In Start, "hand it to `brainstorming`"
     points to this hand-over.
  2. `skills/brainstorming/SKILL.md`, Entry points: drop "when `autonomous-development`
     hands over a decision that blocked implementation"; a hand-over is now a
     `## Discovered` entry. On a hand-over entry, start from its question and read only
     the files it names; don't re-derive the evidence.
  3. Nothing else changes: not the global `CLAUDE.md`, not the brainstorming
     frontmatter (D104), not older epics. Both skill texts together grow by at most
     about 50 words.
  4. Text checks: `grep -c "ask its first question" skills/autonomous-development/SKILL.md`
     — 0; `grep -c "hands over a decision" skills/brainstorming/SKILL.md` — 0;
     `grep -c "\[design\]" skills/autonomous-development/SKILL.md` — at least 1.
  5. One headless test run, an estimated 60,000–150,000 tokens, from PowerShell: a new
     scratch git folder outside this repo, with a `PLAN.md` outcome and a `## Now` item
     that needs a design choice no file settles. The prompt is the goal condition text
     of `autonomous-development`, as `auto_loop.py` uses it for a build. It passes when
     the session log holds no `Skill` call for `brainstorming`; `TODO.md` gains one
     `[design]` entry with the question and its files; the blocked item names that
     entry; and the reply ends with `AWAITING USER DECISION` and asks for `/clear`, then
     `/brainstorming`. A run that hits the session limit counts as failed. Record its
     tokens in `CHANGELOG.md`.

- [x] [phase 2] A hand-over reply ends with the request for a new session, not with the
  design question (D105, builds on D103).
  1. `skills/autonomous-development/SKILL.md`, Decisions, the hand-over paragraph: the
     reply names the blocking question in one line, with no options and no pick; the
     last line above `AWAITING USER DECISION` asks the owner to type `/clear`, then
     `/brainstorming` on that entry.
  2. Same file, Stop: "Put the question or the choice last, directly above that line"
     gains an exception for a hand-over, pointing to the Decisions rule.
  3. Nothing else changes. The skill text grows by at most about 40 words.
  4. One headless test run, an estimated 60,000–150,000 tokens, from PowerShell, set up
     like the D103 test (TODO_DONE.md, item "(D103, D104)", step 5). It passes when the
     reply holds no options and no pick for the design question, its last line above
     `AWAITING USER DECISION` asks for `/clear`, then `/brainstorming`, and the D103
     checks still pass. A run that hits the session limit counts as failed. Record its
     tokens in `CHANGELOG.md`.

- [x] [phase 1] The skill finder reads skills one folder deeper — D106–D110 in
  `docs/epics/decision-log.md`. Design: `docs/epics/skill-finder-nested.md`; D110 in
  `docs/epics/skill-finder.md`, "The list file". Build exactly what they say; every
  choice is made there.
  1. Before any change, run `python skills/find-skill/skill_index.py search libreoffice
     calc spreadsheet ods` and note the count of its last line; no last line counts as
     0.
  2. In `skills/find-skill/skill_index.py`: the list, the list file, the fingerprint,
     the search with the matched sub-skills, and `parse_answer`, as the design says.
     Update the docstring at the top of the file. Change nothing in the keyword prompt
     text or the batch sizes.
  3. In `skills/find-skill/test_skill_index.py`: the tests of "Testing". No test calls
     a model.
  4. In `skills/find-skill/SKILL.md`, "After a match": the copy sentence gets the clause
     for a name with a `/`, as the design says. Change nothing else in the skill.
  5. D110: in `description()` of `skill_index.py`, remove the quotes first, then join
     the words with single spaces. In `test_skill_index.py`, a test: a skill whose
     single-quoted description ends with a blank line before the closing quote, as in
     `bash-pro`, keeps its keywords after a rebuild; its description has no space at
     either end.
  6. Copy `~/.claude/skills-archive/INDEX.before-nested.txt` over
     `~/.claude/skills-archive/INDEX.txt`. Keep the saved copy. The baseline of step 1
     stays 0.
  7. Run the real-library checks of "Testing". Never start the keyword run: it is the
     owner's.
  8. Write the `CHANGELOG.md` entry. It names the D110 fix too: the 11 skills, e.g.
     `bash-pro`, no longer lose their keywords on a rebuild.
  **Done when:** `python skills/find-skill/test_skill_index.py`,
  `python skills/find-skill/test_skill_update.py` and `python test_link.py` pass; the
  real-library checks pass; `skill_update.py` is unchanged. A failed real-library
  check stops the item with the search output.
  Steps 1–4 are built and not committed.

- [x] [phase 7] Effort options, live progress and the new console of `auto_loop.py` —
  D111, D112, D113, D116 in `docs/epics/decision-log.md`. Design:
  `docs/epics/auto-loop-unattended.md`, "The command" (effort options only), "A
  session", "Jev's cost", "The console and the report".
  1. Read one real answer of Jev: a scratch script outside the repo sends one design
     state through `judge.call_jev` and prints the answer's top-level fields and any
     `usage` part, not the scores. Record the fields in the design, "Jev's cost". Cost:
     one Jev call.
  2. `skills/brainstorming/auto_loop.py`: `--b-effort` and `--g-effort`; `--effort`,
     stream mode and the progress rule (word for word from the design) in each
     session's command; the stream reader with its time limit and Ctrl+C; `PROGRESS`
     lines live; the reply's end read without `PROGRESS` lines; the console and report
     format; the Jev log and its line.
  3. `skills/brainstorming/judge.py`: the cost line when `AUTO_LOOP_JEV_LOG` is set.
  4. The tests of the design's "Testing" for these parts, in `test_auto_loop.py` and
     `test_judge.py`; change the old tests that the new format breaks.
  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` and
  `python skills/brainstorming/test_judge.py` pass.

- [x] [phase 7] The step order, blocked items and plan limits of `auto_loop.py` —
  D114, D115, D116 in `docs/epics/decision-log.md`. Design:
  `docs/epics/auto-loop-unattended.md`, "The command", "The step choice", "The stop
  rules", "Plan limits". After the item above.
  1. The step choice in its new order, with line 5 and the blocked set.
  2. `sessions` as an optional cap; `--until` and `--week-line`; the start probe; no
     plan numbers without a cap exits 2; the headroom per kind of step; every window
     and `rejected`; the wait in steps of one minute; the plan use lines.
  3. Windows stays awake during the run, and is released at its end.
  4. The tests of the design's "Testing" for these parts; change the old tests that the
     new rules break (a waiting build, the default of 4 sessions).
  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes.

- [x] [phase 7] The check run of the unattended loop, and the manual — D111–D116 in
  `docs/epics/decision-log.md`. Design: `docs/epics/auto-loop-unattended.md`,
  "Testing". After both items above. It needs the user variable `OPENROUTER_API_KEY`.
  Expected cost: the probe and 2 headless sessions, 250,000–450,000 units; one run.
  1. Build the toy project of `docs/epics/auto-loop.md`, "Checks", part 5, in the
     scratch directory.
  2. From its root, run this repo's `skills/brainstorming/auto_loop.py` with
     `2 --review 0.01 --b-effort medium --g-effort low`. Check the report file with
     `grep`; never read a session's output whole. Stop at once if a session reports the
     account's limit, and count it as failed.
  3. It passes when the probe line shows the plan use, each session prints at least one
     `PROGRESS` line before its end line, each end line shows the plan use, Jev's line
     shows, and every line of the report starts with a time or with `      |  `. Write
     the result under "Testing" in the design.
  4. `docs/auto-loop-manual.md`: remove the "(new)" marks and the note at its top; bring
     it in line with what was built. `--help` names the same arguments and defaults.
  5. In `PLAN.md` mark the phase 7 line done when every condition held.
  If no `PROGRESS` line appears, change no rules text: stop and report.
  **Done when:** every condition of step 3 holds and the manual matches `--help`.

- [x] [phase 3] Switch Jev to 1.14 (D117). Design: `docs/epics/auto-triage.md`, "The switch to Jev 1.14".
  1. `skills/brainstorming/judge.py`: `MODEL = "typesafe/jev-1.14"`. Nothing else in the script changes.
  2. `skills/brainstorming/test_judge.py`: the model name in requests and answers becomes 1.14 (`typesafe/jev-1.14`, and the dated answer form `typesafe/jev-1.14-<date>`).
  3. Docs that name the current model: `docs/epics/auto-triage.md` (the line "Jev is TypeSafe's decision model" and the request body under "The request to Jev"), and the `judge.py` line in `docs/epics/genre-research.md`. Old records keep 1.13: `CHANGELOG.md`, the decision log, the measured parts.
  4. Done when: `python skills/brainstorming/test_judge.py` passes; `judge.py --cases skills/brainstorming/judge_cases.json` and `judge.py --design --cases skills/brainstorming/design_cases.json` both exit 0 (about 53 Jev calls, under one cent); `grep -rn "jev-1.13" skills/` finds nothing; a `CHANGELOG.md` line. If a live check fails, stop and report its lines; do not change cases, lines, questions or the policy.

- [x] [phase 8] The context-line hook — D120 in `docs/epics/decision-log.md`. Design:
  `docs/epics/one-item-sessions.md`, "The safety stop".
  1. New `skills/autonomous-development/context_line.py`, standard library only: the
     hook as the design says, with both messages word for word, the first-prompt
     check, the skipped log lines, the marker folder and `GOAL_CONTEXT_LINE`.
  2. New `skills/autonomous-development/test_context_line.py`, `unittest`: the cases
     for `context_line.py` under "Testing", with small sample logs inside the test.
  3. Time 10 calls through `py -3` on a sample log; each must take under 0.2 s. Write
     the number under "Testing" in the design.
  Do not register the hook yet; the skill-texts item does. A `CHANGELOG.md` line.
  **Done when:** `python skills/autonomous-development/test_context_line.py` passes and
  the timing holds.

- [x] [phase 8] `move_done.py` removes a closed item's `HANDOVER.md` section — D121.
  Design: `docs/epics/one-item-sessions.md`, "HANDOVER.md".
  1. `skills/autonomous-development/move_done.py`: after the move, remove the section
     of each moved item with the match of the design, delete `HANDOVER.md` when no
     section is left, print one line per change, and print a warning line for a
     section that matches no open item. Every other byte stays.
  2. `skills/autonomous-development/test_move_done.py`: the cases for `move_done.py`
     under "Testing"; the old cases still pass.
  A `CHANGELOG.md` line.
  **Done when:** `python skills/autonomous-development/test_move_done.py` passes.

- [x] [phase 8] The loop counts parts — D122. Design: `docs/epics/one-item-sessions.md`,
  "The loop". After the context-line item.
  1. `skills/brainstorming/auto_loop.py`: after a build that ends with `PART DONE`, the
     four checks of the design; then `part N of <item> done` as progress and a build
     again; a failed check fails the session with its reason. The line and the marker
     folder come from `context_line.py`: one source.
  2. `skills/brainstorming/test_auto_loop.py`: the part cases for `auto_loop.py` under
     "Testing".
  Run no headless test: the tests use a stand-in for `claude`. A `CHANGELOG.md` line.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes.

- [x] [phase 8] The loop's part 5 stop, start line and warnings — D122. Design:
  `docs/epics/one-item-sessions.md`, "The loop". After the item above.
  1. `skills/brainstorming/auto_loop.py`: before a build, an open item at part 5 or more
     that is not blocked stops the run with the summary line of the design; a build's
     start line names the part it continues; the two warnings under "What waits for
     you".
  2. `skills/brainstorming/test_auto_loop.py`: those cases.
  3. `docs/auto-loop-manual.md`: parts, `PART DONE`, the part 5 stop and the warnings,
     in the manual's own words.
  Run no headless test. A `CHANGELOG.md` line.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, and the manual
  names the part 5 stop and both warnings.

- [x] [phase 8] The skill texts: one item, the hook, `HANDOVER.md` — D118, D119, D120,
  D121. Design: `docs/epics/one-item-sessions.md`, "One item per session", "Smaller
  items", "The safety stop", "HANDOVER.md". After the four items above, so the hook goes
  live only when the loop knows `PART DONE`.
  1. `skills/autonomous-development/SKILL.md`, its CRLF line endings kept: the hook in
     the frontmatter, started with `py -3`; the new `/goal` block word for word; one
     item per session and the "Next" line; the start reads `HANDOVER.md` as the design
     says; one line that a `Context line:` message comes from the skill's hook and is
     followed; the close command names `HANDOVER.md` when `move_done.py` printed a line
     for it. Nothing else changes.
  2. `skills/brainstorming/SKILL.md`, its LF line endings kept, step 4, the
     `TODO.md ## Now` bullet: the two rules of "Smaller items".
  3. Text checks with `grep -c`, written under "Testing" in the design.
  A `CHANGELOG.md` line.
  **Done when:** the text checks give their numbers; `goal_line()` of
  `skills/brainstorming/auto_loop.py` reads the new block from the real file;
  `python skills/brainstorming/test_auto_loop.py` passes; `git ls-files --eol` shows
  both line endings unchanged.

- [x] [phase 8] The live check of one item per session — D118–D122, D125. Design:
  `docs/epics/one-item-sessions.md`, "Testing". After all items above. It needs the
  user variable `OPENROUTER_API_KEY`. Expected cost: about 300,000–350,000 units per
  run, at most 2 runs. Start a run only when the 5-hour use is under about 80%.
  1. The toy project is built: `%TEMP%/one-item-sessions/toy`, commit 14a450d, 7
     modules in one item. Cut its item to 5 modules: remove `slug.py` and `table.py`
     from the item in its `TODO.md`, "seven" to "five" in its "Done when", and their
     sections in its `docs/epics/textkit.md`. Commit in the toy's git folder; its tree
     must be clean before the run.
  2. From its root, with `GOAL_CONTEXT_LINE=35000`, run this repo's
     `skills/brainstorming/auto_loop.py 3 --until 5h`. Check the report file with
     `grep`; never read a session's output whole. Stop at once if a session reports the
     account's limit, and count it as failed.
  3. If the summary says the hook did not fire, move the hook into
     `~/.claude/settings.json` as the design says, and run once more.
  4. It passes when every condition under "Testing" holds. Write the result there.
  5. In `PLAN.md` mark the phase 8 line done when every condition held.
  If a condition fails in both runs, change no rule text: stop and report.
  **Done when:** every condition holds, written under "Testing".
  Status 2026-10-26: steps 1–3 done; both runs written under "Testing". Run 2 held every
  condition but the last: the summary warned that the hook did not fire in session 2,
  whose context passed the line only after its last tool call. The 2 runs are used. It
  waits for the `[phase 8] [design]` entry in `## Discovered`.
  Status 2026-10-26: replaced by D126. The safety stop is removed, and the live check
  with it.
- [x] [phase 8] Remove the parts from the loop — D126. Design:
  `docs/epics/one-item-sessions.md`, "The safety stop, removed". First, because
  `auto_loop.py` imports the hook script.
  1. `skills/brainstorming/auto_loop.py`: remove everything for `PART DONE` and
     `HANDOVER.md`: the four part checks (`Run.part()`, `new_part()`), the part 5 stop
     (`long_item()`), the start line "It continues the item after part N.", both
     warnings (`Run.check_hook()`, `orphans()`), the context size read only for them
     (`log_context()`, `Run.context_size()`, the stream's `self.context`) and the import
     of `context_line`. A build that ends with neither a closed item nor
     `AWAITING USER DECISION` counts as it did before phase 8. Keep one build per item
     (D118) and `goal_line()`.
  2. `skills/brainstorming/test_auto_loop.py`: remove those cases; keep every other test
     passing.
  3. `docs/auto-loop-manual.md`: remove parts, `PART DONE`, the part 5 stop, both
     warnings and the `HANDOVER.md` entry, in the manual's own words.
  Run no headless test. A `CHANGELOG.md` line.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, and
  `grep -cE "HANDOVER|PART DONE|context_line|part 5|hook did not fire"` prints 0 for each
  of the three files.

- [x] [phase 8] Remove the hook and `HANDOVER.md` from the skills — D126. Design:
  `docs/epics/one-item-sessions.md`, "The safety stop, removed" and "Testing". After the
  item above.
  1. `skills/autonomous-development/SKILL.md`, its CRLF line endings kept: the `/goal`
     block word for word as "One item per session" gives it, without `PART DONE`; the
     start reads no `HANDOVER.md`; remove the `HANDOVER.md` reading rule, the
     `Context line:` line and the `HANDOVER.md` part of the close command. Keep one item
     per session and the "Next" line.
  2. `skills/brainstorming/SKILL.md`, its LF line endings kept, step 4, the
     `TODO.md ## Now` bullet: remove the sentence about an item with a section in
     `HANDOVER.md`.
  3. `skills/autonomous-development/move_done.py` and `test_move_done.py`: remove the
     `HANDOVER.md` code and its tests.
  4. Delete `skills/autonomous-development/context_line.py` and `test_context_line.py`.
  5. `~/.claude/settings.json`: remove the `PostToolUse` entry that runs
     `context_line.py`, and the `hooks` key if it is left empty. The owner allowed this
     edit (D126). Leave every other setting as it is.
  6. In `PLAN.md` mark the phase 8 line done when the checks pass.
  A `CHANGELOG.md` line.
  **Done when:** every text check under "Testing" in the design gives its number;
  `python skills/autonomous-development/test_move_done.py` and
  `python skills/brainstorming/test_auto_loop.py` pass; `git ls-files --eol` shows both
  skill files' line endings unchanged.

- [x] [phase 7] The resume of a cut session in `auto_loop.py` — D127, D128 in
  `docs/epics/decision-log.md`. Design: `docs/epics/limit-resume.md`, "Before a
  session", "A cut" (steps 2, 3, 5, 6, 7, "The session id", "Limits of a cut" except the
  reset time in the past), "Counting", "Testing".
  1. The live check of "Testing" first: 2 runs on haiku in a scratch folder, expected
     40,000–80,000 units. Write the result, both session ids and run 2's answer, into
     the epic. If run 2 does not know the word, stop and hand the question over.
  2. The 5-hour check before a session with `--until week`; `--until 5h` unchanged; the
     new help text of `--until`.
  3. The cut: how the run sees it, the cut line with the session id, the wait, the next
     part with `--resume` and its prompt per step, the session id of each part, the
     3-cut limit, no reset time or no id fails.
  4. The counting: one end line with its cuts, one cap entry, the time limit without
     the wait, the weekly rise over all parts, no 5-hour rise.
  5. The tests of "Testing" for these parts; change the old tests that the new rules
     break.
  **Done when:** the live check passed and is written in the epic, and
  `python skills/brainstorming/test_auto_loop.py` passes.

- [x] [phase 7] The safety rules of the resume, and the manual — D127, D128 in
  `docs/epics/decision-log.md`. Design: `docs/epics/limit-resume.md`, "A cut" (steps 1
  and 4, the reset time in the past, Ctrl+C during the wait). After the item above.
  1. No resume for a build or a triage that is already done; a design or phase session
     goes on.
  2. The week line after the wait: the stop, the failed session, the id and
     `claude --resume <id>` in the stop line.
  3. A reset time in the past: a 5-minute wait, not counted; three in a row fail.
  4. Ctrl+C during the wait of a cut.
  5. The tests of "Testing" for these parts.
  6. `docs/auto-loop-manual.md`: the new `--until week` rule, and how to go on by hand
     after a stop.
  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, and the manual
  states the new rule.

- [x] [phase 7] The default week line is 100 — D130 in `docs/epics/decision-log.md`.
  Design: `docs/epics/auto-loop-unattended.md`, "The command".
  1. `skills/brainstorming/auto_loop.py`: `WEEK_LINE` is 100; the help text says
     `(default: 100)`.
  2. `skills/brainstorming/test_auto_loop.py`: the tests that rely on the default
     expect 100 (the start lines, the help text, the default stops); the tests that
     pass `--week-line` stay. All tests pass.
  3. `docs/auto-loop-manual.md`: the option text says `Default: 100` and tells how to
     keep part of the week; the examples that show the default use 100%, not 80%
     (the start line, the stop line, "Run with the defaults"). No text in the manual
     still gives 80 as the default.
  4. A `CHANGELOG.md` entry.

- [x] [phase 7] The review effort in `auto_loop.py` — D131, D132 in
  `docs/epics/decision-log.md`. Design: `docs/epics/review-effort.md`, "The option",
  "The flow", "Lines", "The rules file", "Edge cases", "Testing".
  1. The pre-check of "Testing" first: 2 tiny headless runs in a scratch folder,
     expected 30,000–60,000 units. Write where the effort shows into the epic. If no
     source shows it, stop and hand the question over.
  2. `skills/brainstorming/auto_loop.py`: `--r-effort` with its help text; the prompt
     sentence `Review effort: <level>.` only when it differs from `--b-effort`; the pause
     and the review part with `--effort`, `--resume` and `review it`; the switch line,
     the warning and the run-start line; a cut resumes at the effort of its part; a
     second pause or no session id fails; the units and time of both parts.
  3. `skills/brainstorming/auto-design.md`: step 4 word for word from the epic; the same
     step in the copy of the rules file in `docs/epics/auto-loop.md`.
  4. The unit tests of "Testing"; change the old tests that the new rules break (the
     run-start line, the design prompt).
  Run no other headless test: the tests use a stand-in for `claude`.
  **Done when:** the pre-check is written in the epic,
  `python skills/brainstorming/test_auto_loop.py` passes, and `git ls-files --eol`
  shows the line endings of `auto-design.md` unchanged.

- [x] [phase 7] The live check of the review effort, and the manual — D131, D132 in
  `docs/epics/decision-log.md`. Design: `docs/epics/review-effort.md`, "Testing", "The
  live check". After the item above. It needs the user variable `OPENROUTER_API_KEY`.
  Expected cost: the probe and 1 headless session with a review, 150,000–400,000
  units; one run.
  1. Build the toy project of `docs/epics/auto-loop.md`, "Checks", part 5, in the
     scratch directory.
  2. From its root, run this repo's `skills/brainstorming/auto_loop.py` with
     `1 --review 0.01 --b-effort medium --r-effort high`. Check the report file and the
     session log with `grep`; never read a session's output whole. Stop at once if the
     session reports the account's limit, and count it as failed.
  3. It passes when every condition of "The live check" holds. Write the result, the
     cache numbers and the time of each part under "Testing" in the epic.
  4. `docs/auto-loop-manual.md`: `--r-effort` in the usage line and the options, with
     the example `--r-effort high` for a cheaper run; the run-start line with three
     efforts; the switch line and the warning. `docs/epics/auto-loop-unattended.md`:
     `--r-effort` in the command and the option list. `--help` names the same arguments
     and defaults.
  5. A `CHANGELOG.md` entry.
  If the second part does not run at the new effort, change no code: stop and report.
  **Done when:** every condition of "The live check" holds and the manual matches
  `--help`.

- [x] [phase 7] The report names items by their title — D133, D134 in
  `docs/epics/decision-log.md`. Design: `docs/epics/short-report.md`, all sections.
  1. `skills/brainstorming/auto_loop.py`: the key and title of an item; matching by key
     with counts (closed, new, changed, removed), with `TODO_DONE.md` read before and
     after each session; the `Done:` lines of the final reply; decisions by ID at any
     heading level; no `First in line` at a build's start or in the next-step line.
  2. `skills/autonomous-development/SKILL.md`: the sentence of "The build skill", word
     for word.
  3. The unit tests of "Testing"; change the old tests that print `First in line` or
     full item texts.
  4. `docs/auto-loop-manual.md` as "The manual" says, and a `CHANGELOG.md` entry.
  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, and
  `git ls-files --eol skills/autonomous-development/SKILL.md` still shows `crlf`.

- [x] [phase 7] **The item lines print live** (D135) — D135 in
  `docs/epics/decision-log.md`. Design: `docs/epics/short-report.md`, "Live item
  lines (D135)".
  1. `skills/brainstorming/auto_loop.py`: `Run.finish` and `Run.interrupted` print the
     session's item lines right after its end line, in the look of the run-end list
     (`- ` bullets, `Done:` indented). The run-end list "What the run did" stays.
  2. The three unit tests of "Testing" in that section.
  3. A `CHANGELOG.md` entry. The manual is already updated.
  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes.

- [x] [phase 7] **The loop allows the project's MCP tools** (D137, D138) — D137, D138 in
  `docs/epics/decision-log.md`. Design: `docs/epics/auto-loop-mcp.md`, all sections.
  1. `skills/brainstorming/auto_loop.py`: `session_command` reads `.mcp.json` in the
     project root as `utf-8-sig` and adds `mcp__<name>` to `--allowedTools` for each
     usable server name, for every session and every resume. The two warning lines of
     "Edge cases" go to the report.
  2. The six unit tests of "Checks". Old tests that expect exactly
     `Bash,PowerShell,Read` stay: they run without a `.mcp.json`.
  3. `docs/auto-loop-manual.md`: one line under FILES on `.mcp.json`. `docs/epics/auto-loop.md`,
     "The four sessions": one line under the command that points to `auto-loop-mcp.md`.
     A `CHANGELOG.md` entry.
  4. The live check of "Checks", part 1 only: one headless Haiku call in
     `C:/Users/taleq/Develop/Godot/circle-draw`. Part 2 runs in that project's next loop
     build.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, and the part 1
  session log shows a result, not an error, for both `WebSearch` and
  `mcp__godot__get_godot_version`.

- [x] [phase 9] **The loop has no phase step** (D140) — D140 in
  `docs/epics/decision-log.md`. Design: `docs/epics/loop-order.md`, "The step choice"
  and "The loop never designs a phase".
  1. `skills/brainstorming/auto_loop.py`: `choose_step` loses the `phase` step and its
     `drafts` parameter. Lines 5–7 of the step choice end the run, each with the line
     about `/brainstorming`. Remove all that only a phase session used, as the epic lists.
  2. `skills/brainstorming/judge.py`: remove the `phase` key and what serves it, as the
     epic lists. A design object must hold `entry`.
  3. `skills/brainstorming/auto-design.md`: remove the phase parts, as the epic lists.
  4. `test_auto_loop.py` and `test_judge.py`: remove the phase tests; add the tests "For
     D140" of "Testing".
  5. `docs/auto-loop-manual.md`: the step list, the stop rules, the exit codes and the
     effort text. A `CHANGELOG.md` entry.
  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** both test files pass, and `phase session`, `next phase`, `phase draft`
  and `AUTO DESIGN nothing` stand nowhere in `auto_loop.py`, `judge.py`, `auto-design.md`
  and `docs/auto-loop-manual.md`.

- [x] [phase 9] **The loop's new order** (D141, D142, D143) — D141, D142, D143 in
  `docs/epics/decision-log.md`. Design: `docs/epics/loop-order.md`, "The step choice",
  "Blocked items", "Stuck work first" and "A design's finding goes last". Runs after
  "The loop has no phase step".
  1. `skills/brainstorming/auto_loop.py`: the blocked set follows the new rule, and a new
     or changed item no longer clears it; `[phase 999]` items start no build; the design
     choice puts an entry that an open item quotes first; a design session's new entries
     are held, and line 4 of the step choice gives them their turn.
  2. `test_auto_loop.py`: the tests "For D141–D143" of "Testing", and the two cases with
     real text.
  3. `docs/auto-loop-manual.md`: the step list and the part on a build that waits. One
     line pointing to `docs/epics/loop-order.md` under "The step choice" in
     `docs/epics/auto-loop.md`, and under "The step choice" and "Blocked items" in
     `docs/epics/auto-loop-unattended.md`. A `CHANGELOG.md` entry.
  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, with the two
  cases with real text.

- [x] [phase 7] **The run ends with a short list of what waits** (D144). Design:
  `docs/epics/waits-list.md`, "What the owner sees", "Rules of the list", "The build
  skill".
  1. `skills/brainstorming/auto_loop.py`: the `Asks:` line read as `Done:` is read, with
     the last-line fallback; the list at the very end, after the report line; drafts and
     `[phase 999]` items as the rules say; full replies in the file only, in a part
     `Full replies:` above "What the run did".
  2. `skills/autonomous-development/SKILL.md`: the sentence of "The build skill", word
     for word. CRLF stays.
  3. Tests 1–8 of "Testing"; change the old tests that read `Waits for you:` above "What
     the run did". D133's and D135's lines stay as they are.
  4. `docs/auto-loop-manual.md`: "Run end" and the blocked-items text; a `CHANGELOG.md`
     entry.
  Done when `test_auto_loop.py` passes.

- [x] [phase 7] **`--ask`: the owner answers a waiting build during the run** (D145).
  Builds on the item above. Design: `docs/epics/waits-list.md`, "The cache, measured",
  "`--ask`", "Edge cases".
  1. `skills/brainstorming/auto_loop.py`: the option, its start check, the pause with its
     50-minute limit, the resume with the answer through the same part loop as a cut.
  2. Tests 9–15 of "Testing".
  3. `docs/auto-loop-manual.md`: SYNOPSIS, ARGUMENTS, EXAMPLES; a `CHANGELOG.md` entry.
  4. The one live check of "Testing", on a toy project; its numbers go into the epic.
  Done when `test_auto_loop.py` passes and the live check shows the cache read. If a plain
  answer does not bring the item to its close without the `/goal` line, stop and hand it
  over: that is a design question for the owner.

- [x] [phase 7] A cut session that is done but has no `result` line — D146 in
  `docs/epics/decision-log.md`. Design: `docs/epics/limit-resume.md`, "What the run
  does", step 1. Today `settle` crashes in `reply_lines(None)` and the run dies.
  1. In `auto_loop.py`, make `reply_lines` take `None` as an empty reply. `done_lines`
     no longer needs its own `or {}`.
  2. In `test_auto_loop.py`, `test_20_the_safety_rules_of_a_cut`, add two subtests: a
     build and a triage that the limit cuts, done, with no `result` line. Each ends with
     no resume and the usual end line ("cut 1 time by the 5-hour limit: 1 item closed",
     or "1 entry handled" for the triage),
     and the run ends with code 0.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, and both new
  subtests fail without the change.

- [x] [phase 7] **`--ask`: an answer to a hand-over is the decision** (D148, D149).
  Builds on the `--ask` item of D145. Design: `docs/epics/waits-list.md`, "An answer to a
  hand-over (D148)" with its edge cases, testing and cost.
  1. `skills/brainstorming/auto_loop.py`: send the answer inside the fixed text of the
     epic, as one argument. The guard for an answer that starts with `-` goes.
  2. `skills/brainstorming/test_auto_loop.py`: test 51 covers the whole path, as
     "Testing (D148)" says; test 58 still passes.
  3. `docs/auto-loop-manual.md`, "Answers during the run": an answer to a design
     question is the decision; the build writes it to the decision log and goes on. A
     `CHANGELOG.md` entry.
  4. The live check of "Testing (D148)", one headless run on a toy project. Its numbers
     go into the epic.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, the prompt
  check of test 51 fails without the change, and the live check passes every point of
  its list. If a point fails, stop and hand it over with the numbers: that is a design
  question for the owner.

- [x] [phase 8] **A build runs only the tests of what it changed, and each full suite once
  at the end** (D150, D151).
  1. `skills/autonomous-development/SKILL.md`, section Verification: after its first
     paragraph, add the paragraph of `docs/epics/test-scope.md`, "The rule", word for
     word, as a paragraph of its own. Keep the file's CRLF line endings. Change nothing
     else.
  Done when: the section holds the paragraph word for word; the `/goal` block and every
  other line of the file are unchanged; the repo's unit tests pass (`test_auto_loop.py`
  reads this file).

- [x] [phase 10] Models and the plan tier in `auto_loop.py` — D152–D156 in
  `docs/epics/decision-log.md`. Design: `docs/epics/fable-designs.md`, "What the owner
  chose", "The plan", "Models and efforts", "Lines", "Testing".
  1. `skills/brainstorming/auto_loop.py`: read the tier before the probe, and count it as unknown when the probe finds no
     plan numbers; the default
     model and effort of each step from the table of "What the owner chose";
     `--b-effort` and `--r-effort` with no argparse default, so a given value wins on
     any plan; their help texts; `--model` in every part of every session through
     `session_command`; the run-start lines, the session start line and the review line
     of "Lines"; the epic in the module's list of designs.
  2. The unit tests of "Testing"; change the old tests that the new rules break (the
     run-start line, the session start line, the review line, the triage effort).
  Run no headless test: the tests use the stand-in for `claude` and a config file in a
  scratch folder, never the real `~/.claude.json`.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, and `--help`
  shows both new help texts.

- [x] [phase 10] The live check of Fable designs, and the manual — D152, D154, D156, D157
  in `docs/epics/decision-log.md`. Design: `docs/epics/fable-designs.md`, "The live
  check". It needs the Max plan and the user variable `OPENROUTER_API_KEY`. Expected
  cost: the probe and 1 headless design session with a review, 150,000–400,000 units,
  at about twice the plan share of Opus tokens; one run, run 2.
  Step 4 is done (run 1 in the epic). Run 1 failed conditions 2 and 4 on the old toy;
  do steps 1–3 and 5 again with the new toy.
  1. Build the toy of `docs/epics/fable-designs.md`, "The live check", "The toy (D157)",
     in a new folder of the scratch directory. Check before the run: `## Now` is empty,
     the entry and `README.md` hold the two new lines, `main.py` is `print("Hello")`.
  2. From its root, run this repo's `skills/brainstorming/auto_loop.py` with
     `1 --review 0.01`. Check the report file and the session logs with `grep`; never
     read a session's output whole. Stop at once if the session reports the account's
     limit, and count it as failed.
  3. It passes when every condition of "The live check" holds. Write the numbers of its
     condition 5 into the epic, under "The live check".
  4. `docs/auto-loop-manual.md`: the defaults of `--b-effort` and `--r-effort`, and
     what `--b-effort high` does on a Max plan; a short
     part on how the plan picks the models; the run-start lines, the session start line
     and the review line in OUTPUT and its notes. `docs/epics/auto-loop-unattended.md`:
     the defaults in its option list. `--help` and the manual name the same defaults.
  5. A `CHANGELOG.md` entry.
  If the session ends without its `AUTO DESIGN` line, or the Skeptic helper runs on
  another model, change no code: stop and report. If the session parks its decision,
  or `judge.py` answers `wait`, there is no third run: stop and report (D157).
  Write run 2's record under run 1's in the epic; keep run 1's record.
  **Done when:** every condition of "The live check" holds in run 2 and the manual
  matches `--help`.

- [x] [phase 7] **Ctrl+X stops the run after the current session** (D158–D160 in
  `docs/epics/decision-log.md`). Design: `docs/epics/soft-stop.md`, all parts.
  1. `skills/brainstorming/auto_loop.py`: `stop_key()`; whether the key is on; the key
     check in the read loop of `start_session` through its new optional `tick` argument,
     in `Run.sleep_until` with steps of `POLL_SECONDS`, and first in each pass of
     `Run.sessions`; rules 1–9 of "The rules"; the three lines of "Lines"; the epic in
     the module's list of designs.
  2. The unit tests 1–14 of "Testing"; change the old tests that the new rules break
     (the start lines, the sleeps of the waits, the stand-in of `start_session`).
  3. `docs/auto-loop-manual.md`: a stop rule for Ctrl+X in STOP RULES; Ctrl+X in the row
     of code `0` in EXIT STATUS; the three lines in OUTPUT; a note next to the Ctrl+C
     note in NOTES, with the limits of D160; one sentence in PLAN LIMITS, "A cut
     session", for D159.
  4. A `CHANGELOG.md` entry.
  Run no headless test.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, and the manual
  names Ctrl+X in the four places of step 3.

- [x] [phase 2] The README says to type `/goal` — D170. Add one line to `README.md`,
  where it tells how to start a `/goal` session: a pasted `/goal` line sets no goal, so
  type `/goal` as a command. Closed when: the line is in `README.md`; `CHANGELOG.md` has
  its line. Text check only, no headless run.
- [x] [phase 7] The phase order reads the letter — D169. In `skills/brainstorming/auto_loop.py`,
  the sort key of `phase_number` reads a letter after the number: `[phase 4]` before
  `[phase 4b]`, `[phase 4b]` before `[phase 4c]`, `[phase 4c]` before `[phase 5]`; an
  entry without a phase number still goes last; `[phase 999]` keeps its meaning. Closed
  when: a unit test shows that order for both `fresh` and the waiting pick; the full test
  suites pass; `CHANGELOG.md` has its line.
- [x] [phase 7] The run's units count helpers and every `result` event — D176.
  In `skills/brainstorming/auto_loop.py`:
  1. `units()` reads `modelUsage` of a `result` event when it holds at least one model:
     the sum over all models of `inputTokens` x 1, `cacheReadInputTokens` x 0.1,
     `cacheCreationInputTokens` x 2, `outputTokens` x 5 (the weights of `WEIGHTS`). A
     missing number counts as 0.
  2. The run keeps the last such total per session id (`session_id` of the event, else
     the started id). Each `result` event adds the new total minus the kept one; a new
     total lower than the kept one adds in full. Then the new total is kept.
  3. A `result` event with no `modelUsage` adds its `usage` units, as today, once per
     event.
  4. The count happens where the events are read, for every `result` event, also in
     the probe. The three later adds go: at a session's end, at the pause before a
     review, at a cut by the 5-hour limit. Nothing counts twice.
  5. `docs/epics/auto-loop.md`: the line "The units come from…" says the new rule.
     `docs/auto-loop-manual.md`, "Units": one sentence, that helpers count, and that
     totals before this change are about 7% lower. `CHANGELOG.md` gets its line.
  6. Delete the `## Discovered` entry "The report's units leave out the calls of
     helpers"; this item builds its fix.
  No live run. Closed when: unit tests show (a) a result with `modelUsage` counts main
  and helper numbers of two models; (b) two `result` events of one session with totals
  56,998 and 56,998 add 56,998; (c) a resumed part with total 59,820 after 56,998 adds
  2,822 more; (d) a lower
  total after a higher one adds in full; (e) a result without `modelUsage` counts as
  before, and the old tests pass unchanged; the full test suite passes.
- [x] [phase 11] The live check of the cache — D162, D163. Design:
  `docs/epics/workflow-audit.md`, Part 3, "The check". Run it exactly as written there:
  five Opus runs and six Haiku probes, in the fixed order, with a throwaway script in a
  temporary folder, from PowerShell. The owner agreed to these runs and to about 25–35%
  of one 5-hour window. Start only when nothing else uses the plan. Stop at the first run
  that reports the session limit; then the lines are `Writes: no` and `Reads: unclear`.
  Closed when: "The check's result" in the epic holds every number, the ratio, one
  `Writes:` line and one `Reads:` line; the `[phase 8]` entry in `## Discovered` holds
  the `Reads:` line; no script and no file of the check is left in the repo.
- [x] [phase 11] The 5-minute cache in the loop — D163. Not built: the rule of D163 did
  not hold (`Writes: no`, ratio 1.04). Design:
  `docs/epics/workflow-audit.md`, Part 3, "The switch". After the item above. With
  `Writes: no` in the epic: change nothing, tick this item and add the note "not built:
  the rule of D163 did not hold". With `Writes: yes`: `auto_loop.py` sets
  `FORCE_PROMPT_CACHING_5M=1` in the environment of every session it starts and resumes,
  but not in a run with `--ask`; `docs/auto-loop-manual.md` gets one line. Closed when:
  unit tests show the variable without `--ask` and its absence with `--ask`; the full test
  suites pass; `CHANGELOG.md` has its line.
- [x] [phase 11] The review reads its roles file — D165. Design:
  `docs/epics/workflow-audit.md`, Part 5. Write `skills/brainstorming/review-roles.md`
  and step 1 of "Design review" in `skills/brainstorming/SKILL.md` word for word from the
  epic; take `REVIEW_SKILL` and its `--add-dir` pair out of `auto_loop.py` and its test;
  add the one line to `docs/epics/design-review.md`. Do not touch `auto-design.md`.
  Closed when: no tracked file under `skills/` holds `multi-agent-brainstorming`;
  `review-roles.md` holds the four role names; the full test suites pass; `CHANGELOG.md`
  has its line. Text checks only, no headless run.
- [x] [phase 7] A build that the run answered leaves "Waits for you:" — D178, D179.
  Design: `docs/epics/waits-list.md`, "A build that the run answered leaves the list
  (D178)", rules 1–8, with its edge cases and testing.
  1. `skills/brainstorming/auto_loop.py`: each `Wait` keeps the entries, without marks,
     that its build added with the `[design]` mark; an entry with no text is not kept.
     When a design session ends as `decided`, take its entry off every wait that keeps
     it, with the same text match as the hand-over check in `settle`. A wait that kept
     at least one entry and keeps none now is answered, and it stays in `self.waits`.
     The end list skips it. `Full replies:` prints it under the head line `Build in
     session N no longer waits: session M decided what it handed over. Its reply:`.
     The line `Session N no longer waits: session M decided what it handed over.` joins
     the deciding session's change lines as the last one, so it prints live and in
     "What the run did". The blocked set and `self.handover` stay as they are (D141,
     D166).
  2. `skills/brainstorming/test_auto_loop.py`: tests 1–8 of "Testing (D178)".
  3. `docs/auto-loop-manual.md`, "Waits for you": one or two sentences: such a build is
     not listed, its reply stays in the file, and the new line. A `CHANGELOG.md` entry.
  Run no headless test: the tests use a stand-in for `claude`.
  Done when `python skills/brainstorming/test_auto_loop.py` passes, and test 1 fails
  without the change of step 1.
- [x] [phase 7] An edited item stays blocked, and "Waits for you:" lists only the latest
  build that found nothing to do — D180, D181, D182. After the item above: it builds on
  that item's change of `Wait` and of the end list.
  Design: `docs/epics/loop-order.md`, "A new text no longer frees a blocked item
  (D180)", rules 1–6; `docs/epics/waits-list.md`, "Only the latest build that found
  nothing to do is listed (D181)", rules 1–5; the edge cases and testing of both. Both
  parts hold the changes of the review (D182).
  1. `skills/brainstorming/auto_loop.py`, D180: `self.blocked` holds item keys, not
     full texts. In `settle`, a waiting build adds the keys of the open items whose
     text it changed, or of every open item if it changed none. `choose_step` takes an
     open item as free when its key is not in the set. When a design session ends as
     `decided`, the keys of the open items whose text held, before the session, the
     first `WAITED_WORDS` words of its entry leave the set (rule 4, D182).
     `[phase 999]`, `self.handover` and the emptying by a decided hand-over stay as
     they are (D141, D166).
  2. The same file, D181: each `Wait` knows whether its build found nothing to do: it
     made no commit, so the state's `head` is the same before and after the session.
     Of these waits, `say_waiting` lists only the one with the highest session number.
     With at least one hidden, a third line stands under its `claude --resume` line,
     with the same indent: `Sessions 13, 28, 32 and 49 also found nothing to do. Their
     replies are in the report.`, and for one `Session 13 also found nothing to do. Its
     reply is in the report.` A wait that the run answered (D178) is skipped as before.
     `Full replies:` does not change.
  3. `skills/brainstorming/test_auto_loop.py`: tests 1–4 of "Testing" of D180, where
     test 34 turns into test 1; tests 1–7 of "Testing (D181)".
  4. `docs/auto-loop-manual.md`: "Blocked items" says that an item leaves by a new
     title, not by any new text, and when a design decides an entry that the item
     names; "Waits for you" gets one or two sentences on the hidden builds and their
     line. A `CHANGELOG.md` entry.
  Run no headless test: the tests use a stand-in for `claude`.
  Done when `python skills/brainstorming/test_auto_loop.py` passes, and test 1 of D180
  and test 1 of D181 fail without the changes of steps 1 and 2.
- [x] [phase 11] Nine skills become slash-only — D164. Design:
  `docs/epics/workflow-audit.md`, Part 4. Run the first Haiku run; add the nine keys to
  `skillOverrides` in `~/.claude/settings.json`; run the second Haiku run; add the nine
  names to the list in `docs/epics/cheaper-sessions.md`, Part 1. `claude-approvals` gets
  no key. Closed when: the second run lists none of the nine, and a name it still lists
  stays and is named in the report, with no second try; "The skills' result" in the epic
  holds the start-up tokens of both runs; `CHANGELOG.md` has its line.
  First run done (2026-12-20). The owner added the keys; second run done (2026-12-22).
- [x] [phase 12] The role proposal in the summary message of a brainstorming session —
  D184, D186. Design: `docs/epics/role-proposal.md`. Add the three texts of the epic,
  "The exact words", word for word and at the places it names: the sentence in step 1
  and the bullet in step 3 of `skills/brainstorming/SKILL.md`, and the sentence in
  `skills/brainstorming/auto-design.md`. Change nothing else. Closed when the text
  checks of the epic, "Testing", pass, the full test suites pass, `CHANGELOG.md` has its
  line and `PLAN.md` marks phase 12 done.

- [x] [phase 5] `skill_update.py` holds back a folder with hidden characters — D193.
  Design: `docs/epics/skill-update-hidden-characters.md`. It does not wait for the
  item above.
  1. `skills/find-skill/skill_update.py`: one function that returns the first hit of
     a folder (the place and the code point) or nothing, by the rules of "The check";
     the state `hidden` in `planned()`, only for a folder that would be `new` or
     `updated`; the report line of "The report", printed only on a hit; the module
     text at the top.
  2. `skills/find-skill/test_skill_update.py`: every case of "Testing".
  3. Run the function once over every top-level folder of the real library
     `~/.claude/skills-archive/`, by a one-off command with no new flag. Write the
     number of hits and the time into the epic, "The build's own check". A hit is a
     finding for `## Discovered`, not a reason to change the library.
  4. `docs/epics/skill-library-update.md`: the table of states and "The report" name
     the state `hidden` and point to the epic. A `CHANGELOG.md` entry.
  Run no update of the real library and no headless test.
  Done when `python skills/find-skill/test_skill_update.py` passes, the tag character
  test fails without the change of step 1, and the epic holds the result of step 3.

- [x] [phase 1] `PLAN.md` back under 150 lines — D199. In each phase whose heading says
  `done`, remove the "Done when" paragraph and one blank line next to it. Change nothing
  else; phase 12 keeps its paragraph while it is open.
  Done when `wc -l PLAN.md` gives less than 150, every phase heading and outcome line is
  still there, and "Done when" stands only in phases that are not done.
- [x] [phase 12] Roles in a loop design session: the rule text and the count — D194 to
  D198. Design: `docs/epics/roles-in-loop.md`.
  1. `skills/brainstorming/auto-design.md`: the three texts of "The exact words", word
     for word, at the places named. Change nothing else in the file.
  2. `skills/brainstorming/auto_loop.py`: everything of "The script": the role line,
     the none line, the three states of a counted design, the end line.
  3. `skills/brainstorming/test_auto_loop.py`: every case of "Testing", "Unit tests".
  4. `docs/auto-loop-manual.md`, "OUTPUT": the role line, the none line and the end
     line, with one example each. A `CHANGELOG.md` entry.
  Run no headless session in this item.
  Done when the full test suites pass and the text checks of "Testing" hold.
- [x] [phase 12] The roles lines stand in the final reply — D200. Design:
  `docs/epics/roles-line-place.md`.
  1. `skills/brainstorming/auto-design.md`: copy the two texts of "The exact words" word
     for word, at the places named. No other change, and the same line endings.
  2. `skills/brainstorming/test_auto_loop.py`: one test, as "The script" says. No change
     in `auto_loop.py`.
  3. `docs/auto-loop-manual.md`, "OUTPUT", "Roles": one sentence says that these lines
     come at the end of the design session, directly before its outcome.
  Done when: `git diff` of `auto-design.md` shows only the two texts; the new test and
  the full test suites pass; the manual holds the sentence. Start no headless run.
- [x] [phase 12] The live check of the roles rule — D198, D200. Its one run is done,
  2026-12-23: conditions 1, 3 and 5 held, 2 and 4 failed (`docs/epics/roles-in-loop.md`,
  "The live check's result"). No second run. It waits for the owner, after the item
  above is built: his next loop run in a project with a roles list
  (`docs/epics/roles-line-place.md`, "Proof"). Closed when he reports a run whose end
  line says `Roles in N of M designs` with N at least 1, and has no part
  `wrote no roles line`; then mark phase 12 done in `PLAN.md`, and add a `CHANGELOG.md`
  line. A run with only none lines closes nothing. A miss is a finding for
  `## Discovered`, with the session's id and the fact whether the line stood in the
  session's final reply.
- [x] [phase 999] The owner's check of Ctrl+X in a real console — D158, D160. Design:
  `docs/epics/soft-stop.md`, "The owner's check". It waits for the owner: only he can
  press a key in a real run. After the item above. Closed when he says that the three
  conditions held; a key line that does not come is a finding for `## Discovered`.
- [x] [phase 12] The epics of `checkup` say that no role runs in the loop — D194, D197.
  It waits for the owner: a session of this repo does not write in another project, and
  a loop run was active there on 2026-12-23. The list: `docs/epics/roles-in-loop.md`,
  "What changes in `checkup`". A session in `outer_audit_tool` corrects the three
  sentences and records the two facts. Closed when he says that it is done.
- [x] [phase 1] The README gives credit for the `brainstorming` skill — D201. In
  `README.md`, under "License", add one short paragraph: the `brainstorming` skill and
  its review roles (`skills/brainstorming/review-roles.md`) began from the skills
  `brainstorming` and `multi-agent-brainstorming` of the collection
  `sickn33/agentic-awesome-skills` (https://github.com/sickn33/agentic-awesome-skills);
  the collection gives its written texts under CC BY 4.0 (link its `LICENSE-CONTENT`
  file); the owner rewrote the text. Before writing, search the collection's
  `docs/sources/sources.md` for `brainstorming` with a command, and read only the
  matching lines, never the whole file: when they name an earlier author or source for
  one of the two skills, name it and its license in the paragraph too. Closed when: the
  paragraph is in `README.md` with both skill names, the collection's link, the license
  name with its link, and the words that the text was changed; `CHANGELOG.md` has one
  line: the repo is public (D201) and the README gives the credit. Text check only, no
  headless run.
- [x] [phase 14] **14.2 Colours, the status line and the process check** — D205, D206,
  D207. Design: `docs/epics/loop-viewer.md`, "The colours", "The status line", "How a
  run ends", "The loop's one change". After 14.1. Build in `watch_loop.py`: the ANSI
  start with `ctypes` and its fallback; the colours of the table, the header line and
  the bar `│` in the session's colour; the status line with all its parts and its
  drawing rules; `still running`, also as a line every 5 minutes without a terminal;
  the process check and `LOOP PROCESS IS GONE`. In `test_watch_loop.py`: tests 12, 13,
  14 and 16, and the rest of test 11. In `docs/auto-loop-manual.md`: a short part "Watch
  a run" with the command, what the three levels and the marks mean, and the two
  accepted limits of D205; one line in "FILES" for the process id sentence of the
  report. Closed when: both test files pass; proof step 2 holds again with colours on
  (the output holds ANSI codes with a terminal stand-in, and none without);
  `CHANGELOG.md` has a line.
- [x] [phase 14] **14.1 The viewer follows a run and prints it** — D202, D203, D204, D205,
  D207. Design: `docs/epics/loop-viewer.md`; read it whole first. Build, without colours
  and without the status line:
  - In `skills/brainstorming/auto_loop.py`, `start_lines` writes `Process id: <N>.` as
    its last sentence, with `console=False`. Read only `start_lines` and `say`; find
    them with a search, and do not read the file whole. `test_auto_loop.py` gets the one
    test of "Testing", last paragraph; find the tests of the start lines with a search.
  - New `skills/brainstorming/watch_loop.py`: "The two sources" whole, "The three
    levels" with the plain header `== Session 4 · build ==` and the bar `|`, "The lines",
    and "How it starts" whole. A warning sentence prints like any report sentence; one
    function tells whether a sentence is a warning, and 14.2 colours by it. Of "How a
    run ends": only the normal end, `RUN ENDED`.
  - New `skills/brainstorming/test_watch_loop.py`: tests 1 to 11 and 15 of "Testing"; of
    test 11 the levels and the function that tells a warning sentence.
  Closed when: `python test_watch_loop.py` and `python test_auto_loop.py` pass; proof
  step 2 of the design holds, and its numbers stand in the commit message; the
  `CHANGELOG.md` has a line.
  Built 2026-12-29; all of these pass. It closes with 14.4, which changes its blind
  rule.
- [x] [phase 14] **14.4 The blind rule takes 75 lines** — D208. Design:
  `docs/epics/loop-viewer.md`; read only "A blind viewer says so" and point 10 of
  "Testing". Find the places with a search for `BLIND_LINES` and `understands no line`;
  do not read the two files whole.
  - `skills/brainstorming/watch_loop.py`: `BLIND_LINES = 75`. The check stays as it is
    if it already counts from the start of the transcript and never warns after one
    counted line; else make it so.
  - `skills/brainstorming/test_watch_loop.py`: test 10b and the colour test of the
    warning write `BLIND_LINES - 1` lines, see no warning, then one more line and see
    it. New test: 37 lines that do not count, one that counts, 100 that do not; no
    warning. The number 37 stands in the test itself. New test: the 75 lines come over
    three reads; the warning prints once, after the last.
  Closed when: `python test_watch_loop.py` passes; the `CHANGELOG.md` has a line. Then
  14.1 is closed too, and both move to `TODO_DONE.md`.
- [x] [phase 15] **15.1 The hook of the loop lock** — D209, D210, D212, D213. Design:
  `docs/epics/loop-lock.md`; read it whole first. In this order:
  1. "Proof", step 1: the one or two headless runs with `--settings` and a temp file.
     Start them from PowerShell. Note which command form starts the hook; the later
     steps and 15.2 use it. If neither form works, stop and report.
  2. New `skills/brainstorming/loop_lock.sh` and `skills/brainstorming/loop_lock.py`:
     "The hook" whole.
  3. New `skills/brainstorming/test_loop_lock.py`: tests 1 to 5 of "Testing".
  Do not touch `~/.claude/settings.json` and `auto_loop.py`; 15.2 does.
  Closed when: `python test_loop_lock.py` passes; the result of step 1 and the command
  form stand in the commit message; `CHANGELOG.md` has a line.
- [x] [phase 15] **15.2 The loop makes the lock, and the hook is installed** — D211,
  D213. Design: `docs/epics/loop-lock.md`, "The lock file", "The loop's own sessions",
  "Install", "Proof". After 15.1. Build:
  - In `skills/brainstorming/auto_loop.py`: the project folder by the walk up, the
    lock with its thread, the delete at the end, the report sentence when there is no
    lock, and `AUTO_LOOP_WORKER=1` for every `claude` process the loop starts. Find
    the places with a search for `Popen` and `environ`; do not read the file whole.
  - In `test_auto_loop.py`: the tests of "Testing", last paragraph.
  - "Proof", step 3: the two headless runs, started from PowerShell.
  - Then the hook entry in `~/.claude/settings.json`, with the command form of 15.1;
    read the file first and change nothing else in it. `README.md` and
    `docs/auto-loop-manual.md` as "Install" says.
  Closed when: both test files pass; proof step 3 holds, and its two results stand in
  the commit message; a new manual session lists no hook error; `PLAN.md` marks phase
  15 done; `CHANGELOG.md` has a line.

- [x] [phase 16] **16.1 The red-first measurement** — D216, D217. Design:
  `docs/epics/agent-skills-ideas.md`, Part 3; read that part, and no other part. Build:
  - New `docs/epics/red-first-measure.py`, as "The script" to "Per commit" say. It
    takes a project folder and the kind of run (`unittest` or `pytest`) as arguments
    and prints the counts and the list of "The result". It writes only into temp
    folders and never into a project.
  - Run it once on this repo and once on
    `C:/Users/taleq/Develop/Cybersecurity/outer_audit_tool`. Give each run its own
    command with the tool's longest time limit.
  - Write the two results into "Result" of the epic, in place of its one line. For a
    project that was not measured, write the reason.
  - Append one entry to `## Discovered`: `[phase 16] [owner] [draft] Red-first: <the
    count of new tests and of those that passed on the old code, per project>. The
    owner decides whether the build skill gets a red-first rule. Numbers:
    docs/epics/agent-skills-ideas.md, "Result". A session on this entry starts from
    that file.`
  Change no skill file and no `CLAUDE.md`. No headless run.
  Closed when: the script is committed; "Result" holds, per project, the counts or the
  reason; for each measured project the five result counts and the renamed count add
  up to its count of new test functions; the `## Discovered` entry is there; `PLAN.md`
  marks phase 16 done; `CHANGELOG.md` has a line.

- [x] [phase 1] **Done phases in `PLAN.md` are cut by a script** — D218, D219. Design:
  `docs/epics/plan-cut.md`; build "The script" and "Testing" as written there.
  1. `skills/autonomous-development/cut_plan.py`: new, built like `cut_log.py`.
  2. `skills/autonomous-development/test_cut_plan.py`: the cases 1–8 and 10 of "Testing".
  3. `skills/autonomous-development/move_done.py`: call the cut where `cut_log.cut` is
     called; case 9 in `test_move_done.py`.
  4. `skills/autonomous-development/SKILL.md`, step 8: the one changed sentence of the
     epic, word for word. Change nothing else in the file.
  5. `README.md`: one line for the new script, where `cut_log.py` is named, if it is.
  Done when both test files and `test_cut_log.py` pass; and, after this item is closed
  by the script itself, `wc -l PLAN.md` gives less than 150, every phase heading is
  still there, phase 14 is byte-equal, and a second run of `cut_plan.py` changes
  nothing. Then write the lines and bytes of `PLAN.md`, before and after, under a new
  heading "Result" in the epic, and add a `CHANGELOG.md` line.
- [x] [phase 14] **14.3 The owner watches one real run** — D202. Design:
  `docs/epics/loop-viewer.md`, "Proof", step 3. After 14.2. It waits for the owner:
  only he sees a real terminal beside a real run. He runs
  `python ~/.claude/skills/brainstorming/watch_loop.py` in the project folder of a
  running loop. Closed when he says that it is good; then mark phase 14 done in
  `PLAN.md`, and add a `CHANGELOG.md` line. What he finds wrong is a finding for
  `## Discovered`.
- [x] [phase 15] The lock test passes inside a session of the loop (D221).
  1. `skills/brainstorming/test_auto_loop.py`,
     `test_lock_e_every_worker_environment_names_the_worker`: remove `AUTO_LOOP_WORKER`
     from `os.environ` for the length of this test, before `run_loop`, and restore it
     after (`mock.patch.dict(os.environ)`, then `os.environ.pop("AUTO_LOOP_WORKER", None)`).
     Both checks stay. `auto_loop.py` does not change.
  2. Done when: `python skills/brainstorming/test_auto_loop.py` passes with
     `AUTO_LOOP_WORKER=1` set and with it unset; a `CHANGELOG.md` line.

- [x] [phase 3] Switch Jev to 1.16 (D220). Design: `docs/epics/auto-triage.md`, "The switch to Jev 1.16".
  1. `skills/brainstorming/judge.py`: `MODEL = "typesafe/jev-1.16"`. Nothing else in the script changes.
  2. `skills/brainstorming/test_judge.py`: the model name in requests and answers becomes 1.16 (`typesafe/jev-1.16`, and the dated answer form `typesafe/jev-1.16-<date>`), in 4 places.
  3. Docs that name the current model: `docs/epics/auto-triage.md` (the line "Jev is TypeSafe's decision model" and the `"model"` line of the request body), and the `judge.py` line in `docs/epics/genre-research.md`. Old records keep their version: `CHANGELOG.md`, the decision log, the measured parts, "The switch to Jev 1.14".
  4. Done when: `python skills/brainstorming/test_judge.py` passes; `judge.py --cases skills/brainstorming/judge_cases.json` and `judge.py --design --cases skills/brainstorming/design_cases.json` both exit 0 (about 53 Jev calls, under one cent); `grep -rn "jev-1.14" skills/ --include=*.py` finds nothing; a `CHANGELOG.md` line. If a live check fails, stop and report its lines; do not change cases, lines, questions or the policy.
  **Status 2026-12-29:** steps 1 to 3 are done, and the unit tests pass. The two live
  checks of step 4 did not run on the changed script: a build session of the loop has no
  `OPENROUTER_API_KEY`, on purpose (`auto-loop.md`). The owner closed the item without
  them. If Jev 1.16 causes problems in the next auto loop run, open this item again.

- [x] [phase 14] **14.5 `--watch`: the loop shows the viewer's screen** — D222, D223,
  D224. Design: `docs/epics/loop-viewer.md`, the section "Inside the loop: `--watch`"
  and the `--watch` parts of "Testing". Find them with a search; do not read the file
  whole. Build:
  - `skills/brainstorming/watch_loop.py` (read it whole, about 7,000 tokens): `Viewer`
    takes an optional report path and then follows only that file; a method `show`
    does one look and prints the newest sentence without the quiet read. In
    `test_watch_loop.py`: tests 17 and 18.
  - `skills/brainstorming/auto_loop.py` (about 22,000 tokens; do not read it whole).
    Find with a search and read only `main`, and in `Run`: `say`, `save`, `check_key`,
    `sleep_until`, `pause`, `loop`, and the call of `start_session` that passes
    `self.check_key`. Build the section's parts "How it works", points 1 to 7, and
    "When the viewer fails" whole. The function that makes the viewer loads
    `watch_loop` inside itself, and the tests replace it.
  - `skills/brainstorming/test_auto_loop.py` (about 53,000 tokens; never read it
    whole). Read its helpers, from `def todo` to the end of `run_loop`, and one test of
    `--ask`, found with a search. Add the `--watch` tests of "Testing", all of them.
  - `docs/auto-loop-manual.md`: the option in the list of the loop's options; in the
    part on watching a run, the one-terminal way with its limits (a text selection in
    the classic console holds the loop; `--w` alone is not clear). The usage texts at
    the top of `auto_loop.py` and `watch_loop.py`. `README.md` only where it lists the
    loop's options; find the place with a search for `--ask`.
  Closed when: `python skills/brainstorming/test_watch_loop.py` and
  `python skills/brainstorming/test_auto_loop.py` pass; `python
  skills/brainstorming/auto_loop.py --help` shows `--watch`; one of the new tests shows
  that a run without the option does not load `watch_loop`; `CHANGELOG.md` has a line.
  The item starts no headless `claude` run.
- [x] [phase 14] **14.6 The owner watches one real run with `--watch`** — D222. Design:
  `docs/epics/loop-viewer.md`, "Proof", point 4. After 14.5. Nothing to build: this item
  waits for the owner. The owner starts one real run with `--watch` in a Windows
  console and says that it is good. Closed on the owner's word. The owner said "is good", 2026-12-29.

- [x] [phase 1] The README gets a GitHub look and a logo — D225, D226. Build exactly
  what `docs/epics/readme-style.md` says, sections 1 to 7; it is the only design file to
  read.
  1. Create `docs/assets/logo.svg` with the SVG text of section 1. Compute the contrast
     of its three colors against `#ffffff` and `#0d1117`; change a color's lightness
     only when it is under 3:1.
  2. Change `README.md`: the title block (section 2), the four badges (section 3), the
     four alert boxes (section 4), the three folding blocks (section 5), the fresh
     numbers with "as of December 2026" (section 6), the small moves (section 7).
     `README.md` has LF line endings; keep them.
  3. Run the checks of the epic's "Checks" with a throw-away script, and do not commit
     the script.
  4. `CHANGELOG.md`: one entry.
  Closed when: every check of "Checks" passes; `git diff` shows no changed `##` heading
  line in `README.md`; `git ls-files --eol README.md` still shows `w/lf`. Text and one
  picture only: no unit tests to write. The owner's look at the page on GitHub after a
  push does not hold this item open.

- [x] [phase 1] The macOS/Linux warning in `README.md` names its systems — D227. Design:
  `docs/epics/readme-style.md`, section "Change: the macOS/Linux warning names its
  systems"; read only that section.
  1. In `README.md`, section "Install", replace the text of the `[!WARNING]` alert
     above the `<details>` block with the two lines of the design. Change nothing
     else. `README.md` has LF line endings; keep them.
  Done when: `README.md` holds "the first of the manual commands below" once and "The
  first command overwrites" no more; it still holds four alerts; the alert has an
  empty line before and after it; the next block after it is the `<details>` block,
  and the first line of that code block is the `echo` line; `git ls-files --eol
  README.md` shows `w/lf`. Add one line to `CHANGELOG.md`.

