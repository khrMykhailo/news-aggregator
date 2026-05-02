"""Application configuration loaded from environment (.env and process env)."""

from functools import lru_cache
from typing import List, Optional

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
  """Shared settings for bot, collector, and worker processes."""

  model_config = SettingsConfigDict(
    env_file='.env',
    env_file_encoding='utf-8',
    extra='ignore',
  )

  # PostgreSQL (async SQLAlchemy + asyncpg)
  database_url: str = Field(
    default='postgresql+asyncpg://postgres:postgres@localhost:5432/newsbot',
    description='SQLAlchemy async URL, e.g. postgresql+asyncpg://user:pass@host:5432/db',
  )

  # Redis (queues / cache)
  redis_url: str = Field(
    default='redis://localhost:6379/0',
    description='Redis URL including DB index if needed',
  )

  # python-telegram-bot
  bot_token: Optional[str] = Field(
    default=None,
    description='Bot token from BotFather',
  )

  # Telethon (user / collector session)
  telegram_api_id: Optional[int] = Field(
    default=None,
    description='Telegram API ID (my.telegram.org)',
  )
  telegram_api_hash: Optional[str] = Field(
    default=None,
    description='Telegram API hash',
  )
  telethon_session_path: str = Field(
    default='telethon.session',
    description='Path to Telethon session file (keep out of VCS)',
  )

  # Comma-separated @usernames or numeric channel IDs (e.g. -1001234567890)
  telegram_channels: str = Field(
    default='',
    description='Comma-separated list of channels to aggregate',
  )

  # Target chat for the aggregated feed (bot must be allowed to post there)
  delivery_chat_id: Optional[int] = Field(
    default=None,
    description='Telegram chat ID where the bot sends the feed',
  )

  # OpenAI (worker / enrichment)
  openai_api_key: Optional[str] = Field(default=None)
  openai_model: str = Field(default='gpt-4o-mini')

  environment: str = Field(default='development')

  @computed_field  # type: ignore[prop-decorator]
  @property
  def telegram_channel_list(self) -> List[str]:
    """Normalized list of channel identifiers from TELEGRAM_CHANNELS."""
    if not self.telegram_channels.strip():
      return []
    return [
      part.strip()
      for part in self.telegram_channels.split(',')
      if part.strip()
    ]


@lru_cache
def get_settings() -> Settings:
  """Return cached settings instance (singleton per process)."""
  return Settings()
