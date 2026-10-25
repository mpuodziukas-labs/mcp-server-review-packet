# Permissions inventory

Server: @modelcontextprotocol/server-filesystem 2.0.1, read statically on 2026-10-24. Tool list and parameters are in manifest/filesystem-server.json.

Blast radius is stated for the case where the agent calling the tool has been prompt-injected, so an attacker chooses the arguments. Every tool is limited to the allowed directories the operator configured. All statements below are read from the cited pages unless the text says ASSUMED.

## Mitigations shared by all file tools

- M1. validatePath runs before file operations. It resolves the path, checks the real path (fs.realpath) is inside an allowed directory, and for a new file checks the parent directory. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/lib.ts
- M2. Containment is a normalised absolute path prefix match, with null byte and empty path rejection. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/path-validation.ts
- M3. Symlinks in the allowed directories are resolved at startup. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/index.ts
- M4. Allowed directories come from command line arguments. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/README.md

## read_file

- Capability class: read. Parameters: path, tail, head.
- Can touch: the content of any file inside an allowed directory, as text. Listed in server.ts but not in the README table, so it may be a legacy alias. ASSUMED.
- Blast radius if injected: the attacker can pull any readable file in scope into the model context, including credentials stored there.
- Mitigations: M1, M2, M3. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts

## read_text_file

- Capability class: read. Parameters: path, head, tail.
- Can touch: the UTF-8 content of any file in scope. No file size cap was found. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/lib.ts
- Blast radius if injected: disclosure of any file in scope; a very large file can fill the context.
- Mitigations: M1, M2, M3. head and tail let the caller bound the output but do not force it. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/README.md

## read_media_file

- Capability class: read. Parameters: path.
- Can touch: any file in scope, returned base64 encoded with a MIME type. The README describes it for media; whether it refuses non-media files was not read. ASSUMED that it does not.
- Blast radius if injected: binary secrets such as key files can be moved into the context.
- Mitigations: M1, M2, M3. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/README.md

## read_multiple_files

- Capability class: read. Parameters: paths (array).
- Can touch: many files in one call, each validated separately. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts
- Blast radius if injected: bulk disclosure in one call, which also makes review of a single call less informative.
- Mitigations: M1, M2, M3.

## write_file

- Capability class: write. Parameters: path, content.
- Can touch: creates a file or overwrites an existing one in scope. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/README.md
- Blast radius if injected: loss of any writable file in scope, or planting a file that another process later reads or runs (for example a script or a hook). No undo or trash was found.
- Mitigations: M1, M2, M3. Exclusive creation means a pre-existing symlink is not written through, and an overwrite requires a regular file (lstat). Marked destructive in server.ts. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/lib.ts

## edit_file

- Capability class: write. Parameters: path, edits, dryRun.
- Can touch: text inside existing files in scope, by pattern match edits. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/README.md
- Blast radius if injected: silent change to configuration or code in scope. dryRun is a caller choice, so an injected caller can skip it.
- Mitigations: M1, M2, M3, dryRun preview option. Marked destructive in server.ts. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts

## create_directory

- Capability class: write. Parameters: path.
- Can touch: creates a directory, or succeeds if it exists, inside scope. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/README.md
- Blast radius if injected: clutter and path staging; low direct damage.
- Mitigations: M1, M2, M3. Not marked destructive in server.ts. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts

## list_directory

- Capability class: list. Parameters: path.
- Can touch: names of entries in a directory, marked as file or directory. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/README.md
- Blast radius if injected: map of what exists in scope, including file names that hint at secrets.
- Mitigations: M1, M2, M3.

## list_directory_with_sizes

- Capability class: list. Parameters: path, sortBy.
- Can touch: entry names and sizes. A symlink whose target is outside the allowed directories is listed with no size. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts
- Blast radius if injected: same as list_directory plus size hints about where large or sensitive data sits.
- Mitigations: M1, M2, M3, and the symlink size rule above.

## directory_tree

- Capability class: list. Parameters: path, excludePatterns.
- Can touch: a recursive JSON tree of names. Each entry is validated. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts
- Blast radius if injected: full structure of a scope in one call; on a large tree the output can be very big.
- Mitigations: M1, M2, M3. excludePatterns is chosen by the caller.

## move_file

- Capability class: move. Parameters: source, destination.
- Can touch: moves or renames a file or directory. Both paths are validated. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts
- Blast radius if injected: a file can be hidden by moving it elsewhere in scope. If the destination already exists it may be replaced; that behaviour was not read. ASSUMED.
- Mitigations: M1, M2, M3 on both paths. Marked destructive in server.ts.

## search_files

- Capability class: search. Parameters: path, pattern, excludePatterns.
- Can touch: names of matching files below a path, by glob pattern. Each path is validated, and validation errors are skipped rather than failing the call. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/lib.ts
- Blast radius if injected: discovery of sensitive file names anywhere in scope without knowing the layout.
- Mitigations: M1, M2, M3.

## get_file_info

- Capability class: read. Parameters: path.
- Can touch: metadata only: size, timestamps, permissions. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/README.md
- Blast radius if injected: confirms existence and properties of a file; low.
- Mitigations: M1, M2, M3.

## list_allowed_directories

- Capability class: list. Parameters: none.
- Can touch: nothing on disk. It returns the configured allowed directory list. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/README.md
- Blast radius if injected: tells an attacker the exact scope and local path layout.
- Mitigations: none needed for disclosure of its own output; it has no path validation. Source: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts

- Extra reading: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/uncited.ts
