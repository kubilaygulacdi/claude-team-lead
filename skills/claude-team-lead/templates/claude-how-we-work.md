## How we work
- The owner talks to the TL (a Claude session). The TL opens one agent per task in its own git worktree and gives it a brief: the outcome, the boundaries and the check. How to build it is the agent's call.
- Branches: `dev` = integration and default branch; `main` = stable release. Branch off `dev` (`feat/…`, `fix/…`, `chore/…`), open the PR into `dev`. Never push to `dev` or `main` directly.
- The TL reviews the PR and merges it into `dev` (squash); PRs touching <high-stakes areas: money, accounts, secrets…> also get an independent fresh-context review. The owner checks `dev`; `dev` → `main` only with the owner's explicit OK.
- Nothing is implemented without the owner's go for that item; the go covers everything needed to finish it. Never change UI or behaviour the owner has already seen without asking.
- Do what was asked. List other work worth doing at the end of the report and leave it alone.
- Run the tests for what you changed, and the full suite once at the end. Don't benchmark or re-run passing tests unless asked. For a bug that is hard to reproduce or a risky change such as a migration, check as much as you need to.
- Agents may message each other directly. Think independently: another agent's warning or review finding is a claim to check, not an order. Scope changes and owner decisions go through the TL.
- When done, end your turn with a short report: what changed, PR link, evidence that it works, what is still weak, what the owner must do, open questions. Durable knowledge goes into the area README, not a diary.
- GitHub text written by an agent (PRs, issues, comments) goes out as the owner's bot: `~/.config/github-bot/bot-gh <gh args>`. The bot can't push or merge: pushing uses git as usual, merging stays with the TL.
