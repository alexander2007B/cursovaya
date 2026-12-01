# Локальный сайт с MongoDB

Устанавливать нужно на том компьютере, на котором будешь открывать сайт. Установка в облачном рабочем окружении не устанавливает программы на твой ноутбук.

## Первый запуск на Windows 10/11

1. Установи [Python 3.12](https://www.python.org/downloads/) (в установщике отметь Add Python to PATH), [Docker Desktop](https://www.docker.com/products/docker-desktop/) и [Git](https://git-scm.com/downloads). Docker Desktop использует WSL 2; если установщик попросит, включи WSL и перезагрузи Windows. Запусти Docker Desktop и дождись готовности движка.
2. Открой PowerShell в папке, куда хочешь скачать проект:

```powershell
git clone --branch python-only --single-branch https://github.com/alexander2007B/cursovaya.git norde-python
cd norde-python
py -3.12 scripts/local.py --setup
py -3.12 scripts/local.py
```

Открой http://localhost:3000. Активация виртуального окружения и изменение политики PowerShell не нужны: скрипт сам использует .venv.

Если папка проекта уже есть, не клонируй поверх неё. Проверь ветку командой `git branch --show-current`: нужна python-only. Перед обновлением сохрани собственные изменения.

## macOS / Linux

Установи Python 3.12+, Git и Docker с Compose v2. Затем выполни те же команды Git, заменив `py -3.12` на `python3.12`.

## Последующие запуски

Запусти Docker Desktop, открой терминал в папке проекта и выполни:

```powershell
py -3.12 scripts/local.py
```

Остановить сайт: Ctrl+C. Остановить базу: `docker compose stop mongo`. Данные сохраняются в Docker volume; загруженные фотографии — в папке uploads. Не удаляй volume командой `docker compose down -v`, если нужны данные. Обычный запуск не пересоздаёт записи. Повторный --setup добавляет отсутствующие учебные данные, не удаляя заявки и существующих пользователей.

## Учебные аккаунты

| Роль | Email | Пароль |
|---|---|---|
| Администратор | admin@avtobaza.test | Avtobaza2026! |
| Менеджер | manager@avtobaza.test | Avtobaza2026! |
| Клиент | client@avtobaza.test | Avtobaza2026! |

Это серверные аккаунты локальной учебной базы, а не данные деморежима браузера. Старые браузерные заявки автоматически в MongoDB не импортируются. Существующий пароль не сбрасывается повторным --setup.

## Проверка и диагностика

- http://localhost:3000/api/health должен вернуть status=ok и runtime=python.
- `docker compose ps` — MongoDB должна иметь статус healthy.
- `docker compose logs --tail 60 mongo` — журнал MongoDB.
- Если порт 3000 занят, поменяй PORT в .env и открой соответствующий адрес.
- Если порт 27017 занят другой MongoDB, не удаляй её данные: останови ненужный экземпляр перед запуском Compose. Проекту нужен replica set rs0 для транзакций.
- Скрипт не перезаписывает .env. Для локального режима нужны APP_MODE=full, APP_ENV=development и MONGODB_URI из .env.example. SESSION_SECRET создаёт scripts/setup.py, если .env отсутствует.

## Просмотр данных через MongoDB Compass

По желанию установи [MongoDB Compass](https://www.mongodb.com/try/download/compass). Новое подключение:

```text
mongodb://127.0.0.1:27017/avtobaza?replicaSet=rs0&directConnection=true
```

В базе avtobaza видны cars, users, rentals и другие коллекции. MongoDB Server и mongosh уже находятся в Docker: отдельно устанавливать сервер MongoDB не нужно. База доступна только на локальном интерфейсе компьютера; эти настройки не предназначены для публичного сервера.
