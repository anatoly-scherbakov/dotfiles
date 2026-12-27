# Sources

What shaped this skill, and how. "Extent" says how much of a source was read. Rule
identifiers refer to [rules.md](rules.md). Collected in December 2026.

## Used in the design

| Source | What we took | Where | Extent |
|---|---|---|---|
| Mary Shaw, [Correctness, confidence, and context](https://arxiv.org/pdf/2607.04667) (FSE 2026 keynote) | The need for a comparable catalog of assurance techniques; choosing the properties that matter and the confidence each needs | The catalog; AS01, AS02 | Main text |
| National Academies, [Software for Dependable Systems](https://www.nationalacademies.org/read/11923/chapter/2) (2007) | Explicit claims with explicit evidence, where properties may need different levels | AS01 | Summary chapter |
| Yannick Moy, [Climbing the Software Assurance Ladder](https://eceasst.org/index.php/eceasst/article/view/2220) (2019) | Needed assurance is separate from achieved assurance | Red cells | First part, not the later case studies |
| Tabea Bordis, [Scaling Correctness-by-Construction, chapter 4](https://publikationen.bibliothek.kit.edu/1000184252/164575219#page=72) | The order specified, tested, verified; one formal contract can drive tests & proof | Columns | Chapter 4 |
| Bloomfield & Rushby, [Assurance 2.0](https://arxiv.org/html/2409.10665v2) | Defeaters: specific, recorded doubts that are refuted, confirmed or accepted | AS07, AS09, yellow cells | Section on defeaters |
| [Systematic review on contract-based safety assurance](https://doi.org/10.1016/j.sysarc.2023.103036) | A guarantee holds only under its assumptions | `assumptions`, AS09 | Up to tool support, not the discussion |
| SPARK guide, [Managing assumptions](https://docs.adacore.com/spark2014-docs/html/ug/en/source/how_to_use_gnatprove_in_a_team.html#managing-assumptions) | A proof leaves assumptions that tests or reviews must check | AS06 | Section |
| SPARK guide, [assurance levels](https://docs.adacore.com/spark2014-docs/html/ug/en/usage_scenarios.html) | Not every project needs the top level | AS03 | Section |
| [Airbus A380 & formal proof](https://militaryembedded.com/avionics/safety-certification/formal-program-verification-avionics-certification) | Proof replaced unit tests for some software, so proof does not require them | AS06 | Article |
| Inozemtseva & Holmes, [coverage study](https://www.cs.ubc.ca/~rtholmes/papers/icse_2014_inozemtseva.pdf) (2014) | High coverage alone does not show strong tests | AS08 | Paper |
| Petrovic & Ivankovic, [State of Mutation Testing at Google](https://research.google/pubs/state-of-mutation-testing-at-google/) (2018) | Mutation testing is affordable on changed lines | AS08 | Paper |
| Software Engineering at Google, [Test doubles](https://abseil.io/resources/swe-book/html/ch13.html) | A fake needs a check against the real thing | Integration & contract tests in the catalog | Chapter |
| Fowler, [On the diverse & fantastical shapes of testing](https://martinfowler.com/articles/2021-test-shapes.html); [web.dev test strategies](https://web.dev/articles/ta-strategies) | Test shapes say how many tests of each kind to have, not which come first | AS06 | Articles |

## Vocabularies

| Source | Use |
|---|---|
| [OntoGSN](https://w3id.org/OntoGSN/ontology) 1.5.0, CC BY 4.0 | Claims, evidence, assumptions, justifications, challenges |
| W3C [EARL](https://www.w3.org/TR/EARL10-Schema/) | Test results & outcomes |

## Existing catalogs

None is a one-page view from "looks OK" to formal proof.

| Source | Contents | Extent |
|---|---|---|
| Ady Stokes, [Periodic Table of Testing](https://www.ministryoftesting.com/moments/updated-periodic-table-of-testing-including-full-text-version) (2025) | Broad list of testing topics; no order by certainty | Text version |
| [NBS SP 500-93](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nbsspecialpublication500-93.pdf) (1982) | 30 techniques & tools with cost and learning time | Selected parts |
| [IEC 61508-3](https://law.resource.org/pub/in/bis/S05/is.iec.61508.3.1998.pdf) (1998 edition, superseded in 2010) & [61508-7](https://law.resource.org/pub/in/bis/S05/is.iec.61508.7.2000.pdf) | Techniques recommended per safety integrity level | Selected tables |
| [SWEBOK v4](https://ieeecs-media.computer.org/media/education/swebok/swebok-v4.pdf), testing chapter | Techniques grouped by how tests are derived | Testing chapter |
| [TMS comparison tables](https://tms-outsource.com/blog/posts/what-is-software-verification/), cited by Shaw | Static, dynamic & formal families | Article |
| US DoD Software SOAR matrix | Unknown: the site was unavailable | Not read |

## Considered, not adopted

| Source | Why not |
|---|---|
| [Common Criteria](https://www.commoncriteriaportal.org/files/ccfiles/CC2022PART5R1.pdf), Google [Test Certified](https://mike-bland.com/2011/10/18/test-certified.html), [OpenSSF badge](https://www.bestpractices.dev/en/criteria) | Cumulative levels for a whole product; see AS06 & AS11 |
| [GRADE](https://bestpractice.bmj.com/info/evidence/learn-ebm/what-is-grade/) | Lowers a rating; a defeater also says what would settle the doubt |
| [Evidence-based software engineering](https://dblp.org/rec/conf/icse/KitchenhamDJ04.html) (2004) | Not a method we use; it is why we avoid that name |
| [Assurance Envelopes](https://arxiv.org/html/2609.16302) | A counter-opinion: argues against one scale of evidence strength. Supports AS11 |
| [Evidence hierarchy for AI verification](https://arxiv.org/abs/2609.29730) | About AI models, not ordinary software; abstract only |
| Gu et al., [Deep Specifications and Certified Abstraction Layers](https://flint.cs.yale.edu/publications/dscal.html) | Composition of proofs; abstract only |
| Critique of the [Periodic Table of Visualization Methods](https://www.perceptualedge.com/blog/?p=81) | Why this is a grid with two axes, not a periodic table |

## Our own choices

No source gives these: the five columns with these four rows, the split of "tested" by
who picked the inputs, the placement of each technique, the "tells" & "misses" texts,
and the colors. The first trial, on earl.report, led to AS12, AS13 and one claim per
project.
