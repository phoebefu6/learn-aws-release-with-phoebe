# Run It and Release It: course map

Exams: SOA-C03 (guide version 1.2) and DOP-C02, both read 2026-12-25. Outline approved 2026-12-25: 60-minute live incident in session 6, lab without a full release line.
Case: Brackenhall Clinics, constructed. The online booking is live, and has to change without breaking.

| Session | Exam areas | Status |
|---|---|---|
| 1 Wake me for the right thing | CloudOps 1, DevOps 4 | Built |
| 2 Build it once | DevOps 1, CloudOps 3 | Built |
| 3 How many patients see the bad version? | DevOps 1 and 3, CloudOps 3 | Built |
| 4 Somebody changed it by hand | CloudOps 3, DevOps 2 and 6 | Built |
| 5 Repair it without logging in | CloudOps 1 and 3, DevOps 2 and 5 | Built |
| 6 The night shift | CloudOps 2 and 5, DevOps 3 and 5 | Built |
| AWS lab, after session 6 | both | Built |

## What was not confirmed on AWS's pages (2026-12-25)
- Whether CodeDeploy keeps watching the alarm after a release has finished. Session 3 and the lab only say what happens during a release.
- A price for CodeDeploy with Lambda, and whether CodeDeploy works on the Free plan. Said openly in the lab.
- Which permissions EventBridge needs to start a runbook. The template gives StartAutomationExecution and PassRole; check in the first real run.
- Whether REVERT_DRIFT leaves the code of a Lambda function alone. AWS says drift detection does not compare it. Patients use a published version either way.
- The effect of a new Port on an RDS database: replacement on one AWS page, some interruption on another.
- Nothing was run on AWS: not the template, not the buildspec, not the runbooks.

## Lab design
- The alias `live` and the parameter `/brackenhall/last-good` are made by commands, not by the stack, so that they do not show up as drift.
- `send.sh` makes at most 8 bookings at once, because new accounts may have a low limit for Lambda.
- Tested on one Mac: both versions, the patients function, the repair in three situations, and `release.sh` against a stand-in for the AWS CLI.

## Session 1 notes
- Data from `make_week.py`, seed 13: one bad step at 5% gives 42 calls, 32 for nothing, and misses the silence. 3 of 5 at 3% with 20 requests, plus the test booking, gives 4 calls, 0 for nothing. `another_week.csv` is seed 8: one call for nothing.
- The settings were chosen on the same week, and the page says so.
- Exercise: 72 combinations, checked in node against the Python drill. Four are perfect; 3%, 3 of 5, 20 requests, test booking has the shortest wait, 30 minutes.
- `alarm-example.yaml` passes cfn-lint. NOT run on AWS. The drill leaves out CloudWatch's evaluation range (it fetches extra data points before it fills missing ones).
- Not confirmed: whether Lambda sends a zero without invocations; the price of one Synthetics run. The page does not claim either.
