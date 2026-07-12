# Release Tasks

The Track 1 submission and post-submission repository synchronization are complete.
Pre-submission backlogs are retained in
[`docs/archive/PRE_SUBMISSION_TASKS.md`](archive/PRE_SUBMISSION_TASKS.md) and are not active
TODOs for the submitted architecture.

| ID | Status | Task | Evidence |
|---|---|---|---|
| TASK-040 | done | Replace static model assumptions with runtime `ALLOWED_MODELS` registry | Dynamic registry tests and final source audit |
| TASK-041 | done | Select the final architecture | A2 beat A0 on independent tournament evidence |
| TASK-042 | done | Productionize and certify A2 | 378 tests; linux/amd64 Docker certification |
| TASK-043 | done | Synchronize the public repository after submission | Final README, architecture, reports archive, consistency audit, commit, and push |

The implementation is frozen. New implementation work requires an explicit post-competition
task and must not silently change the submitted-image behavior.
