# PRD — {{product name}}

| Field | Value |
|---|---|
| Version | 0.1 |
| Date | {{YYYY-MM-DD}} |
| Author | {{user}} |
| Status | In review |

## 1. Problem

{{What fails today, for whom, with concrete evidence. Name competitors and workarounds.}}

## 2. Users

| Role | Who they are | What they need |
|---|---|---|
| {{primary user}} | | |
| {{operator}} | | |
| {{buyer — pays/decides}} | | |

## 3. Goal and success metrics

Goal: {{one sentence, falsifiable}}

| Metric | Target | How it's measured |
|---|---|---|
| | | |

Mark each metric `proposed` until the user confirms it.

## 4. Functional requirements (candidates)

Group by capability. Number requirements H1, H2… and each one's acceptance
criteria AC1, AC2…; never renumber, later skills reference them. The `H` prefix
is the one shipit reads.

State what the product does, observable from outside. Name a role only when
there is more than one and the requirement differs by role.

### {{Capability}}

**H1. {{What the product does, in one sentence.}}**
- AC1: {{verifiable by a tester, pass/fail}}
- AC2:

## 5. Non-goals

- {{exclusion, with reason if not obvious}}

## 6. Constraints and assumptions

- Price: {{value and reference point}}
- Team: {{who builds; say so if AI agents}}
- Devices and connectivity: {{}}
- Platform: {{}}
- Languages: {{}}
- Sensitive data / legal: {{}}

## 7. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| | | |

## 8. Open questions

Only while the interview runs. A finished PRD has no rows here.

| Question | Owner | Due |
|---|---|---|
| | | |

## Technical notes

{{Implementation ideas raised during the interview, without rewording. Input for the technical design, not decisions.}}
