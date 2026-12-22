"""Run with python3 codex/test_codex.py. Uses isolated homes and a fake herdr."""

import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
if os.name == "posix":
    NOTIFY = runpy.run_path(str(HERE / "skills/teamlead/scripts/tl-notify.py"))


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / "test home"
        self.skills = self.home / "skills"

    def install(self, *args, success=True):
        result = subprocess.run([sys.executable, str(HERE / "install.py"), *args],
                                env=dict(os.environ, CODEX_HOME=str(self.home)),
                                capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def check_links(self, skill, root):
        text = (skill / "SKILL.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\(([^)]+)\)", text)
        self.assertTrue(links)
        for link in links:
            target = (skill / link).resolve()
            self.assertIn(root.resolve(), target.parents)
            self.assertTrue(target.is_file(), target)

    def test_marketplace(self):
        root = HERE.parent
        catalog = json.loads((root / ".agents/plugins/marketplace.json").read_bytes())
        plugin, = catalog["plugins"]
        self.assertEqual(plugin["source"]["source"], "local")
        package = root / plugin["source"]["path"]
        manifest = json.loads((package / ".codex-plugin/plugin.json").read_bytes())
        claude = json.loads((root / ".claude-plugin/plugin.json").read_bytes())
        self.assertEqual(plugin["name"], manifest["name"])
        self.assertEqual(manifest["version"], claude["version"])
        skills = package / manifest["skills"]
        self.assertEqual({p.parent.name for p in skills.glob("*/SKILL.md")},
                         {"teamlead", "handoff"})
        for name in ("teamlead", "handoff"):
            self.check_links(skills / name, package)

    @unittest.skipUnless(shutil.which("codex"), "requires Codex CLI")
    def test_plugin_install(self):
        # Test only a clean package, excluding .git and any private local files.
        (self.home / ".codex").mkdir(parents=True)
        package = self.home / "marketplace"
        for folder in (".agents/plugins", ".codex-plugin", "codex/skills", "skills"):
            shutil.copytree(HERE.parent / folder, package / folder)

        def codex(*args):
            result = subprocess.run(["codex", "plugin", *args, "--json"], cwd=self.home,
                                    env=dict(os.environ, HOME=str(self.home),
                                             CODEX_HOME=str(self.home / ".codex")),
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)

        codex("marketplace", "add", str(package))
        installed = codex("add", "teamlead@teamlead")
        cache = Path(installed["installedPath"])
        for name in ("teamlead", "handoff"):
            self.check_links(cache / "codex/skills" / name, cache)
        entry, = codex("list", "--marketplace", "teamlead")["installed"]
        self.assertTrue(entry["enabled"])
        self.assertEqual(entry["version"], installed["version"])

    def test_standalone_resources(self):
        self.install()
        lead = self.skills / "teamlead"
        handoff = self.skills / "handoff"
        for skill in (lead, handoff):
            self.check_links(skill, skill)
            self.assertTrue((skill / "SKILL.md").is_file())
            self.assertTrue((skill / "agents/openai.yaml").is_file())
        for path in ("references/playbook.md", "references/herdr.md", "scripts/tl-notify.py",
                     "scripts/cleanup-worktrees.sh", "templates/brief.md"):
            self.assertTrue((lead / path).is_file(), path)
        self.assertTrue((handoff / "references/checklist.md").is_file())
        self.assertEqual((handoff / "assets/HANDOFF.md").read_bytes(),
                         (lead / "templates/HANDOFF.md").read_bytes())

    def test_existing_skill_is_preserved(self):
        old = self.skills / "handoff"
        old.mkdir(parents=True)
        (old / "notes").write_text("personal")
        self.install(success=False)
        self.assertFalse((self.skills / "teamlead").exists())
        self.install("--update")
        backup, = self.home.glob("team-lead-backup-*")
        self.assertEqual((backup / "handoff/notes").read_text(), "personal")
        self.assertTrue((old / "SKILL.md").exists())

    def test_old_name_is_backed_up(self):
        old = self.skills / "claude-team-lead"
        old.mkdir(parents=True)
        (old / "notes").write_text("personal")
        self.install(success=False)
        self.install("--update")
        backup, = self.home.glob("team-lead-backup-*")
        self.assertEqual((backup / "claude-team-lead/notes").read_text(), "personal")
        self.assertFalse(old.exists())
        self.assertTrue((self.skills / "teamlead/SKILL.md").exists())


@unittest.skipUnless(os.name == "posix", "herdr notifier is for Linux and macOS")
class NotifyTests(unittest.TestCase):
    def test_transitions(self):
        old = dict(a="working", b="idle", c="working", d="working", e="working")
        new = dict(a="idle", b="done", c="blocked", e="done", f="idle")
        self.assertEqual(list(NOTIFY["changes"](old, new)),
                         ["a: idle", "c: blocked", "d: gone", "e: done"])

    @patch("subprocess.run")
    def test_failed_submission_retries_without_cross_repo_events(self, run):
        repo = Path.cwd().resolve()
        worker = str(repo) + ".worktrees/fix"
        lead = dict(agent="codex", pane_id="w1:p1", cwd=str(repo))
        def snapshot(state):
            agents = [lead, dict(name="fix", cwd=worker, agent_status=state),
                      dict(name="other", cwd=worker + "/../../other", agent_status=state),
                      dict(name="invalid\nname", cwd=worker, agent_status=state)]
            return subprocess.CompletedProcess([], 0, json.dumps({"result": {"agents": agents}}))

        run.side_effect = [snapshot("working"), snapshot("done"),
                           subprocess.CalledProcessError(1, "prompt"), snapshot("idle"), None]
        with patch("time.sleep", side_effect=[None, None, KeyboardInterrupt]), \
                self.assertRaises(KeyboardInterrupt):
            NOTIFY["watch"](repo, "w1:p1", False)
        expected = ["herdr", "agent", "prompt", "w1:p1", "[tl-notify] fix: done"]
        self.assertEqual(run.call_args_list[2].args[0], expected)
        self.assertEqual(run.call_args_list[4].args[0], expected)


if __name__ == "__main__":
    unittest.main()
