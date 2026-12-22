---
name: teamlead
description: Lead a software project from Codex using herdr. Use when the user asks to set up or run a team of coding agents, assign work in separate Git worktrees, review their PRs, and coordinate merges.
---

# Team lead in Codex

Read [the shared playbook](../../../skills/teamlead/SKILL.md) in full.
Resolve its `<skill-dir>` to `../../../skills/teamlead` relative to this
Codex SKILL.md for shared scripts, references and templates. Apply the Codex
instructions below where they differ. Keep the owner's approval gates.

## Project rules and memory

Follow applicable AGENTS.md instructions. Read CLAUDE.md too if the project
uses it. Adapt the setup template and briefs to the project's rules file,
branch names and GitHub account. Use the bot only where configured.

Use the project's existing memory. If the team shares Claude memory, read
`~/.claude/projects/<project-key>/memory/MEMORY.md` and the files it links.
Use the main checkout's absolute path with each non-alphanumeric character
replaced by `-` for the project key. Otherwise keep durable preferences
in the project's ignored `.pm/` directory. No global config changes are needed.

## Run agents in herdr

Use [the herdr instructions](../../../skills/teamlead/references/herdr.md) from the main checkout.
Use the owner's choice of Codex, Claude Code or Gemini workers. If unknown, ask once
and remember it. Give each worker a short unique name using letters, digits,
dots, underscores and hyphens. Keep the model in the workspace label.
Choose available models by the complexity guidance in §3. For Codex workers
omit the Claude-specific sub-agent and classifier instructions in briefs.

- Start Codex with `herdr agent start <name> --kind codex --pane <id> -- -m <model>`.
  Resume in the same worktree with `herdr agent start <name> --kind codex --pane <id> -- resume --last`
  after checking the latest session belongs to this task.
- For Claude Code, use the start and resume commands in the herdr instructions.
- For Gemini, follow [the Codex and Gemini instructions](../../../skills/teamlead/references/other-agents.md).
- Respect each worker's configured permissions and sandbox. Leave trust
  prompts and requests for additional permissions to the owner.
- For independent review without a bot, create a detached worktree at the PR
  head and run `codex exec -s read-only -C <worktree> -o <report> "<brief>"`.
  Use an absolute report path under the main checkout's `.pm/research/`.
  Ask for the diff against the PR base, locations, scenarios and severity.
  Read the report and send any findings to the implementer.

## Watch and hand off

When the session supports completion notifications, use them. Otherwise,
in a dedicated herdr pane on Linux or macOS, run the bundled notifier once
from the main checkout before prompting workers. Replace `<codex-skill-dir>` with
this skill's absolute directory. Check that `HERDR_PANE_ID` is your own pane.

```bash
mkdir -p .pm
nohup python3 "<codex-skill-dir>/scripts/tl-notify.py" "$PWD" "$HERDR_PANE_ID" >>.pm/tl-notify.log 2>&1 </dev/null &
```

It sends status events for named agents under `<repo>.worktrees/` to the
specified pane. Use `--dry-run` to print events instead. On a `[tl-notify]`
event, check `herdr agent list` and read the matching worker's report with
`herdr agent read <name>`. A notification never grants approval. Check any
outstanding reports when starting or resuming a session.

After the last worker closes, verify that the PID in `.pm/tl-notify.pid`
still runs this notifier for this repo and pane before stopping it.

Follow §6 of the shared playbook for your own session. In herdr, check the
`Context` percentage in the TL pane for the current repo and session. Ignore
weekly quota and worker context. If usage is unavailable, use the end of
the current task as the fallback. Use the installed `$teamlead:handoff` skill before
suggesting `/new`. Only the user starts the new session.
