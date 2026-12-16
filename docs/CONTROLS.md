# Controls

This is a control template, not an operating control. Each row names a NIST control this repo supports and the command that shows it. "Supports" means the repo is evidence toward the control. It does not mean that any system has put the control in place or that the control works there.

<!-- controls:begin sha=ed148164 -->
| framework | control | control title | what this repo does | proving command |
|---|---|---|---|---|
| NIST SP 800-53 Rev 5 | SA-11 | Developer Testing and Evaluation | Checks every labelled case packet gets the verdict its label says. | `make test` |
| NIST SP 800-53 Rev 5 | SA-11(7) | Verify Scope of Testing and Evaluation | Plants faults in the checker and requires each to be caught. | `make mutants` |
| NIST SP 800-53 Rev 5 | SI-7 | Software, Firmware, and Information Integrity | Rebuilds the proof file and requires no change. | `make regen` |
| NIST AI RMF 1.0 | MEASURE 2.7 | AI systems evaluated for trustworthy characteristics | Scores the held-out packet set as committed, with no tuning. | `make heldout` |
<!-- controls:end -->

The OSCAL file [controls/assessment-results.json](controls/assessment-results.json) also holds the 4 SP 800-53 and AI RMF rows. The receipts-to-oscal tool wrote it in OSCAL 1.1.x from one run of each command. It leaves out the CSF 2.0, SSDF and AI 600-1 rows, because the tool reads only SP 800-53 and AI RMF ids. A script writes this page. To change it, edit the row source and rebuild.
