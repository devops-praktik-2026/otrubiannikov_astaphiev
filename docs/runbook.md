# Runbook: типовые аварии сервиса заказов

Короткие действия для дежурного. Все три сценария воспроизведены 24.12.2026 на
локальном запуске `orders` и `accounts` с SQLite и проверены исправлением.

Обозначения:

- `ORDERS_URL` — адрес сервиса заказов, например `http://127.0.0.1:8002` в
  Docker Compose или `http://127.0.0.1:8101` для `server-1` стенда;
- `ACCOUNTS_URL` — адрес сервиса клиентов, например `http://127.0.0.1:8001`;
- команды `docker compose ...` выполняются из корня репозитория;
- на стенде `DATABASE_URL` и `ACCOUNTS_URL` берутся из `/opt/orders/.env`, а
  команды миграций запускаются от `deploy` с этими переменными:

```bash
sudo -u deploy bash -c 'set -a; . /opt/orders/.env; set +a;
  /opt/orders/current/venv/bin/python -m orders.migrate current'
```

Если `current` ещё указывает на старую версию без `orders.migrate`, используйте
окружение устанавливаемого релиза:
`/opt/orders/releases/v0.3.0/venv/bin/python`.

## 1. После запуска новой версии заказы отвечают 500

### Как заметить

`GET /health` по-прежнему возвращает `200` и `version: "0.3.0"`, но
`POST /orders` и `GET /orders?account_id=...` возвращают `500 Internal Server
Error`. В логе `orders` есть одна из ошибок SQLite:

```text
sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) table orders has no column named created_at
sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such table: orders
```

В логах:

```bash
# Docker Compose
docker compose logs --tail=100 orders
# стенд
sudo tail -100 /var/log/orders-error.log /var/log/orders.log
```

### Как понять причину

Новый код обращается к `created_at`, но миграции к его базе не применены.
Проверьте ревизию схемы:

```bash
# Docker Compose
docker compose exec orders python -m orders.migrate current
# стенд
sudo -u deploy bash -c 'set -a; . /opt/orders/.env; set +a;
  /opt/orders/current/venv/bin/python -m orders.migrate current'
```

Ответ `orders database revision: base` или `0001` подтверждает причину.
`0002` означает, что миграция применена, но процесс смотрит не в ту базу:
сверьте `DATABASE_URL` у процесса и в окружении, из которого запускали команду.

### Как починить

1. Запустите миграцию с тем же `DATABASE_URL`, что у сервиса:

   ```bash
   # Docker Compose
   docker compose exec orders python -m orders.migrate upgrade
   # стенд
   sudo -u deploy bash -c 'set -a; . /opt/orders/.env; set +a;
     /opt/orders/current/venv/bin/python -m orders.migrate upgrade'
   ```

   Ожидается `orders database migrated: base -> 0002` или
   `orders database migrated: 0001 -> 0002`.

2. Повторите создание заказа. В проверке запрос `POST /orders` сразу после
   `upgrade` вернул `201` без перезапуска процесса. Если ошибка осталась,
   перезапустите сервис:

   ```bash
   docker compose restart orders          # Docker Compose
   sudo supervisorctl restart orders     # стенд
   ```

3. Проверьте `GET /orders?account_id=...`: старые заказы возвращаются с
   `created_at: null`, новые — с временем создания.

## 2. Создание заказа возвращает 503 «Сервис клиентов не отвечает»

### Как заметить

`POST /orders` возвращает `503` с телом:

```json
{"detail":"Сервис клиентов не отвечает"}
```

Чтение заказов и `/health` при этом работают. В логе `orders` запрос отмечен как
`503 Service Unavailable`.

### Как понять причину

Сервис заказов не получил ответ от `accounts` по адресу `ACCOUNTS_URL`.
Проверьте, что видит сам `orders`, и доступность клиентов:

```bash
# Docker Compose
docker compose exec orders env | grep -E '^ACCOUNTS_(URL|TIMEOUT_SECONDS)='
docker compose ps accounts
curl -i http://127.0.0.1:8001/health
# стенд
sudo -u deploy grep -E '^ACCOUNTS_' /opt/orders/.env
# с хоста, откуда доступен порт клиентов:
curl -i http://127.0.0.1:8001/health
```

Признаки:

- `Connection refused` или таймаут и `curl` не получает `200` — процесс
  `accounts` не запущен или недоступен;
- `accounts` отвечает на `curl`, но ошибка сохраняется — в `orders` неверный
  `ACCOUNTS_URL` (например, адрес хоста внутри контейнера) или слишком маленький
  `ACCOUNTS_TIMEOUT_SECONDS`.

### Как починить

1. Если `accounts` не запущен, поднимите его и дождитесь health:

   ```bash
   docker compose up -d accounts
   curl -i http://127.0.0.1:8001/health
   ```

   Для отдельного процесса `accounts` запустите его штатным способом и проверьте
   его лог; для стенда — `sudo supervisorctl status accounts` и при необходимости
   `sudo supervisorctl start accounts`.

2. Если адрес неверный, исправьте `ACCOUNTS_URL` в `compose.yaml` или
   `/opt/orders/.env` и перезапустите **orders** — переменные читаются при
   старте. Для стенда:
   `sudo supervisorctl restart orders`.

3. Повторите `POST /orders`. В проверке после запуска `accounts` тот же запрос
   вернул `201` без перезапуска `orders`.

## 3. Миграция отказывается работать с существующей таблицей orders

### Как заметить

Выкладка или `python -m orders.migrate upgrade` завершаются ошибкой до запуска
новой версии:

```text
RuntimeError: Существующая таблица orders несовместима: отсутствуют столбцы quantity
```

(в сообщении перечислены отсутствующие столбцы). Ревизия остаётся `base`, новая
версия не переключается, старая продолжает работать.

### Как понять причину

Миграция `0001` принимает существующую таблицу `orders` без
`alembic_version` только как legacy-схему со столбцами `id`, `account_id`,
`item`, `quantity`. Сначала проверьте, не указан ли неверный `DATABASE_URL`:

```bash
sudo -u deploy bash -c 'set -a; . /opt/orders/.env; set +a;
  echo "$DATABASE_URL"; /opt/orders/releases/v0.3.0/venv/bin/python -m orders.migrate current'
```

Если путь или база не те, исправьте `DATABASE_URL` и повторите `upgrade`.
Если база та, посмотрите фактическую схему (для SQLite):

```bash
sqlite3 /opt/orders/orders.db '.schema orders'
```

Если `sqlite3` не установлен, подойдёт Python из любого окружения релиза:

```bash
/opt/orders/current/venv/bin/python -c 'import sqlite3; c=sqlite3.connect("/opt/orders/orders.db"); print(c.execute("SELECT sql FROM sqlite_master WHERE name=\"orders\"").fetchone())'
```

### Как починить

Не удаляйте несовместимую таблицу: в ней могут быть заказы.

1. Остановите `orders` и сделайте копию файла базы:

   ```bash
   sudo supervisorctl stop orders
   cp /opt/orders/orders.db "/opt/orders/orders.db.bak-$(date +%Y%m%d-%H%M%S)"
   ```

2. Переименуйте несовместимую таблицу, сохранив данные. Подставьте дату в имя:

   ```bash
   /opt/orders/current/venv/bin/python -c 'import sqlite3; c=sqlite3.connect("/opt/orders/orders.db"); c.execute("ALTER TABLE orders RENAME TO orders_incompatible_20261224"); c.commit()'
   ```

3. Примените миграцию окружением нового релиза:

   ```bash
   sudo -u deploy bash -c 'set -a; . /opt/orders/.env; set +a;
     /opt/orders/releases/v0.3.0/venv/bin/python -m orders.migrate upgrade'
   ```

   Ожидается `orders database migrated: base -> 0002`: создаётся совместимая
   пустая таблица `orders`, а прежние строки остаются в
   `orders_incompatible_20261224`.

4. Запустите `orders` и проверьте `GET /health`. Если в архивной таблице были
   нужные заказы, перенесите их в новую таблицу вручную по сопоставлению
   столбцов и только после сверки удалите архивную таблицу и старую копию.

## Проверка после любого исправления

```bash
curl -i "$ORDERS_URL/health"
curl -i -X POST "$ORDERS_URL/orders" -H 'content-type: application/json' \
  -d '{"account_id":1,"item":"Проверка после аварии","quantity":1}'
curl -i "$ORDERS_URL/orders?account_id=1"
```

`account_id=1` замените на номер существующего клиента; при необходимости создайте
его через `POST $ACCOUNTS_URL/accounts`. Ожидается `200` у health, `201` у
создания и список заказов с `200`.
