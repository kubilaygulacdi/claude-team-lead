# teamlead

Run your software project from [Claude Code](https://claude.com/claude-code) or Codex. One session acts as the **team lead (TL)** and coordinates coding agents in separate Git worktrees.

You tell the TL what you want. The TL hands each task to its own coding agent, checks the result and merges it. Changes of a few lines it makes itself, through the same pull request. You only make the decisions.

## How it works

1. You describe a task in chat.
2. The TL writes a short brief and starts a coding agent for it, in its own git worktree and branch. The brief states the outcome, the limits and how to check the result; the agent decides how to build it.
3. The agent does the work and opens a pull request.
4. The TL reviews the pull request. Risky changes (security, money, data, public APIs) also get a second, independent review.
5. The TL merges it into `dev`. You check `dev`.
6. When you say so, `dev` is released to `main`.

Nothing is built without your go, and nothing reaches `main` without your OK.

## Why use it

- **Parallel work without chaos:** every task runs in its own worktree, so several agents can work at once.
- **The right model for each task:** the strongest model writes all code, a cheaper one handles docs and lookups, each with a matching effort level. Each agent's name shows its model, so you always see which one is working.
- **Review on every change:** each pull request is checked before it is merged; the risky ones are checked twice.
- **A clean history:** one commit per pull request, tagged releases.
- **Watch agents work.** A Codex lead runs its workers in herdr. A Claude Code lead can use built-in agents, herdr or tmux.
- **Mix coding agents:** in herdr or tmux, tasks can go to Claude Code, Codex or Gemini agents.
- **Picks up where it left off:** a handoff file lets a new session continue the project.

## Install

> [!IMPORTANT]
> Version 3.0.0 renamed `claude-team-lead` to `teamlead`. If you have the old one, [switch to the new name](#switching-from-claude-team-lead).

### Codex

Add the GitHub marketplace once in a terminal with Codex CLI and Git.

```bash
codex plugin marketplace add kubilaygulacdi/teamlead --ref main
```

Open `/plugins` in Codex, select **Team Lead**
and install it. You can also install from the terminal with
`codex plugin add teamlead@teamlead`.

Start a new session in your project and try either prompt.

- `$teamlead:teamlead Plan the next change and wait for my go.`
- `$teamlead:handoff Can I start a new session with /new?`

To update both skills from inside Codex CLI, run the shell command below
and start a new session. Omit the leading `!` in a regular terminal.

```text
!codex plugin marketplace upgrade teamlead
```

To run workers, start Codex in the project’s [herdr](https://herdr.dev)
workspace. The optional notifier uses Python 3 on Linux and macOS.
Handoff works on its own without herdr or Claude Code.

<details>
<summary>Switching from standalone skills or keeping the Python installer</summary>

If you previously ran `codex/install.py`, install the plugin first. After
confirming it appears in `codex plugin list`, move your old `teamlead`
and `handoff` directories out of `$CODEX_HOME/skills` (default
`~/.codex/skills`) to a backup. Keep any personal edits. This avoids loading
both copies in the next session.

For standalone skills with the short names `$teamlead` and
`$handoff`, skip the plugin and use Git and Python 3.8+.

```bash
git clone https://github.com/kubilaygulacdi/teamlead.git
python3 teamlead/codex/install.py
```

To update a standalone installation, run

```bash
git -C teamlead pull --ff-only
python3 teamlead/codex/install.py --update
```

The installer backs up existing skill directories outside the skills folder
when you pass `--update`. It prints the backup path.

</details>

### Claude Code

```
/plugin marketplace add kubilaygulacdi/teamlead
/plugin install teamlead@teamlead
```

Update later with `/plugin marketplace update teamlead`.

Open Claude Code in your project and say something like *"be the team lead for this project"*. The first time, it asks a few questions and sets the repo up. After that you just talk to it.

For a stand-up message, ask *"write my daily"*: it summarizes the major work since the last working day and what comes next, ready to paste into your team chat.

When a task ends and the team lead's context usage is above 50%, it prepares a handoff before starting another task. You decide when to start a fresh session.

Before you clear a session, ask *"can I clear?"*. It checks that the handoff file holds everything a new session needs, fills in what is missing, and tells you whether clearing is safe or what to wait for. This works in any project.

## Switching from claude-team-lead

Install `teamlead` as above and remove the old plugin, so both copies don't load. The workflow and your project files (`.pm/`, `CLAUDE.md`) stay the same.

Claude Code:

```
/plugin uninstall claude-team-lead@claude-team-lead
/plugin marketplace remove claude-team-lead
```

Codex:

```bash
codex plugin remove claude-team-lead@claude-team-lead
codex plugin marketplace remove claude-team-lead
```

If you used `codex/install.py`, run it from the new checkout with `--update`. It moves the old `claude-team-lead` skill to the backup.

## What's inside

- `codex/` contains the Codex installer, skill instructions and herdr notifier.
- `skills/teamlead/SKILL.md`: the playbook the TL follows.
- `skills/daily/SKILL.md`: writes your daily stand-up message (yesterday / today) for the current project.
- `skills/handoff/SKILL.md`: before a `/clear`, checks the handoff file and says whether clearing is safe.
- `references/`: how to run agents with herdr or tmux, use Codex or Gemini agents, set up a project, release and run previews. The TL reads each only when it needs it.
- `scripts/`: watch agents, clean up merged worktrees, post to GitHub as a bot.
- `templates/`: brief, handoff and `CLAUDE.md` templates.

## Requirements

Use Codex or Claude Code with Git and the GitHub CLI (`gh`) for the pull request workflow. The optional GitHub bot script uses Python 3 and OpenSSL.

Gemini agents need herdr or tmux and one of Google's programs: Gemini CLI with a paid API key or a Code Assist licence, or Antigravity CLI with a personal Google account.

## License

MIT
