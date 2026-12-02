# gateway/ — Docker MCP Gateway setup

PURPOSE: how VoiceGraph gets its tools. The backend connects to **one** MCP endpoint, the Docker
MCP Gateway. The gateway runs each MCP server (catalog servers like `fetch`, plus our own
`notes-mcp`) in its own container, manages their secrets, and exposes all of their tools over
streamable HTTP.

MILESTONE: M4. LEARN FIRST: MCP basics, the Docker MCP Toolkit and its catalog, gateway
transports, secrets (see ROADMAP M4).

> ⚠️ **Verify every command and flag below against the official Docker docs before running it.**
> The Docker MCP Gateway and the `docker mcp` CLI plugin change quickly. Everything here was
> written at scaffold time from memory and is **untested**. Correct this file when you verify it.

## Rules (from CLAUDE.md)

- Only servers listed in [`servers.md`](servers.md) may be enabled. Adding one means asking the
  owner, updating `servers.md`, then allowlisting its tools in `config/tools_allowlist.yaml`.
- Never give a server filesystem or network access beyond what `servers.md` says.
- Secrets (for example a GitHub token) live in the gateway's secret store or in `.env`, never in
  this repo.

## Planned steps (M4), all untested

1. **Install / enable the MCP Toolkit.** In Docker Desktop, turn on the MCP Toolkit (beta
   features). On Docker Engine without Desktop, install the `docker mcp` CLI plugin and the
   gateway image as described in the docs. Check: `docker mcp --help` (untested).
2. **Browse and enable catalog servers** (only those in `servers.md`):
   `docker mcp catalog show` and `docker mcp server enable fetch` (untested; verify the syntax).
3. **Add secrets** for servers that need them, for example
   `docker mcp secret set <SERVER>.<KEY>=<VALUE>`. Verify the syntax, and never paste real
   values into chat or files.
4. **Add notes-mcp.** Two options, to be decided in M4 and recorded as an ADR:
   - (a) build `mcp-servers/notes-mcp` as an image and register it in a custom catalog or
     gateway config, so the gateway starts it like a catalog server (stdio transport);
   - (b) run notes-mcp as its own compose service (streamable HTTP) and point the gateway at it
     as a remote server.
5. **Run the gateway** with the streamable-HTTP transport on port 8811, either locally or as
   the `mcp-gateway` service in `docker-compose.yml`:
   `docker mcp gateway run --transport streaming --port 8811` (untested; verify flags such as
   `--servers`, `--catalog` and `--secrets`).
6. **List tools** to verify names: `docker mcp tools ls` (untested). Then update
   `config/tools_allowlist.yaml` so its tool names match what the gateway actually reports.
   Note whether tool names get a server prefix.
7. **Point the backend at it** with `MCP_GATEWAY_URL` in `.env`. Check
   `GET /api/health/ready` and `GATEWAY=1 uv run pytest -m integration`.

## Security notes

- In compose, the gateway container mounts the Docker socket so it can start server
  containers. That is effectively root on the host. Keep the gateway on the internal
  `tools_net` network only, with no published ports, and learn about this trade-off in M4
  (look for gateway options that avoid it).
- Tool outputs (especially from `fetch`) are untrusted. They may contain prompt-injection text.
  The backend treats them as data only.
- Record the verified commands in the README "Adding an MCP server" section.

## REFERENCES

Docker docs: "MCP Toolkit", "MCP Gateway", "MCP Catalog". The `docker/mcp-gateway` GitHub
README. MCP specification: "Transports".
