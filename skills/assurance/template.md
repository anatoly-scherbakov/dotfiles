---
title: Assurance
hide: [toc]
render_macros: true
"@context":
  - urn:assurance:context
  # The published URL of this page, or `urn:<project>:assurance` if it has none
  - "@base": <base>

$id: "#argument"
$type: Argument
claims:
  - $id: "#project"
    $type: Claim
    statement: <what the whole project promises its users, in one sentence that is true or false>
    evidence:
      # Wanted and done
      - $id: "#<technique>"
        $type: Evidence
        statement: <what this evidence shows, as the reason for the verdict>
        technique: techniques:manual-try
        results:
          - $type: [Artefact, TestResult]
            # An absolute URL, or a path relative to this published page
            link: runs/<YYYY-MM-DD>-<technique>/
            outcome: passed  # or failed, cantTell
            date: <YYYY-MM-DD the result was produced>
        doubts:
          - $type: Claim
            statement: <why this evidence could be wrong>
      # Wanted, not done: no results
      - $id: "#<other-technique>"
        $type: Evidence
        statement: <what is absent, and what that puts at risk>
        technique: techniques:field-trial
    assumptions:
      - $type: Assumption
        statement: <what must be true for the claim to hold, and nobody checks>
    not-planned:
      - $type: Justification
        statement: <a technique you decided against, and why>
---

# Assurance

<!-- Remove this notice when the user confirms the claim and the wanted evidence. -->
!!! warning "Proposed, not confirmed"
    An agent proposed this claim & the wanted evidence. The project owner has not confirmed them.

{% include 'grid.jinja' %}
