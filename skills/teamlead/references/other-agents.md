# Codex and Gemini agents

How a Claude Code or Codex lead runs agents from another vendor. Use one only when the lead chose it, for the project or for a task, and record the choice in memory. It works like any other agent: one task, one worktree, a brief, a PR and your review. It runs in herdr or tmux, not as a built-in sub-agent.

The lead installs the program and signs in once, in their own terminal, before you open an agent. Never handle a key yourself.

**Which Gemini program.** Google has two, and the lead's account decides:

| Account | Program | herdr kind |
|---|---|---|
| Paid Gemini API key, Vertex AI or a Code Assist licence | Gemini CLI, `gemini` | `gemini` |
| Personal Google account, free, AI Pro or AI Ultra | Antigravity CLI, `agy` | `agy` |

Gemini CLI stopped serving personal accounts on 18 June 2026.

**Model.** Code goes to the strongest model the account offers, docs and read-only work to a smaller one. List them with `/model` in Codex, `gemini --list-models` or `agy models`. Put the model in the label as usual. High-stakes work still gets its independent review, preferably from a different vendor's model: it misses different things.

## Commands

Open the worktree and its workspace as in `herdr.md`, then:

| Operation | Codex | Gemini CLI | Antigravity CLI |
|---|---|---|---|
| Start | `herdr agent start <name> --kind codex --pane <root pane> -- -m <model>` | `herdr agent start <name> --kind gemini --pane <root pane> -- --model <model> --approval-mode auto_edit --skip-trust` | `herdr agent start <name> --kind agy --pane <root pane> -- --model <model> --mode accept-edits` |
| Prompt | `herdr agent prompt <name> "Read CLAUDE.md (or AGENTS.md), then the brief .pm/<slug>-001.md in this worktree, and carry it out. Report in English when done."` | the same | the same |
| Read, watch, close | as in `herdr.md` | as in `herdr.md` | as in `herdr.md` |
| Resume, in the worktree | start with `-- resume --last`, after checking the latest session belongs to this task | add `--resume latest` to the start command | add `--continue` |

In tmux, run the same program and flags in the window instead of `claude …`.

- **Name the rules file in the prompt.** Codex reads `AGENTS.md` and Gemini CLI reads `GEMINI.md`. Don't count on any of them to read `CLAUDE.md` by itself.
- **Leave the Claude parts out of the brief:** sub-agents on Sonnet, the auto-mode classifier.
- **`--skip-trust` is for the lead's own repo.** Without it Gemini CLI asks "Do you trust the files in this folder?" in every new worktree. `agy` has no such flag and asks once per folder.
- **`idle` is not always ready.** herdr shows the trust question and the sign-in screen as `idle`, and a prompt sent then answers the wrong question. After the start, read the pane (`herdr pane read <pane>`) and prompt only when the input box is there. Sign-in belongs to the lead.
- **Shell commands still ask.** Codex follows the sandbox and approval settings in the lead's own config; leave its requests for more access to the lead. In the Gemini programs, `auto_edit` and `accept-edits` approve file edits only, so tests, `git` and `gh` stop for approval. Ask the lead which commands to allow in the program's own settings (Gemini CLI: `tools.allowed`, e.g. `["run_shell_command(git)", "run_shell_command(npm test)"]`). `--approval-mode yolo` and `--dangerously-skip-permissions` approve everything: use them only if the lead says so.
- **An agent that stops at once** may have a failed request (wrong key, used-up quota). The error is on its screen.
- **Windows:** if PowerShell blocks scripts, `herdr agent start` times out because npm installs `gemini` as a script. The lead can allow local scripts for their user (`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`).
