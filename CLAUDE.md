# Claude Code Instructions

This is the **dotfiles repo** — shell config, tool configs, Claude Code files, and the
`docs/homebrain/` knowledge base for the HomeBrain home-automation stack. Most of this file is
dotfiles maintenance (shell, install.sh, tools); the HomeBrain section below is a pointer, not a
duplicate of its docs.

## Worktree discipline

**Make every repository change in an isolated git worktree — never edit files, commit, or run
mutating git commands directly on `main`.**

- Before starting any change, create/enter a worktree: use the **EnterWorktree** tool, or the
  fallback `git worktree add .claude/worktrees/<name> -b <branch> <base>`. Worktrees live under
  `.claude/worktrees/` (untracked — they never pollute git status).
- **Base it on the up-to-date default branch.** Keep `main` pushed so the worktree's default base
  (`origin/main`) is current; if `main` is ever ahead of `origin/main`, branch from local `HEAD`.
- Commit on the worktree branch, then integrate via merge or PR, then remove the worktree. Keep
  `main` clean.
- Applies to all tracked files (shell config, tool configs, `claude/`, `docs/`, install scripts).
  Scratchpad/throwaway files outside the repo are not repository changes and are exempt.

## HomeBrain work

HomeBrain = the Home Assistant / Music Assistant / ceiling-speaker stack documented under
`docs/homebrain/`. Those docs are the **source of truth**. Before doing any HomeBrain work, read in
this order:

1. **`docs/homebrain/ONBOARDING.md` first** — the authoritative onboarding / current-state doc.
2. **`docs/homebrain/CHANGELOG.md`** — latest operational changes.
3. The relevant **design/plan docs** for your task (e.g. the F1 / F1-R designs and the plans under
   `docs/homebrain/plans/`).

**HomeBrain state pointer** (detail lives in `ONBOARDING.md` — do not duplicate it here): Inc 0
complete · Inc 1 radio complete · F1/F1-R complete · Speaker reconnect fixed.

## Operating rules (live systems)

The HomeBrain host and Home Assistant are **live**. Without explicit approval:

- Do **not** touch the live host.
- Do **not** SSH — unless the user specifically asks for a read-only check.
- Do **not** restart any service.
- Do **not** modify Home Assistant scripts (or automations/entities/exposure).
- Do **not** expose new ChatGPT tools.

Always:

- **Never** print, log, stage, or commit secrets (tokens, keys, cookies).
- Do **not** stage unrelated files — commit only what the task touches.
- Keep docs, code, and runtime/config changes in separate commits where practical.

## Commits and PRs

- Do NOT mention Claude, Claude Code, or AI in commit messages or PR descriptions
- No `Co-Authored-By: Claude` lines in commits
- Write commit messages as if authored by a human developer

**`main` is protected — every change reaches it by PR.** A direct `git push origin main` is
blocked by a hook.

**Opening a PR: use `claude/scripts/gh-dotfiles.py`, never plain `gh`.** This machine's `gh` is
authenticated as the **work** account `constantinmalii`, which has only read access to
`constantin-malii/dotfiles` (`push: false`), so `gh pr create` fails with a permissions error that
looks like a bug and isn't. Pushing is unaffected — that goes over SSH (`github-work` → `id_work`),
which does have write.

```bash
python ~/.claude/scripts/gh-dotfiles.py --check                 # confirm the token and account
python ~/.claude/scripts/gh-dotfiles.py pr create --base main \
    --head <branch> --title "..." --body-file <path>
python ~/.claude/scripts/gh-dotfiles.py pr edit <number> --body-file <path>
python ~/.claude/scripts/gh-dotfiles.py --self-test             # offline; no token needed
```

The wrapper reads a fine-grained token from `~/.github-personal/.credentials-dotfiles`
(property `api_token`; override with `DOTFILES_GH_TOKEN_FILE`), scrubs every `GH_*`/`GITHUB_*`
variable from the child environment so the work credentials cannot leak in, pins `GH_REPO`,
verifies the login is `constantin-malii` before every call, and allows only a short list of
subcommands — read operations plus `pr create` and `pr edit`. `pr edit` is there because a PR
description goes stale as review changes the branch beneath it, and the next reviewer reads it as
the truth; `pr merge` and `pr close` remain refused. **The token is Metadata read + Contents read + Pull requests write — deliberately no
Contents write**, so it cannot push, delete branches or merge. Widening it widens every call.

⚠️ The token file is separate from `~/.github-personal/.credentials` (the clsk token, scoped to a
different repository) so the two expire and are revoked independently. Never print either, and
never pass a token on a command line.

---

## Shell Config

**Always edit `shell/` — never `~/`**
- `shell/.bashrc`, `shell/.bash_profile`, `shell/.gitconfig`, `shell/starship.toml` are the source of truth
- `~/.bash_profile` etc. are deployed copies — they get overwritten by `bash install.sh`
- If asked to add/change an alias or function, edit the file in `shell/`

**Local override pattern**
- `~/.bashrc.local` and `~/.gitconfig.local` are gitignored and per-machine — never committed
- Company-specific aliases, work paths, and personal git identity belong there, not in `shell/`
- Do not move content from `~/.bashrc.local` into the committed shell files

**Intentionally removed from `shell/.bash_profile`**
The following were in the original `~/.bash_profile` but removed because they are work-machine-specific.
They live in `~/.bashrc.local` on work machines — do not add them back to `shell/`:

```bash
# Work repo navigation
alias prj='cd /c/Users/ConstantinMalii/source/repos'
alias sym='cd /c/Users/ConstantinMalii/source/repos/symend'

# Visual Studio solutions (Symend)
alias gk='start .../Gatekeeper.sln'
alias dd='start .../DataDesigner.sln'
alias sx='start .../SegmentExplorer.sln'

# VS Code workspaces (Symend)
alias code-sym='code .../symend.code-workspace'
alias code-chrome='code .../chrome-extensions.code-workspace'
```

## Tool Configs

Tool-specific configs live in `config/` and are deployed by `install.sh`:

| File | Deployed to |
|------|-------------|
| `config/lazygit.yml` | `~/.config/lazygit/config.yml` |
| `config/lazydocker.yml` | `~/.config/lazydocker/config.yml` |

When changing lazygit or lazydocker settings, edit the files in `config/` and run `bash install.sh`.

To sync settings changed in the UI back to the repo:
```bash
cp ~/.config/lazygit/config.yml ~/repos/dotfiles/config/lazygit.yml
cp ~/.config/lazydocker/config.yml ~/repos/dotfiles/config/lazydocker.yml
```

## Tools (winget)

When a new tool is installed on this machine and should be available on all machines:
1. Run: `winget export -o winget-packages.json`
2. Commit the updated `winget-packages.json`

## Custom Node tools

`tools/` holds small standalone Node CLIs that aren't part of Claude Code (skills/scripts) and
aren't winget packages. Each has its own `package.json` and is **not** auto-installed by
`install.sh` — set up manually per tool.

**Prerequisite: Node.js 18+.** It is deliberately not in `winget-packages.json`, so a machine
bootstrapped by the steps above has no `node`/`npm` and the setup below fails at `npm install`.
Install it first: `winget install OpenJS.NodeJS.LTS`.

**The shell aliases ship everywhere; the dependencies do not.** `install.sh` deploys
`shell/.bash_profile` to every machine, so `url2pdf` and `url2pdf-login` exist as commands
immediately and fail with `Cannot find module 'playwright'` until the per-tool setup is run.
`verify.sh` does **not** check these tools, so a clean `verify.sh` says nothing about them.

- `tools/url2pdf` — renders a URL to PDF via headless Chrome (Playwright). Setup:
  `cd tools/url2pdf && npm install && npx playwright install chromium`. Usage:
  `url2pdf <url> [output.pdf] [--state <state-name>]` (aliases defined in `shell/.bash_profile`).
  - For pages behind a login: `url2pdf-login <url> [state-name]` opens a visible browser, waits for
    you to log in manually (including any email/OTP step), then saves the session to
    `tools/url2pdf/.states/<state-name>.json`. The default name is the URL's hostname **with dots
    and other punctuation replaced by dashes** — `wiki.example.com` becomes `wiki-example-com`.
    `url2pdf-login` prints the exact path it wrote. Pass `--state <state-name>` to `url2pdf` to
    reuse that session across any page on the same site.
  - **Sessions expire.** `url2pdf` detects the usual case (a redirect off the requested host) and
    exits non-zero telling you to re-run `url2pdf-login`. It cannot catch every variant, so if a
    PDF comes back looking like a login screen, that is why — re-capture the session.
  - Tests: `cd tools/url2pdf && npm test` (uses Node's built-in runner; no Playwright needed —
    it covers argument handling and filename derivation, not the browser).
  - `tools/url2pdf/.states/` holds live session cookies — gitignored, never commit it, never print
    its contents. State names are restricted to `[A-Za-z0-9._-]` precisely because the name becomes
    a filename, and a `..` in it would write credentials outside that gitignore.

---

## Agent Task Guide

Use this section when asked to perform common maintenance tasks in this repo.

### Verify install is complete

```bash
bash verify.sh
```

Checks: local override files, shell files, SSH connections, Atlassian credentials, Claude scripts/skills, tool configs (lazygit, lazydocker), Windows Terminal, CLI tools. Returns exit code 0 on success, 1 if anything is missing.

### Bootstrap a new machine

Follow this exact sequence — do not skip steps:

```bash
# 1. Generate SSH keys (if ~/.ssh/id_work and ~/.ssh/id_personal don't exist)
ssh-keygen -t ed25519 -C "work@company.com" -f ~/.ssh/id_work -N ""
ssh-keygen -t ed25519 -C "personal@email.com" -f ~/.ssh/id_personal -N ""

# 2. Create ~/.ssh/config (if it doesn't exist)
cat > ~/.ssh/config << 'EOF'
Host github-work
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_work

Host github-personal
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_personal
EOF

# 3. Show public keys for the user to add to GitHub
cat ~/.ssh/id_work.pub
cat ~/.ssh/id_personal.pub
# STOP — tell the user to add these to the correct GitHub accounts before continuing

# 4. Test SSH (after user confirms keys are added)
ssh -T git@github-work      # must say: Hi constantin-malii!
ssh -T git@github-personal  # must say: Hi constantinmalii!

# 5. Clone and install
git clone git@github-work:constantin-malii/dotfiles.git ~/repos/dotfiles
cd ~/repos/dotfiles && bash install.sh        # installs everything
# Or selectively:
#   bash install.sh --claude   # only Claude Code files (skills, commands, agents)
#   bash install.sh --shell    # only shell configs (.bash_profile, .gitconfig, starship)
#   bash install.sh --config   # only tool configs (lazygit, lazydocker, terminal)
#   bash install.sh --include media-arr   # also install an optional (home-only) skill

# 6. Create local identity
printf '[user]\n\tname = Your Name\n\temail = you@email.com\n' > ~/.gitconfig.local

# 7. Create local overrides
touch ~/.bashrc.local
# Ask the user what REPOS_DIR should be and what work aliases to add

# 8. Install CLI tools (all listed in winget-packages.json)
winget import winget-packages.json --ignore-unavailable

# 9. Install tools not on winget (requires chocolatey)
choco install navi curlie ctop -y

# 10. Set up Atlassian credentials
bash ~/.claude/scripts/setup-credentials-interactive.sh

# 11. Add community marketplaces and install Claude Code plugins
# Community marketplaces
claude plugin marketplace add alirezarezvani/claude-skills        # → "claude-code-skills"
claude plugin marketplace add OthmanAdi/planning-with-files       # → "planning-with-files"
claude plugin marketplace add daymade/claude-code-skills          # → "daymade-skills"

# Superpowers suite
claude plugin install superpowers@claude-plugins-official
claude plugin install engineering-skills@claude-code-skills
claude plugin install finance-skills@claude-code-skills
claude plugin install c-level-skills@claude-code-skills

# Product & project management
claude plugin install product-skills@claude-code-skills
claude plugin install pm-skills@claude-code-skills

# Development workflow
claude plugin install commit-commands@claude-plugins-official
claude plugin install code-review@claude-plugins-official
claude plugin install pr-review-toolkit@claude-plugins-official
claude plugin install skill-creator@claude-plugins-official

# Project maintenance
claude plugin install claude-md-management@claude-plugins-official
claude plugin install claude-code-setup@claude-plugins-official
claude plugin install security-guidance@claude-plugins-official

# Planning & research
claude plugin install planning-with-files@planning-with-files
claude plugin install deep-research@daymade-skills

# Spec-driven development commands (manual — not a plugin)
# Clone: git clone https://github.com/Pimzino/claude-code-spec-workflow.git /tmp/spec-workflow
# Copy commands: cp /tmp/spec-workflow/.claude/commands/spec-*.md ~/.claude/commands/

# 12. Verify
bash verify.sh
```

### Add a new shell alias or function

1. Edit `shell/.bash_profile` in the repo (not `~/.bash_profile`)
2. Place in the appropriate section (aliases by category, functions near similar functions)
3. Run `bash install.sh` to deploy
4. Run `source ~/.bash_profile` to activate in current session
5. Commit

### Add a new CLI tool

1. Install the tool: `winget install Publisher.ToolName`
2. Update the manifest: `winget export -o winget-packages.json`
3. Add any aliases or config to `shell/.bash_profile` if needed
4. Run `bash install.sh` if shell changes were made
5. Commit both `winget-packages.json` and any shell changes

### Add a new Claude script

1. Create the script in `claude/scripts/`
2. If it belongs to a skill, add it to the `SKILL_SCRIPTS` mapping in `install.sh`
3. Run `bash install.sh --only <skill>` to deploy
4. Test: `bash ~/.claude/scripts/<script-name>.sh`
5. Commit

### Machine-specific (optional) skills

A skill that only makes sense on some machines (e.g. `media-arr`, home NAS only) gets an `.optional`
marker file in its directory. `install.sh` then skips it on a full/`--claude` install unless run with
`--include <skill>`; once installed it is kept up to date. `verify.sh` reports a missing optional skill
as OK, not as a failure. `bash install.sh --list` marks optional skills.

### Add a new agent

Agents are reusable subagent definitions available in every project.

1. Create `claude/agents/<name>.md` in the repo
2. Run `bash install.sh` to deploy to `~/.claude/agents/`
3. Commit

Format: standard Claude Code agent markdown with `name`, `description`, and instructions.

### Add a new command

Commands are custom slash commands available in every project.

1. Create `claude/commands/<name>.md` in the repo
2. Run `bash install.sh` to deploy to `~/.claude/commands/`
3. Commit

Format: standard Claude Code command markdown.

### Update Atlassian credentials

```bash
bash ~/.claude/scripts/setup-credentials-interactive.sh
```

Credentials are stored in `~/.atlassian/credentials` (gitignored — never committed).

### Troubleshoot SSH wrong account

```bash
ssh -T git@github-work      # check which account is returned
ssh -T git@github-personal
cat ~/.ssh/config            # verify IdentityFile mapping
ssh-add -l                  # check if agent is overriding config
```

If SSH agent is overriding config, force the key:
```bash
ssh -i ~/.ssh/id_work -T git@github.com
```

### Roll back a bad install

```bash
ls ~/.claude/.backup-*      # find latest backup timestamp
cp -r ~/.claude/.backup-TIMESTAMP/* ~/.claude/
# Also restore shell files if they were changed:
cp ~/.claude/.backup-TIMESTAMP/.bashrc ~/.bashrc
cp ~/.claude/.backup-TIMESTAMP/.bash_profile ~/.bash_profile
cp ~/.claude/.backup-TIMESTAMP/.gitconfig ~/.gitconfig
source ~/.bash_profile
```
