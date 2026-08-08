# Error ledger

Use one entry per generalized failure. Keep entries sanitized and evidence-based.

## Entry template

- ID: ERR-YYYYMMDD-NN
- Date:
- Context class:
- Observed failure:
- User impact:
- Earliest failed step:
- Root cause:
- Why existing validation missed it:
- Corrective action:
- New guardrail:
- Regression case:
- Status: open | mitigated | verified

## Seed entries

### ERR-20260808-01

- Context class: ambiguous decision request
- Observed failure: answered the literal comparison without addressing the decision the comparison was meant to support
- User impact: technically relevant information did not help the user choose
- Earliest failed step: intent analysis
- Root cause: literal wording was treated as the objective
- Why existing validation missed it: answer correctness was checked, outcome usefulness was not
- Corrective action: reconstruct the intended decision before researching complex comparisons
- New guardrail: require an internal intent frame for decision-oriented requests
- Regression case: REG-001
- Status: mitigated
