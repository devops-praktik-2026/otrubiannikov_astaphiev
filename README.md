# Практикум по DevOps

Учебный проект. Здесь лежат два сервиса: один готов и служит
образцом, второй вы дописываете сами. За курс вы доведёте систему от запуска
на своём ноутбуке до установки версии на сервер, который сами же опишете
кодом.

---

## Участники проекта

- Артём Отрубянников — @ArtemOtr
- Николай Астафьев — @ngastafev

##  (занятие 1)

1. **Создайте свой репозиторий.** Нажмите «Use this template» → «Create a new
   repository». Не форк: вам нужна своя чистая история и свой список задач.

2. **Позовите напарника.** Settings → Collaborators → добавьте второго участника
   с правом записи.

3. **Заведите доску.** Вкладка Projects → New project → Board. Колонки:
   `Список задач` · `Готово к работе` · `В работе` · `На проверке` · `Готово`.
   Правила — в [docs/board.md](docs/board.md).

4. **Проверьте, что на компьютере всё есть, и соберите окружение:**

   ```bash
   make check
   make setup
   make test
   ```

   Первая команда скажет, чего не хватает; полный разбор — в разделе
   [«Что должно быть на компьютере»](#что-должно-быть-на-компьютере).
   После `make test` должно быть зелено. 

5. **Посмотрите на образец.** Запустите сервис клиентов:

   ```bash
   make run
   ```

   Команда сначала приведёт структуру базы данных к нужному виду, потом
   запустит сервис. Откройте <http://localhost:8001/docs> — это не рукописная
   документация, она собрана из кода сама. Нажмите «Try it out» у запроса
   создания клиента и создайте кого-нибудь прямо из браузера.

6. **Сломайте тест нарочно.** Откройте
   `services/accounts/tests/test_accounts_api.py`, поменяйте в любом тесте
   ожидаемый код ответа на неправильный, запустите `make test` и прочитайте,
   что пишет pytest. Верните обратно.

7. **Разложите задачи по доске.** Готовые формулировки — в
   [docs/backlog.md](docs/backlog.md). Возьмите задачи этапа 1 в колонку
   «Готово к работе», остальные оставьте в списке.

8. **Запишите свои критерии готовности** в
   [docs/definition-of-done.md](docs/definition-of-done.md) — это ваша
   договорённость о том, когда задачу разрешено считать сделанной.


---

## Что здесь лежит

```
services/accounts/   сервис клиентов — ГОТОВ, это образец
services/orders/     сервис заказов — ЗАГОТОВКА, дописываете вы
infra/server-image/  образ учебного «сервера»: ssh и надзиратель
infra/terraform/     описание стенда кодом 
infra/ansible/       сценарий настройки серверов 
docs/                задачи, правила доски
.github/workflows/   автоматические проверки
compose.yaml         запуск всей системы одной командой
Makefile             короткие команды: make help
```

## Команды

Одинаковые на всех системах, включая Windows.

```
make help      список всех команд
make setup     создать окружение и поставить зависимости
make test      прогнать все тесты
make cov       тесты с показом покрытия построчно
make lint      проверить стиль кода
make fmt       привести код к единому виду
make run       запустить сервис клиентов на своей машине
make migrate   применить миграции базы данных
make up        поднять всю систему в контейнерах
make down      остановить и удалить данные
```

## Что должно быть на компьютере

Не гадайте — запустите проверку. Она ничего не ставит и не меняет, только
смотрит и рассказывает:

```bash
make check
```

А если `make` ещё не стоит — то же самое напрямую:

```bash
python3 scripts/check_env.py     # Linux, macOS, WSL
python scripts\check_env.py      # Windows
```

Она назовёт всё, чего не хватает, и что с этим делать. Ниже подробности.

### Нужно с самого начала

| Что | Зачем | Как проверить |
| --- | --- | --- |
| **Python 3.11 или новее** | на нём написаны оба сервиса | `python3 --version` |
| **Модуль venv** | отдельное окружение проекта | `python3 -m venv --help` |
| **Git** | вся работа с кодом | `git --version` |
| **make** | короткие команды проекта | `make --version` |

`make` ставится на все системы, включая Windows, — команды у всех получаются
одинаковые. Где его взять на Windows, написано ниже.

Плюс **5–10 ГБ свободного места** на диске: образы и данные занимают заметно.

### Понадобится позже

| Что | Зачем | Как проверить |
| --- | --- | --- |
| **Docker** | запуск сервисов в контейнерах | `docker --version` |
| **docker compose** | запуск всей системы одной командой | `docker compose version` |




#### Про каждую из трёх программ

**Python.** Если ставите вручную с [python.org](https://www.python.org/downloads/),
на первом экране установщика обязательно отметьте **Add python.exe to PATH**.
Это самая частая причина того, что дальше ничего не работает. Признак беды —
сообщение «py не является внутренней или внешней командой»: переустановите
с этой галочкой.

**Git.** Ставится с [git-scm.com](https://git-scm.com/download/win), если
winget недоступен. Все настройки установщика можно оставить по умолчанию.

**make.** Пакет `ezwinports.make` — это GNU Make 4.4.1, современная версия.
Не берите `GnuWin32.Make`: там версия 3.81 от 2006 года, и она спотыкается
на путях с пробелами. Другие способы, если winget нет:

```powershell
choco install make        # если стоит Chocolatey
scoop install main/make   # если стоит Scoop
```

Можно и вручную: [архив ezwinports](https://sourceforge.net/projects/ezwinports/files/),
файл вида `make-4.4.1-without-guile-w32-bin.zip` — распаковать, а папку `bin`
добавить в переменную среды PATH.

#### Если winget не находит пакеты

Обновите список источников (`winget source update`) или поставьте «Установщик
приложений» из Microsoft Store — winget входит в его состав.

#### Терминал

Подойдёт любой: Windows Terminal, встроенный PowerShell, терминал внутри
VS Code. `cmd` тоже работает, но примеры в курсе рассчитаны на PowerShell.


### macOS

```bash
xcode-select --install        # даёт git и make
brew install python@3.12
```

Docker: `brew install --cask docker`, либо Rancher Desktop, либо OrbStack —
любой из них даёт и `docker`, и `docker compose`.

### Linux (Ubuntu, Debian)

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git make
```

Docker ставится по официальной инструкции с docker.com. После установки
обязательно:

```bash
sudo usermod -aG docker $USER
```

и перезайдите в систему — иначе каждая команда docker будет требовать `sudo`,
а половина примеров в курсе перестанет работать как написано.

### Что скрывается за короткими командами

`make` — это просто список сокращений, записанный в файле `Makefile`.
Загляните в него, там всё видно. Вот основное:

| Команда | Что выполняется |
| --- | --- |
| `make check` | `python3 scripts/check_env.py` |
| `make setup` | `python3 -m venv .venv`, затем `.venv/bin/python -m pip install -e "./services/accounts[dev]" -e "./services/orders[dev]"` |
| `make test` | `.venv/bin/pytest` |
| `make cov` | `.venv/bin/pytest --cov-report=term-missing` |
| `make lint` | `.venv/bin/ruff check .` и `.venv/bin/ruff format --check .` |
| `make fmt` | `.venv/bin/ruff format .` и `.venv/bin/ruff check --fix .` |
| `make migrate` | миграции `accounts` через Alembic и `orders` через `python -m orders.migrate upgrade` |
| `make run` | миграции, затем `uvicorn accounts.main:app --reload --port 8001` |
| `make run-orders` | миграции, затем `uvicorn orders.main:app --reload --port 8002` |
| `make up` | `docker compose up --build -d` |
| `make down` | `docker compose down -v` |

Пути здесь показаны для Linux и macOS. На Windows окружение устроено иначе —
вместо `.venv/bin/` подставляется `.venv\Scripts\`, вместо `python3` — `py`.
Makefile делает это сам, вручную ничего менять не нужно.

### Если образы не скачиваются

Доступ к официальному хранилищу образов Docker из России ограничен, и
`docker pull` падает с отказом. Лечится зеркалом.

**Docker Desktop:** Settings → Docker Engine, добавить в JSON и нажать
Apply & restart:

```json
{
  "registry-mirrors": ["https://mirror.gcr.io"]
}
```

**Linux:** то же самое в файл `/etc/docker/daemon.json`, затем
`sudo systemctl restart docker`.

Проверить, что помогло:

```bash
python3 scripts/check_env.py --docker
```

Зеркала — сторонние сервисы: они отстают от оригинала и иногда пропадают.
Проверьте своё заранее, а не в тот момент, когда нужно собрать образ.


Три правила, которые действуют весь курс:

1. **Нет карточки — нет кода.** Любое изменение начинается с задачи на доске.
2. **Свои изменения в основную ветку вносит не автор,** а напарник.
3. **В запросе на внесение обязательно `Closes #номер`.** Тогда карточка
   переезжает в «Готово» сама и доска не врёт.

## Два сервиса

```
Клиент  →  Сервис заказов  →(по сети)→  Сервис клиентов  →  PostgreSQL
              вы пишете                    дан готовым
```

**Сервис клиентов** хранит карточки клиентов: создать, прочитать, изменить,
удалить, показать список. К нему написаны тесты, настроены проверки и миграции
базы данных. Смотрите на него как на учебник — то же самое вам предстоит
сделать своими руками.

**Сервис заказов** пока умеет только отвечать на вопрос «жив ли ты». За курс
в нём появятся три запроса: создать заказ, получить заказ, получить список
заказов клиента. Перед созданием заказа сервис должен сходить по сети в сервис
клиентов и убедиться, что такой клиент есть.

Самое интересное начинается там, где эти двое разговаривают друг с другом:
что делать, если сосед не отвечает, как выкатывать их по отдельности, как не
сломать один, меняя другой.


## Наша пара

<!-- Заполните на занятии 1 -->

| Кто | Роль на этапе 1 |
| --- | --- |
| Отрубянников Артём (@ArtemOtr) | ведущий |
| Астафьев Николай (@ngastafev) | второй |


## Как поднять систему

- `make up` — собирает образы и запускает БД и оба сервиса.
- `make ps` — показывает состояние контейнеров.
- `make down` — останавливает систему и удаляет данные БД.

## Как создать учебный стенд (ПЗ‑5)

Для стенда нужны запущенный Docker, OpenTofu 1.10 или новее и SSH-ключ.
Если ключа ещё нет, создайте его командой `ssh-keygen -t ed25519`. По умолчанию
OpenTofu читает открытый ключ из `~/.ssh/id_ed25519.pub`. Для другого пути
задайте переменную окружения `TF_VAR_ssh_public_key_path` перед запуском
команд OpenTofu.

В текущей версии перед первым `tofu init` запустите
[хранилище состояния в MinIO](#хранилище-состояния-в-minio). Если стенд уже был
создан с локальным state, выполните перенос по инструкции в том же разделе.

Из корня репозитория:

```bash
cd infra/terraform
tofu init
tofu plan
tofu apply
tofu state list
tofu output servers
docker ps --filter name=praktikum
```

На чистом стенде план показывает 7 ресурсов. В Docker запускаются PostgreSQL и
два учебных сервера. Для них должны быть свободны порты `5432` (PostgreSQL),
`2201` и `2202` (SSH), `8101` и `8102` (приложение на следующем занятии).
Проверить SSH можно командами `ssh -p 2201 deploy@127.0.0.1` и
`ssh -p 2202 deploy@127.0.0.1`.

Повторный `tofu apply` не должен ничего менять. Чтобы проверить пересоздание,
сохраните вывод `tofu output servers`, выполните `tofu destroy` и `tofu apply`,
затем сравните вывод. `tofu destroy` удаляет в том числе том с данными учебной БД.

Версия Docker-провайдера закреплена в `infra/terraform/.terraform.lock.hcl`.
До подключения MinIO на ПЗ‑7 `terraform.tfstate` хранится локально и не
коммитится. При работе с разными Docker каждый участник управляет своим стендом.

## Как проверить базовую настройку серверов (ПЗ‑6)

Сначала поднимите стенд ПЗ‑5. В каталоге `infra/ansible` установите
коллекцию для Ansible:

```bash
ansible-galaxy collection install -r requirements.yml
```

Для запуска Ansible на компьютере с Docker используйте `inventory.example.ini`,
если порты из `tofu output servers` совпадают с примером. Из контейнера Ansible
на Docker Desktop укажите в своей копии inventory `host.docker.internal` вместо
`127.0.0.1`.

Создайте за пределами репозитория файл `stand-keys.yml`. В
`base_deploy_authorized_keys` укажите по одной полной строке из публичного
`.pub`-файла каждого участника:

```yaml
base_deploy_authorized_keys:
  - "ssh-ed25519 ... ключ первого участника"
  - "ssh-ed25519 ... ключ второго участника"
```

Проверьте подключение и выполните только роль `base`, передав путь к своему
файлу ключей и при необходимости заменив inventory:

```bash
ansible -i inventory.example.ini app -m ping
ansible-playbook -i inventory.example.ini site.yml --tags base -e '@/путь/к/stand-keys.yml'
```

Роль установит системные зависимости, создаст `/opt/orders` для пользователя
`deploy` и добавит переданные ключи, сохранив существующий доступ. При повторном
запуске с теми же параметрами на обоих серверах должно быть `changed=0`.

## Как установить приложение на серверы (ПЗ‑8)

Версия приложения ставится из опубликованного GitHub Release одной командой.
Репозиторий релиза и контрольная сумма wheel передаются параметрами, а `version`
задаёт тег релиза. Ниже для примера используется ранее опубликованный релиз
`v0.1.0`; для текущей версии возьмите сумму строки
`orders-0.3.0-py3-none-any.whl` из файла `SHA256SUMS` в релизе `v0.3.0`.

```bash
RELEASE_VERSION=v0.1.0
RELEASE_REPOSITORY=devops-praktik-2026/otrubiannikov_astaphiev
RELEASE_CHECKSUM=sha256:9c9d013810c79832f77dfcabda9923bda6d67e59c8f8d067db3bf8483ab24eb2
```

Затем из `infra/ansible` установите коллекции, проверьте синтаксис и запустите
сценарий на стенде, используя inventory и файл публичных ключей из предыдущего
раздела:

```bash
ansible-galaxy collection install -r requirements.yml
ansible-playbook -i inventory.example.ini site.yml --syntax-check
ansible-playbook -i inventory.example.ini site.yml \
  -e "version=$RELEASE_VERSION" \
  -e "release_repository=$RELEASE_REPOSITORY" \
  -e "release_checksum=$RELEASE_CHECKSUM" \
  -e '@/путь/к/stand-keys.yml'
```

Если ключ для подключения не выбран через SSH agent, добавьте
`--private-key /путь/к/закрытому/ключу`. В контейнере Ansible используйте свою
копию inventory с `host.docker.internal`, как описано выше.

Роль `app` скачивает wheel выбранного тега из
`https://github.com/<release_repository>/releases/download/<version>/`, сверяет
полученный файл с `release_checksum` до любых изменений работающей версии,
устанавливает пакет с зависимостями от пользователя `deploy` в отдельное
окружение `/opt/orders/releases/<version>/venv` и переключает символическую
ссылку `/opt/orders/current` на новый каталог. `/opt/orders/.env` создаётся с
правами `0600`, `/etc/supervisor/conf.d/orders.conf` запускает
`/opt/orders/current/venv/bin/uvicorn orders.main:app`. Изменение ссылки,
пакета, `.env` или конфигурации Supervisor вызывает handler перезапуска; без
изменений процесс не перезапускается.

Если установленная версия содержит `orders.migrate`, роль перед переключением
`current` применяет миграции базы данных к каталогу `app_directory` с `DATABASE_URL`
из `app_database_url`. Ошибка миграции останавливает установку до переключения
версии. Старые релизы без runner, например `v0.1.0`, устанавливаются без миграции.
Схема, совместимость и ручной откат описаны в
[документации по миграциям](docs/database-migrations.md), действия при типовых
сбоях — в [runbook](docs/runbook.md).

После обработчиков сценарий автоматически ждёт ответ `/health` с HTTP `200`,
`status=ok` и `version`, равным устанавливаемой версии без префикса `v`. Если
проверка не прошла за отведённые попытки или версия не совпала, задача
завершается ошибкой: `ansible-playbook` выходит с ненулевым кодом и
`failed` больше нуля, поэтому неуспешная установка видна сразу. При неверной
контрольной сумме сценарий останавливается ещё до установки пакета и
переключения `current`, поэтому продолжает работать прежняя версия.

Настройки задаются переменными роли:

| Переменная | Значение по умолчанию |
| --- | --- |
| `version` | `v0.3.0` — версия релиза с префиксом `v`; тег должен быть опубликован до запуска роли |
| `release_repository` | `devops-praktik-2026/otrubiannikov_astaphiev` — `owner/repository` публичного GitHub Release |
| `release_checksum` | обязательный параметр: `sha256:<64 шестнадцатеричных символа>` из `SHA256SUMS` релиза |
| `app_releases_directory` | `/opt/orders/releases` |
| `app_current_link` | `/opt/orders/current` |
| `app_directory` | `/opt/orders` |
| `app_health_url` | `http://127.0.0.1:8000/health` |
| `app_database_url` | SQLite-файл `orders.db` в каталоге приложения |
| `app_accounts_url` | `http://host.docker.internal:8001` |
| `app_accounts_timeout_seconds` | `2.0` |

Для создания заказов нужен работающий `accounts`: значение по умолчанию
подходит, если сервис опубликован на порту `8001` компьютера с Docker Desktop.
Для другого размещения передайте доступный **с целевого сервера** адрес через
`-e app_accounts_url=http://...`. Проверка `/health` проверяет сам `orders` и не
обращается к `accounts`. Параметры с доступами передавайте отдельным файлом
вне Git, например `-e '@/путь/к/app-settings.yml'`.

### Проверка установки и повторного запуска

На компьютере с Docker проверьте оба опубликованных порта:

```bash
curl --fail http://127.0.0.1:8101/health
curl --fail http://127.0.0.1:8102/health
ssh -p 2201 deploy@127.0.0.1 'sudo supervisorctl status orders'
ssh -p 2202 deploy@127.0.0.1 'sudo supervisorctl status orders'
```

В Windows PowerShell используйте `curl.exe`. Оба ответа должны содержать
`{"status":"ok","service":"orders","version":"0.3.0"}`, обе службы — быть в состоянии `RUNNING`.
Повторите **тот же полный** `ansible-playbook`: на каждом сервере ожидаются
`changed=0`, `failed=0`, `unreachable=0`.

Для проверки воспроизводимости сохраните нужные данные и выполните
`tofu plan -destroy`, `tofu destroy`, `tofu apply` из `infra/terraform`.
Удаление стенда удаляет и учебную БД. На заново созданных серверах повторите
полную установку, оба запроса `/health` и второй прогон Ansible. Если порт
`5432` занят, используйте один и тот же свободный `TF_VAR_db_port` во всех
командах OpenTofu.

## Inventory из OpenTofu (ПЗ‑7)

Список серверов формируется из output `ansible_inventory`: имена берутся из
созданных контейнеров, SSH-порты — из их опубликованных портов. Количество
серверов соответствует `server_count`. Редактировать `inventory.ini` вручную
не требуется: `make inventory` получает output из текущего состояния OpenTofu
и сохраняет `infra/ansible/inventory.ini` в UTF‑8 без BOM, в том числе в Windows
PowerShell 5.1. Локальный inventory исключён из Git.

### Создать стенд → сформировать inventory → запустить Ansible

Сначала подготовьте файл публичных ключей и параметры релиза по инструкции
ПЗ‑8 выше, а также
[хранилище состояния в MinIO](#хранилище-состояния-в-minio).
Команды OpenTofu выполняйте на компьютере с Docker. Для Ansible, установленного
на этом же компьютере, подходит значение `ansible_host=127.0.0.1` по умолчанию:

```bash
cd infra/terraform
tofu init
tofu plan
tofu apply
tofu output -raw ansible_inventory
cd ../..
make inventory
cd infra/ansible
ansible-galaxy collection install -r requirements.yml
ansible-inventory -i inventory.ini --graph
ansible -i inventory.ini app -m ping
ansible-playbook -i inventory.ini site.yml \
  -e "version=$RELEASE_VERSION" \
  -e "release_repository=$RELEASE_REPOSITORY" \
  -e "release_checksum=$RELEASE_CHECKSUM" \
  -e '@/путь/к/stand-keys.yml'
```

Если Ansible запускается в контейнере Docker Desktop, **до `tofu plan/apply`**
задайте адрес компьютера, доступный из контейнера:

```bash
export TF_VAR_ansible_host=host.docker.internal  # Bash, Linux/macOS
```

В Windows PowerShell используйте `$env:TF_VAR_ansible_host = 'host.docker.internal'`.
После `apply` запустите `make inventory` на компьютере с OpenTofu, затем команды
Ansible в контейнере, используя подключённый `infra/ansible/inventory.ini`.
Менять адреса в сформированном файле не нужно.

Вместо `make inventory` можно выполнить `python scripts/write_inventory.py` из
корня проекта; скрипту нужен только Python 3.11+ и команда `tofu` в `PATH`.
Если OpenTofu завершился с ошибкой или output ещё не сохранён через `apply`,
генератор завершается с ошибкой и сохраняет прежний inventory.

### Проверка восстановления

Выполните полный цикл `tofu plan -destroy` → `tofu destroy` → `tofu apply` с
одинаковыми локальными параметрами стенда, затем снова `make inventory` и
`ansible-playbook -i inventory.ini site.yml` с файлом ключей и параметрами
релиза. Это удаляет данные учебной БД. Проверьте оба `/health` и повторите
Ansible с теми же параметрами: на обоих серверах должны быть `changed=0`,
`failed=0`, `unreachable=0`.

При изменении `ssh_base_port`, `server_count` или `ansible_host` повторяйте
`tofu apply` и `make inventory`. Напарник повторяет эту последовательность у
себя с собственными Docker и состоянием OpenTofu. Параметры проверки SSH-ключа
узла в inventory предназначены для пересоздаваемого локального учебного стенда.

## Хранилище состояния в MinIO

MinIO запускается отдельным Compose-проектом на компьютере с Docker. Его
собственный том сохраняется при перезапуске MinIO и при `tofu destroy` учебного
стенда. Для первого запуска нужны OpenTofu 1.10+ и свободные порты `9000` и `9001`.

В отдельном терминале задайте **локальные** учётные данные MinIO. Их не надо
записывать в файлы репозитория или подставлять в `main.tf`. Bash:

```bash
export AWS_ACCESS_KEY_ID=praktikum
read -rs -p 'Пароль MinIO (не меньше 8 символов): ' AWS_SECRET_ACCESS_KEY
export AWS_SECRET_ACCESS_KEY
```

Windows PowerShell:

```powershell
$env:AWS_ACCESS_KEY_ID = 'praktikum'
$secret = Read-Host 'Пароль MinIO (не меньше 8 символов)' -AsSecureString
$env:AWS_SECRET_ACCESS_KEY = [System.Management.Automation.PSCredential]::new(
  $env:AWS_ACCESS_KEY_ID, $secret
).GetNetworkCredential().Password
```

Из корня репозитория запустите хранилище (первая сборка образа займёт несколько
минут):

```bash
docker compose -f tools/state/compose.yaml up -d --build
```

На Linux, если Compose сообщает об отсутствии Buildx, запустите ту же команду
с `COMPOSE_BAKE=false DOCKER_BUILDKIT=0` перед `docker compose`.

Откройте консоль на <http://127.0.0.1:9001>. При первом запуске создайте бакет
`praktikum-state` и включите версионирование. Если этих команд нет в консоли
или удобнее работать из терминала, используйте AWS CLI с локальным endpoint:

```bash
aws --endpoint-url http://127.0.0.1:9000 --region us-east-1 s3api create-bucket --bucket praktikum-state
aws --endpoint-url http://127.0.0.1:9000 --region us-east-1 s3api put-bucket-versioning --bucket praktikum-state --versioning-configuration Status=Enabled
```

На новом стенде выполните `tofu init` из `infra/terraform`. Если в этом
каталоге уже есть локальный state, завершите другие операции OpenTofu,
сохраните резервную копию `terraform.tfstate` в закрытом каталоге вне Git и
выполните вместо этого:

```bash
tofu init -migrate-state
tofu plan
```

Подтвердите перенос и проверьте наличие `stand/terraform.tfstate` в бакете.
Если план предлагает создать уже работающие ресурсы, остановитесь и проверьте,
что OpenTofu использует тот же state и рабочее пространство. Для следующих
команд `tofu` и `make inventory` используйте те же учётные данные MinIO.

### Проверка блокировки

В двух терминалах с одинаковыми переменными `AWS_ACCESS_KEY_ID` и
`AWS_SECRET_ACCESS_KEY` откройте `infra/terraform`.

1. В первом выполните `tofu apply -refresh-only`. Оставьте вопрос о подтверждении
   без ответа. Если изменений нет и подтверждение не запрошено, временно создайте
   `lock-check.tf` с `output "lock_check" { value = "pending" }` и выполните
   `tofu apply` без автоматического подтверждения.
2. Во втором выполните `tofu plan -lock-timeout=5s`. Пока первый процесс держит
   блокировку, ожидается `Error acquiring the state lock`.
3. Ответьте `no` в первом терминале, удалите временный `lock-check.tf`, если
   создавали его, и повторите `tofu plan` во втором. План должен выполниться.

Блокировка защищает один state, когда процессы используют один и тот же
endpoint, бакет, ключ и рабочее пространство. `127.0.0.1` у каждого участника
указывает на свой компьютер, поэтому локальный MinIO не является общим
хранилищем пары. Для работы с одним стендом с двух компьютеров обоим были бы
нужны доступ к одному backend и к тому же Docker, который управляет ресурсами.

## Настройки и секреты

Пароли, ключи и личные параметры стенда не хранятся в репозитории. Образец
настроек без секретов — `.env.example`: скопируйте его в локальный `.env` и
заполните под себя. `.env`, остальные файлы `.env.*`, личные `*.tfvars`,
`*.tfvars.json`, `*.tfplan`, состояние OpenTofu и закрытые ключи перечислены
в `.gitignore`.

Для локальных инструментов передавайте значения через переменные окружения:
`AWS_ACCESS_KEY_ID` и `AWS_SECRET_ACCESS_KEY` для MinIO и OpenTofu,
`TF_VAR_db_password` и другие `TF_VAR_*` для параметров стенда. Вписывать их
в `main.tf`, `compose.yaml` или workflow не нужно.

Автоматическая публикация образа в GHCR получает токен из хранилища секретов
GitHub Actions (`secrets.GITHUB_TOKEN`) и запускается только после успешного
поиска паролей. Свои секреты при необходимости добавляйте в Settings → Secrets
and variables → Actions (или `gh secret set ИМЯ`) — значения не попадают
в репозиторий и не выводятся в журнал.

Поиск паролей и ключей по всей истории изменений выполняется в проверке
«Поиск паролей» (Gitleaks 8.21.2). Ту же проверку можно запустить локально
перед отправкой изменений — она не изменяет файлы и скрывает находки:

```bash
gitleaks git . --redact
```

Если находок нет, команда завершается с кодом `0`. При находке не добавляйте
секрет в исключения и не переписывайте историю самостоятельно: отзовите
скомпрометированный доступ и замените его новым значением.

## Выпуск версии приложения (ПЗ‑8)

Версия Python-пакета задаётся полем `version` в
`services/orders/pyproject.toml`. Ответ `/health` содержит это же значение:
его получает сам установленный пакет через
`importlib.metadata.version("orders")`.

Отправка метки вида `v*` запускает workflow `Выпуск версии`
(`.github/workflows/release.yml`). Он сверяет имя метки с версией пакета,
собирает wheel сервиса заказов, создаёт `SHA256SUMS` и публикует оба файла
в GitHub Releases. Если номер в `pyproject.toml` не совпадает с меткой,
сборка останавливается до публикации.

Перед выпуском убедитесь, что нужное изменение уже в `main`, а рабочая копия
чиста. Для текущей версии `0.3.0`:

```bash
git switch main
git pull --ff-only
git status --short
git tag v0.3.0
git push origin v0.3.0
```

В GitHub Actions дождитесь успешного завершения workflow «Выпуск версии»,
а в GitHub Releases проверьте файлы `orders-0.3.0-py3-none-any.whl` и
`SHA256SUMS`. Контрольная сумма из `SHA256SUMS` относится к скачанному wheel
и используется при установке этой версии. Предыдущий релиз `v0.1.0` остаётся
опубликованным и используется для возврата версии. Для следующего выпуска увеличьте
`version` в `pyproject.toml`, повторите проверки и создайте новую метку
с тем же номером. Уже опубликованные wheel и метки не изменяйте: исправление
выпускается под новым номером версии.
