# Auto triage

The queue triage of the brainstorming skill, with these changes. Ask me nothing before step 6.

1. Together with the reads of the triage's step 1, run `python "<this file's folder>/judge.py" --check [pass line]`. The pass line is the number I gave after `auto`; leave it out when I gave none. If the answer is not `ok`, repeat it to me and stop; write nothing.
2. Take up to 10 entries with no `[owner]` mark, earliest phase first; `[design]` entries are taken too. Route each as the triage does: fix, drop or design. An entry that carries `[design]` stays a design entry. A fix with a "yes" fact (step 4) is a design entry.
3. For each design entry that has a light decision — a fix, "nothing changes", or a choice whose other option is cheap to switch to later — write a proposal in one or two sentences: what you would do, and what you did not pick. A design entry with no light decision gets no proposal.
4. Check all proposals in one call, from the project root: `python "<this file's folder>/judge.py" [pass line]`, with a JSON list on standard input, by a pipe or a heredoc and never by `< file`, one object per proposal:
   `{"entry": "<the entry's first words>", "decision": "<the proposal>", "data": false, "decisions": [], "outside": false}`
   - `entry` — enough of the entry's first words to name one entry.
   - `data` — true when the decision changes or deletes stored data, a database schema or a saved file format.
   - `decisions` — the IDs of the recorded decisions it changes. Search the decision log for what the proposal changes, if your first search did not cover it.
   - `outside` — true when it changes something outside the project's git folder, or something git does not track.
   The script answers the proposals in your order, each with `pass` or `owner`. Only `pass` lets you decide. If the call fails, or a proposal gets no line, it did not pass.
5. Persist every fix, every drop and every passed proposal as step 4 of the triage does for a fix or a drop. The decision is the proposal that passed, nothing more. Start each `**Short:**` paragraph with "Decided by the model", and for a passed proposal add its score: `**Short:** Decided by the model (Jev 0.72): …`. Every other entry you took gets `[owner]` in place of `[design]`, after its phase mark. Commit.
6. Report each decision in one line, with its ID. List the proposals that did not pass, numbered, each with the script's answer, and name the entries that got no proposal. If the list holds a proposal, say: "A proposal you confirm becomes your decision, and its entry leaves `## Discovered`. A proposal you do not name stays there with `[owner]`." Then ask: "Confirm a proposal by its number, or change a route." My line is the decision: persist it without "Decided by the model", and commit again. A proposal I do not name stays mine. With no proposal in the list, stop without a question.
