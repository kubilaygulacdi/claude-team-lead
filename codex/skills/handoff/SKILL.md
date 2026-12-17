---
name: handoff
description: Check and update the project handoff before ending a Codex session. Use for handoff requests, questions about whether it is safe to reset or close the session, or before suggesting /new. Works without a team lead.
---

# Handoff before /new

Read [the shared handoff checklist](../../../skills/handoff/SKILL.md) in full and
follow it with these substitutions.

- Use `/new` for `/clear`. Only the user starts the new session.
- Use the [bundled template](../../../skills/claude-team-lead/templates/HANDOFF.md) when a handoff file is missing.
  Check AGENTS.md as well as CLAUDE.md for project-specific instructions.
- Check the actual agents, tools, background jobs and previews used here.
  For a herdr notifier, include its pane, PID, log and restart instructions.
- Use the project's existing memory, including shared Claude memory when
  configured. Otherwise keep durable preferences in the ignored `.pm/`
  directory. Do not copy secrets or unrelated project details.

If the user is only asking about the skill itself, answer the question
without starting a handoff.
