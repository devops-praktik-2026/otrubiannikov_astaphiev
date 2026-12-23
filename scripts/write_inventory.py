#!/usr/bin/env python3
"""Сохраняет inventory из OpenTofu в UTF-8 без BOM на всех системах."""

import subprocess
import sys
from pathlib import Path


def write_inventory(project_root: Path) -> Path:
    result = subprocess.run(
        [
            "tofu",
            f"-chdir={project_root / 'infra' / 'terraform'}",
            "output",
            "-raw",
            "ansible_inventory",
        ],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )
    if not result.stdout.startswith("[app]\n"):
        raise ValueError("OpenTofu не вернул inventory группы app. Выполните tofu apply.")
    inventory = project_root / "infra" / "ansible" / "inventory.ini"
    inventory.write_text(result.stdout, encoding="utf-8", newline="\n")
    return inventory


def main() -> int:
    try:
        inventory = write_inventory(Path(__file__).resolve().parents[1])
    except (OSError, subprocess.CalledProcessError, ValueError) as error:
        print(f"Не удалось сформировать inventory: {error}", file=sys.stderr)
        return 1
    print(f"Inventory сохранён: {inventory}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
