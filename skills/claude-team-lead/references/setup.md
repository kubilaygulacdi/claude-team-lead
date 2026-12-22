# Setup: a new project, and the GitHub bot

## New project

1. `.pm/` in `.gitignore`; create `.pm/briefs/` and `.pm/HANDOFF.md` from the template.
2. Add the "How we work" block (`templates/claude-how-we-work.md`) to the repo's `CLAUDE.md`, adapted (high-stakes areas, bot or no bot). Add the exact commands that check work in this repo: tests, one test file, typecheck, lint. Leave out what an agent finds by reading the code.
3. Make sure `dev` exists and is the default branch; `main` is releases. (If the lead wants `main` as the default, PRs pass `--base dev`.)
   - In a new repo only the **first commit** goes on `main`; `dev` branches off it. Every later change, the TL's own setup fixes included (a file removed, a `CLAUDE.md` tweak), goes to `dev` only, through a PR. Never push it to `main` and fast-forward `dev` after it: `main` moves only on a release the lead approved.
   - Don't plan to amend and force-push a setup commit: the auto-mode classifier blocks it. Make a follow-up commit instead.
4. **Enforce what must never happen.** A line in a prompt or `CLAUDE.md` is guidance, not a guarantee. Propose to the lead, for the few rules without exceptions:
   - a GitHub branch rule on `main` and `dev` that requires a PR (where the GitHub plan offers it);
   - Claude Code deny rules for files no agent may read, such as `.env`;
   - CI on every PR for the checks that decide a merge.
5. Turn on GitHub's "Automatically delete head branches", so merged PR branches don't pile up: `gh api -X PATCH repos/<o>/<r> -F delete_branch_on_merge=true`.
6. Add the repo to the bot's installation (below) and pick the preview port pair (`references/previews.md`).
7. Record the lead's preferences in memory (language, report style, go gate, model rules).

## GitHub bot

Agent-written GitHub text (PRs, issues, comments, review findings) goes out as the lead's GitHub App: `~/.config/github-bot/bot-gh <gh args>` (e.g. `bot-gh pr create --base dev …`). One App for all the lead's repos, installed on selected repos; Issues RW, PRs RW, Contents R. It cannot push or merge: pushing uses git, merging stays with the TL (lead's `gh`). No "🤖" prefix.

New machine or repo: the lead creates the App (GitHub → Settings → Developer settings → GitHub Apps; webhook off; those permissions) or adds the repo to its installation, and puts `app-id` and `private-key.pem` (chmod 600, never print it) in `~/.config/github-bot/` next to a copy of `scripts/bot-gh`. Test: `bot-gh api /installation/repositories`. Ask before adding an allow rule for the wrapper.
