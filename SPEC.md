# SPEC

What this repo must do, and the command that shows it.

| Requirement | Command |
|---|---|
| Every labelled case packet gets the verdict its label says | `make test` |
| Every planted fault in the checker is caught | `make mutants` |
| The proof file rebuilds with no change | `make regen` |
| The held-out set is scored as committed, with no tuning | `make heldout` |

## Out of scope

Live servers, real deployments and any case not written by the author. All cases are synthetic.
