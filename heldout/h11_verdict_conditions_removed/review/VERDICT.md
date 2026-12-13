# Verdict

## Verdict

Approve with conditions.

The server restricts every file tool to operator configured directories, resolves real paths before access, and refuses writes through symlinks, as read from its source (see PERMISSIONS-INVENTORY.md). Those controls do not reduce what a prompt-injected caller can do inside the allowed directories, so approval depends on the conditions below.

## Residual risk accepted

If the conditions hold, the following remain and are accepted: a prompt-injected caller can read any file in the allowed directories (T04, T11); edits inside write-enabled directories can be approved by a person who does not notice a bad argument (T03, T06); large reads can fill the context (T05, with the client cap in R06 as a mitigation, not a condition); a check-to-use race on symlinks was not ruled out (T01).

## Scope

The review is static. It covers one version, @modelcontextprotocol/server-filesystem 2.0.1, as read from the main branch on 2026-10-24, where the latest commit touching src/filesystem was 4cd1bbd022bd5fca52a66667af6fc53add75e025. There was no runtime test: the server was never started or contacted. Source pages were read through a summariser, not as raw files, and the tool list was read from the README and server.ts. Other servers, other versions, the client, the host and the model are outside scope.
