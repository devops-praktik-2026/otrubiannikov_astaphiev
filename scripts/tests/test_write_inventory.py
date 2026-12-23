"""Проверки кодировки inventory и сохранения прежнего файла при ошибках OpenTofu."""

import runpy
import subprocess
from pathlib import Path

import pytest

write_inventory = runpy.run_path(str(Path(__file__).parents[1] / "write_inventory.py"))[
    "write_inventory"
]


@pytest.fixture
def project_root(tmp_path):
    (tmp_path / "infra" / "ansible").mkdir(parents=True)
    return tmp_path


def test_inventory_is_utf8_without_bom_and_uses_tofu_output(monkeypatch, project_root):
    content = "[app]\nстенд-1 ansible_host=127.0.0.1 ansible_port=2301\n"

    def run(command, **kwargs):
        assert command == [
            "tofu",
            f"-chdir={project_root / 'infra' / 'terraform'}",
            "output",
            "-raw",
            "ansible_inventory",
        ]
        assert kwargs["check"] is True
        return subprocess.CompletedProcess(command, 0, stdout=content)

    monkeypatch.setattr(subprocess, "run", run)
    inventory = write_inventory(project_root)
    assert inventory == project_root / "infra" / "ansible" / "inventory.ini"
    assert inventory.read_bytes() == content.encode("utf-8")


def test_failed_tofu_keeps_previous_inventory(monkeypatch, project_root):
    inventory = project_root / "infra" / "ansible" / "inventory.ini"
    inventory.write_bytes(b"previous inventory\n")

    def run(command, **kwargs):
        raise subprocess.CalledProcessError(1, command)

    monkeypatch.setattr(subprocess, "run", run)
    with pytest.raises(subprocess.CalledProcessError):
        write_inventory(project_root)
    assert inventory.read_bytes() == b"previous inventory\n"


@pytest.mark.parametrize("output", ["", "Warning: No outputs found\n"])
def test_missing_output_keeps_previous_inventory(monkeypatch, project_root, output):
    inventory = project_root / "infra" / "ansible" / "inventory.ini"
    inventory.write_bytes(b"previous inventory\n")
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda command, **kwargs: subprocess.CompletedProcess(command, 0, stdout=output),
    )
    with pytest.raises(ValueError, match="tofu apply"):
        write_inventory(project_root)
    assert inventory.read_bytes() == b"previous inventory\n"
