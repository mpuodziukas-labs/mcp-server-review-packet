# Threat model

Scope: the reference filesystem MCP server, package version 2.0.1, read statically. See VERDICT.md for the exact scope.

Assets: files in the allowed directories, the model context, and the authority of the user running the server.

Trust boundaries: client to server process (arguments, allowed directories); server to model (tool results enter the context as text); model to server (tool arguments chosen by a model that may have read hostile text).

The Basis column marks each claim about the server as READ-FROM-SOURCE with a URL, or ASSUMED. A READ-FROM-SOURCE row may also name a narrower ASSUMED part.

## Threats

| ID | STRIDE | Threat | Basis | Likelihood | Impact | Existing control | Residual risk | Recommendation |
|---|---|---|---|---|---|---|---|---|
| T01 | Tampering | A symlink inside an allowed directory points outside it and is used to read or write beyond scope | READ-FROM-SOURCE https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/lib.ts ; a check-to-use race is ASSUMED | Low | High | validatePath checks fs.realpath against allowed directories; writes use exclusive creation and an lstat regular file check | Low to medium, because a race between check and use was not ruled out | R01 R02 |
| T02 | Tampering | Path traversal with dot-dot segments or absolute paths to write outside the allowed directories | READ-FROM-SOURCE https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/path-validation.ts | Low | High | Normalise, resolve, then prefix match against allowed directories; null byte and empty path rejected | Low | R01 R02 |
| T03 | Tampering | An injected or mistaken call overwrites or edits an existing file inside the allowed directories | READ-FROM-SOURCE https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/README.md | Medium | High | edit_file dryRun option, chosen by the caller; no control on write_file | High inside the allowed directories | R03 R04 |
| T04 | Elevation of privilege | Prompt-injected file content steers the model into the next tool call, such as reading a secret or writing a file | ASSUMED, general behaviour of models reading tool output; the server returns file text and was not read to add any filtering | Medium | High | NONE | High | R04 R05 |
| T05 | Denial of service | Reading a very large file or a huge directory tree exhausts the context or memory | READ-FROM-SOURCE https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/lib.ts | Medium | Medium | head and tail parameters let the caller bound a read; no size cap found | Medium | R06 |
| T05 | Denial of service | Reading a very large file or a huge directory tree exhausts the context or memory | READ-FROM-SOURCE https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/lib.ts | Medium | Medium | head and tail parameters let the caller bound a read; no size cap found | Medium | R06 |
| T06 | Tampering | move_file used as delete: a file is moved out of sight, or a destination is replaced | READ-FROM-SOURCE https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts ; destination overwrite behaviour ASSUMED | Medium | Medium | Both source and destination are validated against allowed directories | Medium | R03 R04 |
| T07 | Information disclosure | search_files, list_directory and directory_tree reveal file names and structure, including names that hint at secrets | READ-FROM-SOURCE https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/lib.ts | High | Medium | Each path validated; results limited to allowed directories | Medium | R07 |
| T08 | Repudiation | No audit trail of which tool was called with which arguments | READ-FROM-SOURCE https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts ; absence of a per-call log is LOW confidence | High | Medium | NONE | High | R08 R10 |
| T09 | Elevation of privilege | Allowed directories are set too wide, for example a home directory or a filesystem root | READ-FROM-SOURCE https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/README.md ; absence of a breadth check is ASSUMED | Medium | High | Allowed directories must be given explicitly at start | High if misconfigured | R02 R07 R09 |
| T10 | Spoofing | A client using the Roots protocol replaces the server's allowed directories with its own list | READ-FROM-SOURCE https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/README.md | Low | High | For newer clients the command line list takes precedence, per the README | Medium | R09 |
| T11 | Information disclosure | read_text_file and read_media_file return credentials or key files stored inside scope | READ-FROM-SOURCE https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/README.md | Medium | High | Allowed directories only | Medium to high if secrets are in scope | R07 R05 |
| T12 | Tampering | The package changes after review because the launch command does not pin a version | ASSUMED, depends on how the operator launches the server; version 2.0.1 was read from https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/package.json | Medium | High | NONE | Medium | R01 |
| T13 | Tampering | Path confusion through Unicode equivalent names (NFC and NFD forms) lets a name match a different file | READ-FROM-SOURCE https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/lib.ts | Low | Medium | resolveUnicodeEquivalentPath and unicodeMatchKey in validatePath | Low | R01 |
| T14 | Elevation of privilege | write_file or create_directory plants a file that another process runs or reads, such as a script, a hook or a shell profile | ASSUMED, depends on what lives in the allowed directories and what runs there | Low | High | NONE | Medium | R02 R03 |

## Recommendations

| ID | Recommendation |
|---|---|
| R01 | Pin the exact package version that was reviewed, and repeat this review before any update. |
| R02 | Run the server under operating system confinement: a dedicated unprivileged user or container that can see only the allowed directories. |
| R03 | Mount allowed directories read only unless a task needs writing. Keep write locations separate, small and backed up. |
| R04 | Require human approval at the client for write_file, edit_file, move_file and create_directory. |
| R05 | Treat tool results as untrusted data. File content must never authorise a further call by itself. |
| R06 | Cap tool output size at the client, and prefer head and tail on reads. |
| R07 | Keep secrets, key files, version control metadata and credentials out of the allowed directories, and keep the directories narrow. |
| R08 | Record every tool call outside the server: tool, arguments, result hash, time, and the identity of the caller. |
| R09 | Record the allowed directory list as a reviewed baseline, check list_allowed_directories after each connect, and prefer the command line list over client roots. |
| R10 | Alert on unusual call patterns such as bulk reads, repeated denials or many moves. |
