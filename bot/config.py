from dataclasses import dataclass
import os

@dataclass(frozen=True)
class BotConfig:
    bot_token: str
    database_url: str

def load_config() -> BotConfig:
    try:
        from dotenv import load_dotenv

        load_dotenv()

    except ImportError:
        pass

    bot_token = os.getenv("BOT_TOKEN", "").strip()

    if not bot_token:
        raise ValueError("BOT_TOKEN переменная не найдена")

    database_url = os.getenv("DATABASE_URL", "sqlite:///repair_shop.db").strip()
    os.environ.setdefault("DATABASE_URL", database_url)

    return BotConfig(bot_token=bot_token, database_url=database_url)