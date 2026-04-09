# Тестовое задание — AI Tools Specialist

Мини-дашборд заказов с полным потоком:

`mock_orders.json -> RetailCRM -> Supabase -> dashboard -> Telegram alert`

## Что реализовано

- импорт 50 тестовых заказов в RetailCRM через API
- синк заказов из RetailCRM в Supabase
- статический dashboard для Vercel на данных из Supabase
- Telegram-уведомления по заказам дороже 50 000

## Структура

- `mock_orders.json` — тестовые заказы
- `scripts/bootstrap_supabase.py` — создаёт таблицу `orders` и policy для dashboard
- `scripts/import_mock_orders.py` — загружает mock-заказы в RetailCRM
- `scripts/sync_retailcrm_to_supabase.py` — синкает заказы в Supabase и отправляет Telegram alert
- `index.html`, `app.js`, `styles.css` — мини-дашборд

## Настройка

Создайте `.env.local` по образцу `.env.example`.

Обязательные переменные:

```env
RETAILCRM_BASE_URL=
RETAILCRM_API_KEY=
RETAILCRM_SITE_CODE=

SUPABASE_URL=
SUPABASE_PUBLISHABLE_KEY=
SUPABASE_SECRET_KEY=
SUPABASE_PERSONAL_ACCESS_TOKEN=
SUPABASE_PROJECT_REF=

TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
```

## Запуск

```bash
python scripts/bootstrap_supabase.py
python scripts/import_mock_orders.py
python scripts/sync_retailcrm_to_supabase.py
```

После этого dashboard можно открыть локально или задеплоить на Vercel.

## Что сдавать

- ссылка на dashboard
- ссылка на GitHub-репозиторий
- скриншот Telegram-уведомления

## Какие промпты давал AI

Использовал AI как ускоритель для:

- проектирования минимальной архитектуры тестового
- выбора короткого стека без лишней инфраструктуры
- сборки Python-скриптов для RetailCRM/Supabase
- упаковки статического dashboard под быстрый деплой на Vercel

## Где были узкие места

- у mock-данных `orderType=eshop-individual`, а в живом RetailCRM demo-аккаунте доступен код `main`
- для Supabase в новой панели нужно использовать `publishable` и `secret` keys, а не legacy-ключи
- чтобы dashboard читал данные с клиента, пришлось отдельно включить policy на публичный `select`

## Как решил

- при импорте заказы нормализуются под реальные справочники RetailCRM
- таблица `orders` и policy создаются отдельным bootstrap-скриптом
- Telegram alert отправляется после синка и помечается в Supabase, чтобы не было дублей
