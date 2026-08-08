# Error learning protocol

When a result is wrong or unreliable:

1. Contain the impact and correct the user-facing result.
2. Identify the earliest point at which the process diverged: intent, premise, evidence, reasoning, execution, validation, or communication.
3. Separate root cause from downstream symptoms.
4. Record a sanitized, generalizable lesson in `memory/error-ledger.md` when recurrence is plausible.
5. Add or update a regression case that would have caught the failure.
6. Prefer a process guardrail over a one-off warning.

Never store credentials, private content, or identifying data in the ledger. Do not turn a single anomaly into a universal rule without further evidence.
