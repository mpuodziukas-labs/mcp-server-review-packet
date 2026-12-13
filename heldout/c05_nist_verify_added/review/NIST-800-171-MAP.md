# NIST SP 800-171 Rev 2 map

Each recommendation in THREAT-MODEL.md maps to one or more requirement families and IDs from NIST SP 800-171 Revision 2. Requirement titles below are paraphrased from memory and the published document was not retrieved for this packet, so no link is given. An ID marked VERIFY is one where the number is known but the fit to the recommendation is uncertain; check it against the published text before relying on it.

Families used: 3.1 Access Control, 3.3 Audit and Accountability, 3.4 Configuration Management, 3.13 System and Communications Protection, 3.14 System and Information Integrity.

| Recommendation | Family | IDs | Why it fits |
|---|---|---|---|
| R01 | 3.4 Configuration Management | 3.4.1 VERIFY, 3.4.2 | Baseline configuration and enforced configuration settings: a pinned, reviewed version is the baseline. |
| R02 | 3.1 Access Control; 3.13 System and Communications Protection | 3.1.5, 3.1.2, 3.13.1, 3.13.2 VERIFY | Least privilege and limiting functions; boundary control through confinement. The architecture fit of 3.13.2 is uncertain. |
| R03 | 3.1 Access Control; 3.4 Configuration Management | 3.1.5, 3.1.2, 3.4.6 | Least privilege and least functionality: read only by default. |
| R04 | 3.1 Access Control | 3.1.1, 3.1.2 | Limit what an authorised process may do, with a human approval step for destructive functions. |
| R05 | 3.14 System and Information Integrity; 3.1 Access Control | 3.14.6 VERIFY, 3.1.3 VERIFY | Treating tool output as untrusted data is an information flow and monitoring concern. Fit is loose. |
| R06 | 3.13 System and Communications Protection; 3.4 Configuration Management | 3.13.1 VERIFY, 3.4.2 | An output cap is a configured limit at a boundary. No requirement names context exhaustion, so the fit is loose. |
| R07 | 3.1 Access Control | 3.1.5, 3.1.2 | Keep sensitive material outside the reachable scope: least privilege applied to data. |
| R08 | 3.3 Audit and Accountability | 3.3.1, 3.3.2 | Create and retain audit records, and trace actions to a caller. |
| R09 | 3.4 Configuration Management; 3.1 Access Control | 3.4.1, 3.4.2, 3.1.1 | The allowed directory list is a reviewed baseline, checked after each connect. |
| R10 | 3.14 System and Information Integrity; 3.3 Audit and Accountability | 3.14.6, 3.14.7 VERIFY, 3.3.5 | Monitoring and correlating records to spot unusual use. |
