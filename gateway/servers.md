# Allowed MCP servers

This is the **only** list of MCP servers VoiceGraph may enable in the gateway (CLAUDE.md hard
restriction). To add a server: ask the owner, add a row here, then allowlist its tools in
`config/tools_allowlist.yaml`. Status: **planned**. Nothing is enabled until M4.

| Server | Source | Purpose | Highest tool risk | Access granted | Secrets | Status |
|--------|--------|---------|-------------------|----------------|---------|--------|
| `notes` | ours: `mcp-servers/notes-mcp` | create / list / search / delete notes | destructive (`delete_note`) | its own SQLite file on the `notes_data` volume only; no network | none | planned M4 |
| `fetch` | Docker MCP Catalog | fetch a public web page as text/markdown | read | outbound HTTP(S) only; no filesystem | none | planned M4 |
| `github` | Docker MCP Catalog | read issues / repos; create issues | write (`create_issue`) | GitHub API with a **fine-grained token limited to one demo repo** | `github.personal_access_token` (gateway secret store) | optional, M4+ |
| `filesystem` | Docker MCP Catalog | read/write files for demos | write (`write_file`) | **one** mounted directory, `./data/sandbox`; nothing else | none | optional, M8 |

## Risk rules

- `read`: runs without approval.
- `write`: always needs approval (it creates or changes data).
- `destructive`: always needs approval, and the dialog shows an explicit warning (it deletes
  data or cannot be undone).

The executor enforces these rules from `config/tools_allowlist.yaml`, whatever the planner says.

## Not allowed (examples)

Shell or command-execution servers, browser-automation servers with logged-in sessions,
email/messaging servers, and any server needing broad cloud credentials. Each of these would
need an ADR and explicit approval.
