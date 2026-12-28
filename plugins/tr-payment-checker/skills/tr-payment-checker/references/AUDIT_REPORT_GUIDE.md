# Audit output: code issues and project manager review

Each analysis receives a live website URL and a GitHub repository URL. Use the website to examine actual journeys, checkout, pricing/packages and published terms; use the repository to identify implementation and configuration causes. Correlate the two without assuming a repository revision matches production.

Use [the checklist](./TURKEY_PAYMENT_INTEGRATION_CHECKLIST.md) as working criteria and consult [provider](./PROVIDER_SOURCES.md) and [regulatory](./REGULATORY_SOURCES.md) sources as relevant. The final report contains exactly the two sections below. Translate headings and field labels into the user's language; default to Turkish.

## 1. Code issues

Include confirmed implementation or configuration problems whose required correction is sufficiently established. Use one issue-ready draft per distinct problem. Apply an existing repository issue template when suitable, retaining the evidence and acceptance criteria below.

### <Concrete problem title>

**Priority:** Critical / High / Medium / Low — choose one and connect it to the impact.  
**Problem and impact:** What fails and whom or what it affects.  
**Evidence:** Repository path and relevant line/symbol; affected website URL/flow where applicable. Attach the official requirement only when it supports this issue.  
**Reproduction or verification:** Minimal steps and observed result, or a decisive static trace. State any material validation limit.  
**Expected / actual:** The required behavior and the demonstrated deviation, without repeating the reproduction.  
**Suggested correction:** The smallest coherent change that resolves the cause.  
**Acceptance criteria:**

- [ ] <Observable behavior that demonstrates the correction.>
- [ ] <Relevant failure or boundary behavior, when needed.>

Keep each field short and avoid repeating the same evidence. Drafting an issue does not authorize publishing it to GitHub. If publication is requested, check existing issues before creating another one.

## 2. Project manager review

Include specific product, commercial, content or operational decisions and confirmations. Examine user journeys, sales channels, current contracts/policies, subscription packages, pricing, trials, renewal/cancellation promises and provider onboarding dependencies. Ground each item in this project's evidence.

### <Decision or review topic>

**Current situation:** What the website, repository or supplied records show; include the relevant URL or location.  
**Why it needs review:** The concrete customer, sales, collection or approval consequence.  
**Decision needed:** The exact choice, clarification or external confirmation required.  
**Recommended direction:** A practical proposal, or the specific missing fact needed before choosing.  
**Affected areas:** The pages, contract clauses, packages, flows or related code issues that depend on the decision.

Do not invent the intended sales model, rewrite binding terms or turn optional commercial choices into mandatory code fixes. Identify the provider or responsible party when external confirmation is needed.

### Routing and brevity rules

- A broken cancellation endpoint is a code issue. An unclear cancellation policy needs project-manager review. If both exist, describe each distinct responsibility once and cross-reference them.
- A broken contract link is a code issue. Contract wording that conflicts with the sales offer needs project-manager review, with the conflicting statements cited.
- An established billing rule implemented incorrectly is a code issue. An undecided trial, package or pricing rule belongs in project-manager review.
- Missing evidence of a live merchant permission belongs under the specific confirmation needed in section 2; it is not proof of a code defect.
- Report material actionable findings only. Put uncertainty in the affected item; if access prevents assessment of a whole input, use one brief limitation sentence inside the relevant section. Do not manufacture an issue from an access gap.
- If a section has no supported items, state that in one sentence, scoped to the available evidence. Retain both section headings.
- Keep sources beside the claims they support. Omit generic advice, checklists, inventories of all 26 providers, passing checks, method descriptions and opening/closing summaries.
