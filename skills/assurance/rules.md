# Assurance rules

**AS01**: Write one claim for the whole project, with one grid. It is one sentence
that is true or false, and whose failure would matter to the project's users. Do not
write a claim for a single feature.

**AS02**: The user decides the claims and the wanted evidence. Propose both, and
write only what the user confirms. When the user asks to see a grid before that,
keep the template's "Proposed, not confirmed" notice until they confirm.

**AS03**: An evidence item in the file means that the project wants it. Leave out a
technique that nobody wants. Its cell keeps the page background.

**AS04**: Never write a color or a state. The query derives it: a failed result or
no result is `failing` (red); an open doubt or a `cantTell` outcome is `in doubt`
(yellow); otherwise the state is `passed` (green). A cell shows its worst state.

**AS05**: Record a result only after you saw it in this session: run the test, open
the CI run, or read the trial notes. Give its outcome, its link and its date.
If you could not check it, use `cantTell`. The link opens the evidence itself, not
the code under test. For a local or manual run, write a page
`docs/assurance/runs/<date>-<technique>.md` with the revision, the commands and what
you saw, and link to it.

**AS06**: A cell does not include the cells above it or to its left. Judge each cell
by its own evidence.

**AS07**: Record a specific doubt, with the reason why the evidence could be wrong.
"The test data is hand-made" is a doubt; "tests may be incomplete" is not.

**AS08**: Techniques without a cell (mutation testing, code coverage, continuous
integration, independent review) check other evidence. Record what they find as a
doubt about that evidence.

**AS09**: Set `refuted: true` on a doubt only when a check showed that it is false.
When the user accepts a doubt without checking it, remove the doubt and record an
assumption on the claim instead.

**AS10**: Record a technique under `not-planned` when a reader would expect it, and
give the reason.

**AS11**: Do not combine cells into a score, a percentage or a level.

**AS12**: Write one evidence item per technique, with one result: the verdict for the
whole project. The outcome is `failed` when a failure in it breaks the claim. Keep
single tests and runs on the evidence page that the item links to. The grid must not
grow when the project gets more tests.

**AS13**: Choose between the two "Run" columns with one question: did a person pick
the inputs that matter to the claim? A test file that does both gives two evidence
items, because it uses two techniques. The column does not say how strong the evidence is; a test that tries only one
random input per run has a doubt.

**AS14**: Write the statement as the reason for the verdict, in words that a user of
the project knows. Without a result, say what is absent and what that puts at risk.
The page shows it as a tooltip on the verdict; for `in doubt`, the open doubts replace it. All texts are Markdown: put code in
backticks.
