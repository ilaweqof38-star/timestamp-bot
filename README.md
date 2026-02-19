# Timestamp Bot

Telegram-бот, который по ссылке predict.fun возвращает время события (Europe/Warsaw) и Unix timestamp, используя Polymarket Gamma API.

## Установка

```bash
pip install -r requirements.txt
cp .env.example .env
# Вставить реальный токен в .env
```

## Запуск

```bash
python bot.py
```

## Использование

Отправить боту ссылку вида:

```
https://predict.fun/market/nba-hou-cha-2026-02-19
```

Бот ответит:

```
Europe/Warsaw: 19.02.2026 02:00
Unix: 1739926800
```

Если событие не найдено — бот ответит `error`.
