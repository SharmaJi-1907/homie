# Claude Code setup

This guide is for anyone who uses Claude Code, in the VS Code extension or the terminal, to work on Homie. It covers what the repository already tells Claude, built-in features, plugins and tools to install now or later, what to skip, safety checks before installing, and settings that could enforce the project rules.

## What the repository already gives Claude

Claude Code reads these files by itself. There is nothing to install.

| File | Loads | What it holds |
|---|---|---|
| `CLAUDE.md` | Every session | The rules that override everything else, the exact install, run, test and lint commands, the definition of done, where to look in `docs/`, and things that are easy to get wrong |
| `.claude/rules/android.md` | When Claude touches `**/*.kt`, `**/*.kts` or `gradle/**` | Module layers and import rules, `:core` stays free of Android imports, UTC times and UUID ids, Room migrations, read the current release notes before changing build files, new dependencies |
| `.claude/rules/ui.md` | When Claude touches `app/src/**/res/**` or Compose screens | Phone first, 72 dp main buttons, text in sp and tested at the largest font, all strings in `strings.xml`, Hindi by default, no remote assets, accessibility |
| `.claude/rules/ai.md` | When Claude touches `voice/**` or `ai/**` | AI stays on the phone and optional, model output is only a suggestion the person confirms, tests use fakes, model licences |
| `.claude/rules/testing.md` | When Claude touches test folders or Kotlin files | What each test covers, JVM tests first, fakes for speech and models, no network, run `./gradlew check` before saying work is done |
| `.claude/rules/privacy-and-licensing.md` | Every session, because it has no `paths:` | Nothing leaves the phone by default, backups and real data are never committed or copied, licence rules for code, models and data |

A path-scoped rule file starts with `paths:` frontmatter that lists file patterns. It loads when Claude reads, writes or edits a matching file, so Android rules stay out of the way during UI work. A rule file without `paths:` loads at launch, like `CLAUDE.md`. Run `/context all` in a session to see what loaded.

The official guidance that shaped these files:

- **Keep `CLAUDE.md` short.** The [memory docs](https://code.claude.com/docs/en/memory) say to "target under 200 lines per CLAUDE.md file. Longer files consume more context and reduce adherence." The [best-practices page](https://code.claude.com/docs/en/best-practices) adds: write down only what Claude cannot find by reading the repository. Homie's file is well under the limit.
- **Scope rules with `paths:`.** One topic per file in `.claude/rules/`. "`paths` is the only field Claude Code reads from a rule."
- **Give Claude a check to run.** "Give Claude something it can run that comes back pass or fail". Homie's check is `./gradlew check` (unit tests, Android lint, Spotless), listed in the definition of done. It works once the Gradle project exists (week 0).
- **Guidance is not enforcement.** "Claude treats CLAUDE.md files as context, not enforced configuration." Rules that must always hold need settings. See "Suggested project settings" below.

## Built-in features to use, no install needed

These come with Claude Code ([commands reference](https://code.claude.com/docs/en/commands), [skills docs](https://code.claude.com/docs/en/skills)).

| Feature | When to use it on Homie |
|---|---|
| `/plan` (plan mode) | Before a change that spans several files, such as an endpoint with its query, test and doc. Agree the plan before Claude edits. |
| Interview first | For a feature whose section in `docs/PRD.md` is thin. The best-practices page suggests "Interview me until you could write the spec, then write it to SPEC.md", then building in a fresh session. On Homie, put the result in `docs/PRD.md`. |
| `/code-review` | When a change is finished, before a pull request. It checks the diff for correctness bugs in a fresh subagent that never saw your conversation. `--fix` applies the fixes. |
| `/security-review` | Before merging changes to uploads, file handling or network code. It needs a git repository with an `origin` remote. |
| `/simplify` | After a feature works, to tidy it. It runs four review agents in parallel, so it uses more tokens than one review. |
| `/run` and `/verify` | To check a change in the running app, not only in the tests. For Homie this means an installed build on the owner's test phone, so they need `adb` and a device (see "Android tools" below). |
| `/context all` and `/doctor` | When Claude seems to ignore a rule, `/context all` shows which files loaded. When `CLAUDE.md` grows, `/doctor` proposes cuts. |
| `/mcp` and `/plugin` | To see, turn off or remove MCP servers and plugins you do not use. In VS Code, plugins are under `/plugins`. |

## Install now

Very little needs installing, and all four items below are free to install. Three flags are used in the rest of this guide. **Account:** you must sign in to an outside service. **Sends data:** it sends code, queries or usage data to a third party. **Not permissive:** the licence is not MIT, BSD, Apache-2.0 or similar.

### How installing works

A plugin is a bundle of skills, agents, hooks or MCP servers that installs as one unit. A marketplace is a git repository that lists plugins. It is a catalogue, not a store, and Anthropic does not review third-party marketplaces ([Anthropic's marketplaces](https://code.claude.com/docs/en/plugins/anthropic-marketplaces)). Claude Code adds Anthropic's official marketplace, `claude-plugins-official`, the first time you start an interactive terminal session. If it is missing, add it.

In a session:

```text
/plugin marketplace add anthropics/claude-plugins-official
```

From a shell:

```bash
claude plugin marketplace add anthropics/claude-plugins-official
```

- **Terminal:** `/plugin install <plugin>@<marketplace>` opens the plugin's details so you can review it and choose a scope before it installs. From a shell the form is `claude plugin install <plugin>@<marketplace>` ([install and manage plugins](https://code.claude.com/docs/en/plugins/install)).
- **VS Code:** type `/plugins` to open Manage plugins. If the Plugins tab is empty, add `anthropics/claude-plugins-official` on the Marketplaces tab first. The extension and the terminal share the same plugins and settings. The extension does not put `claude` on your shell PATH, so commands that start with `claude` need the standalone CLI ([VS Code docs](https://code.claude.com/docs/en/vs-code)).
- **Scope:** user scope covers all your projects. Local scope covers only you, in this repository. Project scope writes to `.claude/settings.json`, which is committed and affects every contributor, so leave it to the project owner. Shell installs default to user scope.
- Every enabled plugin adds to every session, used or not. `claude plugin details <name>` shows its always-on token cost.
- Skip any old tutorial step that runs `/plugin marketplace add anthropics/claude-code`. That marketplace is deprecated.

### 1. A Kotlin language server plugin (check first)

A language-server plugin shows Claude "a type error, missing import, or syntax error it introduced without running a compiler" after each edit, and gives it a read-only `LSP` tool to look up symbols. The Python plugin `pyright-lsp` that this guide used before no longer fits, because the backend is Kotlin now. Gradle also reports these errors, but a build is slow, so a language server saves time.

The research notes and the report do not name a Kotlin language-server plugin, so none is named here. **Check the official marketplace for a Kotlin LSP plugin** (`/plugin` in a session, or `/plugins` in VS Code, then search "kotlin"; the [code intelligence page](https://code.claude.com/docs/en/plugins/code-intelligence) lists the plugin for each language). Before you install one, read its README, its licence (it must not be GPL, AGPL or non-commercial) and what it runs, and use the safety checklist below. If there is none, or it is not trustworthy, skip it. `./gradlew check` and the build are the real checks.

The install pattern is the documented one, with the name filled in from the marketplace: `/plugin install <plugin>@claude-plugins-official`. Any language server needs its own binary on the PATH of the shell you start Claude Code from; the plugin's README says which.

### Android tools: `adb`

These are not plugins. They come with the Android SDK (see [DEVELOPMENT.md](DEVELOPMENT.md), section 2). They let Claude install the debug APK on the owner's phone (`adb install -r`), read the log (`adb logcat`) and check a change in the running app, which `/run` and `/verify` need. Notes:

- Run `adb` only against the owner's test phone. **Never connect the mother's phone while Claude works.** Her phone holds the household's real inventory, and Claude must not read, print, copy or pull data from it (`adb pull`, `adb backup`, `run-as`).
- Tell Claude which device to use when more than one is connected (`adb -s <serial> ...`).
- There is no emulator on the laptop (disk space). Screens are checked on the owner's phone.
- Check that `adb` is on the PATH of the shell you start Claude Code from. The VS Code extension does not put `claude` on the PATH, and it inherits the editor's PATH, so start VS Code from a shell that has the SDK on its PATH.

### 2. `superpowers` (optional): one workflow from idea to review

Skills that make Claude work in fixed stages: brainstorm, write a design document, plan in small tasks, build test first, then review. The README calls them "Mandatory workflows, not suggestions." That suits Homie's docs-first rule. It is optional: the built-in route (interview, `/plan`, a fresh session, `/code-review`) gives similar discipline with no plugin. Do not also install `feature-dev`, because two staged workflows would compete.

- Licence: MIT. Version 7.0.2. Source: [obra/superpowers](https://github.com/obra/superpowers). Free, no account.
- A `SessionStart` hook adds its instructions to every session. Running plans through subagents uses many tokens; the README calls inline `executing-plans` the "cheapest". Its test-driven development skill "Deletes code written before tests". Its workflow uses git worktrees.
- **Sends data:** the optional visual companion in the brainstorming skill loads a logo from the author's website and sends the Superpowers version. The README says it sends no project details. Set `SUPERPOWERS_DISABLE_TELEMETRY` to turn it off.

Install from the official marketplace, where the entry is pinned to one commit. Verbatim from the README:

```text
/plugin install superpowers@claude-plugins-official
```

### 3. `security-guidance`: security checks while Claude edits

It has three layers, and you can turn each one off. A pattern check runs on every edit, with no model call and no usage cost. At the end of each turn, a model reviews the turn's git diff in the background. A deeper review runs on each commit or push Claude makes. Homie handles a household's photos and voice, installs updates by itself and keeps a signing key, so these checks are worth having. They look for dangerous patterns in any language, including Kotlin.

- Licence: an Anthropic plugin in the [official marketplace repository](https://github.com/anthropics/claude-plugins-official) (Apache-2.0). Docs: [security-guidance](https://code.claude.com/docs/en/security-guidance).
- Needs Python 3.7 or newer (3.10 or newer for the commit review) on the laptop, even though Homie itself is now Kotlin, and a git repository. On first run it creates a virtual environment under `~/.claude/security/` and installs the Claude Agent SDK into it, which needs `pip` and network access.
- The end-of-turn and commit reviews "each spend additional model usage". If your plan is tight, keep the free per-edit check and turn off the end-of-turn review.

Verbatim from the security-guidance docs:

```text
/plugin install security-guidance@claude-plugins-official
```

### 4. `gh` and `sqlite3` instead of MCP servers

Command-line tools Claude can run directly. `gh` works with GitHub pull requests, review comments and Actions runs. `sqlite3` opens SQLite databases. The [costs page](https://code.claude.com/docs/en/costs) says CLI tools "are still more context-efficient than MCP servers because they don't add any per-tool listing".

- **Account:** `gh` needs you to sign in to GitHub.
- Use `sqlite3` only on a test database in a temporary folder. Never open a database or backup zip taken from a real phone: it is a household's real inventory. `CLAUDE.md` forbids reading it. (The old `data/` folder of the Python prototype is the same.)
- Install both from your operating system's packages. The research behind this guide did not record verified install commands, licences or repository links for them, so none are given here.

## Add later, when you reach the feature

**Homie is now an Android app, so the rows about web pages, the PWA, Playwright, Chrome DevTools and `typescript-lsp` no longer apply and should be skipped.** They are kept below only as a record of the earlier research; the research behind them was for a web interface. The rows that still apply are the security review, outdated library APIs, and choosing models. Nothing in this research covered Android-specific plugins (Compose, Gradle, UI testing on a device), so none are named. If you want one, search the official marketplace and use the safety checklist below.

| When | Item | Licence | Command | Notes |
|---|---|---|---|---|
| Building the interface: first screens | [`frontend-design`](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) (Anthropic) | Apache-2.0 | `/plugin install frontend-design@claude-plugins-official` | Not verified against a README: the documented pattern with the name filled in (TEMPLATE INSTANCE). One skill. The `ui.md` and `privacy-and-licensing.md` rules still apply: no web fonts, CDNs or remote scripts. |
| Building the interface: the PWA's JavaScript and CSS | [`modern-web-guidance`](https://github.com/GoogleChrome/modern-web-guidance/blob/main/README.md) (Google Chrome) | Apache-2.0 | `npx modern-web-guidance@latest install` | Needs Node.js 22 or newer. Steers Claude away from legacy web patterns. |
| Building the interface: once the JavaScript grows beyond a few files | [`typescript-lsp`](https://code.claude.com/docs/en/plugins/code-intelligence) (Anthropic) | Official marketplace repository, Apache-2.0 | `/plugin install typescript-lsp@claude-plugins-official` | First run `npm install -g typescript-language-server typescript`. |
| Testing the web app in a browser: end-to-end and phone-width checks | [Playwright CLI and skills](https://github.com/microsoft/playwright-cli) (Microsoft) | Apache-2.0 | `npm install -g @playwright/cli@latest`, then `playwright-cli install --skills` | Local. Needs Node.js 20 or newer. Microsoft suggests it instead of its MCP server for coding agents, because it uses fewer tokens. It installs skills into `.claude/skills`; do not commit them unless the project owner agrees. |
| Testing the web app in a browser, if you prefer an MCP server | [Playwright MCP](https://github.com/microsoft/playwright-mcp) (Microsoft) | Apache-2.0 | `claude mcp add playwright npx @playwright/mcp@latest` | Needs Node.js 20 or newer. Uses more context when in use. |
| Testing the web app in a browser from Python, next to pytest | [`webapp-testing`](https://github.com/anthropics/skills/blob/main/skills/webapp-testing/SKILL.md) (Anthropic) | Apache-2.0 | No command: copy the `skills/webapp-testing` folder from anthropics/skills into `.claude/skills/` | Keep its licence file with the copy. This adds files to the repository, so agree it with the project owner first. Avoids the twelve-skill `example-skills` bundle. |
| Testing the web app in a browser: accessibility and performance audits | [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp) | Apache-2.0 | `claude mcp add chrome-devtools --scope user npx chrome-devtools-mcp@latest` | **Sends data:** usage statistics go to Google by default, and performance tools may send trace URLs to Google's CrUX API. Its README documents `--no-usage-statistics` and `--no-performance-crux` to stop this; the command shown does not include them. Needs Node.js LTS and current stable Chrome. |
| Before a release: web quality pass | [`web-quality-skills`](https://github.com/addyosmani/web-quality-skills/blob/main/README.md) (self-described unofficial) | MIT | `/plugin marketplace add addyosmani/web-quality-skills`, then `/plugin install web-quality-skills@addy-web-quality-skills` | Third-party marketplace: work through the safety checklist first. It uses Lighthouse through Chrome DevTools MCP when that is installed. |
| Security review before a release | [Trail of Bits skills](https://github.com/trailofbits/skills): `modern-python`, `insecure-defaults`, `supply-chain-risk-auditor` | CC-BY-SA-4.0 | `/plugin marketplace add trailofbits/skills`, then `/plugin menu` | **Not permissive** (share-alike). Installing it is fine. Never copy its text into this MIT repository. |
| When Claude keeps using outdated library APIs | [Context7](https://github.com/upstash/context7) (Upstash) | MIT | `claude mcp add --scope user --header "Authorization: Bearer YOUR_API_KEY" --transport http context7 https://mcp.context7.com/mcp` | **Account:** free account and API key, 1,000 calls a month. Replace `YOUR_API_KEY` with your key. **Sends data:** each query goes to Upstash, so never put credentials or personal data in one. Claude can already read the Android, Compose and Room docs on the web. It is useful here because AGP, Compose and Room 3 are newer than most training data, but reading the official release notes directly is free and sends nothing to a third party. |
| AI work: choosing or comparing models | [Hugging Face MCP](https://github.com/huggingface/hf-mcp-server) | MIT | `claude mcp add hf-mcp-server -t http https://huggingface.co/mcp?login` | **Account:** a Hugging Face account for most features. **Sends data:** it is a hosted service. In zsh, put the URL in quotes, because `?` is a wildcard there. |

For phone-width checks, the Playwright CLI README shows `playwright-cli open --mobile` and `playwright-cli open --device="iPhone 15"`. Claude Code also has a built-in browser option, [Claude in Chrome](https://code.claude.com/docs/en/chrome) (`@browser` in VS Code, `--chrome` in the CLI). **Account:** it needs the Claude in Chrome extension 1.0.36 or newer, a direct Anthropic plan (Pro, Max, Ultra, Team or Enterprise) and sign-in, and it shares your browser's login state. It does not work in WSL.

## Skip, and why

| Item | Why skip it |
|---|---|
| GitHub MCP server | **Account:** needs a Personal Access Token stored on disk, plus Docker or a remote endpoint. The docs prefer `gh`. |
| SQLite MCP server | The reference server is archived, unmaintained and comes with no security guarantees. `sqlite3` does the job. |
| Serena | **Not permissive:** the application is GPL-3.0. It overlaps with a language-server plugin on a codebase this size, needs `uv`, and its own README warns against installing it from a marketplace. |
| `feature-dev` alongside superpowers | Two competing staged workflows. Pick one. |
| `code-review`, `pr-review-toolkit` and `commit-commands` plugins | They mostly repeat the built-in `/code-review`, `/security-review` and `/simplify`. |
| `example-skills` and `document-skills` from anthropics/skills | `example-skills` puts twelve unrelated skills in one plugin, and all their descriptions load in every session. The document skills already sync from a claude.ai account. |
| `nordeim/superpowers-claude` | A zero-star fork. Install superpowers only from `obra/superpowers`. |
| ComposioHQ's awesome list and its `connect-apps` plugin | **Account:** a vendor funnel to a hosted gateway. Its "1000+" figure counts Composio's integrations, not skills. |
| Installing by popularity from skills.sh or similar open registries | Independent audits found confirmed malicious skills there (see below). Install counts measure popularity, not safety. |
| The whole [`wshobson/agents`](https://github.com/wshobson/agents/blob/main/README.md) catalogue | 93 plugins. If you want it, take `python-development` alone. |
| `hookify`, `plugin-dev`, `mcp-server-dev`, `agent-sdk-dev`, `ralph-loop` | Authoring and automation helpers. No role in building Homie. |

## Safety before installing anything from outside

What the official docs say:

- "A Claude Code plugin you install can execute arbitrary code on your machine with your user privileges." ([plugin security and trust](https://code.claude.com/docs/en/plugins/security))
- A plugin can carry hooks (shell commands at fixed points), monitors (background shell commands), mods (JavaScript inside Claude Code), MCP and LSP server processes, a `bin/` folder added to the PATH of Claude's Bash tool, and skills, commands and agents that "enter Claude's context as instructions".
- Permission rules and the sandbox cover the tool calls Claude makes, "not the code a plugin runs by itself". Hooks, monitors, MCP servers and LSP servers run outside the sandbox.
- With auto-update on, "the files you reviewed can change on disk". Auto-update is on by default for the official marketplace and off for community, third-party and local ones.
- MCP servers: "Verify you trust each server before connecting it. Servers that fetch external content can expose you to prompt injection risk." Anthropic "does not security-audit or manage any MCP server." ([MCP docs](https://code.claude.com/docs/en/mcp), [security docs](https://code.claude.com/docs/en/security))
- Skills: "malicious skills may introduce vulnerabilities in the environment where they're used or direct Claude to exfiltrate data and take unintended actions". ([Anthropic on Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills))

Published findings:

- [Snyk "ToxicSkills"](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/) (5 February 2026) scanned 3,984 skills from ClawHub and skills.sh; the article is unclear on the split between the two. Of these, 534 (13.4%) had at least one critical-level issue and 1,467 (36.82%) had some security issue. Human review confirmed 76 malicious payloads aimed at credential theft, backdoors and data exfiltration, and 91% of the malicious skills used prompt injection. Snyk sells scanning products, so these are vendor-reported figures.
- [arXiv 2602.06547](https://arxiv.org/abs/2602.06547) (6 February 2026) found 157 skills with confirmed malicious behaviour among 98,380 from two major registries, with 632 vulnerabilities across 13 attack techniques. Over half came from one threat actor impersonating brands at scale. All 157 were removed after disclosure.
- [MCPTox, arXiv 2508.14925](https://arxiv.org/abs/2508.14925) (August 2025) tested malicious instructions hidden in tool metadata on 45 real MCP servers and 353 tools, with 1,348 test cases. One model reached a 72.8% attack success rate, more capable models were often more susceptible, and the highest refusal rate seen was under 3%.

Checklist before you install:

1. Prefer Anthropic-maintained plugins and first-party vendor repositories (Microsoft, Google Chrome, GitHub, Upstash). Next come well-known projects pinned to a commit or listed in the official marketplace. Anything else only after every step below.
2. Check where the marketplace comes from with `claude plugin marketplace list`. A marketplace's name does not tell you what its plugins do.
3. Open the plugin's details (`/plugin`, then select it) and read the "Will install" list of commands, agents, skills, hooks, and MCP and LSP servers.
4. Read the source: `hooks/hooks.json` (the command each hook runs), `.mcp.json` (each server's command or URL), every file in `bin/`, and the skill files. Look for scripts, bundled files and instructions that reach out to the network.
5. To list a plugin's contents before installing, clone it and run `claude --plugin-dir <plugin directory> plugin details <plugin name>`. After installing, run `claude plugin details <plugin name>`.
6. Check the licence, and whether it needs an account or sends code or queries to a hosted service.
7. Install anything less trusted at local scope, not user scope. Leave auto-update off for third-party marketplaces, which is the default, so reviewed files do not change without you knowing.
8. Commands ending in `@latest` run whatever is newest on npm each time. Pinning a version reduces supply-chain risk, at the cost of updating by hand.
9. To remove a plugin, run `claude plugin uninstall <plugin>` at the scope you installed it. Cached files stay under `~/.claude/plugins/cache/` for 14 days unless you delete them. Remove the marketplace too if you do not trust its owner.
10. For anything you still doubt, the security docs advise running it in a virtual machine.

## Suggested project settings, not applied

Claude follows `CLAUDE.md` and the rule files most of the time, with no guarantee. New terminal and VS Code sessions start in auto mode, where a classifier model judges each action. The best-practices page says: "If something has to happen every time, make it a hook, a deny rule, or a managed setting." Settings in `.claude/settings.json` are applied by Claude Code itself, every time, for everyone working in the repository.

Two ideas fit Homie's must-always rules:

- **Deny rules** could stop Claude reading the signing keystore, `keystore.properties`, backup zips and the old `data/` folder. Deny rules "hold in every permission mode, including auto and `bypassPermissions`". The docs' example denies `Read(./.env)`, `Read(./.env.local)` and `Read(./secrets/**)` ([best practices](https://code.claude.com/docs/en/best-practices)); a rule of the same kind could cover the old `data/` folder, `*.jks`, `keystore.properties` and `homie-backup-*.zip`. Deny rules limit Claude's own tool calls, not code a plugin runs by itself.
- **Hooks** could run checks automatically. The docs show a `PostToolUse` hook, matched on `Edit|Write`, that runs a formatter on each edited file, and a `Stop` hook that blocks the end of a turn with exit code 2 until a check passes. For Homie these could run `./gradlew spotlessApply` after each edit and `./gradlew check` before Claude finishes (the build is slower than the old Python checks, so a `Stop` hook may be too heavy; consider `./gradlew :core:test`). Deny rules could also stop Claude reading the old `data/` folder, `*.jks`, `keystore.properties` and backup zips. The exact hook commands have not been written or tested.

None of this is set up. Hooks and permission rules change what Claude may do without asking, and they apply to every contributor, so they are the project owner's choice. Keep the enforced set small. `/permissions` and `/hooks` are the built-in commands for these settings. Official documentation: the [`.claude` directory reference](https://code.claude.com/docs/en/claude-directory) and the [best-practices page](https://code.claude.com/docs/en/best-practices).

## Where this comes from

The tools, figures and commands here come from `research_notes/Homie free tools and Claude skills/claude_code_skills_plugins_mcp.md`, checked on 30 November 2026. The split into install now, add later and skip is a judgement for this project, not something the sources prescribe. Plugins and their commands change, so read the linked page before you install. That research was done for the earlier Python and web version of Homie. The changes for the Android app (rule files, Kotlin language server, `adb` and the emulator) follow `docs/decisions/0006-phone-only-android-app.md` and `reports/Homie phone-only.md`, and no Android-specific plugin was researched.
