"""Install both Codex skills from this checkout, including their shared resources."""

import argparse
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory, mkdtemp

SOURCE = Path(__file__).resolve().parent
SHARED = SOURCE.parent / "skills"
NAMES = ("teamlead", "handoff")
OLD_NAMES = ("claude-team-lead",)  # before 3.0.0


def assemble(stage):
    for name in NAMES:
        shutil.copytree(SOURCE / "skills" / name, stage / name,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        # Plugin paths are relative to the repository. Standalone installs
        # carry a private copy of the resources inside each skill instead.
        entry = stage / name / "SKILL.md"
        text = entry.read_text(encoding="utf-8")
        for source, local in (
            ("../../../skills/teamlead/SKILL.md", "references/playbook.md"),
            ("../../../skills/teamlead/templates/HANDOFF.md", "assets/HANDOFF.md"),
            ("../../../skills/handoff/SKILL.md", "references/checklist.md"),
            ("../../../skills/teamlead", "."),
            ("$teamlead:handoff", "$handoff"),
        ):
            text = text.replace(source, local)
        entry.write_text(text, encoding="utf-8")
    lead = stage / "teamlead"
    base = SHARED / "teamlead"
    for folder in ("references", "templates", "scripts"):
        shutil.copytree(base / folder, lead / folder, dirs_exist_ok=True)
    shutil.copyfile(base / "SKILL.md", lead / "references/playbook.md")
    handoff = stage / "handoff"
    (handoff / "references").mkdir()
    (handoff / "assets").mkdir()
    shutil.copyfile(SHARED / "handoff/SKILL.md", handoff / "references/checklist.md")
    shutil.copyfile(base / "templates/HANDOFF.md", handoff / "assets/HANDOFF.md")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--update", action="store_true",
                        help="back up existing skill directories before replacing them")
    args = parser.parse_args()
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
    skills = home / "skills"
    skills.mkdir(parents=True, exist_ok=True)
    existing = []
    for name in NAMES + OLD_NAMES:
        dest = skills / name
        if dest.is_symlink() or (dest.exists() and not dest.is_dir()):
            parser.error(f"Refusing to replace {dest}")
        if dest.exists():
            if not args.update:
                parser.error(f"{dest} already exists. Use --update to back it up and replace it.")
            existing.append(name)

    with TemporaryDirectory(dir=home) as tmp:
        stage = Path(tmp)
        assemble(stage)
        if existing:
            backup = Path(mkdtemp(prefix="team-lead-backup-", dir=home))
            print(f"Backup directory: {backup}")
            for name in existing:
                (skills / name).rename(backup / name)
        for name in NAMES:
            (stage / name).rename(skills / name)
            print(f"Installed {skills / name}")


if __name__ == "__main__":
    main()
