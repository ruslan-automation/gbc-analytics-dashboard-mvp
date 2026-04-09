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

## Какие промпты давал Claude Code

Ниже примеры задач, с которыми использовал Claude Code как помощника:

1. Спроектировать минимальный поток для тестового без лишней инфраструктуры:
   `mock_orders.json -> RetailCRM -> Supabase -> Vercel dashboard -> Telegram alert`

2. Предложить структуру Python-скриптов:
   - импорт mock-заказов в RetailCRM
   - синк заказов из RetailCRM в Supabase
   - bootstrap таблицы и policy в Supabase

3. Подсказать безопасную схему для статического dashboard на Vercel, который читает данные из Supabase только на чтение.

4. Быстро проверить узкие места по API:
   - какой `site` использовать в RetailCRM
   - какой `orderType` реально доступен в demo-аккаунте
   - какие ключи Supabase использовать в новой панели (`publishable` и `secret`)

## Где застрял

1. В mock-данных указан `orderType=eshop-individual`, но в реальном demo-аккаунте RetailCRM этот тип не принимался.

2. В Supabase новая панель API Keys отличается от старых гайдов: сначала было неочевидно, какие ключи использовать для frontend и backend.

3. Для клиентского dashboard на Vercel нужно было отдельно настроить policy на публичный `select`, иначе браузер не мог читать данные из таблицы.

4. Vercel при первом деплое не распознал проект как простой статический сайт из-за наличия Python-скриптов в репозитории.

## Как решил

1. При импорте нормализовал заказы под реальные справочники RetailCRM:
   - использую рабочий `site`
   - заменяю `orderType` на доступный `main`

2. Для Supabase разделил ключи по назначению:
   - `publishable key` для dashboard
   - `secret key` для серверного sync-скрипта

3. Таблицу `orders` и policy на чтение вынес в отдельный `bootstrap_supabase.py`, чтобы схема создавалась воспроизводимо.

4. Для Telegram уведомлений добавил флаг `telegram_alert_sent`, чтобы по дорогим заказам не уходили дубли при повторном sync.

5. Для Vercel добавил явную статическую сборку в `dist`, чтобы деплой стабильно проходил как обычный frontend.
