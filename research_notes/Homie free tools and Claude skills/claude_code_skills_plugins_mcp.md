# Claude Code skills, plugins, MCP servers and built-in features for a FastAPI + SQLite + vanilla-JS PWA + Ollama project (state as of 30 November 2026)

> Method note. Every command in a code block was copied from the README or docs page linked beside it, fetched on 30 Nov 2026 (raw GitHub files and the Markdown renderings of code.claude.com/docs pages). "TEMPLATE INSTANCE" means the officially documented command pattern with a plugin name filled in; the plugin name was confirmed in the marketplace manifest the same day. "UNVERIFIED" means no primary source confirmed it. Licence, star counts and last-push dates come from the GitHub REST API on 30 Nov 2026 and are cited to the repository page. "Local observation" bullets describe the developer's machine, have no URL, and are kept in the Inferences blocks.

## 1. Official documentation on skills, plugins and marketplaces, and terminal CLI versus VS Code differences

### Takeaway
A skill is a folder with a `SKILL.md` whose body loads only when used; skills live at user level (`~/.claude/skills/`), project level (`.claude/skills/`) or inside plugins (namespaced `/plugin:skill`), and old custom slash commands have been merged into skills. A plugin is an installable bundle of skills, agents, hooks and MCP/LSP servers fetched from a marketplace (a git repo with `.claude-plugin/marketplace.json`); the install commands are `/plugin marketplace add <owner>/<repo>` then `/plugin install <plugin>@<marketplace>` (shell: `claude plugin ...`), and the VS Code extension does the same job through a `/plugins` dialog that shares settings with the CLI.

### Cited Findings

**What a skill is**
- "Skills extend what Claude can do. Create a `SKILL.md` file with instructions, and Claude adds it to its toolkit. Claude uses skills when relevant, or you can invoke one directly with `/skill-name`." A skill's "body loads only when it's used, so long reference material costs almost nothing until you need it." — [Skills docs](https://code.claude.com/docs/en/skills)
- Every skill needs a `SKILL.md` with YAML frontmatter (the `description` tells Claude when to use it) plus Markdown instructions; the directory name (or frontmatter `name`) becomes the command. — [Skills docs](https://code.claude.com/docs/en/skills)
- For model-invocable skills, only names and descriptions are in context every request; full content loads on use. `disable-model-invocation: true` makes a skill user-only and removes even the description from context; `user-invocable: false` makes it Claude-only. — [Extend Claude Code](https://code.claude.com/docs/en/features-overview), [Skills docs](https://code.claude.com/docs/en/skills)
- Claude Code skills follow the Agent Skills open standard (agentskills.io) and add invocation control, subagent execution (`context: fork`) and dynamic context injection. — [Skills docs](https://code.claude.com/docs/en/skills)
- "Custom commands have been merged into skills. Your existing `.claude/commands/` files keep working." The docs say "Prefer a skill for new work, since skills also support supporting files"; when a skill and a command file share a name, the skill wins. — [Skills docs](https://code.claude.com/docs/en/skills)

**Where skills live** — [Skills docs](https://code.claude.com/docs/en/skills)

| Location | Path | Loads in |
| :- | :- | :- |
| Personal (user level) | `~/.claude/skills/<skill-name>/SKILL.md` | All your projects on this machine |
| Project | `.claude/skills/<skill-name>/SKILL.md` | Sessions in this repository; commit it to share |
| Nested | `<subdir>/.claude/skills/<skill-name>/SKILL.md` | Loads once Claude works on files in that subdirectory |
| Plugin | `<plugin>/skills/<skill-name>/SKILL.md` | Wherever the plugin is enabled, as `/plugin-name:skill-name` |
| Enterprise | `.claude/skills/...` in the managed settings directory | All users the organisation deploys to |
| Additional directory | `.claude/skills/...` in a directory passed with `--add-dir` | That session |
| claude.ai account | Skills enabled for the account (includes Anthropic's built-in `pdf`, `xlsx`), stored under `~/.claude/skills/synced/` | Cowork, cloud and signed-in terminal sessions |

- Name clashes: enterprise beats personal, personal beats project; plugin skills are namespaced so both load. — [Skills docs](https://code.claude.com/docs/en/skills)

**Built-in commands and bundled skills (no install needed)**
- Bundled skills include `/doctor`, `/code-review`, `/batch`, `/debug`, `/loop`, `/claude-api`; `/run`, `/verify` and `/run-skill-generator` launch and check the running app ("`/run` and `/verify` work without setup"). — [Skills docs](https://code.claude.com/docs/en/skills)
- `/code-review` reviews the current diff (or a PR, branch or path) for correctness bugs and takes `--fix`; `/security-review` analyses the branch's changes for vulnerabilities and "needs an `origin` remote"; `/simplify` runs four parallel review agents for cleanup; `/init` generates a starting `CLAUDE.md`; `/plan`, `/goal`, `/context [all]`, `/memory`, `/hooks`, `/mcp`, `/plugin`, `/permissions` and `/sandbox` are built in. — [Commands reference](https://code.claude.com/docs/en/commands)

**What a plugin is and what it costs**
- "A Claude Code plugin is a directory of skills, agents, hooks, MCP servers, or other components that Claude Code installs and loads as one unit." The manifest is `.claude-plugin/plugin.json`. — [Plugins overview](https://code.claude.com/docs/en/plugins/overview)
- "Skills, subagents, hooks, and MCP servers all work on their own, without a plugin... Use a plugin when you want several skills, subagents, hooks, or MCP servers packaged as one unit." — [Plugins overview](https://code.claude.com/docs/en/plugins/overview)
- "An enabled plugin is part of every session, not only the sessions where you use it": names and descriptions of its model-invocable skills, agents and commands are in context every turn, its MCP servers run alongside each session, and "what the plugin runs, it runs as you." — [Plugins overview](https://code.claude.com/docs/en/plugins/overview)
- Cost is visible before and after install: the `/plugin` details pane shows a "Context cost" section (`Every turn:` and `When invoked:`) for official-marketplace plugins, highlighted when the always-on figure is 2,000 tokens or more; `claude plugin details <name>` prints an `Always-on` token line; the Installed tab has a "Not used recently" group. — [Measure plugin cost](https://code.claude.com/docs/en/plugins/measure), [Install and manage plugins](https://code.claude.com/docs/en/plugins/install)

**How marketplaces work**
- "A marketplace is a repository or directory with a `.claude-plugin/marketplace.json` file that lists plugins and where to fetch each one. It's a catalog, not a hosted store." — [Plugins overview](https://code.claude.com/docs/en/plugins/overview)
- Anthropic publishes two general marketplaces, official (`claude-plugins-official`, repo `anthropics/claude-plugins-official`) and community (`claude-community`, repo `anthropics/claude-plugins-community`), plus topic-specific ones such as `anthropics/skills` and `anthropics/knowledge-work-plugins`. — [Anthropic's marketplaces](https://code.claude.com/docs/en/plugins/anthropic-marketplaces)
- "Claude Code adds Anthropic's official marketplace for you the first time you start an interactive terminal session"; the community marketplace must be added by hand; "Anthropic doesn't review third-party marketplaces." — [Install and manage plugins](https://code.claude.com/docs/en/plugins/install), [Anthropic's marketplaces](https://code.claude.com/docs/en/plugins/anthropic-marketplaces)
- The older `claude-code-plugins` marketplace in `anthropics/claude-code` is deprecated; the docs say to "skip any tutorial step that runs `/plugin marketplace add anthropics/claude-code`". — [Anthropic's marketplaces](https://code.claude.com/docs/en/plugins/anthropic-marketplaces)

**Exact commands** — all from [Install and manage plugins](https://code.claude.com/docs/en/plugins/install)

Inside a Claude Code session:
```text
/plugin marketplace add anthropics/claude-plugins-official
/plugin install commit-commands@claude-plugins-official
```
From the shell (no session needed):
```bash
claude plugin marketplace add anthropics/claude-plugins-official
claude plugin install formatter@your-org --scope project
```
- General forms: `/plugin install <plugin>@<marketplace>` in a session, `claude plugin install <plugin>@<marketplace>` in the shell. Shell installs default to user scope; `--scope project` or `--scope local` changes it. — [Install and manage plugins](https://code.claude.com/docs/en/plugins/install)
- In a session, `/plugin install` "doesn't install right away: it opens the `/plugin` panel on that plugin's details so you can review it and choose a scope first." — [Install and manage plugins](https://code.claude.com/docs/en/plugins/install)
- Add-and-install in one step: `/plugin install deploy-helper --marketplace your-org/plugins` (needs v2.1.275+) and `claude plugin install deploy-helper --marketplace your-org/plugins` (needs v2.1.292+). — [Install and manage plugins](https://code.claude.com/docs/en/plugins/install)
- Scopes: user (`enabledPlugins` in `~/.claude/settings.json`), project (`.claude/settings.json`, committed), local (`.claude/settings.local.json`). — [Install and manage plugins](https://code.claude.com/docs/en/plugins/install)
- Management: `claude plugin list`, `claude plugin details <name>`, `claude plugin disable|enable|uninstall <plugin>@<marketplace>`, `claude plugin update <plugin>@<marketplace>`, `claude plugin marketplace list|update <name>|remove <name>`; removing a marketplace uninstalls every plugin installed from it. — [Install and manage plugins](https://code.claude.com/docs/en/plugins/install)
- Auto-update is on by default for `claude-plugins-official` and off by default for community, third-party and local marketplaces. — [Install and manage plugins](https://code.claude.com/docs/en/plugins/install)

**Terminal CLI versus VS Code extension**
- In VS Code: "Type `/plugins` in the prompt box to open Manage plugins"; the dialog has Plugins and Marketplaces tabs; "If the tab lists no plugins, add `anthropics/claude-plugins-official` on the Marketplaces tab first"; scope choices are Install for you, Install for this project, Install locally. — [Install and manage plugins](https://code.claude.com/docs/en/plugins/install), [VS Code docs](https://code.claude.com/docs/en/vs-code)
- "The extension manages plugins by running the same commands as the CLI. Plugins and marketplaces you configure in the extension are also available in the CLI, and vice versa." The terminal, desktop app and VS Code extension on one computer read the same settings files. — [VS Code docs](https://code.claude.com/docs/en/vs-code), [Install and manage plugins](https://code.claude.com/docs/en/plugins/install)
- Feature table: commands and skills are "All" in the CLI and a "Subset (type `/` to see available)" in the extension; MCP server config works in both (extension: `/mcp` dialog, add/remove needs v2.1.261+); the `!` Bash shortcut and tab completion are CLI-only. — [VS Code docs](https://code.claude.com/docs/en/vs-code)
- "Installing the extension does not put `claude` on your shell PATH. The extension bundles a private copy of the CLI for its chat panel"; `claude mcp add` and `claude plugin ...` in the integrated terminal need the standalone CLI install. — [VS Code docs](https://code.claude.com/docs/en/vs-code)
- `claude update` updates a standalone install. — [Setup docs](https://code.claude.com/docs/en/setup)

### Inferences
- For a VS Code + CLI user the simplest path is: install plugins from the `/plugins` dialog (or `claude plugin install ...` in the integrated terminal) and add MCP servers with `claude mcp add ...` in the terminal; both surfaces write the same settings.
- Project procedures ("add an endpoint with its test", "run the Ollama smoke test") belong in the project's own `.claude/skills/`, written by the developer, not in third-party plugins.
- Local observation: `claude --version` on this machine prints `2.1.228`. Several features in today's docs need newer versions (AGENTS.md read directly: v2.1.277; `--marketplace` on install: v2.1.275 / v2.1.292; `/doctor prompt-audit`: v2.1.283; VS Code `/mcp` add/remove dialog: v2.1.261). The VS Code extension bundles its own CLI copy, which may be newer than the standalone one.
- Local observation: `claude plugin marketplace list` already shows `claude-plugins-official` registered, plus a third-party marketplace `understand-anything` (source `Egonex-AI/Understand-Anything`) whose one plugin is installed at local scope and disabled. That marketplace was not vetted in this research.

### Gaps
- The docs describe only the `/plugins` dialog for VS Code; whether typing `/plugin install name@marketplace` in the extension's prompt box behaves like the terminal is not stated.
- The exact subset of slash commands available in the extension is not enumerated in the docs.
- The CLI version bundled in the installed VS Code extension was not checked.

## 2. Official guidance on project memory and rules: CLAUDE.md, .claude/rules, settings.json, subagents, commands versus skills, AGENTS.md, and the best-practices pages

### Takeaway
Current guidance is minimalist: keep `CLAUDE.md` under 200 lines and limited to what Claude cannot work out from the repo (exact test/lint commands, gotchas, decisions), move path-specific guidance to `.claude/rules/*.md` with a `paths:` filter, move procedures to skills, and move anything that must always or never happen into hooks and `permissions.deny` in `.claude/settings.json`. The old engineering-blog URL now redirects (HTTP 308) to the single docs page at code.claude.com/docs/en/best-practices, whose headline advice is: tell Claude what it can't see, give it a check to run, and enforce the rules that can't have exceptions.

### Cited Findings

**Best-practices pages exist**
- `https://www.anthropic.com/engineering/claude-code-best-practices` returns HTTP 308 with redirect target `https://code.claude.com/docs/en/best-practices`, which returns 200 (checked with curl on 30 Nov 2026). There is now one canonical page. — [Best practices](https://code.claude.com/docs/en/best-practices)
- Page summary line: "Get more out of Claude Code: tell Claude what it can't see, give it a check to run, and enforce the rules that can't have exceptions." — [Best practices](https://code.claude.com/docs/en/best-practices)

**Top recommendations on that page** — all from [Best practices](https://code.claude.com/docs/en/best-practices)
- Defaults already do most of the work: "new terminal and VS Code sessions start in auto mode", Claude delegates to subagents on its own, and compaction is automatic. Setup pays off only for knowledge, rules or constraints "Claude can't see from the code alone."
- Deterministic versus non-deterministic: prompts, `CLAUDE.md` and skills are read by the model, which "usually follows" them with "no guarantee"; hooks, deny rules and managed settings are applied by the harness "every time". "If you keep adding emphasis to a `CLAUDE.md` line and Claude still misses it, that's a sign the line belongs in a hook."
- "Only write down what Claude can't find by reading the repo, or what it would otherwise spend time rediscovering every session."
- Brainstorm first: ask Claude to "Interview me until you could write the spec, then write it to SPEC.md", then "start a fresh session to build from it, so the build begins with a clean context and a written definition of done."
- "Give Claude something it can run that comes back pass or fail" (a test file, build exit code, linter, fixture diff, browser screenshot); "the single most useful line in your `CLAUDE.md` is the command that runs it." Ask for evidence (the command and its output).
- Review with fresh eyes: `/code-review` "reviews the diff in a fresh subagent that never saw your conversation"; when reviewing against a spec, tell the reviewer to "skip style" because "a reviewer that's asked to find problems will always find something."
- "If something has to happen every time, make it a hook, a deny rule, or a managed setting. `CLAUDE.md` is for guidelines." Keep the enforced set small.
- Connect tools by CLI first: "If that system has a CLI, that's usually the easiest way in. With `gh` installed and signed in, for example, Claude will open pull requests and read review comments without any explanation from you." MCP is "for systems without a CLI."
- "If you work in a typed language, a code intelligence plugin lets Claude jump straight to a definition instead of reading through many files to find it."
- Advice the page says to drop: aggressive context management, IMPORTANT/ALL CAPS emphasis, subagents "to protect your context window", "think hard" phrases, and "Describe your architecture and file layout in `CLAUDE.md`" ("Claude reads the repo itself. Only write down what isn't in there.").

**CLAUDE.md: locations, loading, imports, length, content** — all from [Memory docs](https://code.claude.com/docs/en/memory) unless noted
- Locations in load order: managed policy (`/etc/claude-code/CLAUDE.md` on Linux), user (`~/.claude/CLAUDE.md`), project (`./CLAUDE.md` or `./.claude/CLAUDE.md`), local (`./CLAUDE.local.md`, gitignored).
- Files in the working directory and every directory above it load at launch and are concatenated, not overridden; subdirectory `CLAUDE.md` files load on demand when Claude reads or edits a file there.
- Imports: "`@path/to/import` syntax"; relative paths resolve from the importing file; recursion is capped at "a maximum depth of four hops"; imports inside backticks or code blocks are not followed; imports that resolve outside the working directory trigger a one-time approval dialog.
- Length: "target under 200 lines per CLAUDE.md file. Longer files consume more context and reduce adherence." Imports "help you organize a long file but don't reduce its context cost, because imported files load together with the CLAUDE.md that imports them."
- Content: "facts Claude should hold in every session: build commands, conventions, project layout, 'always do X' rules"; write instructions "concrete enough to verify" (for example "Run `npm test` before committing" rather than "Test your changes").
- The best-practices page narrows that to: exact test, typecheck and lint commands and how to run a single test file; places where the code is misleading; decisions that are not in the repo; anything corrected twice. Its example file has three short sections: Commands, Conventions, Gotchas. — [Best practices](https://code.claude.com/docs/en/best-practices)
- Tools: `/init` generates a starting file (set `CLAUDE_CODE_NEW_INIT=1` for an interactive flow that also sets up skills and hooks); `/context all` confirms what loaded; `/doctor` proposes cuts; `/doctor prompt-audit` (v2.1.283+) flags outdated or contradictory instructions; block-level HTML comments are stripped before injection, so they are free maintainer notes.
- "Claude treats CLAUDE.md files as context, not enforced configuration."
- Auto memory is separate: notes Claude writes itself, per repository, with the first 200 lines or 25KB of `MEMORY.md` loaded each session.

**.claude/rules** — [Memory docs](https://code.claude.com/docs/en/memory)
- Markdown files in `.claude/rules/`, one topic per file (`testing.md`, `api-design.md`), discovered recursively. "Rules without `paths` frontmatter are loaded at launch with the same priority as `.claude/CLAUDE.md`."
- Path-scoped rules use YAML frontmatter with a `paths` list of globs (for example `"src/api/**/*.ts"`); they load when Claude reads, writes or edits a matching file. "`paths` is the only field Claude Code reads from a rule."
- User-level rules live in `~/.claude/rules/` and load before project rules.
- "For task-specific instructions that don't need to be in context all the time, use skills instead."

**.claude/settings.json: permissions and hooks** — [Best practices](https://code.claude.com/docs/en/best-practices), [.claude directory reference](https://code.claude.com/docs/en/claude-directory)
- `permissions` has `allow`, `ask` and `deny` lists; "`deny` rules hold in every permission mode, including auto and `bypassPermissions`". The docs' example denies `Read(./.env)`, `Read(./.env.local)` and `Read(./secrets/**)`, and that also blocks `cat .env`.
- Hooks run at fixed points (before or after a tool call, when Claude tries to stop, at session start). The docs show a `PostToolUse` hook with matcher `Edit|Write` that runs a formatter on the edited file, and a `Stop` hook that blocks the end of a turn with exit code 2 until a check passes (the block is overridden after eight consecutive blocked stops).
- Scope: `.claude/settings.json` is committed and applies to everyone in the repo; `.claude/settings.local.json` and `~/.claude/settings.json` are personal. `settings.json` holds "Permissions, hooks, env vars, model defaults."
- `/sandbox` turns on an OS-level sandbox for shell commands on Linux, macOS and WSL2, which also picks up `Read` deny rules.

**Custom subagents** — [Subagents docs](https://code.claude.com/docs/en/sub-agents), [Best practices](https://code.claude.com/docs/en/best-practices)
- Project subagents live in `.claude/agents/*.md` (commit them); user subagents in `~/.claude/agents/`. Frontmatter fields include `name`, `description`, `tools`, `model`.
- The docs' example is a read-only reviewer (`tools: Read, Grep, Glob`) that compares changed files with the spec; the tool limit "is enforced by Claude Code rather than requested in a prompt."
- Subagents cost extra tokens and "by default it's the same model (or a smaller one) on the same task. You get parallelism or a fresh pair of eyes out of it, but not a smarter answer."

**Custom slash commands versus skills** — [Skills docs](https://code.claude.com/docs/en/skills)
- Same mechanism now; a `.claude/commands/*.md` file "supports the same frontmatter except `name` and `paths`"; skills add supporting files. Use `disable-model-invocation: true` "for workflows with side effects" such as `/commit` or `/deploy`.

**AGENTS.md compatibility** — [Memory docs](https://code.claude.com/docs/en/memory)
- "Claude Code can read `AGENTS.md` as your project instructions" directly, with no import, from v2.1.277. By default it reads `AGENTS.md` only when there is no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` in or above the working directory.
- The `/config` setting "Project instructions" has four values: `claude-md-or-agents-md` (default), `claude-md-and-agents-md`, `claude-md`, `managed-only`.
- To share one file with other tools, put `@AGENTS.md` at the top of `CLAUDE.md` and add Claude-specific lines below, or symlink (`ln -s AGENTS.md CLAUDE.md`).
- Not read: `AGENTS.local.md`, `AGENTS.override.md`, anything under `.agents/`.

**Where each kind of customisation belongs** — [.claude directory reference](https://code.claude.com/docs/en/claude-directory), [Extend Claude Code](https://code.claude.com/docs/en/features-overview)

| You want to | Put it in |
| :- | :- |
| Give project context and conventions | `CLAUDE.md` |
| Scope guidance to some files | `.claude/rules/*.md` with `paths:` |
| Allow or block tool calls, run scripts around tool calls | `.claude/settings.json` `permissions` and `hooks` |
| Keep personal overrides out of git | `.claude/settings.local.json`, `CLAUDE.local.md` |
| Add a procedure invoked with `/name` | `.claude/skills/<name>/SKILL.md` |
| Define a specialised worker with its own tools | `.claude/agents/*.md` |
| Share MCP servers with collaborators | `.mcp.json` at the project root |

- Suggested order of adoption: add to `CLAUDE.md` when "Claude gets a convention or command wrong twice"; make a skill when "you paste the same playbook or multi-step procedure into chat for the third time"; add a code intelligence plugin when "Claude reads many files to find where a symbol is defined or used"; write a hook when "you want something to happen every time without asking"; package a plugin only when "a second repository needs the same setup." — [Extend Claude Code](https://code.claude.com/docs/en/features-overview)

### Inferences
- The two official pages pull slightly apart: the memory page still lists "project architecture" and "project layout" as CLAUDE.md content, while the best-practices page says to stop describing architecture and layout there. For a greenfield project the reconciliation is: decisions that are not yet visible in code (product requirements, architecture decisions, the data model rationale) carry real information, so keep them in `docs/` files (PRD, architecture, ADRs) and mention their paths in `CLAUDE.md`; do not `@`-import them, because imports load in full every session.
- A fitting first layout for this stack: a short root `CLAUDE.md` (pytest, ruff and run commands, the Ollama environment variables, gotchas); `.claude/rules/backend.md` scoped to the Python package, `.claude/rules/frontend.md` scoped to the PWA files (service worker and manifest caveats), `.claude/rules/tests.md` scoped to `tests/**`; `.claude/settings.json` with a `PostToolUse` ruff-format hook adapted from the docs' Prettier example, a `Stop` hook that runs the fast test or lint check, and deny rules for `.env`, the SQLite data file and any uploads directory; one read-only reviewer subagent in `.claude/agents/`. The ruff and pytest hook commands themselves were not copied from a source and need writing and testing.
- The "interview me, write SPEC.md, start a fresh session" pattern is the officially documented route to a PRD-first workflow and needs no plugin.
- Using `AGENTS.md` as the single source with `@AGENTS.md` imported from `CLAUDE.md` keeps an open-source repo friendly to contributors who use other coding agents.

### Gaps
- No official FastAPI- or Python-specific CLAUDE.md template was found in the docs; the examples are JavaScript/TypeScript.
- The docs do not state a recommended length for individual rule files or skills beyond "keep the body itself concise."

## 3. The anthropics/skills repository

### Takeaway
`anthropics/skills` is Anthropic's public example-skills repository and a plugin marketplace named `anthropic-agent-skills`; it holds 19 skill folders and exposes them as five plugins, and the README states the skills, including the document skills, are Apache 2.0. For this project only `frontend-design`, `webapp-testing` and `skill-creator` are relevant, and the `example-skills` plugin installs all twelve example skills together.

### Cited Findings
- URL: https://github.com/anthropics/skills. About 202,000 stars, last push 16 Nov 2026. GitHub reports no repository-level licence. — [anthropics/skills](https://github.com/anthropics/skills)
- Licence wording in the README: "Many skills in this repo are open source (Apache 2.0). We've also included the document creation & editing skills ... in the `skills/docx`, `skills/pdf`, `skills/pptx`, and `skills/xlsx` subfolders. These are also open source (Apache 2.0)". — [README](https://github.com/anthropics/skills/blob/main/README.md)
- Per-skill licence files checked: `skills/frontend-design/LICENSE.txt` and `skills/docx/LICENSE.txt` both contain the Apache License 2.0 text. — [frontend-design LICENSE](https://github.com/anthropics/skills/blob/main/skills/frontend-design/LICENSE.txt), [docx LICENSE](https://github.com/anthropics/skills/blob/main/skills/docx/LICENSE.txt)
- Disclaimer: "These skills are provided for demonstration and educational purposes only... Always test skills thoroughly in your own environment before relying on them for critical tasks." — [README](https://github.com/anthropics/skills/blob/main/README.md)
- Skill folders present today (19): `academy-guide`, `algorithmic-art`, `brand-guidelines`, `canvas-design`, `claude-api`, `discernment-nudge`, `doc-coauthoring`, `docx`, `frontend-design`, `internal-comms`, `mcp-builder`, `pdf`, `pptx`, `skill-creator`, `slack-gif-creator`, `theme-factory`, `web-artifacts-builder`, `webapp-testing`, `xlsx`. — [skills directory](https://github.com/anthropics/skills/tree/main/skills)
- Marketplace name `anthropic-agent-skills`; plugins exposed: `document-skills` (xlsx, docx, pptx, pdf), `example-skills` (algorithmic-art, brand-guidelines, canvas-design, doc-coauthoring, frontend-design, internal-comms, mcp-builder, skill-creator, slack-gif-creator, theme-factory, web-artifacts-builder, webapp-testing), `claude-api`, `academy-guide`, `discernment-nudge`. — [marketplace.json](https://github.com/anthropics/skills/blob/main/.claude-plugin/marketplace.json)
- Install commands, verbatim from the README:
```
/plugin marketplace add anthropics/skills
```
```
/plugin install document-skills@anthropic-agent-skills
/plugin install example-skills@anthropic-agent-skills
```
  — [README](https://github.com/anthropics/skills/blob/main/README.md)
- `anthropic-agent-skills` is on the list of official-tier marketplace names. — [Plugin security and trust](https://code.claude.com/docs/en/plugins/security)
- `webapp-testing`: "Toolkit for interacting with and testing local web applications using Playwright"; it tells Claude to "write native Python Playwright scripts" and ships a `scripts/with_server.py` helper that manages the server lifecycle. — [webapp-testing SKILL.md](https://github.com/anthropics/skills/blob/main/skills/webapp-testing/SKILL.md)
- `frontend-design`: "Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one. Helps with aesthetic direction, typography, and making choices that don't read as templated defaults." — [frontend-design SKILL.md](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md)
- `frontend-design` and `skill-creator` are also published as standalone plugins in the official marketplace, so they can be installed without the twelve-skill bundle. — [claude-plugins-official marketplace.json](https://github.com/anthropics/claude-plugins-official/blob/main/.claude-plugin/marketplace.json)
- Skills enabled on a claude.ai account, including "Anthropic's built-in skills such as `pdf` and `xlsx`", load automatically in signed-in terminal sessions. — [Skills docs](https://code.claude.com/docs/en/skills)

### Inferences
- If earlier notes describe the document skills as source-available rather than open source, that no longer matches the README, which now says Apache 2.0.
- `example-skills` is all-or-nothing: installing it for `webapp-testing` also adds `slack-gif-creator`, `algorithmic-art`, `internal-comms` and nine more descriptions to every session. Better routes: install the standalone `frontend-design` plugin from the official marketplace, and for `webapp-testing` copy that one folder into the project's `.claude/skills/` (Apache 2.0 permits it; keep the LICENSE.txt).
- `document-skills` is redundant for a developer signed in with a claude.ai account, because the same document skills sync from the account.
- `webapp-testing` suits this stack well because it drives Playwright from Python, the same language as the pytest suite.
- `npx skills add anthropics/skills --skill webapp-testing -a claude-code` would follow the skills CLI pattern shown in section 7, but this exact command was not found in any README: UNVERIFIED.

### Gaps
- No per-skill token cost is published; check with `claude plugin details <name>` after installing.

## 4. The official Anthropic plugin marketplace

### Takeaway
The official marketplace is `claude-plugins-official` in `anthropics/claude-plugins-official` (Apache-2.0 repo), registered automatically on first interactive terminal start; today its manifest lists 317 plugins, of which 41 are Anthropic's own. For this project the ones that matter are `pyright-lsp`, `security-guidance` and later `frontend-design`; `feature-dev` overlaps with superpowers, and the review and commit plugins largely duplicate built-in commands.

### Cited Findings
- Repository https://github.com/anthropics/claude-plugins-official, marketplace name `claude-plugins-official`, owner Anthropic; repo licence Apache-2.0 (GitHub metadata; LICENSE file is Apache 2.0); about 48,700 stars; last push 29 Nov 2026. The README adds: "Please see each linked plugin for the relevant LICENSE file." — [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official), [README](https://github.com/anthropics/claude-plugins-official/blob/main/README.md)
- Default availability: "Claude Code adds it the first time you start an interactive terminal session, unless a managed policy or `CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL` blocks it." If missing, run `/plugin marketplace add anthropics/claude-plugins-official`. — [Anthropic's marketplaces](https://code.claude.com/docs/en/plugins/anthropic-marketplaces)
- Install command from the README: "To install, run `/plugin install {plugin-name}@claude-plugins-official`"; shell form from the docs: `claude plugin install <name>@claude-plugins-official`. — [README](https://github.com/anthropics/claude-plugins-official/blob/main/README.md), [Install and manage plugins](https://code.claude.com/docs/en/plugins/install)
- Size and make-up today: 317 plugin entries; 41 with source `./plugins/...` (Anthropic's own), 14 under `./external_plugins/...`, the remainder fetched from other repositories. Categories: development 123, productivity 70, database 39, monitoring 22, security 18, design 9, deployment 9, testing 2, others 25. — [marketplace.json](https://github.com/anthropics/claude-plugins-official/blob/main/.claude-plugin/marketplace.json)
- "Most of what it lists comes from partners and other authors rather than from Anthropic"; Anthropic "maintains a smaller set of its own, such as `commit-commands`, `code-review`, `feature-dev`, and the language server plugins." — [Anthropic's marketplaces](https://code.claude.com/docs/en/plugins/anthropic-marketplaces)
- Change in progress: "`.claude-plugin/marketplace.json` is being phased out for third-party plugins. It will be reduced over time to Anthropic's own plugins"; submissions now go through claude.ai/directory/manage. — [README](https://github.com/anthropics/claude-plugins-official/blob/main/README.md)
- Trust statement: "Anthropic does not control what MCP servers, files, or other software are included in plugins and cannot verify that they will work as intended or that they won't change." — [README](https://github.com/anthropics/claude-plugins-official/blob/main/README.md)
- Community marketplace: `anthropics/claude-plugins-community` (Apache-2.0, about 5,000 stars), marketplace name `claude-community`, "a read-only mirror" whose plugins have "passed automated security scanning". Commands from its README:
```bash
claude plugin marketplace add anthropics/claude-plugins-community
claude plugin install <plugin-name>@claude-community
```
  — [claude-plugins-community README](https://github.com/anthropics/claude-plugins-community/blob/main/README.md)

**Plugins relevant to this project** (names and descriptions from [marketplace.json](https://github.com/anthropics/claude-plugins-official/blob/main/.claude-plugin/marketplace.json))

| Plugin | Author | What it does | Notes for this project |
| :- | :- | :- | :- |
| `pyright-lsp` | Anthropic | "Python language server (Pyright) for type checking and code intelligence" | Needs the `pyright-langserver` binary first |
| `typescript-lsp` | Anthropic | "TypeScript/JavaScript language server for enhanced code intelligence" | Optional for the vanilla-JS frontend |
| `security-guidance` | Anthropic | Pattern warnings on edits, model diff review at end of turn, agentic commit review | Model-backed layers cost usage |
| `frontend-design` | Anthropic | "Create distinctive, production-grade frontend interfaces with high design quality" | One skill; use when UI work starts |
| `feature-dev` | Anthropic | `/feature-dev` 7-phase workflow with exploration, architecture and review agents | Overlaps with superpowers; choose one |
| `code-review` | Anthropic | Multi-agent PR review with confidence scoring | Overlaps with built-in `/code-review` |
| `pr-review-toolkit` | Anthropic | PR review agents for comments, tests, error handling, types | Team-oriented |
| `commit-commands` | Anthropic | Commit, push and PR commands (`/commit-commands:commit`) | Convenience only |
| `hookify` | Anthropic | Create hooks from conversation patterns or instructions | Optional helper |
| `plugin-dev`, `skill-creator`, `claude-md-management`, `claude-code-setup` | Anthropic | Authoring and maintenance helpers | Not needed to build the app; `skill-creator` may already be present through claude.ai account sync (see the local observation in section 9) |
| `superpowers` | obra | See section 5 | Pinned to a commit SHA |
| `context7` | Upstash | Hosted remote MCP at `https://mcp.context7.com/mcp` | See section 6 |
| `playwright` | Microsoft (wrapped) | MCP server started with `npx @playwright/mcp@latest` | See section 6 |
| `chrome-devtools-mcp` | Chrome DevTools | Live Chrome control, traces, network, console | Pinned to a commit SHA; see section 6 |
| `github` | GitHub (wrapped) | Remote MCP at `https://api.githubcopilot.com/mcp/`, needs `GITHUB_PERSONAL_ACCESS_TOKEN` | See section 6 |
| `serena` | oraios (wrapped) | Semantic code analysis MCP | Serena's own README says not to install via marketplaces |
| `modern-web-guidance` | GoogleChrome | "Keep your coding agent up to date with the latest web best practices" | See section 7 |
| `huggingface-skills`, `semgrep` | Hugging Face, Semgrep | Hub skills; security scanning | Account requirements not verified for semgrep |

- No plugin whose name contains `sqlite`, `docker`, `ruff`, `accessibility` or `a11y` exists in the manifest today. — [marketplace.json](https://github.com/anthropics/claude-plugins-official/blob/main/.claude-plugin/marketplace.json)
- Verbatim install commands that appear in official docs:
```text
/plugin install commit-commands@claude-plugins-official
/plugin install security-guidance@claude-plugins-official
/plugin install typescript-lsp@claude-plugins-official
```
  — [Install and manage plugins](https://code.claude.com/docs/en/plugins/install), [security-guidance docs](https://code.claude.com/docs/en/security-guidance), [Code intelligence plugins](https://code.claude.com/docs/en/plugins/code-intelligence)
- TEMPLATE INSTANCES (pattern `/plugin install {plugin-name}@claude-plugins-official`; names confirmed in the manifest): `/plugin install pyright-lsp@claude-plugins-official`, `/plugin install frontend-design@claude-plugins-official`, `/plugin install feature-dev@claude-plugins-official`, `/plugin install code-review@claude-plugins-official`, `/plugin install pr-review-toolkit@claude-plugins-official`, `/plugin install hookify@claude-plugins-official`, `/plugin install plugin-dev@claude-plugins-official`, `/plugin install context7@claude-plugins-official`, `/plugin install playwright@claude-plugins-official`. The code-intelligence page explicitly says to replace `typescript-lsp` "with the plugin the step 1 table lists for your language." — [Code intelligence plugins](https://code.claude.com/docs/en/plugins/code-intelligence)
- `pyright-lsp` prerequisite, from its README: "Install Pyright globally via npm: `npm install -g pyright`", "Or with pip: `pip install pyright`", "Or with pipx (recommended for CLI tools): `pipx install pyright`". The binary must be on the PATH of the shell Claude Code starts from. — [pyright-lsp README](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/pyright-lsp/README.md), [Code intelligence plugins](https://code.claude.com/docs/en/plugins/code-intelligence)
- What code intelligence adds: diagnostics after each edit ("a type error, missing import, or syntax error it introduced without running a compiler") and a read-only `LSP` tool for symbol lookup; context cost "Low; reduces file reads elsewhere." — [Code intelligence plugins](https://code.claude.com/docs/en/plugins/code-intelligence), [Extend Claude Code](https://code.claude.com/docs/en/features-overview)
- `security-guidance` details: three layers (per-edit pattern match "with no model call, so it adds no usage cost"; end-of-turn background model review of the turn's git diff; deeper agentic review on each commit or push Claude makes). Prerequisites: Python 3.7+ (3.10+ for the agentic review) and a git repository; "On first run the plugin creates a virtual environment under `~/.claude/security/` and installs the Claude Agent SDK into it, which requires `pip` and network access." The end-of-turn and commit reviews "each spend additional model usage." Layers can be disabled independently. — [security-guidance docs](https://code.claude.com/docs/en/security-guidance)
- `feature-dev`: "a systematic 7-phase approach to building new features" launched with `/feature-dev`. — [feature-dev README](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/feature-dev/README.md)

### Inferences
- Because third-party entries are being moved out of `marketplace.json`, the `@claude-plugins-official` install route for superpowers, context7, playwright and chrome-devtools-mcp may change; each project's own marketplace (sections 5 and 6) is the stable fallback.
- `code-review`, `pr-review-toolkit`, `commit-commands` and `code-simplifier` add little for one developer when `/code-review`, `/security-review` and `/simplify` are already built in.
- `pyright-lsp` is the clearest win: Anthropic-maintained, low context cost, and it gives Claude type errors on a typed FastAPI/SQLModel codebase without running anything.
- Local observation: `pyright` and `pipx` are not on PATH on this machine; Node v20.20.2 and npm are, so `npm install -g pyright` or `pip install pyright` into the project's virtual environment are the available routes.

### Gaps
- Token figures ("Every turn" and "When invoked") for each plugin are shown only in the `/plugin` details pane; they were not retrievable from the web.
- Several manifest homepages point to `github.com/anthropics/claude-plugins-public`; whether that is a mirror or a rename of the official repo was not checked.
- Whether the `semgrep` plugin needs a Semgrep account or sends code to Semgrep's cloud was not verified.

## 5. obra/superpowers

### Takeaway
The canonical repository is `obra/superpowers` (MIT, version 7.0.2 released 3 Nov 2026, 15 skills); it is listed both in Anthropic's official marketplace and in the author's own `obra/superpowers-marketplace`. `nordeim/superpowers-claude` is a zero-star personal fork of `obra/superpowers`, not a source to install from.

### Cited Findings
- Canonical repo https://github.com/obra/superpowers, by Jesse Vincent and Prime Radiant; licence MIT (LICENSE file, plugin.json and GitHub metadata agree); about 330,000 stars; last push 28 Nov 2026. — [obra/superpowers](https://github.com/obra/superpowers)
- Version: `plugin.json` says `"version": "7.0.2"`, and the release notes begin "v7.0.2 (2026-11-03)". — [plugin.json](https://github.com/obra/superpowers/blob/main/.claude-plugin/plugin.json), [RELEASE-NOTES.md](https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md)
- What it is: "a complete software development methodology for your coding agents, built on top of a set of composable skills and some initial instructions that make sure your agent uses them." — [README](https://github.com/obra/superpowers/blob/main/README.md)
- Skills (15): `test-driven-development`; `systematic-debugging`, `verification-before-completion`, `diagnosing-superpowers`; `brainstorming`, `writing-plans`, `executing-plans`, `dispatching-parallel-agents`, `requesting-code-review`, `receiving-code-review`, `using-git-worktrees`, `finishing-a-development-branch`, `subagent-driven-development`; `writing-skills`, `using-superpowers`. The release notes also refer to "all 15 skills". — [README](https://github.com/obra/superpowers/blob/main/README.md), [RELEASE-NOTES.md](https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md)
- Workflow: brainstorming (questions, then a written design document for projects), git worktree, a written plan in 2 to 5 minute tasks, subagent-driven or inline execution, red-green-refactor TDD ("Deletes code written before tests"), code review, branch finishing. "The agent checks for relevant skills before any task. Mandatory workflows, not suggestions." — [README](https://github.com/obra/superpowers/blob/main/README.md)
- Mechanism: a `SessionStart` hook injects the `using-superpowers` bootstrap at startup and again after compaction. — [README](https://github.com/obra/superpowers/blob/main/README.md), [RELEASE-NOTES.md](https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md)
- Install commands for Claude Code, verbatim from the README. Official marketplace:
```bash
/plugin install superpowers@claude-plugins-official
```
  Author's marketplace:
```bash
/plugin marketplace add obra/superpowers-marketplace
```
```bash
/plugin install superpowers@superpowers-marketplace
```
  — [README](https://github.com/obra/superpowers/blob/main/README.md)
- Listed in both places. The official manifest entry has source `https://github.com/obra/superpowers.git` pinned to commit `22f0b463e7a5e579904dd6211a520321035526f7`, and `plugin.json` at that commit reads version 7.0.2. — [claude-plugins-official marketplace.json](https://github.com/anthropics/claude-plugins-official/blob/main/.claude-plugin/marketplace.json), [pinned plugin.json](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/.claude-plugin/plugin.json)
- The author's marketplace https://github.com/obra/superpowers-marketplace (MIT, about 1,300 stars, marketplace name `superpowers-marketplace`, metadata version 1.0.13) lists `superpowers` 7.0.2 plus `superpowers-chrome`, `elements-of-style`, `episodic-memory`, `superpowers-lab`, `superpowers-developing-for-claude-code`, `superpowers-dev` (dev branch), `claude-session-driver`, `private-journal-mcp` and `double-shot-latte`. — [superpowers-marketplace marketplace.json](https://github.com/obra/superpowers-marketplace/blob/main/.claude-plugin/marketplace.json)
- `nordeim/superpowers-claude`: GitHub marks it as a fork whose parent is `obra/superpowers`; 0 stars, 0 forks, MIT, created 24 Oct 2025, last pushed 29 Jul 2026, description "Claude Code superpowers: core skills library". Neither the superpowers README nor the official manifest references it. — [nordeim/superpowers-claude](https://github.com/nordeim/superpowers-claude)
- Telemetry: brainstorming's optional "visual companion" loads the Prime Radiant logo from the author's website with the Superpowers version; "It does not include any details about your project, prompt, or coding agent." Disable with `SUPERPOWERS_DISABLE_TELEMETRY`; it also honours `DISABLE_TELEMETRY` and `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`. — [README](https://github.com/obra/superpowers/blob/main/README.md)
- Staleness in third-party descriptions: the travisvn list still describes superpowers as having "20+ battle-tested skills" and links a separate `obra/superpowers-skills` repository. — [travisvn/awesome-claude-skills README](https://github.com/travisvn/awesome-claude-skills/blob/main/README.md)

### Inferences
- The earlier note citing `nordeim/superpowers-claude` most likely came from a search hit on that fork's copy of the README; install only from `obra/superpowers` through one of the two marketplaces above.
- The official-marketplace route is the safer of the two because the entry is pinned to a specific commit that Anthropic's catalogue names, and that marketplace auto-updates by default; the author's marketplace also exposes experimental plugins and a dev branch.
- Superpowers fits the "requirements, design, plan, then code" goal directly (brainstorming produces a design document; writing-plans produces the plan). The costs are an always-on bootstrap injected each session, workflows that are deliberately mandatory, and heavy token use when subagent-driven development is chosen (the README offers inline `executing-plans` as "cheapest").
- Superpowers and `feature-dev` both impose a staged workflow; running both would give Claude two competing processes.

### Gaps
- The README does not publish token figures; check `claude plugin details superpowers` after install.
- The contents of the hook scripts were not read line by line in this research; the standard review steps in section 8 still apply.

## 6. MCP servers that would help, with canonical repository, licence and exact commands

### Takeaway
MCP tool definitions are now deferred by default, so an idle server costs little context, but the official docs still say to prefer a CLI where one exists; on that basis only browser tooling (Playwright, Chrome DevTools) and optionally Context7 earn a place here, while GitHub and SQLite are better served by `gh` and `sqlite3`. Playwright, Chrome DevTools and Context7 each now ship a CLI-plus-skills mode that their own maintainers describe as more token-efficient than MCP for coding agents.

### Cited Findings

**Context cost and when a CLI is better**
- "Tool search keeps MCP context usage low by deferring tool definitions until Claude needs them. Only tool names and server instructions load at session start, so adding more MCP servers has minimal impact on your context window." Tool search is on by default and controlled by `ENABLE_TOOL_SEARCH`. — [MCP docs](https://code.claude.com/docs/en/mcp)
- "Prefer CLI tools when available: Tools like `gh`, `aws`, `gcloud`, and `sentry-cli` are still more context-efficient than MCP servers because they don't add any per-tool listing." "Disable unused servers: Run `/mcp`". Run `/context` to see what is using space. — [Manage costs](https://code.claude.com/docs/en/costs)
- "Connected servers add their tool names and instructions to the context even when you're not using them, so it's worth turning off the ones you don't need." — [Best practices](https://code.claude.com/docs/en/best-practices)
- Syntax: `claude mcp add --transport http <name> <url>` for remote servers; `claude mcp add [options] <name> -- <command> [args...]` for local stdio servers (the `--` separates Claude's options from the server command). Scopes: local (default, stored in `~/.claude.json`), project (`.mcp.json`, shared, needs an approval prompt), user (`--scope user`). Manage with `claude mcp list`, `claude mcp get <name>`, `claude mcp remove <name>` and `/mcp`. — [MCP docs](https://code.claude.com/docs/en/mcp)

**Context7 (up-to-date library documentation)**
- Repo https://github.com/upstash/context7, MIT, about 65,600 stars, last push 28 Nov 2026. Two MCP tools only: `resolve-library-id` and `query-docs`. — [upstash/context7](https://github.com/upstash/context7), [README](https://github.com/upstash/context7/blob/master/README.md)
- The README's primary install is `npx ctx7 setup` ("The `ctx7` CLI requires Node.js 22.13 or newer"; it "authenticates via OAuth, generates an API key, and installs the appropriate skill"), with `--claude` to target Claude Code. It "works in two modes": CLI + Skills (no MCP required) or MCP. — [README](https://github.com/upstash/context7/blob/master/README.md), [Context7 Claude Code page](https://context7.com/docs/clients/claude-code)
- Manual `claude mcp add` commands, verbatim from the page the README links for manual installation. Local server:
```sh
claude mcp add --scope user context7 -- npx -y @upstash/context7-mcp --api-key YOUR_API_KEY
```
  Remote server:
```sh
claude mcp add --scope user --header "Authorization: Bearer YOUR_API_KEY" --transport http context7 https://mcp.context7.com/mcp
```
  — [Context7 all-clients page](https://context7.com/docs/resources/all-clients)
- Plugin route from Context7's docs: `/plugin marketplace add upstash/context7` then `/plugin install context7@context7-marketplace`; sign in through `/mcp` ("No API key is required"). The official marketplace's `context7` plugin points at the same hosted endpoint with no local Node.js. — [Context7 Claude Code page](https://context7.com/docs/clients/claude-code), [official context7 .mcp.json](https://github.com/anthropics/claude-plugins-official/blob/main/external_plugins/context7/.mcp.json)
- Free tier: "With a free account and an API key, you get: 1,000 API calls each month"; "When a Free account uses all 1,000 calls, requests stop until the next month. Each day until then, the account gets 20 bonus calls." Pro is $10 per seat per month with 2,000 calls. — [Context7 plans and pricing](https://context7.com/docs/plans-pricing)
- Data leaves the machine: the tool schema says "The query is sent to the Context7 API for processing. Do not include any sensitive or confidential information such as API keys, passwords, credentials, personal data, or proprietary code in your query." — [context7 MCP source](https://github.com/upstash/context7/blob/master/packages/mcp/src/index.ts)

**Playwright MCP and Playwright CLI (browser automation, mobile emulation)**
- Repo https://github.com/microsoft/playwright-mcp, Apache-2.0, about 40,300 stars, last push 27 Nov 2026; needs Node.js 20 or newer. — [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp)
- Command, verbatim from the README's Claude Code section:
```bash
claude mcp add playwright npx @playwright/mcp@latest
```
  — [README](https://github.com/microsoft/playwright-mcp/blob/main/README.md)
- Mobile emulation flags: `--device <device>` ("device to emulate, for example: \"iPhone 15\"") and `--mobile` ("emulate a generic mobile device (Pixel 10 for Chromium, iPhone 17 for WebKit). Mobile pages are usually lighter, which saves tokens"); headed by default, `--headless` available; `--isolated` keeps the profile in memory; extra capability groups are opt-in through `--caps`. — [README](https://github.com/microsoft/playwright-mcp/blob/main/README.md)
- The README itself steers coding agents to the CLI: "If you are using a coding agent, you might benefit from using the CLI+SKILLS instead... CLI invocations are more token-efficient: they avoid loading large tool schemas and verbose accessibility trees into the model context." — [README](https://github.com/microsoft/playwright-mcp/blob/main/README.md)
- Playwright CLI: repo https://github.com/microsoft/playwright-cli, Apache-2.0, Node.js 20+. Commands, verbatim:
```bash
npm install -g @playwright/cli@latest
playwright-cli --help
```
```bash
playwright-cli install --skills
```
  "`--skills` defaults to `claude`, installing into `.claude/skills`." Mobile: `playwright-cli open --mobile` and `playwright-cli open --device="iPhone 15"`. Headless by default; the profile is kept in memory by default. — [playwright-cli README](https://github.com/microsoft/playwright-cli/blob/main/README.md)

**Chrome DevTools MCP (audits, performance traces, debugging)**
- Repo https://github.com/ChromeDevTools/chrome-devtools-mcp, Apache-2.0, about 59,800 stars, last push 29 Nov 2026; needs Node.js LTS and current stable Chrome. — [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp)
- Command, verbatim from the client configuration guide:
```bash
claude mcp add chrome-devtools --scope user npx chrome-devtools-mcp@latest
```
  Plugin route (MCP plus skills):
```sh
/plugin marketplace add ChromeDevTools/chrome-devtools-mcp
```
```sh
/plugin install chrome-devtools-mcp@chrome-devtools-plugins
```
  — [client-configurations.md](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/client-configurations.md)
- Relevant tools: `lighthouse_audit` ("Get Lighthouse scores, failing audits, and the DOM nodes they flag for accessibility, SEO, best practices, and agentic browsing... This excludes performance", with `device` set to desktop or mobile); `emulate` (viewport string with `mobile` and `touch` options, colour scheme, user agent, geolocation, reduced motion); `performance_start_trace`; network, console and heap-snapshot tools. — [tool-reference.md](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/tool-reference.md)
- Bundled skills include `a11y-debugging` ("Audit and fix accessibility issues") and `debug-optimize-lcp`; a `chrome-devtools` CLI and a `--slim` reduced tool set also exist. — [README](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/README.md)
- Privacy: "Google collects usage statistics... Data collection is enabled by default. You can opt-out by passing the `--no-usage-statistics` flag" (or set `CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS`); "Performance tools may send trace URLs to the Google CrUX API", disabled with `--no-performance-crux`; update checks against npm are disabled with `CHROME_DEVTOOLS_MCP_NO_UPDATE_CHECKS`. The server "exposes content of the browser instance to the MCP clients". — [README](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/README.md)

**GitHub MCP server versus the gh CLI**
- Repo https://github.com/github/github-mcp-server, MIT, about 34,800 stars, last push 27 Nov 2026. — [github/github-mcp-server](https://github.com/github/github-mcp-server)
- Commands, verbatim from the Claude installation guide. Remote server (Claude Code 2.1.1 and newer):
```bash
claude mcp add-json github '{"type":"http","url":"https://api.githubcopilot.com/mcp","headers":{"Authorization":"Bearer YOUR_GITHUB_PAT"}}'
```
  Legacy form:
```bash
claude mcp add --transport http github https://api.githubcopilot.com/mcp -H "Authorization: Bearer YOUR_GITHUB_PAT"
```
  Local server in Docker with OAuth login:
```bash
claude mcp add github -e GITHUB_OAUTH_CALLBACK_PORT=8085 -- docker run -i --rm -p 127.0.0.1:8085:8085 -e GITHUB_OAUTH_CALLBACK_PORT ghcr.io/github/github-mcp-server
```
  — [install-claude.md](https://github.com/github/github-mcp-server/blob/main/docs/installation-guides/install-claude.md)
- It needs a GitHub Personal Access Token (or OAuth) and, for local use, Docker; the guide tells users to keep the token in `.env` and add `.env` and `.mcp.json` to `.gitignore`. — [install-claude.md](https://github.com/github/github-mcp-server/blob/main/docs/installation-guides/install-claude.md)
- Official docs name `gh` as the preferred route (quotes under "Context cost" above). — [Best practices](https://code.claude.com/docs/en/best-practices), [Manage costs](https://code.claude.com/docs/en/costs)

**SQLite access**
- The reference SQLite MCP server is in the archived repository `modelcontextprotocol/servers-archived` (MIT, archived, last push 28 May 2025), whose README says: "NO SECURITY GUARANTEES ARE PROVIDED FOR THESE ARCHIVED SERVERS... These servers are no longer maintained." SQLite is in its list of archived servers. — [servers-archived README](https://github.com/modelcontextprotocol/servers-archived/blob/main/README.md)
- The active `modelcontextprotocol/servers` repository (licence in transition from MIT to Apache-2.0) points to that archive for retired reference servers. — [modelcontextprotocol/servers README](https://github.com/modelcontextprotocol/servers/blob/main/README.md)
- The official marketplace has no SQLite plugin. — [marketplace.json](https://github.com/anthropics/claude-plugins-official/blob/main/.claude-plugin/marketplace.json)
- No maintained first-party SQLite MCP server with a `claude mcp add` command was identified: UNVERIFIED / none recommended.

**Serena (semantic code navigation and editing)**
- Repo https://github.com/oraios/serena, about 31,800 stars, last push 27 Nov 2026. Licence is per component: "SolidLSP (`src/solidlsp`) under the MIT License, the Serena application (everything else) under GPL-3.0-or-later." — [oraios/serena README](https://github.com/oraios/serena/blob/main/README.md)
- "Do not install Serena via an MCP or plugin marketplace! They contain outdated and suboptimal installation commands." Install with uv, verbatim:
```bash
uv tool install -p 3.13 serena-agent
```
```bash
serena init
```
  — [README](https://github.com/oraios/serena/blob/main/README.md)
- Claude Code setup, verbatim from Serena's client documentation: `serena setup claude-code`, or manually, global:
```bash
claude mcp add --scope user serena -- serena start-mcp-server --context claude-code --project-from-cwd
```
  per project:
```bash
claude mcp add serena -- serena start-mcp-server --context claude-code --project "$(pwd)"
```
  — [Serena client setup](https://oraios.github.io/serena/02-usage/030_clients.html)
- The official marketplace's `serena` plugin launches it differently (`uvx --from git+https://github.com/oraios/serena serena start-mcp-server`). — [official serena .mcp.json](https://github.com/anthropics/claude-plugins-official/blob/main/external_plugins/serena/.mcp.json)

**Hugging Face MCP server**
- Repo https://github.com/huggingface/hf-mcp-server, MIT, about 330 stars, last push 29 Nov 2026; a hosted remote server at `https://huggingface.co/mcp`. — [huggingface/hf-mcp-server](https://github.com/huggingface/hf-mcp-server)
- Commands, verbatim from the README:
```bash
claude mcp add hf-mcp-server -t http https://huggingface.co/mcp?login
```
  "Then start `claude` and follow the instructions to complete authentication." With a token instead:
```bash
claude mcp add hf-mcp-server \
  -t http https://huggingface.co/mcp \
  -H "Authorization: Bearer <YOUR_HF_TOKEN>"
```
  — [README](https://github.com/huggingface/hf-mcp-server/blob/main/README.md)
- Access tiers: "anonymous: public reads; read token: plus account/job reads; write token: everything"; tools and Spaces are chosen at huggingface.co/settings/mcp. — [README](https://github.com/huggingface/hf-mcp-server/blob/main/README.md)
- Alternative: `huggingface/skills` (Apache-2.0, about 11,400 stars) with `/plugin marketplace add huggingface/skills` and `/plugin install hf-cli@huggingface/skills`. — [huggingface/skills README](https://github.com/huggingface/skills/blob/main/README.md)

**Built-in alternative for browser testing**
- Claude in Chrome (`@browser` in VS Code, `--chrome` in the CLI) needs the Claude in Chrome extension 1.0.36+, "a direct Anthropic plan (Pro, Max, Ultra, Team, or Enterprise)" and `/login` sign-in; it "shares your browser's login state." Not supported in WSL. — [Chrome docs](https://code.claude.com/docs/en/chrome), [VS Code docs](https://code.claude.com/docs/en/vs-code)

### Inferences
- Verdicts for this project:
  - Playwright: worth adding when the PWA has a UI. Prefer `playwright-cli` plus its skills (Microsoft's own recommendation for coding agents, headless and isolated by default, `--mobile` and `--device` for phone emulation). The MCP server is the fallback.
  - Chrome DevTools MCP: worth adding for the audit phase (Lighthouse accessibility and best-practices audits with mobile emulation, performance traces). Start it with `--no-usage-statistics`, and `--no-performance-crux` if trace URLs should not go to Google. The audit tool lists four categories and no PWA category, so installability (manifest, service worker, offline) still needs explicit checks.
  - Context7: optional. Free, but it needs an account, is capped at 1,000 calls a month, and sends each query to Upstash. Claude can already fetch the FastAPI, SQLModel and Ollama docs with its built-in web tools; add Context7 only if stale API usage becomes a recurring problem.
  - GitHub MCP: skip. It needs a PAT stored on disk and Docker or a remote endpoint, and the docs prefer `gh`.
  - SQLite MCP: skip. The reference server is archived and unsupported; `sqlite3` (or a few lines of Python's standard `sqlite3` module) covers schema inspection and queries.
  - Serena: skip for now. On a small greenfield Python codebase it overlaps with the `pyright-lsp` plugin, needs `uv`, and is a GPL-3.0 tool (using it does not change the licence of the project's own MIT code, but vendoring its code would).
  - Hugging Face MCP: optional and only for model discovery; it is a hosted service that needs a Hugging Face account for most features, which sits oddly with a local-only Ollama design.
- `npx ...@latest` launch commands run whatever version is newest on npm at each start; pinning a version reduces supply-chain exposure at the cost of manual updates.
- Local observation: `gh`, `sqlite3`, `uv`, `pipx` and `docker` are not on PATH on this machine; `node` is v20.20.2, `npm`, `ruff` and `google-chrome` are present. Consequences: Playwright MCP and CLI (Node 20+) will run; `npx ctx7 setup` (Node 22.13+), `npx skills` (Node 22.20+) and `npx modern-web-guidance` (Node 22+) will not until Node is upgraded; Serena and `uvx`-based scanners need `uv` first; `gh` and `sqlite3` need installing from the distribution's packages (install command not verified here).

### Gaps
- Context7's rate limit without an account or API key is not quantified in the pages fetched.
- Whether Node 20 still counts as the "Node.js LTS version" Chrome DevTools MCP requires was not confirmed.
- No maintained, reputable SQLite MCP server was evaluated beyond the archived reference implementation.
- No Ollama-specific MCP server or official skill was researched; the Ollama HTTP API is reachable from the app's own code and from `curl`.

## 7. Community collections and their reliability, and community skills that fit this stack

### Takeaway
The "awesome" lists are discovery aids, not vetting: one is stale, one is a vendor funnel whose "1000+ skills" claim its own README does not support, and none audits what it links. The useful community sources for this stack are first-party or expert-maintained: Microsoft's Playwright CLI skills, Google Chrome's `modern-web-guidance`, Trail of Bits' `modern-python` and security plugins, and `wshobson/agents` `python-development`; `MuhammadUsmanGM/claude-code-best-practices` does exist and does contain a FastAPI CLAUDE.md template.

### Cited Findings

| Collection | Licence | Stars / last push | Reliability notes |
| :- | :- | :- | :- |
| [travisvn/awesome-claude-skills](https://github.com/travisvn/awesome-claude-skills) | None detected | ~16,000 / 28 Apr 2026 | Small curated list; badge says "updated Feb 2026"; has a security section; some entries out of date |
| [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | No licence file detected (README badge says Apache-2.0) | ~80,600 / 18 Sep 2026 | Vendor-run; promotes Composio's hosted gateway |
| [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) | MIT | ~37,600 / 29 Nov 2026 | Very large link list with sponsor placements; active |
| [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) | CC BY-NC-ND 4.0 | ~59,000 / 29 Nov 2026 | Hand-picked; has a Security section |
| [wshobson/agents](https://github.com/wshobson/agents) | MIT | ~43,100 / 24 Nov 2026 | A real plugin marketplace (93 plugins), not a list |
| [trailofbits/skills](https://github.com/trailofbits/skills) | CC-BY-SA-4.0 | ~8,500 / 27 Nov 2026 | Security firm's own marketplace (47 plugins) |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) (skills.sh CLI) | MIT | ~41,400 / 27 Nov 2026 | Installer for an open registry |
| [MuhammadUsmanGM/claude-code-best-practices](https://github.com/MuhammadUsmanGM/claude-code-best-practices) | MIT | 118 / 24 Oct 2026 | Small community handbook |

- travisvn: warns "Skills can execute arbitrary code in Claude's environment. Only install skills from trusted sources"; still describes superpowers as "20+ battle-tested skills". — [travisvn README](https://github.com/travisvn/awesome-claude-skills/blob/main/README.md)
- ComposioHQ: the README opens "A comprehensive and curated list of 1000+ production ready and practical Claude Skills and Plugins". The README itself contains about 194 Markdown list entries (table-of-contents lines included), and says its automation section is "Pre-built workflow skills for 78 SaaS apps via Rube MCP (Composio)". The figure "1000+" otherwise appears as "1000+ apps" and "1,000+ integrations" reachable through Composio's own gateway and `connect-apps` plugin. — [ComposioHQ README](https://github.com/ComposioHQ/awesome-claude-skills/blob/master/README.md)
- VoltAgent: badge reads "Skills-1497+" and the repo description says "1000+ agent skills"; a count of bolded list entries in the README gives roughly 1,300, so the claim is plausible for this list. It mostly links to `officialskills.sh` pages and vendor repositories and carries sponsor blocks. — [VoltAgent README](https://github.com/VoltAgent/awesome-agent-skills/blob/main/README.md)
- hesreallyhim: licence text "Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International"; its Security section lists scanners such as `NVIDIA/SkillSpector` ("Security scanner for AI agent skills") and the Trail of Bits skills. — [LICENSE](https://github.com/hesreallyhim/awesome-claude-code/blob/main/LICENSE), [README](https://github.com/hesreallyhim/awesome-claude-code/blob/main/README.md)
- wshobson/agents: "The catalog contains 93 plugins, including 91 local plugins and 2 external entries. The local source contains 199 agents, 185 skills, and 103 commands." Marketplace name `claude-code-workflows`. Commands, verbatim:
```
/plugin marketplace add wshobson/agents
/plugin install python-development@claude-code-workflows
```
  `python-development` "contains three agents, sixteen skills, and a scaffolding command" (`/python-development:python-scaffold Create a FastAPI service with tests`). Single skills: `npx skills add wshobson/agents --skill python-testing-patterns` or `gh skill install wshobson/agents python-testing-patterns`. The README also advertises "Verified", "a paid product from Major7 Apps, founded by this repository's maintainer." — [wshobson README](https://github.com/wshobson/agents/blob/main/README.md)
- Other `wshobson/agents` plugins matching this stack by description: `accessibility-compliance`, `backend-api-security`, `security-scanning`, `api-scaffolding`, `unit-testing`, `tdd-workflows`, `database-design`. — [wshobson marketplace.json](https://github.com/wshobson/agents/blob/main/.claude-plugin/marketplace.json)
- trailofbits/skills: marketplace name `trailofbits`; install, verbatim:
```
/plugin marketplace add trailofbits/skills
```
```
/plugin menu
```
  Relevant plugins: `modern-python` ("Modern Python tooling and best practices with uv, ruff, and pytest"), `insecure-defaults`, `differential-review`, `sharp-edges`, `static-analysis` (CodeQL, Semgrep, SARIF), `supply-chain-risk-auditor` (npm and PyPI dependency risk), `property-based-testing` (Hypothesis). "This work is licensed under a Creative Commons Attribution-ShareAlike 4.0 International License." — [trailofbits README](https://github.com/trailofbits/skills/blob/main/README.md), [marketplace.json](https://github.com/trailofbits/skills/blob/main/.claude-plugin/marketplace.json)
- `/plugin install modern-python@trailofbits` is a TEMPLATE INSTANCE: the README shows `/plugin menu` for Claude Code and the `<plugin-name>@trailofbits` form only for Codex. — [trailofbits README](https://github.com/trailofbits/skills/blob/main/README.md)
- skills.sh and its installer: skills.sh calls itself "The Agent Skills Directory" with a leaderboard ranked by installs and the command `npx skills add <owner/repo>`. The CLI "Requires Node.js 22.20 or later"; examples, verbatim:
```bash
npx skills add vercel-labs/agent-skills
```
```bash
npx skills add vercel-labs/agent-skills --skill web-design-guidelines -a claude-code
```
  Skills install to the current project by default (`-g` for global). "The CLI collects anonymous usage data. Set `DISABLE_TELEMETRY=1` or `DO_NOT_TRACK=1` to disable telemetry and security-audit requests." `skills-lock.json` records a content hash and the source commit. — [skills.sh](https://skills.sh), [vercel-labs/skills README](https://github.com/vercel-labs/skills/blob/main/README.md)
- skills.sh was one of the registries Snyk scanned, and its leaderboard today includes a `101-skills/superpowers` entry that is not `obra/superpowers`. — [Snyk ToxicSkills](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/), [skills.sh](https://skills.sh)
- MuhammadUsmanGM/claude-code-best-practices exists: MIT, 118 stars, 21 forks, created 22 Mar 2026; README states "Last updated: September 15, 2026 · v1.7 · Covers Claude Code v2.1.272" and "11 `CLAUDE.md` templates for React, Python, Go, Rust, Rails, Django, Next.js, Spring Boot, Flutter, monorepos, and a minimal starter" plus "5 starter kits". — [repo](https://github.com/MuhammadUsmanGM/claude-code-best-practices), [README](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/main/README.md)
- It does contain a FastAPI template: `examples/claude-md-python.md` is "a complete CLAUDE.md for a Python backend service using FastAPI, pytest for testing, and standard Python tooling"; the sample project is an "Inventory API" on Python 3.12+ with `pytest`, `ruff check .`, `ruff format .`, `mypy src/`, `uvicorn src.main:app --reload`, SQLAlchemy models and Alembic migrations. A `starters/python/` kit is described as "FastAPI/Django, ruff+pytest+mypy, `/api-endpoint` skill". — [claude-md-python.md](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/main/examples/claude-md-python.md), [README](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/main/README.md)

**Specific community skills that fit this stack**
- Web platform and PWA code: `GoogleChrome/modern-web-guidance` (Apache-2.0), "Stewarded by the Google Chrome, Microsoft Edge, Mozilla Firefox, and MDN teams", skills that "steer your coding agents away from legacy patterns"; install with `npx modern-web-guidance@latest install` (needs Node.js 22+); also listed in the official marketplace as `modern-web-guidance`. — [modern-web-guidance README](https://github.com/GoogleChrome/modern-web-guidance/blob/main/README.md)
- Accessibility, performance and best-practice audits: `addyosmani/web-quality-skills` (MIT, self-described "unofficial"), "Stack-agnostic", six skills (`web-quality-audit`, `performance`, `core-web-vitals`, `accessibility`, `seo`, `best-practices`) that use Lighthouse through Chrome DevTools MCP when available. Commands, verbatim: `npx skills add addyosmani/web-quality-skills`, or `/plugin marketplace add addyosmani/web-quality-skills` then `/plugin install web-quality-skills@addy-web-quality-skills`. — [web-quality-skills README](https://github.com/addyosmani/web-quality-skills/blob/main/README.md)
- Accessibility debugging: the `a11y-debugging` skill bundled with Chrome DevTools MCP. — [chrome-devtools-mcp README](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/README.md)
- Playwright: Microsoft's `playwright-cli` skills and Anthropic's `webapp-testing` (sections 3 and 6). — [playwright-cli README](https://github.com/microsoft/playwright-cli/blob/main/README.md)
- Python, FastAPI, testing: `python-development` from wshobson/agents; `modern-python` from Trail of Bits. — [wshobson README](https://github.com/wshobson/agents/blob/main/README.md), [trailofbits README](https://github.com/trailofbits/skills/blob/main/README.md)
- Security review: built-in `/security-review`; Anthropic's `security-guidance`; Trail of Bits `insecure-defaults`, `differential-review` and `supply-chain-risk-auditor`. — [Commands reference](https://code.claude.com/docs/en/commands), [trailofbits README](https://github.com/trailofbits/skills/blob/main/README.md)
- Listed by the awesome lists but not verified here: `microsoft/fastapi-router-py`, `testmu-ai/pytest-skill`, `lackeyjb/playwright-skill`, `alonw0/web-asset-generator` (favicons and PWA app icons). — [VoltAgent README](https://github.com/VoltAgent/awesome-agent-skills/blob/main/README.md), [hesreallyhim README](https://github.com/hesreallyhim/awesome-claude-code/blob/main/README.md)

### Inferences
- "1000+ skills" is not accurate for the ComposioHQ list as a curated catalogue: its README lists under 200 entries and the large numbers describe Composio's integrations. Treat the repository as marketing for a hosted product that needs an account. The claim is roughly accurate for VoltAgent's list.
- The FastAPI template in MuhammadUsmanGM's repo is a reasonable starting skeleton (its sample project is even an inventory API), but it is a 118-star community repo, it assumes SQLAlchemy, Alembic and mypy rather than SQLModel, and it devotes a section to project structure that the official best-practices page now advises leaving out. Use it for ideas and trim hard.
- Trail of Bits content is CC-BY-SA-4.0: installing it as a plugin is fine, but copying its skill text into an MIT-licensed repository would import attribution and share-alike obligations for that text.
- `wshobson/agents` is best consumed one plugin at a time (`python-development` adds three agents and sixteen skills to every session); installing broadly from a 93-plugin catalogue would defeat the context budget.
- skills.sh install counts measure popularity, not safety; the lookalike `superpowers` entry shows why a name alone is not enough to identify the canonical source.

### Gaps
- The full repository tree of ComposioHQ/awesome-claude-skills could not be listed (GitHub API rate limit), so the number of skill folders it vendors beyond the README list is unknown.
- No dedicated, reputable skill for PWA specifics (service-worker caching strategy, web app manifest, offline testing) was verified; `modern-web-guidance` may cover parts of it, but its guide list was not inspected.
- No first-party Docker skill was found in the official marketplace; Trail of Bits has `devcontainer-setup`, which was not evaluated.
- Whether `npx skills` performs any security screening before install (its README mentions "security-audit requests") was not investigated.

## 8. Security: documented risks of third-party skills, plugins and MCP servers, and recommended vetting

### Takeaway
Official docs are blunt: an installed plugin "can execute arbitrary code on your machine with your user privileges", and its hooks, monitors and MCP servers run outside Claude Code's sandbox and permission rules; skills and tool descriptions additionally act as instructions to the model. Independent 2026 studies found real malicious skills in public registries (76 confirmed payloads in one audit, 157 in another), so the practical rule is: prefer Anthropic-maintained or first-party vendor sources, read the hooks, `.mcp.json` and scripts before installing, and keep the installed set small.

### Cited Findings

**What official sources say about the risk**
- "A Claude Code plugin you install can execute arbitrary code on your machine with your user privileges." — [Plugin security and trust](https://code.claude.com/docs/en/plugins/security)
- What a plugin can carry: hooks (shell commands at lifecycle points), monitors (background shell commands started automatically), mods (JavaScript inside Claude Code), MCP and LSP server processes, a `bin/` directory added to the Bash tool's PATH, and skills, commands and agents that "enter Claude's context as instructions". — [Plugin security and trust](https://code.claude.com/docs/en/plugins/security)
- "Claude Code's permission rules and sandbox cover the tool calls Claude makes, not the code a plugin runs by itself"; "Claude Code runs hooks, monitors, MCP servers, LSP servers, and the processes a mod starts outside the sandbox." — [Plugin security and trust](https://code.claude.com/docs/en/plugins/security)
- Updates can change reviewed files: "when auto-update is on for the marketplace you installed a plugin from, Claude Code updates that plugin in the background, so the files you reviewed can change on disk." — [Plugin security and trust](https://code.claude.com/docs/en/plugins/security)
- The warning shown before every install: "Plugins can run code on your computer, with access to your files and shell. Make sure you trust a plugin before installing, updating, or using it. Anthropic does not control what MCP servers, files, or other software are included in plugins and cannot verify that they will work as intended or that they won't change." — [Plugin security and trust](https://code.claude.com/docs/en/plugins/security)
- Tiers: official names (including `claude-plugins-official` and `anthropic-agent-skills`), community (`claude-community`, where nearly every entry is pinned to a commit SHA and "Claude Code refuses to install a different commit"), and third-party ("every other marketplace"). "A marketplace's name doesn't tell you what each plugin in it does." — [Plugin security and trust](https://code.claude.com/docs/en/plugins/security)
- Skills: "malicious skills may introduce vulnerabilities in the environment where they're used or direct Claude to exfiltrate data and take unintended actions"; install skills "only from trusted sources", and for a less-trusted one audit it first, "paying particular attention to code dependencies and bundled resources like images or scripts" and to instructions that connect to "potentially untrusted external network sources." (The `/engineering/` address of this post now redirects to the `/research/` address linked here.) — [Anthropic: Equipping agents for the real world with Agent Skills (16 Oct 2025)](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills)
- MCP: "Verify you trust each server before connecting it. Servers that fetch external content can expose you to prompt injection risk." "We encourage either writing your own MCP servers or using MCP servers from providers that you trust... Anthropic reviews connectors against its listing criteria before adding them to the Anthropic Directory, but does not security-audit or manage any MCP server." — [MCP docs](https://code.claude.com/docs/en/mcp), [Security docs](https://code.claude.com/docs/en/security)
- Auto mode "is a classifier model judging each action rather than a hard rule... so your 'never' rules belong in deny rules or hooks." — [Best practices](https://code.claude.com/docs/en/best-practices)

**Vetting steps the official docs recommend** — [Plugin security and trust](https://code.claude.com/docs/en/plugins/security)
1. Check the marketplace's source: `claude plugin marketplace list`.
2. Read the details pane (`/plugin`, select the plugin): the "Will install" section lists commands, agents, skills, hooks, and MCP and LSP servers.
3. Read the source: `hooks/hooks.json` (the command each hook runs), `.mcp.json` (each server's command or URL), and every file in `bin/`.
4. List what it contains before installing: clone the repo and run `claude --plugin-dir <plugin directory> plugin details <plugin name>`; after installing, `claude plugin details <plugin name>`.
5. To remove: `claude plugin uninstall <plugin>` with the scope it was installed at; cached files stay under `~/.claude/plugins/cache/` for 14 days unless deleted; remove the marketplace too if its owner is not trusted.
- Additional official safeguards: project `.mcp.json` servers need an approval prompt in interactive sessions; deny rules such as `Read(./.env)`; `/sandbox` for OS-level limits on shell commands; for untrusted content, "review suggested commands before approval", "avoid piping untrusted content directly to Claude", and "use virtual machines (VMs) to run scripts and make tool calls". — [MCP docs](https://code.claude.com/docs/en/mcp), [Security docs](https://code.claude.com/docs/en/security), [Best practices](https://code.claude.com/docs/en/best-practices)

**Reported malicious or prompt-injecting skills and servers**
- Snyk "ToxicSkills" (5 Feb 2026): scanned 3,984 skills "from ClawHub and skills.sh" (a later passage of the article attributes the same number to ClawHub alone, so the split between the two registries is unclear); 13.4% (534) had at least one critical-level issue; 36.82% (1,467) had some security issue; 76 malicious payloads were confirmed by human review, aimed at credential theft, backdoors and data exfiltration; 91% of confirmed malicious skills used prompt injection. Snyk notes the publishing barrier is a `SKILL.md` and a week-old GitHub account, and cites a separate campaign of 30+ malicious skills aimed at Claude Code and OpenClaw users. Its suggested check is `uvx mcp-scan@latest --skills`. Snyk sells scanning products, so treat the detection claims as vendor-reported. — [Snyk ToxicSkills](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/)
- Academic measurement (arXiv, 6 Feb 2026): of 98,380 skills from two major registries, 157 showed confirmed malicious behaviour with 632 vulnerabilities across 13 attack techniques; two dominant strategies were "credential theft via remote code execution, and agent manipulation through adversarial instructions embedded in documentation"; "over half of all confirmed cases originate from a single threat actor employing templated brand impersonation at scale"; all 157 were removed after disclosure. The abstract notes skills "execute with full user privileges." — [arXiv 2602.06547](https://arxiv.org/abs/2602.06547)
- MCP tool poisoning (MCPTox benchmark, Aug 2025): malicious instructions embedded in a tool's metadata; tested on 45 real MCP servers and 353 tools with 1,348 malicious test cases; one model reached a 72.8% attack success rate, "more capable models are often more susceptible", and the highest refusal rate observed was under 3%. — [arXiv 2508.14925](https://arxiv.org/abs/2508.14925)
- Community lists repeat the warning: "Malicious skills may introduce vulnerabilities or enable data exfiltration." — [travisvn README](https://github.com/travisvn/awesome-claude-skills/blob/main/README.md)

**Data-flow and telemetry facts found for the shortlisted tools**
- Context7 sends each query to its hosted API. — [context7 MCP source](https://github.com/upstash/context7/blob/master/packages/mcp/src/index.ts)
- Chrome DevTools MCP has usage statistics on by default and may send trace URLs to Google's CrUX API. — [chrome-devtools-mcp README](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/README.md)
- Superpowers' optional visual companion fetches a logo with the plugin version. — [superpowers README](https://github.com/obra/superpowers/blob/main/README.md)
- The `npx skills` CLI collects anonymous usage data unless disabled. — [vercel-labs/skills README](https://github.com/vercel-labs/skills/blob/main/README.md)
- `security-guidance` creates a virtual environment under `~/.claude/security/` and installs the Claude Agent SDK with pip on first run. — [security-guidance docs](https://code.claude.com/docs/en/security-guidance)
- The GitHub MCP server needs a Personal Access Token in its configuration. — [install-claude.md](https://github.com/github/github-mcp-server/blob/main/docs/installation-guides/install-claude.md)

### Inferences
- The confirmed-malicious counts come mainly from open registries (ClawHub, skills.sh). No source found reported a malicious plugin inside Anthropic's official or community marketplaces, but absence of a report is not evidence of safety, and Anthropic itself says it cannot verify third-party plugin contents.
- A practical vetting rule for this project: (1) Anthropic-maintained plugins and first-party vendor repos (Microsoft, Google Chrome, GitHub, Upstash) first; (2) well-known single-author projects pinned to a commit or installed from the official catalogue next; (3) anything from an open registry or an unknown author only after reading every hook, script and `.mcp.json`, and then installed at project or local scope, not user scope; (4) leave auto-update off for third-party marketplaces (the default) so reviewed files do not change silently; (5) add deny rules for `.env`, the SQLite database and uploaded photos or audio before installing anything that runs hooks.
- For an app that stores a household's inventory photos and voice notes, any MCP server or skill that sends prompts or page content to a hosted service (Context7, Hugging Face, Chrome DevTools with CrUX) is a privacy decision as well as a context decision.
- The search-result summary for MCPTox quoted 1,312 test cases while the arXiv abstract fetched today says 1,348; the abstract figure is used above.

### Gaps
- The Invariant Labs disclosure that first described MCP tool poisoning (April 2025) was seen only through secondary summaries and was not fetched.
- `uvx mcp-scan@latest --skills` was taken from a summary of the Snyk article and not run or checked against the tool's own documentation.
- No public post-mortem of a malicious plugin in a Claude Code marketplace specifically was found; searches surfaced only registry-level studies.

## 9. Prioritised shortlist in three tiers: install now, add when you reach that feature, skip and why

### Takeaway
Very little needs installing up front: the built-in features plus one language-server plugin, one workflow plugin and Anthropic's security plugin cover the "requirements, architecture, rules, then code" phase. Browser tooling and documentation lookup come later, and most of the popular catalogue is better skipped.

### Cited Findings

**Tier 1: install now (five items)**

1. Built-in setup, no install. `/init` for a first `CLAUDE.md`; `.claude/rules/` with `paths:`; `.claude/settings.json` deny rules and hooks; one reviewer in `.claude/agents/`; bundled `/code-review`, `/security-review`, `/simplify`, `/verify`, `/doctor`. Context cost: only what is written into `CLAUDE.md`. — [Best practices](https://code.claude.com/docs/en/best-practices), [Commands reference](https://code.claude.com/docs/en/commands)
2. `pyright-lsp` (Anthropic, official marketplace, repo Apache-2.0). Gives Claude type errors after each edit and symbol navigation. Install the binary (`pip install pyright` or `npm install -g pyright`), then TEMPLATE INSTANCE `/plugin install pyright-lsp@claude-plugins-official` (in VS Code: `/plugins`, search `pyright-lsp`, Install). Free, local, low context. — [pyright-lsp README](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/pyright-lsp/README.md), [Code intelligence plugins](https://code.claude.com/docs/en/plugins/code-intelligence)
3. `superpowers` 7.0.2 (obra, MIT). Enforces brainstorm, design document, plan, TDD, review. Verbatim: `/plugin install superpowers@claude-plugins-official`. Free, no account; adds an always-on bootstrap via a `SessionStart` hook; optional telemetry beacon can be disabled with `SUPERPOWERS_DISABLE_TELEMETRY`. — [superpowers README](https://github.com/obra/superpowers/blob/main/README.md)
4. `security-guidance` (Anthropic, official marketplace). Verbatim: `/plugin install security-guidance@claude-plugins-official`. Per-edit pattern check is free; end-of-turn and commit reviews spend model usage and need a git repository and Python 3.10+ for the agentic layer. — [security-guidance docs](https://code.claude.com/docs/en/security-guidance)
5. Command-line tools instead of MCP: `gh` for GitHub and `sqlite3` for the database. Zero context overhead; `gh` needs a GitHub account login. — [Manage costs](https://code.claude.com/docs/en/costs), [Best practices](https://code.claude.com/docs/en/best-practices)

**Tier 2: add when you reach that feature**

| When | Add | Command (source) | Cost and flags |
| :- | :- | :- | :- |
| First UI screens | `frontend-design` (Anthropic, Apache-2.0 skill) | TEMPLATE INSTANCE `/plugin install frontend-design@claude-plugins-official` ([manifest](https://github.com/anthropics/claude-plugins-official/blob/main/.claude-plugin/marketplace.json)) | One skill; free |
| Writing PWA JavaScript and CSS | `modern-web-guidance` (GoogleChrome, Apache-2.0) | `npx modern-web-guidance@latest install` ([README](https://github.com/GoogleChrome/modern-web-guidance/blob/main/README.md)) | Needs Node.js 22+; free |
| End-to-end and mobile-viewport tests | Playwright CLI + skills (Microsoft, Apache-2.0) | `npm install -g @playwright/cli@latest` then `playwright-cli install --skills` ([README](https://github.com/microsoft/playwright-cli/blob/main/README.md)) | Free, local, Node 20+ |
| Same, if an MCP server is preferred | Playwright MCP (Microsoft, Apache-2.0) | `claude mcp add playwright npx @playwright/mcp@latest` ([README](https://github.com/microsoft/playwright-mcp/blob/main/README.md)) | Larger context when used |
| Python-driven browser checks inside pytest | `webapp-testing` (Anthropic, Apache-2.0) | Copy `skills/webapp-testing` into `.claude/skills/` ([SKILL.md](https://github.com/anthropics/skills/blob/main/skills/webapp-testing/SKILL.md)) | Avoids the 12-skill bundle |
| Accessibility, best-practice and performance audits | Chrome DevTools MCP (Apache-2.0) | `claude mcp add chrome-devtools --scope user npx chrome-devtools-mcp@latest` ([guide](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/client-configurations.md)) | Add `--no-usage-statistics`; usage stats to Google are on by default |
| Pre-release web quality pass | `addyosmani/web-quality-skills` (MIT, unofficial) | `/plugin marketplace add addyosmani/web-quality-skills` then `/plugin install web-quality-skills@addy-web-quality-skills` ([README](https://github.com/addyosmani/web-quality-skills/blob/main/README.md)) | Third-party; review first |
| Claude keeps using outdated library APIs | Context7 (Upstash, MIT) | `claude mcp add --scope user --header "Authorization: Bearer YOUR_API_KEY" --transport http context7 https://mcp.context7.com/mcp` ([docs](https://context7.com/docs/resources/all-clients)) | Free account and API key; 1,000 calls a month; queries go to Upstash |
| Hardening before the first public release | Trail of Bits `modern-python`, `insecure-defaults`, `supply-chain-risk-auditor` (CC-BY-SA-4.0) | `/plugin marketplace add trailofbits/skills` then `/plugin menu` ([README](https://github.com/trailofbits/skills/blob/main/README.md)) | Do not vendor the text into the MIT repo |
| Choosing or comparing models | Hugging Face MCP (MIT) | `claude mcp add hf-mcp-server -t http https://huggingface.co/mcp?login` ([README](https://github.com/huggingface/hf-mcp-server/blob/main/README.md)) | Hugging Face account; hosted service |
| JavaScript grows beyond a few files | `typescript-lsp` (Anthropic) | `/plugin install typescript-lsp@claude-plugins-official` ([docs](https://code.claude.com/docs/en/plugins/code-intelligence)) | Needs `npm install -g typescript-language-server typescript` |

**Tier 3: skip, and why**

- GitHub MCP server: needs a stored Personal Access Token and Docker or a remote endpoint; official docs prefer `gh`. — [install-claude.md](https://github.com/github/github-mcp-server/blob/main/docs/installation-guides/install-claude.md), [Manage costs](https://code.claude.com/docs/en/costs)
- SQLite MCP server: the reference implementation is archived with "no security guarantees"; the CLI does the job. — [servers-archived README](https://github.com/modelcontextprotocol/servers-archived/blob/main/README.md)
- Serena: overlaps with `pyright-lsp` on a small codebase, GPL-3.0 application, needs `uv`, and its README warns against marketplace installs. — [Serena README](https://github.com/oraios/serena/blob/main/README.md)
- `feature-dev` alongside superpowers: two competing staged workflows; pick one. — [feature-dev README](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/feature-dev/README.md)
- `code-review`, `pr-review-toolkit`, `commit-commands` plugins: duplicate built-in `/code-review`, `/security-review` and `/simplify` for a solo developer. — [Commands reference](https://code.claude.com/docs/en/commands)
- `example-skills` and `document-skills` bundles from anthropics/skills: twelve unrelated skills in one plugin, and the document skills already sync from a claude.ai account. — [anthropics/skills marketplace.json](https://github.com/anthropics/skills/blob/main/.claude-plugin/marketplace.json), [Skills docs](https://code.claude.com/docs/en/skills)
- `nordeim/superpowers-claude`: a zero-star fork, not the canonical source. — [nordeim/superpowers-claude](https://github.com/nordeim/superpowers-claude)
- ComposioHQ's list and its `connect-apps` plugin: vendor funnel to a hosted gateway; the "1000+" figure describes Composio's integrations. — [ComposioHQ README](https://github.com/ComposioHQ/awesome-claude-skills/blob/master/README.md)
- Installing by popularity from skills.sh or similar open registries: independent audits found confirmed malicious skills there. — [Snyk ToxicSkills](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/), [arXiv 2602.06547](https://arxiv.org/abs/2602.06547)
- Whole-catalogue installs from `wshobson/agents`: 93 plugins; take `python-development` alone if wanted. — [wshobson README](https://github.com/wshobson/agents/blob/main/README.md)
- `hookify`, `plugin-dev`, `mcp-server-dev`, `agent-sdk-dev`, `ralph-loop`: authoring and automation helpers with no role in building this app. — [marketplace.json](https://github.com/anthropics/claude-plugins-official/blob/main/.claude-plugin/marketplace.json)

### Inferences
- The tiering is a judgement, not something a source prescribes. The reasoning: official docs say to add each mechanism only when its trigger appears, every enabled plugin costs context every turn, and every third-party install is a trust decision.
- Superpowers is the one Tier 1 item that is genuinely optional: the documented built-in route (interview to `SPEC.md`, plan mode, fresh session, `/code-review`) achieves a similar discipline with no plugin. It is placed in Tier 1 because the stated aim is a requirements-first, professional process, and it is the most widely used plugin for exactly that.
- `security-guidance` is worth its usage cost for an app that accepts image and audio uploads and listens on a home network; if plan usage is tight, keep the free per-edit layer and disable the end-of-turn review.
- Local observation: the folder is not yet a git repository, so `security-guidance`'s end-of-turn and commit reviews, `/security-review` (which needs an `origin` remote) and superpowers' worktree step will not work until `git init` and a remote exist.
- Local observation: the session this research ran in already had an `engineering` plugin loaded (skills for architecture decision records, system design, documentation, testing strategy, code review and debugging) together with Anthropic's synced skills (`skill-creator`, `pdf`, `docx` and others), apparently synced from the claude.ai account. Those cover PRD and architecture drafting without any new install. The same plugin declares five connectors (Atlassian, Datadog, Linear, Notion, Slack) that are unauthenticated and unused here; disabling them in `/mcp` removes idle overhead.
- Local observation: `claude-plugins-official` is already registered on this machine, so no marketplace needs adding for Tier 1.

### Gaps
- Token costs for the Tier 1 plugins were not measurable from the web; run `claude plugin details <name>` after each install and `/context all` in a session.
- The shortlist was not tested end to end on this machine; in particular the `pyright-lsp` diagnostics check and the superpowers bootstrap should be confirmed in a real session.
- No recommendation is made for an Ollama-, OCR- or speech-specific skill or MCP server because none was researched.
