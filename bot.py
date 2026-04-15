import logging
import os

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Привет! Используй команду:\n"
        "/chatname <id>\n\n"
        "Пример:\n"
        "/chatname -1001234567890"
    )


async def chatname(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text("Укажи id чата: /chatname <id>")
        return

    chat_id_raw = context.args[0]
    try:
        chat_id = int(chat_id_raw)
    except ValueError:
        await update.message.reply_text("id должен быть числом. Пример: /chatname -1001234567890")
        return

    try:
        chat = await context.bot.get_chat(chat_id=chat_id)
    except Exception:  # noqa: BLE001
        logger.exception("Failed to get chat by id=%s", chat_id)
        await update.message.reply_text(
            "Не удалось получить чат по этому id.\n"
            "Проверь id и убедись, что бот добавлен в группу/канал."
        )
        return

    title = chat.title or chat.full_name or chat.username or "Без названия"
    await update.message.reply_text(f"Название: {title}")


def create_application(token: str) -> Application:
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("chatname", chatname))
    return app


def main() -> None:
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("Не найден BOT_TOKEN в переменных окружения.")

    app = create_application(token)

    if os.getenv("BOT_DRY_RUN") == "1":
        logger.info("BOT_DRY_RUN=1: app created successfully, exiting.")
        return

    app.run_polling()


if __name__ == "__main__":
    main()
