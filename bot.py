"""
Telegram bot that converts predict.fun market links
to event timestamps via Polymarket Gamma API.
"""

import asyncio
import logging
import re
import sys
from datetime import datetime
from os import getenv
from zoneinfo import ZoneInfo

import httpx
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = getenv("BOT_TOKEN")
if not BOT_TOKEN:
    sys.exit("BOT_TOKEN is not set in .env")

WARSAW_TZ = ZoneInfo("Europe/Warsaw")
GAMMA_EVENTS_URL = "https://gamma-api.polymarket.com/events"

# Matches predict.fun market URLs and captures the slug (stops at whitespace or end)
LINK_RE = re.compile(r"https?://(?:www\.)?predict\.fun/market/([a-zA-Z0-9-]+(?:-\d{4}-\d{2}-\d{2}))")

dp = Dispatcher()


async def fetch_event(slug: str) -> dict | None:
    """
    Fetch event from Polymarket Gamma API by exact slug match.
    Slugs on predict.fun map directly to Polymarket event slugs.
    """
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(GAMMA_EVENTS_URL, params={"slug": slug})
        resp.raise_for_status()
        events = resp.json()

    if not events:
        return None

    # Return first event that has a startTime (actual game start)
    for event in events:
        if event.get("startTime"):
            return event

    return None


def format_response(start_time_iso: str) -> str:
    """
    Convert ISO 8601 startTime (UTC) to Europe/Warsaw time
    and return formatted response with Unix timestamp.
    """
    # Parse ISO 8601 date — handle both 'Z' suffix and '+00:00'
    dt_utc = datetime.fromisoformat(start_time_iso.replace("Z", "+00:00"))
    dt_warsaw = dt_utc.astimezone(WARSAW_TZ)
    unix_ts = int(dt_warsaw.timestamp())

    return (
        f"Europe/Warsaw: {dt_warsaw.strftime('%d.%m.%Y %H:%M')}\n"
        f"Unix: {unix_ts}"
    )


@dp.message(CommandStart())
async def handle_start(message: Message) -> None:
    await message.answer(
        "Отправь ссылку вида:\n"
        "https://predict.fun/market/nba-hou-cha-2026-02-19\n\n"
        "Получишь время события и Unix timestamp."
    )


@dp.message()
async def handle_message(message: Message) -> None:
    if not message.text:
        return

    match = LINK_RE.search(message.text)
    if not match:
        return

    slug = match.group(1)

    try:
        event = await fetch_event(slug)
        if not event or not event.get("startTime"):
            await message.answer("error")
            return

        await message.answer(format_response(event["startTime"]))
    except Exception as exc:
        logging.error("Failed to process slug '%s': %s", slug, exc)
        await message.answer("error")


async def main() -> None:
    bot = Bot(token=BOT_TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())
