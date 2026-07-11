# Track 1 rebuild dataset audit

The prior corrected 110-task seal was executed by the next-architecture study
and graded at aggregate/task-ID level. It is no longer sealed and is retained
only as evaluation history.

## Corrected nonsealed controls

An objective generator defect excluded the keyed answer from 23 logic prompts.
The raw assets remain preserved in the generalization worktree; corrected copies
were materialized before full selection.

| Suite | Count | Runtime SHA-256 | Corrected logic rows |
|---|---:|---|---:|
| development | 182 | `faa9183a7cdd1ca08c7c9999e5e6432dcd088b90c7e21cfdb98c0e098e8280b3` | 9 |
| validation | 112 | `3c21eee2f6907204db174b6d33c64fa842e63af4eb864d221d757fa6d57da309` | 6 |
| OOD | 70 | `1f9dd3055e1e96c1f9fc112eaf824606e4831c1627599158062bf2e98eda5815` | 3 |
| contracts | 72 | `72ba732e2c52345d8dfbaa8820bfea3cae1259305c8095a1447ddeda690e9cc5` | 0 |
| long context | 60 | `cf4ab83a15e24670f6a542974961004bb2fad617b39827ea4c09a14d21faf58e` | 5 |

## Fresh seal

The credential-free generator received only the frozen high-level spec and
finalist-manifest hash. Oracle audit passed before candidate execution.

- tasks: 136;
- runtime SHA-256: `0e979f33845a2b624a50f36a4f37d5ca39f0611aa935994e35b5a56fa516788d`;
- key SHA-256: `4dc2f6018e4544c6a5e59bd1d5eb2bd61c290deabb013cdb4cbe81e635b0d64d`;
- finalist manifest SHA-256: `fdc83a684441b28813e41fe21e6b410ace937160df180f9dbd4a08776f3f95c9`.

Runtime files contain only `task_id` and `prompt`; keys and validators were not
opened until all five finalist outputs completed.
