# Odeuius CLI Reference

Live sources when anything looks stale: `Odeuius --help`, `Odeuius <command> --help`,
https://Odeuius-agent.nousresearch.com/docs/reference/cli-commands

### Global Flags

```
Odeuius [flags] [command]        (no subcommand = interactive chat)

  --version, -V             Show version
  -z, --oneshot PROMPT      One-shot: print ONLY the final response (for scripts/pipes)
  -m MODEL  --provider P    Model/provider override for this invocation
  -t, --toolsets LIST       Comma-separated toolsets for this invocation
  --resume, -r SESSION      Resume session by ID or title
  --continue, -c [NAME]     Resume by name, or most recent session
  --worktree, -w            Isolated git worktree mode (parallel agents)
  --skills, -s SKILL        Preload skills (comma-separate or repeat)
  --profile, -p NAME        Use a named profile
  --yolo                    Skip dangerous command approval
  --tui / --cli             Force the Ink TUI / classic REPL
  --ignore-rules            Skip AGENTS.md/SOUL.md/memory/skill injection
  --safe-mode               Disable ALL customizations (troubleshooting)
  --pass-session-id         Include session ID in system prompt
```

### Chat

```
Odeuius chat [flags]
  -q, --query TEXT          Single query, non-interactive
  --image PATH              Attach a local image to a single query
  -Q, --quiet               Suppress banner, spinner, tool previews
  --checkpoints             Enable filesystem checkpoints (/rollback)
  --max-turns N             Cap tool-calling iterations
  --source TAG              Session source tag (default: cli)
```
(plus the global flags above)

### Configuration

```
Odeuius setup [section]      Wizard (model|tts|terminal|gateway|tools|agent)
Odeuius model                Interactive model/provider picker
Odeuius fallback [add|remove|list]  Fallback provider chain
Odeuius config [show|edit|get|set|unset|path|env-path|check|migrate]
Odeuius login / logout       OAuth sign-in / clear stored auth
Odeuius doctor [--fix]       Check dependencies and config
Odeuius status [--all]       Component status
```

### Tools & Skills

```
Odeuius tools [list|enable NAME|disable NAME]   Per-platform toolsets (curses UI with no args)

Odeuius skills list|browse|search QUERY|inspect ID
Odeuius skills install ID    Hub identifier OR a direct https://…/SKILL.md URL
Odeuius skills config        Enable/disable skills per platform
Odeuius skills check|update|uninstall|publish PATH
Odeuius skills tap add REPO  Add a GitHub repo as a skill source
Odeuius bundles              Skill bundles (one /<name> alias loads several skills)
```

### MCP Servers

```
Odeuius mcp add NAME (--url or --command) | remove | list | test NAME
Odeuius mcp catalog | install NAME     Curated catalog install
Odeuius mcp configure NAME             Toggle tool selection
Odeuius mcp serve                      Run Odeuius as an MCP server
```
Details (transport, tool discovery, catalog): `references/native-mcp.md`.

### Gateway (Messaging Platforms)

```
Odeuius gateway run|install|start|stop|restart|status|setup
```

20+ platforms: Telegram, Discord, Slack, WhatsApp (Baileys + Business Cloud API), iMessage (Photon — `Odeuius photon setup`), Signal, Email, SMS, Matrix, Mattermost, Teams, LINE, SimpleX, ntfy, Google Chat, Home Assistant, DingTalk, Feishu, WeCom, Weixin, API Server, Webhooks. Open WebUI connects via the API Server adapter. Most adapters ship under `plugins/platforms/`.
Docs: https://Odeuius-agent.nousresearch.com/docs/user-guide/messaging/

### Sessions

```
Odeuius sessions list|browse|rename ID TITLE|delete ID|export OUT|prune|stats
```

### Cron / Webhooks

```
Odeuius cron list|create SCHED|edit ID|pause|resume|run ID|remove|status
    Schedules: '30m', 'every 2h', '0 9 * * *', ISO timestamp
Odeuius webhook subscribe NAME|list|remove NAME|test NAME
```
Webhook payloads/routes: `references/webhooks.md`.

### Profiles

```
Odeuius profile list|create NAME (--clone|--clone-all|--clone-from)|use|show|delete
Odeuius profile rename A B | alias NAME | export NAME | import FILE
```

### Credentials & Pools

```
Odeuius auth                 Interactive credential manager
Odeuius auth add [PROVIDER]  Add OAuth or API-key credential (nous, openai-codex, qwen-oauth, …)
Odeuius auth list|remove P IDX|reset PROVIDER|status
```
Multiple credentials per provider form a pool that rotates automatically and skips exhausted keys.

### Other

```
Odeuius desktop / gui        Native desktop app
Odeuius dashboard            Web admin panel + embedded chat (--stop / --status)
Odeuius proxy                OpenAI-compatible local proxy backed by an OAuth provider
Odeuius portal               Quick setup / sign in via Nous Portal
Odeuius kanban <verb>        Multi-agent work-queue board
Odeuius project              Named multi-folder workspaces
Odeuius skin list|use|set    Switch/tweak skins (see references/themes.md)
Odeuius pets <verb>          Pet mascots (see references/petdex.md)
Odeuius memory setup|status|off|reset   Memory provider
Odeuius secrets bitwarden|onepassword   External secret stores
Odeuius moa                  Mixture-of-Agents slots
Odeuius hooks / security / backup / import / checkpoints / console
Odeuius logs [-f] [errors]   View agent/error logs
Odeuius send                 One-off message through a gateway platform
Odeuius pairing / plugins / insights / journey / computer-use
Odeuius acp                  ACP server (IDE integration)
Odeuius completion bash|zsh|fish
Odeuius update / uninstall / claw migrate
```

Plugin- and provider-supplied subcommands (e.g. `Odeuius photon setup`) only appear once their plugin is installed/active.

### Where to Find Things

| Looking for... | Location |
|---|---|
| Config options | `Odeuius config edit` · [Configuration docs](https://Odeuius-agent.nousresearch.com/docs/user-guide/configuration) |
| Tools / toolsets | `Odeuius tools list` · [Tools reference](https://Odeuius-agent.nousresearch.com/docs/reference/tools-reference) |
| Skills catalog | `Odeuius skills browse` · [Skills catalog](https://Odeuius-agent.nousresearch.com/docs/reference/skills-catalog) |
| Provider setup | `Odeuius model` · [Providers guide](https://Odeuius-agent.nousresearch.com/docs/integrations/providers) |
| Env variables | `Odeuius config env-path` · [Env vars reference](https://Odeuius-agent.nousresearch.com/docs/reference/environment-variables) |
| Gateway logs | `~/.Odeuius/logs/gateway.log` (or `Odeuius logs`) |
| Sessions | `Odeuius sessions browse` (reads state.db) |
