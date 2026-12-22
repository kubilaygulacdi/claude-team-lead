# Previews

Use the `dev-start` / `dev-stop` skills where installed; they handle ports, PIDs and Windows. By hand:

- `main` and `dev` previews run detached from their own worktrees on a fixed port pair (n / n+1).
- Feature previews: an agent runs its own on a free port above the pair and stops it when done, **by its own PID only**. Never `pkill`/`killall` a dev server: that takes the dev preview down with it.
- When the lead wants to see an unmerged PR, start a detached preview yourself from the task worktree on a free port (`setsid nohup npm run dev -- -p <port> … &`, log under `~/.local/state/dev-start/<repo>/`), give the local and LAN URLs, and stop it after the merge.
  - Record the PID of the process that listens on the port, `ss -ltnp 'sport = :<port>'` (Windows: `netstat -ano`), not `$!`. `$!` is often not the server: `cd x && setsid nohup … &` backgrounds the whole chain as a subshell, and `npm run dev` starts the server as a child. Killing the wrong PID leaves the server running.
- If the dev preview is down, check its log, then restart it.
