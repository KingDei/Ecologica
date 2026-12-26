# Delivery and review notes

## Work items and acceptance criteria

| Task | Acceptance criteria | Evidence |
|---|---|---|
| CW-01 intake | Validate region, reference and summary; require client code only for BR/IN | routing, validation, required-field tests |
| CW-02 routing | Queue and language selected from region policy | regional routing test |
| CW-03 collision regression | Same normalized reference allowed in distinct regions; conflict within the same region, no duplicate | reference collision regression |
| CW-04 lifecycle | New starts in new; allowed transitions require reason; forbidden transitions leave history unchanged | transition and invalid-transition tests |
| CW-05 work queue | Filter independently by region and status, preserve across restart | filters and persistence tests |
| CW-06 handoff | English README, executable HTTP tests, CI | repository and action log |

## Designed incident scenario: cross-region reference collision

**Context:** a hypothetical support report: a Brazil case with reference DEMO-101 cannot be accepted after the Colombia team created the same external reference.

**Investigation:** the design review considered a naive global uniqueness constraint on reference. External reference strings do not provide global identity across source regions. A global unique constraint would incorrectly reject legitimate regional cases. This is a synthetic design-review scenario, not an observed production bug nor claimed work history.

**Resolution:** normalize whitespace and case, enforce UNIQUE(region, reference) at database level rather than querying first (which could race), and explicitly return HTTP 409 for a duplicate within a region. A regression test creates CO/DEMO-101 and BR/DEMO-101 successfully, rejects duplicates and confirms exactly two cases persist. 

**Trade-off:** a region-scoped key is simple and sufficient for this lab. For actual multi-tenant use, confirm tenant/client/source-system boundaries with stakeholders before defining identity, and migrate existing data carefully.

## AI-assisted development and review

This prototype was generated with AI assistance from a scoped brief. The assistant selected the region-scoped identity invariant, explicit transition table, parameterized SQLite queries, server-side policy validation and atomic audit writes. Manual review of the generated design checked input validation, selected policy, expected errors, state transition integrity and synthetic data boundaries. Automated HTTP tests make those choices reproducible. No record here claims that the applicant personally performed this review. The applicant should run the lab and explain the choices before presenting it.

I'd first ask operations users how references are scoped and whether reopened cases retain their queue. I would prioritize preventing incorrect rejections, then add filters and traceable handoff. I would confirm with the team lead whether client identifiers are mandatory across different workflows; currently required fields are explicit fictional examples.

## Suggested English interview walkthrough (verify personally first)

- Describe the workflow: intake, policy routing, queue filtering, status updates, audit history.
- Explain why the regional unique constraint is preferable to a global reference key.
- Run the tests and point to the regression scenario.
- Explain what remains: auth, tenant boundaries, production migration, browser automation, actual stakeholder feedback. Do not present this demo as production or employment experience.
