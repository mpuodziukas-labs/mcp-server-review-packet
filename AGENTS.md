Purpose: a static security review packet for one public MCP server, with the packet's own consistency checked by machine.
Verify: `python3 evaluate.py`, or `bash run.sh` for the table, the tests and the mutants.
Pass: exit 0 with the lines `cases: 11/11 match` and `mutants: caught 9/9`. Anything else is not verified.
