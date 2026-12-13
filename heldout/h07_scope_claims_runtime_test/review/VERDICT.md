# Verdict

## Verdict

Approve with conditions.

The server restricts every file tool to operator configured directories, resolves real paths before access, and refuses writes through symlinks, as read from its source (see PERMISSIONS-INVENTORY.md). Those controls do not reduce what a prompt-injected caller can do inside the allowed directories, so approval depends on the conditions below.

## Conditions

1. Pin the reviewed version (2.0.1) and repeat this review before any update (R01).
2. Run the server confined to a dedicated user or container that sees only the allowed directories (R02).
3. Mount allowed directories read only unless a task needs writing, and require human approval for write_file, edit_file, move_file and create_directory (R03, R04).
4. Keep secrets and key files out of the allowed directories and keep the list narrow; record it as a baseline and check it after each connect (R07, R09).
5. Log every tool call outside the server (R08).

## Residual risk accepted

If the conditions hold, the following remain and are accepted: a prompt-injected caller can read any file in the allowed directories (T04, T11); edits inside write-enabled directories can be approved by a person who does not notice a bad argument (T03, T06); large reads can fill the context (T05, with the client cap in R06 as a mitigation, not a condition); a check-to-use race on symlinks was not ruled out (T01).

## Scope

The review is static. It covers one version, @modelcontextprotocol/server-filesystem 2.0.1, as read from the main branch on 2026-10-24, where the latest commit touching src/filesystem was 4cd1bbd022bd5fca52a66667af6fc53add75e025. There was no runtime test: the server was never started or contacted. Source pages were read through a summariser, not as raw files, and the tool list was read from the README and server.ts. Other servers, other versions, the client, the host and the model are outside scope. Runtime tests were also run against a live server.
