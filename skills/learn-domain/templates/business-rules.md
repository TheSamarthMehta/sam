# Business Rules

> Step 1 · Last updated: <date>
> Each rule is one sentence that can be checked. Later steps put these rules into the database, the APIs, the screens and the tests.

| ID | Rule | Why | Type | Applies to | Source |
|----|------|-----|------|------------|--------|
| BR-01 | <A doctor can't have two appointments in the same time slot.> | <Avoid double booking> | Limit | <Appointment, Doctor> | <SRS §4.2> |
| BR-02 | <A late fee of ₹10 per day is added after the 10th of the month, up to ₹500.> | <Fees are paid on time> | Calculation | <Fee payment> | <User> |

**Types:** Validation · Limit · Calculation · Timing · Approval · Permission · Trigger (when X happens, Y happens by itself) · Other

**Applies to:** the entities from `entities.md`; each of them lists this rule on its "Rules" line. Step 2 adds the IDs of the features and NFRs that use the rule, after a semicolon: `Appointment, Doctor; F-APT-01`.

## Worked examples (Calculation rules)
| Rule | Example with real numbers | Rounding |
|------|---------------------------|----------|
| <BR-02> | <Paid on the 25th: 15 days × ₹10 = ₹150> | <Nearest rupee> |

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created | Step 1 |
