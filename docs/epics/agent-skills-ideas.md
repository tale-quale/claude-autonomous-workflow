# What the workflow takes from `addyosmani/agent-skills`

Status: decided by the owner, 2026-12-29. Reviewed the same day: REVISE (D217).
Decisions: D214 to D217.

The owner asked for a comparison of this workflow with
https://github.com/addyosmani/agent-skills (MIT, read at commit `702dac3`, 2026-12-22),
and for the best ideas to take.

## Part 1: the comparison

**What was read.** 17 process skills whole, with their code examples cut by a script;
the 10 commands; three of the five reviewer agents; the hook guides; the guides for
skill structure, agents and orchestration; the test guide in part. The 9 web skills
(accessibility, API design, browser testing, CI, deprecation, frontend, observability,
performance, security) were read as names, descriptions and headings only.

**Nothing needs copying.** The library `~/.claude/skills-archive/` already holds 25 of
the 26 skills under the same names. Only `accessibility-engineering` is missing.
`/find-skill` reaches them.

**How the two work.**

- Their repo: 26 skills along one path: define, plan, build, verify, review, ship. A
  person starts each step with a command. The rules are prose; every skill ends with a
  table of excuses and answers, a list of warning signs and a checklist. Five reviewer
  agents give a second look at built code; `/ship` starts three of them at once.
- This workflow: two modes, files as the one truth, scripts for mechanical work, and a
  loop that runs alone. Token cost is measured.
- Shared already: one question at a time, listed assumptions, an explicit confirm,
  small items with acceptance criteria, findings noted and not fixed, a stop for what
  git cannot undo, no helper that starts helpers.
- Cost, estimated from file sizes at 4 bytes per token: one feature on their full path
  loads about 29,000 tokens of instructions (8 skills, 116,637 bytes). The two skills
  here are about 5,000 tokens (20,260 bytes).
- The one gap: their path looks at built code a second time. This workflow reviews
  designs, never code. A build's only proof is tests that the same agent wrote.

**Not taken, with the reason (D214).**

| Idea of the repo | Why not |
|---|---|
| The session-start text `using-agent-skills` | About 2,700 tokens in every session. Their own hook file says not to use it on Claude Code |
| Tables of excuses, warning signs and checklists in the two skills | About 600 tokens per skill in every session (estimate), no measured gain |
| `SPEC.md`, `tasks/plan.md`, `tasks/todo.md` | The same job as the epics, `PLAN.md` and `## Now` |
| A code review by new helpers after each build (`/review`, `/ship`) | A helper loads 15,000 to 30,000 tokens before it reads anything; `/ship` starts three. The owner can run Claude Code's own `/code-review` by hand |
| The Skeptic on another model than the designer | It would reopen D152 to D156, and a fair test needs many costly runs. Not asked for |
| Each item names its files, and a script counts them | It belongs to the parked long-builds entry of phase 8, not to this session |

## Part 2: the guard for weaker tests is not built (D215)

**The idea**, from their skill `constraint-driven-development`: an agent with a failing
test can delete the test, mark it skipped or remove a check. A script reads a build's
diff and names such moves. The build skill forbids them in words only.

**The design that was reviewed.** A script `build_guard.py` counts, per test file,
removed and added test functions, check lines and skip marks. The loop runs it after
each build, says a `Warning:` sentence for a file with fewer checks, and writes a
`## Discovered` entry that the triage judges.

**Measured, 2026-12-29**, on the git history of the owner's 11 local projects with
tests. 646 commits touch test files.

| Rule | Commits flagged | Of them with fewer checks | With new skip marks only |
|---|---|---|---|
| Sum over the whole commit | 47 | 16 | 31 |
| Per test file | 61 | 31 | 30 |

The 31 commits with fewer checks were listed with the names of their removed tests.
About 27 are planned: the removed tests match the commit's title, for example "Remove
one-color generation (D25)". About 4 are unclear from the names; one of them is most
likely a move to another file. None shows a test that was removed to hide a failure.
The diffs themselves were not read.

**So:** no proven case in 646 commits. A warning would be planned about 27 times in 31,
and the owner could only ignore it or pay a session to judge it.

**The way back.** When a real case of a weakened test is seen, this part is the start
of a new design. The count can be repeated in a minute with `git log -p` and a short
script over the test files.

## Part 3: the red-first measurement (D216)

**The question.** When a build adds tests, do they depend on the build's code? A new
test that also passes on the code from before the build proves nothing about the
change. The repo's skill `test-driven-development` answers with a rule: a new test must
fail once before the code makes it pass. That rule would be text in every build
session. So the size of the problem is measured first, by a script, with no model.

**The script**: `docs/epics/red-first-measure.py`, committed beside this file, so the
numbers can be made again. It has no test file of its own.

**The projects**: this repo, and `outer_audit_tool`
(`C:/Users/taleq/Develop/Cybersecurity/outer_audit_tool`). Each is only read.

**The commits.** Per project, the newest 30 commits of the current branch, merges left
out, that add at least one new test function and change at least one `.py` file that is
no test file. A test file is a `.py` file named `test_*.py` or inside a folder `tests`.

**A new test function** is a function or method whose name starts with `test`, found
with Python's `ast`, that the test file has at the commit and does not have at the
commit's parent. In a file that is new in the commit, every test function is new. A new
function whose body is the same (`ast.dump`) as the body of a test function that left
any test file in the same commit is a renamed test: it is not run, and it is counted as
"renamed".

**Per commit:**

1. Unpack `git archive <commit>~1` into a new temp folder.
2. Put the commit's test files on top, each from `git show <commit>:<path>`.
3. Prove that the code under test loads from the temp folder: with the run's
   interpreter and folder, import one project module and compare its `__file__` with
   the temp folder. For this repo the module is the first changed non-test `.py` file
   of the commit, imported from its own folder. For `outer_audit_tool` it is `checkup`.
   When this fails for a commit, the commit is counted as "not measured". When it fails
   for the first 3 commits of a project, the project is not measured, and the result
   says so.
4. Run only the new test functions, in the temp folder, at most 120 seconds for the
   commit. This repo: `python -m unittest -v <module>.<Class>.<test> …` from the test
   file's folder. `outer_audit_tool`: its own `.venv/Scripts/python.exe -m pytest -q -rA
   --tb=no -p no:cacheprovider <test ids>` from the temp folder's root. No option turns
   the live tests on.
5. Give each new test function one result: **passed**, **failed** (an assertion),
   **error** (another exception, or the time limit), **did not load** (the test file
   could not be imported or collected), or **skipped**.
6. Delete the temp folder.

**The result** goes into "Result" below: per project the count of commits measured and
not measured, of new test functions, of renamed ones, and of each of the five results;
then the list of the tests that passed on the old code, each as `<commit> <subject> —
<test id>`, at most 40 lines per project and the count of the rest.

**How to read it.** This is the model's reading, not a decision.

- A low count of "passed" says that new tests already depend on their change. Then the
  rule is not needed. This answer is clear.
- A high count is a hint only. A test that passes on old code is sometimes wanted, for
  example a test that pins behaviour before a change. The list shows which they are.
- "Did not load" and "error" look red and prove little: a test that imports a module
  born in the same commit cannot load on the old code. They are counted apart.
- Accepted limits: Python projects only, no Godot project; old tests run with today's
  interpreter and today's installed packages; a commit that holds only tests is left
  out; a changed test with an old name is not seen.

**After the numbers** the owner decides in a `/brainstorming` session whether the build
skill gets a red-first rule. The measurement adds no rule.

### Result

Measured 2026-12-29 with `red-first-measure.py`, the newest 30 fitting commits per project.

| | this repo | `outer_audit_tool` |
|---|---|---|
| Commits measured | 28 | 30 |
| Commits not measured | 2 | 0 |
| New test functions | 185 | 289 |
| Renamed | 0 | 0 |
| **Passed on the old code** | **15 (8%)** | **32 (11%)** |
| Failed (an assertion) | 39 | 90 |
| Error | 106 | 108 |
| Did not load | 25 | 58 |
| Skipped | 0 | 1 |

The two commits not measured made their first code file themselves, so the old code has no
module to import: `a07dbd5` (`loop_lock.py`, 16 new tests) and `8f9af8f`
(`context_line.py`, 19 new tests). Their tests are not in the counts.

Control: the same tests on the code of their own commit. All pass, 220 of 220 here (the
two commits above included) and 288 of 289 there; the last one is skipped. So the temp
folder causes no red result. Most errors on the old code are a missing name
(`AttributeError`): they show that the test uses new code, not that its check is right.

**Passed on the old code, this repo** (all 15):

- 42ef0b0 The library update holds back skills with hidden characters (D193, phase 5) — skills/find-skill/test_skill_update.py::UpdateTest.test_content_of_a_file_with_a_nul_byte_is_not_checked
- 42ef0b0 The library update holds back skills with hidden characters (D193, phase 5) — skills/find-skill/test_skill_update.py::UpdateTest.test_edited_and_unchanged_folders_are_not_checked
- 6782e60 Auto loop: an edited item stays blocked, and the list shows only the latest idle build (D180, D181, D182, phase 7) — skills/brainstorming/test_auto_loop.py::LoopTest.test_34b_a_new_title_frees_that_item_alone
- 6782e60 Auto loop: an edited item stays blocked, and the list shows only the latest idle build (D180, D181, D182, phase 7) — skills/brainstorming/test_auto_loop.py::LoopTest.test_90_a_build_that_closed_an_item_and_an_idle_build_are_both_listed
- 6782e60 Auto loop: an edited item stays blocked, and the list shows only the latest idle build (D180, D181, D182, phase 7) — skills/brainstorming/test_auto_loop.py::LoopTest.test_91_a_build_that_added_an_entry_is_not_idle
- 6782e60 Auto loop: an edited item stays blocked, and the list shows only the latest idle build (D180, D181, D182, phase 7) — skills/brainstorming/test_auto_loop.py::LoopTest.test_92_one_idle_build_is_listed_with_no_further_line
- 0716388 Auto loop: a build that the run answered leaves "Waits for you:" (D178, D179, phase 7) — skills/brainstorming/test_auto_loop.py::LoopTest.test_80_a_parked_entry_or_a_draft_keeps_the_build_on_the_list
- 0716388 Auto loop: a build that the run answered leaves "Waits for you:" (D178, D179, phase 7) — skills/brainstorming/test_auto_loop.py::LoopTest.test_81_a_build_that_handed_nothing_over_stays_listed
- 0716388 Auto loop: a build that the run answered leaves "Waits for you:" (D178, D179, phase 7) — skills/brainstorming/test_auto_loop.py::LoopTest.test_83_an_entry_with_no_design_mark_or_no_text_does_not_count
- 17b6b0e The loop's new order: a wait blocks only its item, stuck work first, a design's finding last (D141-D143, phase 9) — skills/brainstorming/test_auto_loop.py::LoopTest.test_32_a_build_that_waits_and_changed_nothing_blocks_every_open_item
- 17b6b0e The loop's new order: a wait blocks only its item, stuck work first, a design's finding last (D141-D143, phase 9) — skills/brainstorming/test_auto_loop.py::LoopTest.test_40_an_entry_that_a_build_adds_is_not_held
- 44c5d39 The loop has no phase step (D140, phase 9) — skills/brainstorming/test_judge.py::DesignTest.test_04_changed_decision_gives_review_and_still_waits_at_the_limit
- 44c5d39 The loop has no phase step (D140, phase 9) — skills/brainstorming/test_judge.py::DesignTest.test_08_a_design_sends_the_line_about_a_finding_and_no_policy
- e86fd50 Allow the project's MCP tools in every loop session (D137, D138, phase 7) — skills/brainstorming/test_auto_loop.py::LoopTest.test_25_no_mcp_file_leaves_the_command_as_it_was
- f27e455 Remove a closed item's HANDOVER.md section in move_done.py (D121, phase 8) — skills/autonomous-development/test_move_done.py::MoveDoneTest.test_13_no_handover_file_or_no_move_works_as_today

**Passed on the old code, `outer_audit_tool`** (all 32):

- 531e372 ZAP: five notes for the operator make no finding; the fix text by rule number, then by level (D287, D288) — tests/test_zap_step.py::test_fix_text_goes_by_the_worse_level_of_two_sites
- d2447e4 The papers name the owner as the sender while there is no company (D281 to D283) — tests/test_report_sender.py::test_a_filled_brand_file_prints_the_company
- d2447e4 The papers name the owner as the sender while there is no company (D281 to D283) — tests/test_report_sender.py::test_a_company_needs_no_person_key
- d2447e4 The papers name the owner as the sender while there is no company (D281 to D283) — tests/test_report_sender.py::test_only_the_exact_placeholder_is_refused
- d2447e4 The papers name the owner as the sender while there is no company (D281 to D283) — tests/test_report_sheet.py::test_a_sheet_with_a_company_names_both_and_prints_no_line
- 2593daf Report: the appendix line of a domain with no names says "got no names", and that this does not mean there are none (D280) — tests/test_report_discovered.py::test_an_empty_subfinder_answer_gives_the_domain
- 69b16be Re-check: a takeover finding whose DNS record is deleted shows as Fixed (D278) — tests/test_dns_assets.py::test_takeover_a_name_with_a_cname_wins
- 69b16be Re-check: a takeover finding whose DNS record is deleted shows as Fixed (D278) — tests/test_dns_assets.py::test_takeover_one_cname_target_answered_is_no_error
- 69b16be Re-check: a takeover finding whose DNS record is deleted shows as Fixed (D278) — tests/test_dns_assets.py::test_a_failed_dnsx_command_gives_the_takeover_step_no_target
- 9084033 Server report: the kernel name rule takes a flavour that starts with a digit (D277) — tests/test_server_adapters.py::test_d277_a_hostile_name_of_100_characters_gives_a_result
- 9084033 Server report: the kernel name rule takes a flavour that starts with a digit (D277) — tests/test_server_adapters.py::test_d277_686_and_686_pae_are_two_groups
- 9084033 Server report: the kernel name rule takes a flavour that starts with a digit (D277) — tests/test_server_adapters.py::test_d277_limit_a_stable_32_bit_kernel_next_to_a_running_backports_kernel_stays
- 2e10249 Report: an Ubuntu server with no kernel package says that the kernel was not checked (D275) — tests/test_report_server.py::test_d275_an_empty_package_list_prints_no_line
- 1be2040 Re-check: a name that the DNS steps checked leaves the rule 11 line (D274) — tests/test_changes.py::test_rule_11_does_not_read_the_list_of_a_third_step
- 1be2040 Re-check: a name that the DNS steps checked leaves the rule 11 line (D274) — tests/test_dns_assets.py::test_a_run_records_the_check_of_an_excluded_name
- 49950b2 M8: the report names the earlier runs that the pick skipped (D271) — tests/test_earlier.py::test_the_hand_controls_print_no_skip_line
- 52594bf M8: the Earlier line of the re-check names its hosts when it holds for only some of the row (D270) — tests/test_changes.py::test_earlier_line_of_the_whole_row_names_no_host
- 273954d M8: the first-seen names line prints only for a run that looked for names (D269) — tests/test_changes.py::test_a_look_that_gave_only_scope_names_keeps_the_count
- 273954d M8: the first-seen names line prints only for a run that looked for names (D269) — tests/test_changes.py::test_other_not_tested_lines_leave_the_count_alone
- e2e0143 M8: a name of the later scope leaves the rule 11 line of the re-check (D268) — tests/test_hosting.py::test_every_in_scope_name_of_subfinder_is_a_hosting_target
- ceb2a04 Report: a line under the package table explains "Fixed in" for a kernel package (D265) — tests/test_report_server.py::test_d265_no_line_under_an_empty_table
- 1f86d06 M8: checkup purge deletes due runs, or one client now (D258, D260) — tests/test_purge.py::test_purge_ends_an_unmarked_checkup_itself
- 1f86d06 M8: checkup purge deletes due runs, or one client now (D258, D260) — tests/test_purge.py::test_other_folders_and_files_stay
- 1f86d06 M8: checkup purge deletes due runs, or one client now (D258, D260) — tests/test_purge.py::test_a_link_stays_and_is_an_error
- 1f86d06 M8: checkup purge deletes due runs, or one client now (D258, D260) — tests/test_purge.py::test_yes_needs_a_client
- ba0294e M8: each finished report writes stats.json (D260) — tests/test_finding_ids.py::test_no_check_id_holds_its_asset
- 5a60c79 M8: the client_type line of the scope file (D260) — tests/test_scope.py::test_client_type_unknown_value_is_refused
- fb5bb97 M8: the delete dates, checkup close and the notices (D257, D259) — tests/test_retention.py::test_the_numbers
- fb5bb97 M8: the delete dates, checkup close and the notices (D257, D259) — tests/test_retention.py::test_no_folder_and_no_database_give_no_notice_and_no_file
- 7a60922 M8: the re-check page and the line on the owner page (D256) — tests/test_report_changes.py::test_no_earlier_run_or_no_recheck_gives_no_page_and_no_line
- c6fe95c Server report: a Debian run with an unchecked kernel says so (D253) — tests/test_report_server.py::test_d253_a_tree_file_that_cannot_be_read_raises
- fe29283 The server report says how the Debian kernel is checked; epics updated (D251, part 2) — tests/test_report_server.py::test_d251_no_debian_kernel_sentence_when_trivy_did_not_answer

## The review, 2026-12-29 (D217)

The reviewed draft held Part 2 as a design to build, with the triage entry, and Part 3.

| # | Objection of the Skeptic | Outcome |
|---|---|---|
| 1 | Triage has little to judge with; a wrong "fix" makes a build restore tests of a removed feature; a "design" route costs a full design session that the estimate left out | Accepted |
| 2 | The guard rests on zero proven cases of harm | Accepted. The list of the 31 commits confirmed it. The reason why Part 2 is not built |
| 3 | The judged session writes the commit title that goes into `TODO.md`; a title with `[draft]` would hide the entry | Accepted |
| 4 | Open details: where a pattern matches in a line, renames, the phase of the entry, a failed commit | Accepted |
| 5 | Cheap tricks pass, such as a commented-out test; "flagged none" then reads as proof | Accepted |
| 6 | A project whose tests fit no name rule is never checked, and no sentence says so | Accepted |
| 7 | Weak tests left uncommitted escape the check | Rejected: the loop fails a session that leaves uncommitted changes |
| 8 | The loop's own commit of `TODO.md` is a new failure point | Accepted. Today the loop writes only its report |
| 9 | The red-first sample is biased: a renamed test counts as new, a test that cannot load looks red, no Godot project, no threshold | Accepted in part: renamed tests are left out; the other limits are written down in Part 3 |
| 10 | The measurement script is thrown away, and "120 seconds" is unclear | Accepted: the script is committed, and the limit is per commit |
| – | The manual text of the guard may cost tokens in sessions | Rejected: no skill or rule file names the manual |

Constraint Guardian: four build sessions and a triage cost with no upper limit, for no
measured gain. User Advocate: a warning that is planned 27 times in 31 teaches the owner
to ignore it, and a skip note gives him nothing to act on.

The helper used about 28,000 tokens.
