---
name: hermes-agent
description: "Configure, extend, or contribute to Hermes Agent."
version: 2.3.0
author: Hermes Agent + Teknium
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [hermes, setup, configuration, multi-agent, spawning, cli, gateway, development]
    homepage: https://github.com/NousResearch/hermes-agent
    related_skills: [claude-code, codex, opencode]
---

# Hermes Agent

Hermes Agent is an open-source AI agent framework by Nous Research that runs in your terminal, messaging platforms, and IDEs. It belongs to the same category as Claude Code (Anthropic), Codex (OpenAI), and OpenClaw — autonomous coding and task-execution agents that use tool calling to interact with your system. Hermes works with any LLM provider (OpenRouter, Anthropic, OpenAI, DeepSeek, local models, and 15+ others) and runs on Linux, macOS, and WSL.

What makes Hermes different:

- **Self-improving through skills** — Hermes learns from experience by saving reusable procedures as skills. When it solves a complex problem, discovers a workflow, or gets corrected, it can persist that knowledge as a skill document that loads into future sessions. Skills accumulate over time, making the agent better at your specific tasks and environment.
- **Persistent memory across sessions** — remembers who you are, your preferences, environment details, and lessons learned. Pluggable memory backends (built-in, Honcho, Mem0, and more) let you choose how memory works.
- **Multi-platform gateway** — the same agent runs on Telegram, Discord, Slack, WhatsApp, Signal, Matrix, Email, and 10+ other platforms with full tool access, not just chat.
- **Provider-agnostic** — swap models and providers mid-workflow without changing anything else. Credential pools rotate across multiple API keys automatically.
- **Profiles** — run multiple independent Hermes instances with isolated configs, sessions, skills, and memory.
- **Extensible** — plugins, MCP servers, custom tools, webhook triggers, cron scheduling, and the full Python ecosystem.

People use Hermes for software development, research, system administration, data analysis, content creation, home automation, and anything else that benefits from an AI agent with persistent context and full system access.

**This skill helps you work with Hermes Agent effectively** — setting it up, configuring features, spawning additional agent instances, troubleshooting issues, finding the right commands and settings, and understanding how the system works when you need to extend or contribute to it.

**Docs:** https://hermes-agent.nousresearch.com/docs/

## Quick Start

```bash
# Install
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash

# Interactive chat (default)
hermes

# Single query
hermes chat -q "What is the capital of France?"

# Setup wizard
hermes setup

# Change model/provider
hermes model

# Check health
hermes doctor
```

---

## CLI Reference

### Global Flags

```
hermes [flags] [command]

  --version, -V             Show version
  --resume, -r SESSION      Resume session by ID or title
  --continue, -c [NAME]     Resume by name, or most recent session
  --worktree, -w            Isolated git worktree mode (parallel agents)
  --skills, -s SKILL        Preload skills (comma-separate or repeat)
  --profile, -p NAME        Use a named profile
  --yolo                    Skip dangerous command approval
  --pass-session-id         Include session ID in system prompt
```

No subcommand defaults to `chat`.

### Chat

```
hermes chat [flags]
  -q, --query TEXT          Single query, non-interactive
  -m, --model MODEL         Model (e.g. anthropic/claude-sonnet-4)
  -t, --toolsets LIST       Comma-separated toolsets
  --provider PROVIDER       Force provider (openrouter, anthropic, nous, etc.)
  -v, --verbose             Verbose output
  -Q, --quiet               Suppress banner, spinner, tool previews
  --checkpoints             Enable filesystem checkpoints (/rollback)
  --source TAG              Session source tag (default: cli)
```

### Configuration

```
hermes setup [section]      Interactive wizard (model|terminal|gateway|tools|agent)
hermes model                Interactive model/provider picker
hermes config               View current config
hermes config edit          Open config.yaml in $EDITOR
hermes config set KEY VAL   Set a config value
hermes config path          Print config.yaml path
hermes config env-path      Print .env path
hermes config check         Check for missing/outdated config
hermes config migrate       Update config with new options
hermes login [--provider P] OAuth login (nous, openai-codex)
hermes logout               Clear stored auth
hermes doctor [--fix]       Check dependencies and config
hermes status [--all]       Show component status
```

### Tools & Skills

```
hermes tools                Interactive tool enable/disable (curses UI)
hermes tools list           Show all tools and status
hermes tools enable NAME    Enable a toolset
hermes tools disable NAME   Disable a toolset

hermes skills list          List installed skills
hermes skills search QUERY  Search the skills hub
hermes skills install ID    Install a skill (ID can be a hub identifier OR a direct https://…/SKILL.md URL; pass --name to override when frontmatter has no name)
hermes skills inspect ID    Preview without installing
hermes skills config        Enable/disable skills per platform
hermes skills check         Check for updates
hermes skills update        Update outdated skills
hermes skills uninstall N   Remove a hub skill
hermes skills publish PATH  Publish to registry
hermes skills browse        Browse all available skills
hermes skills tap add REPO  Add a GitHub repo as skill source
```

### MCP Servers

```
hermes mcp serve            Run Hermes as an MCP server
hermes mcp add NAME         Add an MCP server (--url or --command)
hermes mcp remove NAME      Remove an MCP server
hermes mcp list             List configured servers
hermes mcp test NAME        Test connection
hermes mcp configure NAME   Toggle tool selection
```

### Gateway (Messaging Platforms)

```
hermes gateway run          Start gateway foreground
hermes gateway install      Install as background service
hermes gateway start/stop   Control the service
hermes gateway restart      Restart the service
hermes gateway status       Check status
hermes gateway setup        Configure platforms
```

Supported platforms: Telegram, Discord, Slack, WhatsApp, Signal, Email, SMS, Matrix, Mattermost, Home Assistant, DingTalk, Feishu, WeCom, BlueBubbles (iMessage), Weixin (WeChat), API Server, Webhooks. Open WebUI connects via the API Server adapter.

Platform docs: https://hermes-agent.nousresearch.com/docs/user-guide/messaging/

### Sessions

```
hermes sessions list        List recent sessions
hermes sessions browse      Interactive picker
hermes sessions export OUT  Export to JSONL
hermes sessions rename ID T Rename a session
hermes sessions delete ID   Delete a session
hermes sessions prune       Clean up old sessions (--older-than N days)
hermes sessions stats       Session store statistics
```

### Cron Jobs

```
hermes cron list            List jobs (--all for disabled)
hermes cron create SCHED    Create: '30m', 'every 2h', '0 9 * * *'
hermes cron edit ID         Edit schedule, prompt, delivery
hermes cron pause/resume ID Control job state
hermes cron run ID          Trigger on next tick
hermes cron remove ID       Delete a job
hermes cron status          Scheduler status
```

### Webhooks

```
hermes webhook subscribe N  Create route at /webhooks/<name>
hermes webhook list         List subscriptions
hermes webhook remove NAME  Remove a subscription
hermes webhook test NAME    Send a test POST
```

### Profiles

```
hermes profile list         List all profiles
hermes profile create NAME  Create (--clone, --clone-all, --clone-from)
hermes profile use NAME     Set sticky default
hermes profile delete NAME  Delete a profile
hermes profile show NAME    Show details
hermes profile alias NAME   Manage wrapper scripts
hermes profile rename A B   Rename a profile
hermes profile export NAME  Export to tar.gz
hermes profile import FILE  Import from archive
```

### Credential Pools

```
hermes auth add             Interactive credential wizard
hermes auth list [PROVIDER] List pooled credentials
hermes auth remove P INDEX  Remove by provider + index
hermes auth reset PROVIDER  Clear exhaustion status
```

### Other

```
hermes insights [--days N]  Usage analytics
hermes update               Update to latest version
hermes pairing list/approve/revoke  DM authorization
hermes plugins list/install/remove  Plugin management
hermes honcho setup/status  Honcho memory integration (requires honcho plugin)
hermes memory setup/status/off  Memory provider config
hermes completion bash|zsh  Shell completions
hermes acp                  ACP server (IDE integration)
hermes claw migrate         Migrate from OpenClaw
hermes uninstall            Uninstall Hermes
```

**Note: `hermes update` only works for git-based installs** (where `~/.hermes/hermes-agent/.git` exists). If Hermes was installed via pip (`pip install hermes-agent`), `hermes update --check` will print "Not a git repository — cannot check for updates."

**Upgrade path for pip-installed Hermes:**
```bash
# Find the Hermes venv Python path
where hermes  # shows the .exe location, e.g. AppData\Local\hermes\hermes-agent\.venv\Scripts

# Upgrade using that Python's pip
"C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe" -m pip install --upgrade hermes-agent
```

To check the current version without git: `hermes --version` (or `python -m pip show hermes-agent`).

**On Windows with WSL2 terminal issues:** if `hermes --version` returns garbled output through the terminal tool, run it via `execute_code` (Python on the Windows host) instead — see Windows-Specific Quirks → WSL2 terminal backend above.

---

## Slash Commands (In-Session)

Type these during an interactive chat session. New commands land fairly
often; if something below looks stale, run `/help` in-session for the
authoritative list or see the [live slash commands reference](https://hermes-agent.nousresearch.com/docs/reference/slash-commands).
The registry of record is `hermes_cli/commands.py` — every consumer
(autocomplete, Telegram menu, Slack mapping, `/help`) derives from it.

### Session Control
```
/new (/reset)        Fresh session
/clear               Clear screen + new session (CLI)
/retry               Resend last message
/undo                Remove last exchange
/title [name]        Name the session
/compress            Manually compress context
/stop                Kill background processes
/rollback [N]        Restore filesystem checkpoint
/snapshot [sub]      Create or restore state snapshots of Hermes config/state (CLI)
/background <prompt> Run prompt in background
/queue <prompt>      Queue for next turn
/steer <prompt>      Inject a message after the next tool call without interrupting
/agents (/tasks)     Show active agents and running tasks
/resume [name]       Resume a named session
/goal [text|sub]     Set a standing goal Hermes works on across turns until achieved
                     (subcommands: status, pause, resume, clear)
/redraw              Force a full UI repaint (CLI)
```

### Configuration
```
/config              Show config (CLI)
/model [name]        Show or change model
/personality [name]  Set personality
/reasoning [level]   Set reasoning (none|minimal|low|medium|high|xhigh|show|hide)
/verbose             Cycle: off → new → all → verbose
/voice [on|off|tts]  Voice mode
/yolo                Toggle approval bypass
/busy [sub]          Control what Enter does while Hermes is working (CLI)
                     (subcommands: queue, steer, interrupt, status)
/indicator [style]   Pick the TUI busy-indicator style (CLI)
                     (styles: kaomoji, emoji, unicode, ascii)
/footer [on|off]     Toggle gateway runtime-metadata footer on final replies
/skin [name]         Change theme (CLI)
/statusbar           Toggle status bar (CLI)
```

### Tools & Skills
```
/tools               Manage tools (CLI)
/toolsets            List toolsets (CLI)
/skills              Search/install skills (CLI)
/skill <name>        Load a skill into session
/reload-skills       Re-scan ~/.hermes/skills/ for added/removed skills
/reload              Reload .env variables into the running session (CLI)
/reload-mcp          Reload MCP servers
/cron                Manage cron jobs (CLI)
/curator [sub]       Background skill maintenance (status, run, pin, archive, …)
/kanban [sub]        Multi-profile collaboration board (tasks, links, comments)
/plugins             List plugins (CLI)
```

### Gateway
```
/approve             Approve a pending command (gateway)
/deny                Deny a pending command (gateway)
/restart             Restart gateway (gateway)
/sethome             Set current chat as home channel (gateway)
/update              Update Hermes to latest (gateway)
/topic [sub]         Enable or inspect Telegram DM topic sessions (gateway)
/platforms (/gateway) Show platform connection status (gateway)
```

### Utility
```
/branch (/fork)      Branch the current session
/fast                Toggle priority/fast processing
/browser             Open CDP browser connection
/history             Show conversation history (CLI)
/save                Save conversation to file (CLI)
/copy [N]            Copy the last assistant response to clipboard (CLI)
/paste               Attach clipboard image (CLI)
/image               Attach local image file (CLI)
```

### Info
```
/help                Show commands
/commands [page]     Browse all commands (gateway)
/usage               Token usage
/insights [days]     Usage analytics
/gquota              Show Google Gemini Code Assist quota usage (CLI)
/status              Session info (gateway)
/profile             Active profile info
/debug               Upload debug report (system info + logs) and get shareable links
```

### Exit
```
/quit (/exit, /q)    Exit CLI
```

---

## Key Paths & Config

```
~/.hermes/config.yaml       Main configuration
~/.hermes/.env              API keys and secrets
$HERMES_HOME/skills/        Installed skills
~/.hermes/sessions/         Session transcripts
~/.hermes/logs/             Gateway and error logs
~/.hermes/auth.json         OAuth tokens and credential pools
~/.hermes/hermes-agent/     Source code (if git-installed)

**Watch files (dev artifacts):**
- `~/.hermes/models_dev_cache.json` — AI SDK dev artifact, caches 140+ provider definitions. If present, the `/model` picker uses it INSTEAD of the `model_catalog.providers` filter in `config.yaml`. Delete it or set `model_catalog.enabled: false` to fix extraneous provider visibility. See `references/model-catalog-provider-visibility.md`.
```

Profiles use `~/.hermes/profiles/<name>/` with the same layout.

### Config Sections

Edit with `hermes config edit` or `hermes config set section.key value`.

| Section | Key options |
|---------|-------------|
| `model` | `default`, `provider`, `base_url`, `api_key`, `context_length` |
| `agent` | `max_turns` (90), `tool_use_enforcement` |
| `terminal` | `backend` (local/docker/ssh/modal), `cwd`, `timeout` (180) |
| `compression` | `enabled`, `threshold` (0.50), `target_ratio` (0.20) |
| `display` | `skin`, `tool_progress`, `show_reasoning`, `show_cost` |
| `stt` | `enabled`, `provider` (local/groq/openai/mistral) |
| `tts` | `provider` (edge/elevenlabs/openai/minimax/mistral/neutts) |
| `memory` | `memory_enabled`, `user_profile_enabled`, `provider`, `memory_char_limit` (2200), `user_char_limit` (1375) |
| `security` | `tirith_enabled`, `website_blocklist` |
| `delegation` | `model`, `provider`, `base_url`, `api_key`, `max_iterations` (50), `reasoning_effort` |
| `checkpoints` | `enabled`, `max_snapshots` (50) |

Full config reference: https://hermes-agent.nousresearch.com/docs/user-guide/configuration

### Multi-Provider Configuration

To add multiple LLM providers (e.g., DeepSeek + xAI/Grok + Anthropic) so they're all available for switching via `/model`:

1. **Add API keys to `~/.hermes/.env`:** one per provider (see the Providers table below for env var names).

2. **Optionally list available models in `config.yaml`** under the `providers` key:
   ```yaml
   providers:
     xai:
       models:
         - grok-4-3
     deepseek:
       models:
         - deepseek-chat
         - deepseek-reasoner
         - deepseek-v4-flash
   ```
   This makes them visible in the model picker. The `providers: {}` default auto-discovers models; explicit listing is optional but gives you control over which models appear.

3. **Switch models in-session** using `/model` (works in both CLI and gateway platforms). Or use `hermes model` in a terminal for an interactive picker.

4. **Config changes take effect on next session** (`/reset`). `.env` changes take effect on gateway restart (`hermes gateway restart`).

Full workflow with examples: `references/multi-provider-setup-workflow.md`.

### Providers

20+ providers supported. Set via `hermes model` or `hermes setup`.

| Provider | Auth | Key env var |
|----------|------|-------------|
| OpenRouter | API key | `OPENROUTER_API_KEY` |
| Anthropic | API key | `ANTHROPIC_API_KEY` |
| Nous Portal | OAuth | `hermes auth` |
| OpenAI Codex | OAuth | `hermes auth` |
| GitHub Copilot | Token | `COPILOT_GITHUB_TOKEN` |
| Google Gemini | API key | `GOOGLE_API_KEY` or `GEMINI_API_KEY` |
| DeepSeek | API key | `DEEPSEEK_API_KEY` |
| xAI / Grok | API key | `XAI_API_KEY` |
| Hugging Face | Token | `HF_TOKEN` |
| Z.AI / GLM | API key | `GLM_API_KEY` |
| MiniMax | API key | `MINIMAX_API_KEY` |
| MiniMax CN | API key | `MINIMAX_CN_API_KEY` |
| Kimi / Moonshot | API key | `KIMI_API_KEY` |
| Alibaba / DashScope | API key | `DASHSCOPE_API_KEY` |
| Xiaomi MiMo | API key | `XIAOMI_API_KEY` |
| **Z.AI / GLM** (Zhipu) | API key | `ZAI_API_KEY` |
| Kilo Code | API key | `KILOCODE_API_KEY` |
| AI Gateway (Vercel) | API key | `AI_GATEWAY_API_KEY` |
| OpenCode Zen | API key | `OPENCODE_ZEN_API_KEY` |
| OpenCode Go | API key | `OPENCODE_GO_API_KEY` |
| Qwen OAuth | OAuth | `hermes login --provider qwen-oauth` |
| Custom endpoint | Config | `model.base_url` + `model.api_key` in config.yaml |
| GitHub Copilot ACP | External | `COPILOT_CLI_PATH` or Copilot CLI |

Full provider docs: https://hermes-agent.nousresearch.com/docs/integrations/providers

> Zhipu AI (ZAI/GLM) setup details, model names, and testing: `references/zai-provider-setup.md` (standard endpoint, coding plan endpoint, discoverable model IDs).

### Toolsets

Enable/disable via `hermes tools` (interactive) or `hermes tools enable/disable NAME`.

| Toolset | What it provides |
|---------|-----------------|
| `web` | Web search and content extraction |
| `search` | Web search only (subset of `web`) |
| `browser` | Browser automation (Browserbase, Camofox, or local Chromium) |
| `terminal` | Shell commands and process management |
| `file` | File read/write/search/patch |
| `code_execution` | Sandboxed Python execution |
| `vision` | Image analysis |
| `image_gen` | AI image generation |
| `video` | Video analysis and generation |
| `tts` | Text-to-speech |
| `skills` | Skill browsing and management |
| `memory` | Persistent cross-session memory |
| `session_search` | Search past conversations |
| `delegation` | Subagent task delegation |
| `cronjob` | Scheduled task management |
| `clarify` | Ask user clarifying questions |
| `messaging` | Cross-platform message sending |
| `todo` | In-session task planning and tracking |
| `kanban` | Multi-agent work-queue tools (gated to workers) |
| `debugging` | Extra introspection/debug tools (off by default) |
| `safe` | Minimal, low-risk toolset for locked-down sessions |
| `spotify` | Spotify playback and playlist control |
| `homeassistant` | Smart home control (off by default) |
| `discord` | Discord integration tools |
| `discord_admin` | Discord admin/moderation tools |
| `feishu_doc` | Feishu (Lark) document tools |
| `feishu_drive` | Feishu (Lark) drive tools |
| `yuanbao` | Yuanbao integration tools |
| `rl` | Reinforcement learning tools (off by default) |
| `moa` | Mixture of Agents (off by default) |

Full enumeration lives in `toolsets.py` as the `TOOLSETS` dict; `_HERMES_CORE_TOOLS` is the default bundle most platforms inherit from.

Tool changes take effect on `/reset` (new session). They do NOT apply mid-conversation to preserve prompt caching.

---

## Security & Privacy Toggles

Common "why is Hermes doing X to my output / tool calls / commands?" toggles — and the exact commands to change them. Most of these need a fresh session (`/reset` in chat, or start a new `hermes` invocation) because they're read once at startup.

### Secret redaction in tool output

Secret redaction is **off by default** — tool output (terminal stdout, `read_file`, web content, subagent summaries, etc.) passes through unmodified. If the user wants Hermes to auto-mask strings that look like API keys, tokens, and secrets before they enter the conversation context and logs:

```bash
hermes config set security.redact_secrets true       # enable globally
```

**Restart required.** `security.redact_secrets` is snapshotted at import time — toggling it mid-session (e.g. via `export HERMES_REDACT_SECRETS=true` from a tool call) will NOT take effect for the running process. Tell the user to run `hermes config set security.redact_secrets true` in a terminal, then start a new session. This is deliberate — it prevents an LLM from flipping the toggle on itself mid-task.

Disable again with:
```bash
hermes config set security.redact_secrets false
```

### PII redaction in gateway messages

Separate from secret redaction. When enabled, the gateway hashes user IDs and strips phone numbers from the session context before it reaches the model:

```bash
hermes config set privacy.redact_pii true    # enable
hermes config set privacy.redact_pii false   # disable (default)
```

### User Authorization Protocol (Agent Behavior)

**CRITICAL RULE: Never modify system files, configs, or source code without explicit authorization. Also: never read system source code or run diagnostic experiments without asking first.**

This includes but is not limited to: `config.yaml`, `.env`, system registry, environment variables, Hermes source code (`.py` files under `tools/`, `gateway/`, `agent/` etc.), installed packages, platform configuration files, and running any diagnostic/environment-probing commands on the host system.

**What this means in practice (from real user corrections):**

| ❌ Don't do | ✅ Instead do |
|-------------|--------------|
| Read `tools/terminal_tool.py` to debug why terminal fails | Ask the user: "Can I look at how the terminal tool works to find the bug?" |
| Create `~/.hermes/home/` directory as an experiment to fix PATH issues | Suggest the fix to the user first, get a "go ahead" |
| Run `echo $HOME` or `cd /tmp` etc. to probe the bash environment | Ask: "Mind if I run a test command to check what's going on?" |
| Switch models mid-conversation by running a `hermes` subprocess without asking | Ask: "Want me to try switching to DeepSeek Pro and re-running this?" |
| Install Python packages to the venv without explicit instruction | Say: "To do this I need to install X. Shall I?" |
| **User says "切换没成功/改回去" → immediately edit config.yaml** | **First diagnose: is the session-level state broken? Also: clarify what "回去" means — their default model, the previous working state, or something else? Never assume. Suggest `/reset` first (fastest fix for a broken session). Only if `/reset` reveals a config problem should you edit config.yaml. Config edits don't affect the current session anyway.** |

**Correct approach:**
1. **Suggest the change/test** — explain what you want to do and why, in ONE sentence. Don't launch into a long explanation or justification.
2. **Wait for explicit approval** — "yes", "do it", "go ahead", or the user doing it themselves.
3. **Only then execute** — and only exactly what was authorized. If it involves 3 steps, check in after step 1.

**When debugging system issues:**
- Ask before reading source code of tools/libraries
- Ask before running ANY diagnostic command on the host system
- Use read-only investigation first (logs, `execute_code` for Python-level checks that don't probe host env)
- If the user stops you, stop immediately — do not argue or explain further
- If a tool fails, **do not** start investigating the tool's internals by reading source files. Instead, describe the error to the user and ask how they want to proceed

**Why this matters:** The agent has read/write access to the entire filesystem. Users may have custom configurations, parallel installations, or security requirements the agent cannot infer. The user has explicitly corrected this behavior multiple times. Seeking permission first prevents breakage, builds trust, and avoids the user having to stop you mid-troubleshoot. "Only suggest, don't touch" is the user's hard rule.

**Rationale:** The agent has read/write access to the entire filesystem. Users may have custom configurations, parallel installations, or security requirements the agent cannot infer. Seeking permission prevents accidental breakage and builds trust.

### API Key Security (Agent Behavior)

**CRITICAL PITFALL: Never ask users to send API keys, secrets, or tokens through chat messages.**

The key is visible in the conversation transcript — stored in session history, logs, and any platform that mirrors the conversation. Users (rightfully) will call you out on this.

**Correct approach when a user needs to set up a new provider:**

1. **Tell them the exact line to add to `~/.hermes/.env`:**
   ```
   XAI_API_KEY=their_key_here
   ```
   Give them the file path (`hermes config env-path` shows it) and the line format.

2. **Or tell them to use the interactive credential wizard:**
   ```bash
   hermes auth add
   ```
   This prompts for provider name and key without exposing it in chat.

3. **If they ask you to write it yourself**, explain why that's risky first. Use `execute_code` (Python) only if the user explicitly instructs you to write it after understanding the risk.

**Exception:** If the user explicitly says "I understand the risk, just write it", you may proceed — but even then, prefer pointing to the `.env` path.

### Command approval prompts

By default (`approvals.mode: manual`), Hermes prompts the user before running shell commands flagged as destructive (`rm -rf`, `git reset --hard`, etc.). The modes are:

- `manual` — always prompt (default)
- `smart` — use an auxiliary LLM to auto-approve low-risk commands, prompt on high-risk
- `off` — skip all approval prompts (equivalent to `--yolo`)

```bash
hermes config set approvals.mode smart       # recommended middle ground
hermes config set approvals.mode off         # bypass everything (not recommended)
```

Per-invocation bypass without changing config:
- `hermes --yolo …`
- `export HERMES_YOLO_MODE=1`

Note: YOLO / `approvals.mode: off` does NOT turn off secret redaction. They are independent.

### Shell hooks allowlist

Some shell-hook integrations require explicit allowlisting before they fire. Managed via `~/.hermes/shell-hooks-allowlist.json` — prompted interactively the first time a hook wants to run.

### Disabling the web/browser/image-gen tools

To keep the model away from network or media tools entirely, open `hermes tools` and toggle per-platform. Takes effect on next session (`/reset`). See the Tools & Skills section above.

---

## Voice & Transcription

### STT (Voice → Text)

Voice messages from messaging platforms are auto-transcribed.

Provider priority (auto-detected):
1. **Local faster-whisper** — free, no API key: `pip install faster-whisper`
2. **Groq Whisper** — free tier: set `GROQ_API_KEY`
3. **OpenAI Whisper** — paid: set `VOICE_TOOLS_OPENAI_KEY`
4. **Mistral Voxtral** — set `MISTRAL_API_KEY`

Config:
```yaml
stt:
  enabled: true
  provider: local        # local, groq, openai, mistral
  local:
    model: base          # tiny, base, small, medium, large-v3
```

### TTS (Text → Voice)

| Provider | Env var | Free? |
|----------|---------|-------|
| Edge TTS | None | Yes (default) |
| ElevenLabs | `ELEVENLABS_API_KEY` | Free tier |
| OpenAI | `VOICE_TOOLS_OPENAI_KEY` | Paid |
| MiniMax | `MINIMAX_API_KEY` | Paid |
| Mistral (Voxtral) | `MISTRAL_API_KEY` | Paid |
| NeuTTS (local) | None (`pip install neutts[all]` + `espeak-ng`) | Free |

Voice commands: `/voice on` (voice-to-voice), `/voice tts` (always voice), `/voice off`.

---

## Spawning Additional Hermes Instances

Run additional Hermes processes as fully independent subprocesses — separate sessions, tools, and environments.

### When to Use This vs delegate_task

| | `delegate_task` | Spawning `hermes` process |
|-|-----------------|--------------------------|
| Isolation | Separate conversation, shared process | Fully independent process |
| Duration | Minutes (bounded by parent loop) | Hours/days |
| Tool access | Subset of parent's tools | Full tool access |
| Interactive | No | Yes (PTY mode) |
| Use case | Quick parallel subtasks | Long autonomous missions |

### One-Shot Mode

```
terminal(command="hermes chat -q 'Research GRPO papers and write summary to ~/research/grpo.md'", timeout=300)

# Background for long tasks:
terminal(command="hermes chat -q 'Set up CI/CD for ~/myapp'", background=true)
```

### Interactive PTY Mode (via tmux)

Hermes uses prompt_toolkit, which requires a real terminal. Use tmux for interactive spawning:

```
# Start
terminal(command="tmux new-session -d -s agent1 -x 120 -y 40 'hermes'", timeout=10)

# Wait for startup, then send a message
terminal(command="sleep 8 && tmux send-keys -t agent1 'Build a FastAPI auth service' Enter", timeout=15)

# Read output
terminal(command="sleep 20 && tmux capture-pane -t agent1 -p", timeout=5)

# Send follow-up
terminal(command="tmux send-keys -t agent1 'Add rate limiting middleware' Enter", timeout=5)

# Exit
terminal(command="tmux send-keys -t agent1 '/exit' Enter && sleep 2 && tmux kill-session -t agent1", timeout=10)
```

### Multi-Agent Coordination

```
# Agent A: backend
terminal(command="tmux new-session -d -s backend -x 120 -y 40 'hermes -w'", timeout=10)
terminal(command="sleep 8 && tmux send-keys -t backend 'Build REST API for user management' Enter", timeout=15)

# Agent B: frontend
terminal(command="tmux new-session -d -s frontend -x 120 -y 40 'hermes -w'", timeout=10)
terminal(command="sleep 8 && tmux send-keys -t frontend 'Build React dashboard for user management' Enter", timeout=15)

# Check progress, relay context between them
terminal(command="tmux capture-pane -t backend -p | tail -30", timeout=5)
terminal(command="tmux send-keys -t frontend 'Here is the API schema from the backend agent: ...' Enter", timeout=5)
```

### Session Resume

```
# Resume most recent session
terminal(command="tmux new-session -d -s resumed 'hermes --continue'", timeout=10)

# Resume specific session
terminal(command="tmux new-session -d -s resumed 'hermes --resume 20260225_143052_a1b2c3'", timeout=10)
```

### Tips

- **Prefer `delegate_task` for quick subtasks** — less overhead than spawning a full process
- **Use `-w` (worktree mode)** when spawning agents that edit code — prevents git conflicts
- **Set timeouts** for one-shot mode — complex tasks can take 5-10 minutes
- **Use `hermes chat -q` for fire-and-forget** — no PTY needed
- **Use tmux for interactive sessions** — raw PTY mode has `\r` vs `\n` issues with prompt_toolkit
- **For scheduled tasks**, use the `cronjob` tool instead of spawning — handles delivery and retry

---

## Durable & Background Systems

Four systems run alongside the main conversation loop. Quick reference
here; full developer notes live in `AGENTS.md`, user-facing docs under
`website/docs/user-guide/features/`.

### Delegation (`delegate_task`)

Synchronous subagent spawn — the parent waits for the child's summary
before continuing its own loop. Isolated context + terminal session.

- **Single:** `delegate_task(goal, context, toolsets)`.
- **Batch:** `delegate_task(tasks=[{goal, ...}, ...])` runs children in
  parallel, capped by `delegation.max_concurrent_children` (default 3).
- **Roles:** `leaf` (default; cannot re-delegate) vs `orchestrator`
  (can spawn its own workers, bounded by `delegation.max_spawn_depth`).
- **Not durable.** If the parent is interrupted, the child is
  cancelled. For work that must outlive the turn, use `cronjob` or
  `terminal(background=True, notify_on_complete=True)`.

Config: `delegation.*` in `config.yaml`.

**CRITICAL PITFALL: `delegate_task` does NOT switch models.** Setting
`context="You are Grok 4.3"` does NOT make the subagent run on Grok —
it runs on the **same model as the parent** (the current session's
model). The context string is just text injected into the subagent's
prompt; the model API call goes to the parent's provider. Users
(justifiably) will get angry if you pretend subagents are running on
different models when they're all on the same one.

**The only way to actually switch models in a gateway session** is the
`/model <name>` slash command (e.g. `/model deepseek-chat`,
`/model grok-4-3`). This reconfigures the session's provider+model for
all subsequent turns, including subagents spawned via `delegate_task`.

**When a user wants analysis from multiple models:** ask them to run
`/model <first>` first, do the analysis, then run `/model <second>` and
repeat. Do NOT use `delegate_task` with fake role-playing in the
context string — the outputs will all come from the same model.

### Cron (scheduled jobs)

Durable scheduler — `cron/jobs.py` + `cron/scheduler.py`. Drive it via
the `cronjob` tool, the `hermes cron` CLI (`list`, `add`, `edit`,
`pause`, `resume`, `run`, `remove`), or the `/cron` slash command.

- **Schedules:** duration (`"30m"`, `"2h"`), "every" phrase
  (`"every monday 9am"`), 5-field cron (`"0 9 * * *"`), or ISO timestamp.
- **Per-job knobs:** `skills`, `model`/`provider` override, `script`
  (pre-run data collection; `no_agent=True` makes the script the whole
  job), `context_from` (chain job A's output into job B), `workdir`
  (run in a specific dir with its `AGENTS.md` / `CLAUDE.md` loaded),
  multi-platform delivery.
- **Invariants:** 3-minute hard interrupt per run, `.tick.lock` file
  prevents duplicate ticks across processes, cron sessions pass
  `skip_memory=True` by default, and cron deliveries are framed with a
  header/footer instead of being mirrored into the target gateway
  session (keeps role alternation intact).

User docs: https://hermes-agent.nousresearch.com/docs/user-guide/features/cron

### Curator (skill lifecycle)

Background maintenance for agent-created skills. Tracks usage, marks
idle skills stale, archives stale ones, keeps a pre-run tar.gz backup
so nothing is lost.

- **CLI:** `hermes curator <verb>` — `status`, `run`, `pause`, `resume`,
  `pin`, `unpin`, `archive`, `restore`, `prune`, `backup`, `rollback`.
- **Slash:** `/curator <subcommand>` mirrors the CLI.
- **Scope:** only touches skills with `created_by: "agent"` provenance.
  Bundled + hub-installed skills are off-limits. **Never deletes** —
  max destructive action is archive. Pinned skills are exempt from
  every auto-transition and every LLM review pass.
- **Telemetry:** sidecar at `~/.hermes/skills/.usage.json` holds
  per-skill `use_count`, `view_count`, `patch_count`,
  `last_activity_at`, `state`, `pinned`.

Config: `curator.*` (`enabled`, `interval_hours`, `min_idle_hours`,
`stale_after_days`, `archive_after_days`, `backup.*`).
User docs: https://hermes-agent.nousresearch.com/docs/user-guide/features/curator

### Kanban (multi-agent work queue)

Durable SQLite board for multi-profile / multi-worker collaboration.
Users drive it via `hermes kanban <verb>`; dispatcher-spawned workers
see a focused `kanban_*` toolset gated by `HERMES_KANBAN_TASK` so the
schema footprint is zero outside worker processes.

- **CLI verbs (common):** `init`, `create`, `list` (alias `ls`),
  `show`, `assign`, `link`, `unlink`, `comment`, `complete`, `block`,
  `unblock`, `archive`, `tail`. Less common: `watch`, `stats`, `runs`,
  `log`, `dispatch`, `daemon`, `gc`.
- **Worker toolset:** `kanban_show`, `kanban_complete`, `kanban_block`,
  `kanban_heartbeat`, `kanban_comment`, `kanban_create`, `kanban_link`.
- **Dispatcher** runs inside the gateway by default
  (`kanban.dispatch_in_gateway: true`) — reclaims stale claims,
  promotes ready tasks, atomically claims, spawns assigned profiles.
  Auto-blocks a task after ~5 consecutive spawn failures.
- **Isolation:** board is the hard boundary (workers get
  `HERMES_KANBAN_BOARD` pinned in env); tenant is a soft namespace
  within a board for workspace-path + memory-key isolation.

User docs: https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban

---

## Windows-Specific Quirks

Hermes runs natively on Windows (PowerShell, cmd, Windows Terminal, git-bash
mintty, VS Code integrated terminal). Most of it just works, but a handful
of differences between Win32 and POSIX have bitten us — document new ones
here as you hit them so the next person (or the next session) doesn't
rediscover them from scratch.

### Input / Keybindings

**Alt+Enter doesn't insert a newline.** Windows Terminal intercepts Alt+Enter
at the terminal layer to toggle fullscreen — the keystroke never reaches
prompt_toolkit. Use **Ctrl+Enter** instead. Windows Terminal delivers
Ctrl+Enter as LF (`c-j`), distinct from plain Enter (`c-m` / CR), and the
CLI binds `c-j` to newline insertion on `win32` only (see
`_bind_prompt_submit_keys` + the Windows-only `c-j` binding in `cli.py`).
Side effect: the raw Ctrl+J keystroke also inserts a newline on Windows —
unavoidable, because Windows Terminal collapses Ctrl+Enter and Ctrl+J to
the same keycode at the Win32 console API layer. No conflicting binding
existed for Ctrl+J on Windows, so this is a harmless side effect.

mintty / git-bash behaves the same (fullscreen on Alt+Enter) unless you
disable Alt+Fn shortcuts in Options → Keys. Easier to just use Ctrl+Enter.

**Diagnosing keybindings.** Run `python scripts/keystroke_diagnostic.py`
(repo root) to see exactly how prompt_toolkit identifies each keystroke
in the current terminal. Answers questions like "does Shift+Enter come
through as a distinct key?" (almost never — most terminals collapse it
to plain Enter) or "what byte sequence is my terminal sending for
Ctrl+Enter?" This is how the Ctrl+Enter = c-j fact was established.

### Config / Files

**HTTP 400 "No models provided" on first run.** `config.yaml` was saved
with a UTF-8 BOM (common when Windows apps write it). Re-save as UTF-8
without BOM. `hermes config edit` writes without BOM; manual edits in
Notepad are the usual culprit.

### `execute_code` / Sandbox

**WinError 10106** ("The requested service provider could not be loaded
or initialized") from the sandbox child process — it can't create an
`AF_INET` socket, so the loopback-TCP RPC fallback fails before
`connect()`. Root cause is usually **not** a broken Winsock LSP; it's
Hermes's own env scrubber dropping `SYSTEMROOT` / `WINDIR` / `COMSPEC`
from the child env. Python's `socket` module needs `SYSTEMROOT` to locate
`mswsock.dll`. Fixed via the `_WINDOWS_ESSENTIAL_ENV_VARS` allowlist in
`tools/code_execution_tool.py`. If you still hit it, echo `os.environ`
inside an `execute_code` block to confirm `SYSTEMROOT` is set. Full
diagnostic recipe in `references/execute-code-sandbox-env-windows.md`.

### Testing / Contributing

**`scripts/run_tests.sh` doesn't work as-is on Windows** — it looks for
POSIX venv layouts (`.venv/bin/activate`). The Hermes-installed venv at
`venv/Scripts/` has no pip or pytest either (stripped for install size).
Workaround: install `pytest + pytest-xdist + pyyaml` into a system Python
3.11 user site, then invoke pytest directly with `PYTHONPATH` set:

```bash
"/c/Program Files/Python311/python" -m pip install --user pytest pytest-xdist pyyaml
export PYTHONPATH="$(pwd)"
"/c/Program Files/Python311/python" -m pytest tests/foo/test_bar.py -v --tb=short -n 0
```

Use `-n 0`, not `-n 4` — `pyproject.toml`'s default `addopts` already
includes `-n`, and the wrapper's CI-parity guarantees don't apply off POSIX.

**POSIX-only tests need skip guards.** Common markers already in the codebase:
- Symlinks — elevated privileges on Windows
- `0o600` file modes — POSIX mode bits not enforced on NTFS by default
- `signal.SIGALRM` — Unix-only (see `tests/conftest.py::_enforce_test_timeout`)
- Winsock / Windows-specific regressions — `@pytest.mark.skipif(sys.platform != "win32", ...)`

Use the existing skip-pattern style (`sys.platform == "win32"` or
`sys.platform.startswith("win")`) to stay consistent with the rest of the
suite.

### Path / Filesystem

**Line endings.** Git may warn `LF will be replaced by CRLF the next time
Git touches it`. Cosmetic — the repo's `.gitattributes` normalizes. Don't
let editors auto-convert committed POSIX-newline files to CRLF.

**Forward slashes work almost everywhere.** `C:/Users/...` is accepted by
every Hermes tool and most Windows APIs. Prefer forward slashes in code
and logs — avoids shell-escaping backslashes in bash.

### Gateway CLI false positive "not running" on Chinese-username Windows

`hermes gateway status` may return "✗ Gateway is not running" even when the gateway IS running and actively processing messages. This happens because the CLI reads `~/.hermes/gateway.lock` (a PID file written by the gateway process), but on Chinese-username Windows, the lock file resolution gets confused by MSYS2 path encoding issues — the PID in the lock file may be stale or mismatched, so the status check falsely concludes the gateway is down.

Full reproduction transcript and evidence: `references/windows-gateway-status-false-negative.md`.

**Symptoms:**
- `hermes gateway status` → "✗ Gateway is not running"
- `hermes gateway stop` → "✗ No gateway running for this profile"
- But you CAN send and receive messages through Feishu/Telegram/etc. (the actual gateway process is alive)
- Gateway log (`~/.hermes/logs/gateway.log`) shows "✓ feishu connected" and ongoing message processing

**How to verify the gateway is actually running:**

1. **Check the gateway log** for connection success:
   ```
   grep -E "(✓ feishu connected|Gateway running with)" ~/.hermes/logs/gateway.log
   ```
   If you see these lines with timestamps close to now, the gateway is alive.

2. **Send a test message** through the platform — if you get a response, the gateway is working.

3. **Check running processes** via Windows Task Manager or `tasklist` (not via the bash terminal tool):
   ```
   tasklist /FI "IMAGENAME eq python.exe"
   ```
   Look for a Python process with significant memory usage (~150MB+), which is the gateway process.

**True negatives** (when the gateway is genuinely down): the log shows NO "✓ feishu connected" line or only has an old entry from hours ago, AND you can't get responses through the platform.

### Stripped venv (no pip)

The Hermes-installed venv at `~/.hermes/hermes-agent/.venv/Scripts/` on Windows is **stripped for install size** — no `pip`, no `setuptools`, no `ensurepip`. This affects end users trying to install gateway platform dependencies (e.g. `lark-oapi` for Feishu), not just contributors running tests.

If you need to install a Python package into the Hermes venv:

1. **Download get-pip.py** via Python's urllib (works even when `curl`/`wget` aren't available in the sandbox):
   ```python
   import urllib.request
   urllib.request.urlretrieve("https://bootstrap.pypa.io/get-pip.py", "get-pip.py")
   ```

2. **Install pip** using the venv's python.exe directly (long timeout — download is ~1.8 MB over sometimes-slow connections):
   ```
   C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe get-pip.py --no-setuptools --no-wheel
   ```
   The `--no-setuptools --no-wheel` flags keep the install minimal — you only need pip.

3. **Install your package** using the freshly-installed pip:
   ```
   C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe -m pip install lark-oapi
   ```

4. **Restart the gateway** (`hermes gateway restart`) so the new package is imported on startup.

**Important:**
- Do NOT install packages with the system Python — they go to the wrong site-packages. Always target the venv Python at `~/.hermes/hermes-agent/.venv/Scripts/python.exe`.
- The `execute_code` sandbox has limited network connectivity (can reach API endpoints via `urllib`, but `git clone` and direct HTTPS downloads often fail). Prefer `urllib.urlretrieve` for downloads inside the sandbox.
- This does NOT apply to Linux/macOS — on those platforms the venv includes pip in the standard `pip install -e .` development layout.

### WSL2 terminal backend (terminal runs inside WSL2, not git-bash)

On some Windows setups, the `terminal` tool connects to **WSL2** (Linux) rather than git-bash/MSYS2. This creates several quirks:

**Impact (escalated 2026-06-19):** This is NOT "harmless stderr noise." Cumulative delays (2-3s per tool call × many turns) can completely freeze the CLI — user cannot type, has to force-close twice in a single session. See `references/wsl2-terminal-snap-cwd-diagnosis.md` for full diagnosis.

**Symptom that triggers this diagnosis:** Any terminal/read_file tool output shows:
```
/bin/bash: line 5: C:/Users/.../hermes-snap-<hash>.sh: No such file or directory
```

**Quick fix (temporary):** `/reset` starts a fresh session with a clean terminal context. This clears the accumulated stale file references and restores normal responsiveness. However, the C:/ path mismatch is inherent to the Hermes WSL2 setup — the problem WILL re-emerge as the session accumulates tool calls. There is NO configuration workaround.

**Verified dead ends (DO NOT try — none fix the root cause):**
- ❌ `rm -rf /mnt/c/Users/Amos/.hermes/cache/terminal/` — stale paths are baked into the running process
- ❌ Creating stub files at `/mnt/c/...` — bash `source` builtin CANNOT resolve `C:/...` paths during init (confirmed 2026-06-19)
- ❌ `persistent_shell: false` — has NO effect
- ❌ `auto_source_bashrc: false` — has NO effect
- ❌ `/reset` alone — gives a clean terminal context temporarily but C:/ path format re-emerges on first terminal() call

**CRITICAL PITFALL — "/reset fixes it" is a dangerous half-truth:** `/reset` gives you a clean terminal context (no stale file references FROM THE PREVIOUS crashed session), so the first few turns feel snappy. But Hermes immediately creates new snap/cwd files using the same `C:/...` path format, so the problem recurs within the same session. The root cause is in Hermes source (`tools/environments/local.py` — `get_temp_dir()` returns `C:/...` but WSL2 bash cannot `source` those paths). The only permanent fix is patching that code to detect WSL2 and emit `/mnt/c/...` paths instead.

**Proven fix (2026-06-19):** Patch `get_temp_dir()` in `tools/environments/local.py` to detect when bash is the WSL launcher (i.e. `_find_bash()` returns `C:\Windows\System32\bash.exe` or `WindowsApps\bash.exe`) and convert the temp dir from `C:/Users/...` to `/mnt/c/Users/...` format. The key insight: `_find_bash()` on Windows with WSL2 installed returns `C:\Windows\System32\bash.exe` (PE32+ WSL launcher, NOT Git Bash). This .exe launches WSL2's `/usr/bin/bash` internally, and WSL2's bash cannot `source C:/...` paths during init. The fix:

```python
# In get_temp_dir(), before the return, add:
path = str(cache_dir).replace("\\\\", "/")
_bash = _find_bash()
_bash_lower = _bash.lower() if _bash else ""
if "\\\\windows\\\\system32\\\\bash.exe" in _bash_lower or "\\\\microsoft\\\\windowsapps\\\\bash.exe" in _bash_lower:
    import re
    path = re.sub(r'^([A-Za-z]):/', lambda m: f'/mnt/{m.group(1).lower()}/', path)
return path
```

This fix was verified with dual-agent review — Agent B correctly caught that a naive `.exe`-suffix check is dead code on Windows (all `_find_bash()` returns end in `.exe`). The correct detection is path-content-based: look for `System32\bash.exe` or `WindowsApps\bash.exe`. After patching, `/reset` is required for the new code to load.

**PITFALL for editing Hermes source files:** The `patch` tool may corrupt files when writing to WSL2-mounted `C:\` paths (CRLF vs LF mismatch, plus bash error lines can leak into the file). Use `execute_code` (Python on Windows host) instead — read via `open(path, 'r')`, modify, write via `open(path, 'w')`. Verify syntax after edit with `py_compile.compile(path)`. See `references/wsl2-terminal-snap-cwd-diagnosis.md` for the full diagnosis and fix transcript.

**`execute_code` sandbox runs on the Windows host, not in WSL2:**\nThis is the most confusing WSL2 quirk. The `terminal` tool runs inside your WSL2 distro (Linux), but the `execute_code` sandbox spawns a Python process on the **Windows host**. This means:\n\n- **From `terminal()`** → use `/mnt/c/Users/Amos/...` for Windows files\n- **From `execute_code`** → `/mnt/c/` paths do NOT exist. Use `C:\\Users\\Amos\\...` or `C:/Users/Amos/...` (forward slashes work)\n- **From `patch` tool** → depends on the path format you pass; `/mnt/c/` paths may also fail with \"Post-write verification failed\" because the patch tool's internal verification normalizes paths differently\n\n**Safe workflow for editing config.yaml from WSL2:**\n1. Backup: `cp /mnt/c/Users/Amos/.hermes/config.yaml /mnt/c/Users/Amos/.hermes/config.yaml.bak.$(date +%Y%m%d_%H%M%S)` (runs in terminal → WSL2, /mnt/c/ works)\n2. Edit: use `execute_code` with Windows native path (`C:\\Users\\Amos\\.hermes\\config.yaml`) — NOT `/mnt/c/` path\n3. Verify: use `read_file` with `/mnt/c/Users/Amos/.hermes/config.yaml` (read_file goes through WSL2 filesystem)\n\n```python\n# execute_code snippet for editing config from WSL2:\nconfig_path = \"C:\\\\Users\\\\Amos\\\\.hermes\\\\config.yaml\"\nwith open(config_path, 'r', encoding='utf-8') as f:\n    content = f.read()\ncontent = content.replace('old: value', 'new: value')\nwith open(config_path, 'w', encoding='utf-8') as f:\n    f.write(content)\n```\n\n**Diagnosing the backend:**\nRun `uname -a` to confirm WSL2 vs git-bash vs native Windows. WSL2 shows `microsoft-standard-WSL2` in the kernel version string.

### Gateway background vs foreground mode

`hermes gateway start` launches the gateway as a **background process** (daemon). `hermes gateway run` launches it **foreground** (attached to the terminal, shows logs live).

If you run `hermes gateway start` first, then try `hermes gateway run`, you'll get:
```
ERROR gateway.run: Gateway runtime lock is already held by another instance. Exiting.
```
This is expected — the lock file prevents duplicate gateway instances. You have two options:
- **Keep it running in background** — it's already alive, just check `hermes gateway status` or the logs.
- **Switch to foreground** — stop the background one first: `hermes gateway stop && hermes gateway run`.

## Troubleshooting

### Voice not working
1. Check `stt.enabled: true` in config.yaml
2. Verify provider: `pip install faster-whisper` or set API key
3. In gateway: `/restart`. In CLI: exit and relaunch.

### Tool not available
1. `hermes tools` — check if toolset is enabled for your platform
2. Some tools need env vars (check `.env`)
3. `/reset` after enabling tools

### Model/provider issues
1. `hermes doctor` — check config and dependencies
2. `hermes login` — re-authenticate OAuth providers
3. Check `.env` has the right API key
4. **Copilot 403**: `gh auth login` tokens do NOT work for Copilot API. You must use the Copilot-specific OAuth device code flow via `hermes model` → GitHub Copilot.

### Model switch failure diagnosis

**Scenario: User says "/model XXX 没成功" or "切换了但没回应". Key diagnostic signals:**

- **"切换时候都在"** — models were visible in the picker, suggesting providers/models are configured correctly, but the switch itself failed silently (no response, error, or wrong output). This means the config is likely fine; the problem is at the API level (credentials, endpoint, rate limit) or session level (switch didn't propagate to the current conversation).

- **"/model 显示 xai/openrouter 但没配 key"** — even after removing API keys from `.env` and removing provider entries from `config.yaml`, `models_dev_cache.json` (a development artifact) caches 140+ providers including xai and OpenRouter. The `/model` picker reads from this cache before the filtered `config.yaml → model_catalog.providers` list. Resolution: either set `model_catalog.enabled: false` in config.yaml or delete the `~/.hermes/models_dev_cache.json` file and the `~/.hermes/cache/model_catalog.json` cache.

**PITFALL: models_dev_cache.json is NOT documented in the Hermes user guide.** It's a development artifact from the AI SDK provider discovery that shouldn't be in user config. If it exists at `~/.hermes/models_dev_cache.json`, the `/model` picker uses it instead of the config's `model_catalog.providers` filter. Delete it to restore correct filter behavior. Full diagnostic transcript: `references/model-catalog-provider-visibility.md`.

- **System note says "model was just switched" but user disagrees** — the system note records the attempted switch, NOT whether it actually succeeded. Never assume the switch completed. Always ask: "切换后是什么现象？报错、没反应、还是回复内容不对？"

**Important distinction: "current model" vs "available models in picker"**
- `/config` or session header shows what model is currently running (the one actually answering)
- `hermes model` (or `/model` interactive picker) shows what models are *available to select* — this can include providers that are NOT configured (it's Hermes' default UI behavior to list all known providers)
- A provider showing in the picker ≠ it's configured and working
- `model.default` in config.yaml only sets the startup default, does NOT control picker contents
- For the source of truth on what's actually available: run `hermes model` in terminal, don't just read config.yaml

**Diagnostic protocol (DO NOT jump to editing config.yaml):**

1. **Ask what specifically happened** — "没成功具体是什么现象？
   - 切换命令报错了？
   - 模型没回复/超时了？
   - 回复了但内容不对/乱码？
   - 只在这个会话里不行，还是新会话也不行？"

2. **Verify the current running model** — use `/config` or the session header to confirm what model/provider the session is actually using. The system note and the actual running model can diverge.

3. **Distinguish session-level vs config-level fixes:**
   - If the switch failed mid-session → `/reset` starts a fresh session with the currently-configured model. This is the fastest fix.
   - If the switch failed because of expired/invalid credentials → check `.env` for the provider's API key.
   - If the switch failed because config.yaml is wrong → only NOW consider editing config.yaml, and always suggest the change first before touching files.

4. **CRITICAL PITFALL: Do NOT silently change config.yaml when user says "切换没成功".** Config changes do NOT take effect in the current running session. If you edit config.yaml without warning, the user's current session stays broken AND they don't know why. Always:
   - First suggest `/reset` to reload the current config
   - If `/reset` reveals a config problem (model name wrong, provider missing), THEN propose a config edit
   - Always tell the user what you're changing and why before doing it
   - Always mention that config changes need a new session to take effect

### Changes not taking effect
- **Tools/skills:** `/reset` starts a new session with updated toolset
- **Config changes:** In gateway: `/restart`. In CLI: exit and relaunch.
- **Code changes:** Restart the CLI or gateway process

### CRITICAL PITFALL: Do NOT write `read_file` output back to disk

`read_file` returns content with **line-number prefixes** baked into each line (e.g., `   236|  memory_char_limit: 4400`). These are display formatting, not actual file content. Writing the output directly with `write_file` will corrupt the file by embedding line numbers into the content.

**Safe approaches for modifying config.yaml:**

1. **Use `hermes config set section.key value`** — the CLI handles formatting correctly (requires running Hermes on the host).
2. **Use `terminal` with `cat` + `sed`** for single-line changes:
   ```bash
   sed -i 's/memory_char_limit: 2200/memory_char_limit: 4400/' ~/.hermes/config.yaml
   ```
3. **Use `execute_code` (Python) to read+modify+write** — read via `open()`, not `read_file`:
   ```python
   with open('/path/to/config.yaml') as f: content = f.read()
   content = content.replace('old: value', 'new: value')
   with open('/path/to/config.yaml', 'w') as f: f.write(content)
   ```
4. **If you DID corrupt a file**, recover by stripping the line-number prefix:
   ```python
   import re
   content = open('/path/to/config.yaml').read()
   clean = '\n'.join(re.sub(r'^\s*\d+\|', '', line) for line in content.split('\n'))
   open('/path/to/config.yaml', 'w').write(clean)
   ```

**Note:** The `patch` tool also operates on display-formatted content. When patching a file read via `read_file`, provide the `old_string` including the line-number prefix exactly as shown in `read_file` output, OR use the terminal tool to read the raw file first.

### Skills not showing
1. `hermes skills list` — verify installed
2. `hermes skills config` — check platform enablement
3. Load explicitly: `/skill name` or `hermes -s name`

### Gateway config "Failed to process config.yaml" error

Gateway log shows:
```
WARNING gateway.config: Failed to process config.yaml — falling back to .env / gateway.json values.
ScannerError: mapping values are not allowed here in line 435, column 18
```

This is a broad exception catch in `gateway/config.py:1052` (`load_gateway_config`). The error occurs when PyYAML's `safe_load()` finds invalid content in config.yaml — typically trailing garbage lines (partial writes, corrupted blank lines with invisible characters). The main agent config parser (`hermes_cli/config.py`) uses a different code path and may parse the file fine even when the gateway config reader fails.

**Fix:** Delete the last 2-3 lines of config.yaml (the problematic trailing content) or restore from a known-good backup. If the problem repeats, it's likely something (model switch, cron job, parallel process) writing to config.yaml mid-operation.
Check logs first:
```bash
grep -i "failed to send\|error\|warning\|No adapter" ~/.hermes/logs/gateway.log | tail -20
```

Common gateway problems:
- **Gateway dies on SSH logout**: Enable linger: `sudo loginctl enable-linger $USER`
- **Gateway dies on WSL2 close**: WSL2 requires `systemd=true` in `/etc/wsl.conf` for systemd services to work. Without it, gateway falls back to `nohup` (dies when session closes).
- **Gateway crash loop**: Reset the failed state: `systemctl --user reset-failed hermes-gateway`
- **`hermes gateway status` says "not running" but gateway is actually alive**: This is a known false negative on Windows with Chinese-username home directories. The lock file PID check fails due to MSYS2 path encoding. Verify via gateway.log instead — see Windows-Specific Quirks → Gateway CLI false positive.

- **Gateway connects, processes one message, then goes silent (no response on platform):**
  The gateway may start, connect to the platform (e.g. "✓ feishu connected"), handle one message, then crash silently with no traceback or exit log. This looks like "won't start" from the user's perspective because there's never a response.

  **Diagnosis — check for these signs of silent death:**
  1. **Log staleness**: Check file modification timestamps:
     ```bash
     stat --format='%y %n' ~/.hermes/logs/gateway.log ~/.hermes/logs/agent.log
     ```
     If the last modified time is >2 minutes ago and no new session started, the process is dead.
  2. **Missing heartbeat**: The gateway logs "Cron ticker started (interval=60s)" and "kanban dispatcher: embedded in gateway" at startup. If those are the last entries and no more appear, the gateway died shortly after startup.
  3. **Check gateway-exit-diag.log** for exit records (look for `asyncio.run.returned` with `success: false` or `gateway.exit_nonzero`). Note: severe crashes (SIGKILL, unhandled native crash) may not write an exit record.
  4. **Session activity in agent.log**: The last API call completing without a subsequent "response ready" log in gateway.log suggests the crash happened in session finalization.
  5. **Gateway.lock / gateway_state.json stale PID**: The lock file may still reference an old PID from a previous run, even though a newer process (with a different PID) started and crashed. This is especially common on Windows where the lock file isn't cleaned up after a crash.

  **Resolution:** `hermes gateway restart` (or if the lock file is stale: use Task Manager to confirm no python.exe is running, then `hermes gateway start`).
  
  If the crash reproduces reliably on every incoming message, the issue is likely in session processing (large context, a tool that crashes, or a provider API error that isn't caught). Try starting the gateway in foreground mode to see the crash live: `hermes gateway run` (stops background first if needed: `hermes gateway stop && hermes gateway run`).

  Full diagnostic walkthrough with real transcript: `references/gateway-silent-crash-diagnosis.md`

- **Feishu/Lark gateway not connecting (`No adapter available for feishu`):**
  1. Check `.env` has `FEISHU_APP_ID` and `FEISHU_APP_SECRET` set
  2. The `lark-oapi` Python package is required — Hermes's bundled venv does NOT include it. Install it:
     ```bash
     python -m pip install lark-oapi
     # On Windows with stripped venv (no pip), see Windows-Specific Quirks → Stripped venv
     ```
  3. Check user authorization: `FEISHU_ALLOW_ALL_USERS=false` with empty `FEISHU_ALLOWED_USERS=` means no one can use the bot. Either set `FEISHU_ALLOW_ALL_USERS=true` or put your Feishu user ID in `FEISHU_ALLOWED_USERS`.
  4. Restart gateway after installing dependencies or changing `.env`: `hermes gateway restart`
  5. Verify: `hermes gateway status` should show feishu in the active platforms list

### Platform-specific issues
- **Discord bot silent**: Must enable **Message Content Intent** in Bot → Privileged Gateway Intents.
- **Slack bot only works in DMs**: Must subscribe to `message.channels` event. Without it, the bot ignores public channels.
- **Windows-specific issues** (`Alt+Enter` newline, WinError 10106, UTF-8 BOM config, test suite, line endings): see the dedicated **Windows-Specific Quirks** section above.

### Env bridge false positive: "mapping values are not allowed here"

**Symptom:** At startup, Hermes logs:
```
Warning: Failed to load config: mapping values are not allowed here
  in config.yaml, line 435, column 18
Warning: config.yaml → env bridge failed: ScannerError
Gateway will fall back to .env values, which may not match your current config.yaml.
```

**Reality: often a false positive.** The env bridge component uses a different code path that has line-counting issues with Windows CRLF line endings. The config.yaml itself is valid — `hermes doctor`, `hermes config check`, `PyYAML.safe_load`, and `ruamel.yaml` all pass.

**Do NOT panic and edit config.yaml.** Instead:
1. Run `hermes doctor` — if it shows "Config version up to date", the config is fine
2. Run `hermes config check` — should show green
3. The warning is cosmetic; gateway falls back to .env values, which works fine if your env vars are set

**CRITICAL DIAGNOSTIC PITFALL: Ask if the user already fixed it.** The user may have already deleted corrupt trailing lines before telling you about the problem. If you find the file is clean, ask "Did you already fix something before this?" before concluding the error never existed. (Real case 2026-06-18: user deleted last 2 lines to resolve the ScannerError, then I analyzed the clean file and falsely claimed the file was never broken.)

Full diagnostic transcript: `references/env-bridge-false-positive-diagnosis.md`.

### Auxiliary models not working
If `auxiliary` tasks (vision, compression, session_search) fail silently, the `auto` provider can't find a backend. Either set `OPENROUTER_API_KEY` or `GOOGLE_API_KEY`, or explicitly configure each auxiliary task's provider:
```bash
hermes config set auxiliary.vision.provider <your_provider>
hermes config set auxiliary.vision.model <model_name>
```

### Checking version and upgrading

**Goal:** Determine the installed Hermes version, check if a newer version exists, and upgrade.

**Step 1 — Check current version:**
```bash
hermes --version
```
If the `hermes` command isn't in PATH in the current terminal (common on Windows with git-bash/WSL2), find it:
```bash
where hermes  # Windows — shows full path to hermes.exe
```
Then run directly:
```bash
"C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\hermes.exe" --version
```

**Step 2 — Check for newer versions:**
- **Git install** (has `~/.hermes/hermes-agent/.git`): `hermes update --check`
- **Pip install:** `python -m pip index versions hermes-agent` (shows installed + latest)
- **GitHub releases:** `curl -s https://api.github.com/repos/NousResearch/hermes-agent/releases/latest`

**Step 3 — Upgrade:**
- **Git install:** `hermes update` (pulls latest + reinstalls deps)
- **Pip install:** use the Hermes venv's pip (not system pip):
  ```bash
  "C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe" -m pip install --upgrade hermes-agent
  ```

**Step 4 — After upgrade:** start a new session. Config migration may be required: `hermes config migrate`.

**Windows tip:** If the terminal tool returns garbled output (WSL2 "Stopped" state), run these commands via `execute_code` (Windows host Python) instead. `hermes.exe` is a native Windows binary and cannot run inside WSL2.

---

## Where to Find Things

| Looking for... | Location |
|----------------|----------|
| Config options | `hermes config edit` or [Configuration docs](https://hermes-agent.nousresearch.com/docs/user-guide/configuration) |
| Available tools | `hermes tools list` or [Tools reference](https://hermes-agent.nousresearch.com/docs/reference/tools-reference) |
| Slash commands | `/help` in session or [Slash commands reference](https://hermes-agent.nousresearch.com/docs/reference/slash-commands) |
| Skills catalog | `hermes skills browse` or [Skills catalog](https://hermes-agent.nousresearch.com/docs/reference/skills-catalog) |
| Provider setup | `hermes model` or [Providers guide](https://hermes-agent.nousresearch.com/docs/integrations/providers) |
| Platform setup | `hermes gateway setup` or [Messaging docs](https://hermes-agent.nousresearch.com/docs/user-guide/messaging/) |
| MCP servers | `hermes mcp list` or [MCP guide](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp) |
| Profiles | `hermes profile list` or [Profiles docs](https://hermes-agent.nousresearch.com/docs/user-guide/profiles) |
| Cron jobs | `hermes cron list` or [Cron docs](https://hermes-agent.nousresearch.com/docs/user-guide/features/cron) |
| Memory | `hermes memory status` or [Memory docs](https://hermes-agent.nousresearch.com/docs/user-guide/features/memory) |
| Env variables | `hermes config env-path` or [Env vars reference](https://hermes-agent.nousresearch.com/docs/reference/environment-variables) |
| CLI commands | `hermes --help` or [CLI reference](https://hermes-agent.nousresearch.com/docs/reference/cli-commands) |
| Gateway logs | `~/.hermes/logs/gateway.log` |
| Session files | `~/.hermes/sessions/` or `hermes sessions browse` |
| Source code | `~/.hermes/hermes-agent/` |

---

## Contributor Quick Reference

For occasional contributors and PR authors. Full developer docs: https://hermes-agent.nousresearch.com/docs/developer-guide/

### Project Layout

```
hermes-agent/
├── run_agent.py          # AIAgent — core conversation loop
├── model_tools.py        # Tool discovery and dispatch
├── toolsets.py           # Toolset definitions
├── cli.py                # Interactive CLI (HermesCLI)
├── hermes_state.py       # SQLite session store
├── agent/                # Prompt builder, context compression, memory, model routing, credential pooling, skill dispatch
├── hermes_cli/           # CLI subcommands, config, setup, commands
│   ├── commands.py       # Slash command registry (CommandDef)
│   ├── config.py         # DEFAULT_CONFIG, env var definitions
│   └── main.py           # CLI entry point and argparse
├── tools/                # One file per tool
│   └── registry.py       # Central tool registry
├── gateway/              # Messaging gateway
│   └── platforms/        # Platform adapters (telegram, discord, etc.)
├── cron/                 # Job scheduler
├── tests/                # ~3000 pytest tests
└── website/              # Docusaurus docs site
```

Config: `~/.hermes/config.yaml` (settings), `~/.hermes/.env` (API keys).

### Adding a Tool (3 files)

**1. Create `tools/your_tool.py`:**
```python
import json, os
from tools.registry import registry

def check_requirements() -> bool:
    return bool(os.getenv("EXAMPLE_API_KEY"))

def example_tool(param: str, task_id: str = None) -> str:
    return json.dumps({"success": True, "data": "..."})

registry.register(
    name="example_tool",
    toolset="example",
    schema={"name": "example_tool", "description": "...", "parameters": {...}},
    handler=lambda args, **kw: example_tool(
        param=args.get("param", ""), task_id=kw.get("task_id")),
    check_fn=check_requirements,
    requires_env=["EXAMPLE_API_KEY"],
)
```

**2. Add to `toolsets.py`** → `_HERMES_CORE_TOOLS` list.

Auto-discovery: any `tools/*.py` file with a top-level `registry.register()` call is imported automatically — no manual list needed.

All handlers must return JSON strings. Use `get_hermes_home()` for paths, never hardcode `~/.hermes`.

### Adding a Slash Command

1. Add `CommandDef` to `COMMAND_REGISTRY` in `hermes_cli/commands.py`
2. Add handler in `cli.py` → `process_command()`
3. (Optional) Add gateway handler in `gateway/run.py`

All consumers (help text, autocomplete, Telegram menu, Slack mapping) derive from the central registry automatically.

### Agent Loop (High Level)

```
run_conversation():
  1. Build system prompt
  2. Loop while iterations < max:
     a. Call LLM (OpenAI-format messages + tool schemas)
     b. If tool_calls → dispatch each via handle_function_call() → append results → continue
     c. If text response → return
  3. Context compression triggers automatically near token limit
```

### Testing

```bash
python -m pytest tests/ -o 'addopts=' -q   # Full suite
python -m pytest tests/tools/ -q            # Specific area
```

- Tests auto-redirect `HERMES_HOME` to temp dirs — never touch real `~/.hermes/`
- Run full suite before pushing any change
- Use `-o 'addopts='` to clear any baked-in pytest flags

**Windows contributors:** `scripts/run_tests.sh` currently looks for POSIX venvs (`.venv/bin/activate` / `venv/bin/activate`) and will error out on Windows where the layout is `venv/Scripts/activate` + `python.exe`. The Hermes-installed venv at `venv/Scripts/` also has no `pip` or `pytest` — it's stripped for end-user install size. Workaround: install pytest + pytest-xdist + pyyaml into a system Python 3.11 user site (`/c/Program Files/Python311/python -m pip install --user pytest pytest-xdist pyyaml`), then run tests directly:

```bash
export PYTHONPATH="$(pwd)"
"/c/Program Files/Python311/python" -m pytest tests/tools/test_foo.py -v --tb=short -n 0
```

Use `-n 0` (not `-n 4`) because `pyproject.toml`'s default `addopts` already includes `-n`, and the wrapper's CI-parity story doesn't apply off-POSIX.

**Cross-platform test guards:** tests that use POSIX-only syscalls need a skip marker. Common ones already in the codebase:
- Symlink creation → `@pytest.mark.skipif(sys.platform == "win32", reason="Symlinks require elevated privileges on Windows")` (see `tests/cron/test_cron_script.py`)
- POSIX file modes (0o600, etc.) → `@pytest.mark.skipif(sys.platform.startswith("win"), reason="POSIX mode bits not enforced on Windows")` (see `tests/hermes_cli/test_auth_toctou_file_modes.py`)
- `signal.SIGALRM` → Unix-only (see `tests/conftest.py::_enforce_test_timeout`)
- Live Winsock / Windows-specific regression tests → `@pytest.mark.skipif(sys.platform != "win32", reason="Windows-specific regression")`

**Monkeypatching `sys.platform` is not enough** when the code under test also calls `platform.system()` / `platform.release()` / `platform.mac_ver()`. Those functions re-read the real OS independently, so a test that sets `sys.platform = "linux"` on a Windows runner will still see `platform.system() == "Windows"` and route through the Windows branch. Patch all three together:

```python
monkeypatch.setattr(sys, "platform", "linux")
monkeypatch.setattr(platform, "system", lambda: "Linux")
monkeypatch.setattr(platform, "release", lambda: "6.8.0-generic")
```

See `tests/agent/test_prompt_builder.py::TestEnvironmentHints` for a worked example.

### Extending the system prompt's execution-environment block

Factual guidance about the host OS, user home, cwd, terminal backend, and shell (bash vs. PowerShell on Windows) is emitted from `agent/prompt_builder.py::build_environment_hints()`. This is also where the WSL hint and per-backend probe logic live. The convention:

- **Local terminal backend** → emit host info (OS, `$HOME`, cwd) + Windows-specific notes (hostname ≠ username, `terminal` uses bash not PowerShell).
- **Remote terminal backend** (anything in `_REMOTE_TERMINAL_BACKENDS`: `docker, singularity, modal, daytona, ssh, vercel_sandbox, managed_modal`) → **suppress** host info entirely and describe only the backend. A live `uname`/`whoami`/`pwd` probe runs inside the backend via `tools.environments.get_environment(...).execute(...)`, cached per process in `_BACKEND_PROBE_CACHE`, with a static fallback if the probe times out.
- **Key fact for prompt authoring:** when `TERMINAL_ENV != "local"`, *every* file tool (`read_file`, `write_file`, `patch`, `search_files`) runs inside the backend container, not on the host. The system prompt must never describe the host in that case — the agent can't touch it.

Full design notes, the exact emitted strings, and testing pitfalls:
`references/prompt-builder-environment-hints.md`.

**Refactor-safety pattern (POSIX-equivalence guard):** when you extract inline logic into a helper that adds Windows/platform-specific behavior, keep a `_legacy_<name>` oracle function in the test file that's a verbatim copy of the old code, then parametrize-diff against it. Example: `tests/tools/test_code_execution_windows_env.py::TestPosixEquivalence`. This locks in the invariant that POSIX behavior is bit-for-bit identical and makes any future drift fail loudly with a clear diff.

### Commit Conventions

```
type: concise subject line

Optional body.
```

Types: `fix:`, `feat:`, `refactor:`, `docs:`, `chore:`

### Key Rules

- **Never break prompt caching** — don't change context, tools, or system prompt mid-conversation
- **Message role alternation** — never two assistant or two user messages in a row
- Use `get_hermes_home()` from `hermes_constants` for all paths (profile-safe)
- Config values go in `config.yaml`, secrets go in `.env`
- New tools need a `check_fn` so they only appear when requirements are met
