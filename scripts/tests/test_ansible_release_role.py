"""Проверки роли Ansible: установка выбранного релиза и контроль после старта."""

from pathlib import Path

import yaml

ROLE = Path(__file__).resolve().parents[2] / "infra" / "ansible" / "roles" / "app"


def load_yaml(relative_path: str):
    return yaml.safe_load((ROLE / relative_path).read_text(encoding="utf-8"))


def task_by_module(tasks: list[dict], module: str) -> dict:
    matches = [task for task in tasks if module in task]
    assert len(matches) == 1, f"Ожидалась одна задача {module}, найдено {len(matches)}"
    return matches[0]


def task_index(tasks: list[dict], module: str) -> int:
    return tasks.index(task_by_module(tasks, module))


def test_release_parameters_build_wheel_url_and_checksum():
    defaults = load_yaml("defaults/main.yml")
    assert defaults["version"] == "v0.3.0"
    assert defaults["package_version"] == "{{ version | regex_replace('^v', '') }}"
    assert defaults["release_wheel_filename"] == ("orders-{{ package_version }}-py3-none-any.whl")
    assert (
        "{{ release_repository }}/releases/download/{{ version }}"
        in (defaults["release_wheel_url"])
    )
    assert defaults["app_releases_directory"] == "{{ app_directory }}/releases"
    assert defaults["app_current_link"] == "{{ app_directory }}/current"
    assert "release_checksum" in defaults["app_release_checksum"]
    assert "sha256:" in defaults["app_release_checksum"]


def test_selected_release_is_checked_before_switching_current():
    tasks = load_yaml("tasks/main.yml")

    parameter_check = tasks[0]
    assert "ansible.builtin.assert" in parameter_check
    conditions = "\n".join(parameter_check["ansible.builtin.assert"]["that"])
    assert "version is match" in conditions
    assert "release_repository is match" in conditions
    assert "app_release_checksum is match" in conditions

    get_url = task_by_module(tasks, "ansible.builtin.get_url")
    assert get_url["ansible.builtin.get_url"]["url"] == "{{ release_wheel_url }}"
    assert get_url["ansible.builtin.get_url"]["checksum"] == ("sha256:{{ app_release_checksum }}")
    assert get_url["ansible.builtin.get_url"]["dest"] == (
        "{{ app_release_directory }}/{{ release_wheel_filename }}"
    )

    stat_task = task_by_module(tasks, "ansible.builtin.stat")
    assert stat_task["ansible.builtin.stat"]["path"] == (
        "{{ app_release_directory }}/{{ release_wheel_filename }}"
    )
    assert stat_task["ansible.builtin.stat"]["checksum_algorithm"] == "sha256"

    download_index = task_index(tasks, "ansible.builtin.get_url")
    checksum_index = next(
        index
        for index, task in enumerate(tasks)
        if "ansible.builtin.assert" in task and "Проверить SHA256" in task.get("name", "")
    )
    pip_index = task_index(tasks, "ansible.builtin.pip")
    link_index = next(
        index
        for index, task in enumerate(tasks)
        if "ansible.builtin.file" in task and task["ansible.builtin.file"].get("state") == "link"
    )
    assert download_index < checksum_index < pip_index < link_index

    pip_task = tasks[pip_index]["ansible.builtin.pip"]
    assert pip_task["name"] == ("{{ app_release_directory }}/{{ release_wheel_filename }}")
    assert pip_task["virtualenv"] == "{{ app_release_directory }}/venv"

    link_task = tasks[link_index]["ansible.builtin.file"]
    assert link_task["src"] == "releases/{{ package_version }}"
    assert link_task["dest"] == "{{ app_current_link }}"


def test_supervisor_runs_service_through_current_symlink():
    template = (ROLE / "templates" / "orders.conf.j2").read_text(encoding="utf-8")
    assert "command={{ app_current_link }}/venv/bin/uvicorn orders.main:app" in template
    assert "{{ app_directory }}/venv" not in template


def test_post_install_check_waits_for_version_and_fails_clearly():
    tasks = load_yaml("tasks/main.yml")
    handlers = load_yaml("handlers/main.yml")
    assert any(handler.get("name") == "Перезапустить orders" for handler in handlers)

    meta_index = next(
        index
        for index, task in enumerate(tasks)
        if "ansible.builtin.meta" in task and task["ansible.builtin.meta"] == "flush_handlers"
    )
    uri_index = task_index(tasks, "ansible.builtin.uri")
    assert meta_index < uri_index

    uri_task = tasks[uri_index]
    uri = uri_task["ansible.builtin.uri"]
    assert uri["url"] == "{{ app_health_url }}"
    assert uri["status_code"] == 200
    assert uri_task["failed_when"] is False
    assert "app_health.json.status" in uri_task["until"]
    assert "app_health.json.version" in uri_task["until"]
    assert "package_version" in uri_task["until"]
    assert uri_task["retries"] == 10
    assert uri_task["delay"] == 2

    confirmation = next(
        task
        for task in tasks
        if "ansible.builtin.assert" in task and "Подтвердить" in task.get("name", "")
    )["ansible.builtin.assert"]
    conditions = "\n".join(confirmation["that"])
    assert "app_health.status == 200" in conditions
    assert "app_health.json.status" in conditions
    assert "app_health.json.version" in conditions
    assert "package_version" in conditions
    assert "Проверка после установки не прошла" in confirmation["fail_msg"]


def test_database_migrations_run_after_install_and_before_current_switch():
    tasks = load_yaml("tasks/main.yml")

    support_task = next(
        task
        for task in tasks
        if "ansible.builtin.command" in task and "поддержку миграций" in task["name"]
    )
    support_command = support_task["ansible.builtin.command"]
    assert support_command["argv"][0] == "{{ app_release_directory }}/venv/bin/python"
    assert "find_spec('orders.migrate')" in support_command["argv"][-1]
    assert support_task["register"] == "app_migration_support"
    assert support_task["changed_when"] is False
    assert support_task["failed_when"] is False

    migration_task = next(
        task
        for task in tasks
        if "ansible.builtin.command" in task and "Применить миграции" in task["name"]
    )
    migration_command = migration_task["ansible.builtin.command"]
    assert migration_command["argv"] == [
        "{{ app_release_directory }}/venv/bin/python",
        "-m",
        "orders.migrate",
        "upgrade",
    ]
    assert migration_command["chdir"] == "{{ app_directory }}"
    assert migration_task["environment"] == {"DATABASE_URL": "{{ app_database_url }}"}
    assert migration_task["when"] == "app_migration_support.rc == 0"
    assert "migrated" in migration_task["changed_when"]
    assert "unchanged" not in migration_task["changed_when"]

    pip_index = task_index(tasks, "ansible.builtin.pip")
    migration_index = tasks.index(migration_task)
    link_index = next(
        index
        for index, task in enumerate(tasks)
        if "ansible.builtin.file" in task and task["ansible.builtin.file"].get("state") == "link"
    )
    assert pip_index < migration_index < link_index


def test_previous_release_without_migrations_still_deploys():
    tasks = load_yaml("tasks/main.yml")

    migration_task = next(
        task
        for task in tasks
        if "ansible.builtin.command" in task and "Применить миграции" in task["name"]
    )

    assert migration_task["when"] == "app_migration_support.rc == 0"
