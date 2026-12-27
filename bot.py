"""SSNBOT — answers repetitive Rocket League setup questions with the right FAQ post."""

from __future__ import annotations

import logging
import time

import discord

from config import Settings, load_dotenv
from router import Category, build_reply, match_category

log = logging.getLogger("ssnbot")

INTENTS = discord.Intents.default()
INTENTS.message_content = True

REPLYABLE_MESSAGE_TYPES = {discord.MessageType.default, discord.MessageType.reply}

TEXT_CHANNEL_TYPES: tuple[type, ...] = tuple(
    cls for cls in (discord.TextChannel, getattr(discord, "NewsChannel", None)) if cls is not None
)


class SsnBot(discord.Client):
    def __init__(self, settings: Settings) -> None:
        super().__init__(intents=INTENTS)
        self.settings = settings
        self._user_replied_at: dict[int, float] = {}
        self._category_replied_at: dict[tuple[int, str], float] = {}

    async def on_ready(self) -> None:
        log.info("SSNBOT online as %s (dry run: %s)", self.user, self.settings.dry_run)

    async def on_message(self, message: discord.Message) -> None:
        try:
            await self.handle_message(message)
        except discord.HTTPException:
            log.exception("Discord rejected a reply")

    async def handle_message(self, message: discord.Message) -> None:
        if message.author.bot or message.webhook_id is not None:
            return
        if message.guild is None or message.type not in REPLYABLE_MESSAGE_TYPES:
            return
        if not self._is_monitored(message.channel):
            return
        if self._is_staff(message.author):
            return

        category = match_category(message.content)
        if category is None:
            return

        target_id = self.settings.thread_ids.get(category.key) or self.settings.faq_channel_id
        if target_id is None:
            log.warning("Matched %s but no FAQ channel or thread id is configured", category.key)
            return

        now = time.monotonic()
        if self._is_on_cooldown(message.author.id, message.channel.id, category.key, now):
            log.info("Cooldown active: skipping %s for %s in #%s", category.key, message.author, message.channel)
            return

        if self.settings.dry_run:
            log.info("[dry run] would reply to %s in #%s with %s", message.author, message.channel, category.title)
        else:
            await self._reply(message, category, target_id)

        self._record(message.author.id, message.channel.id, category.key, now)
        self._prune(now)

    async def _reply(self, message: discord.Message, category: Category, target_id: int) -> None:
        content = build_reply(category, message.author.mention, f"<#{target_id}>")
        await message.reply(content, mention_author=False)
        log.info("Replied to %s in #%s with %s", message.author, message.channel, category.key)

    def _is_monitored(self, channel: discord.abc.GuildChannel | discord.Thread) -> bool:
        if isinstance(channel, discord.Thread):
            if channel.parent_id == self.settings.faq_channel_id:
                return False
            if self.settings.support_channel_ids:
                return (
                    channel.id in self.settings.support_channel_ids
                    or channel.parent_id in self.settings.support_channel_ids
                )
            return True
        if channel.id == self.settings.faq_channel_id:
            return False
        if self.settings.support_channel_ids:
            return channel.id in self.settings.support_channel_ids
        return isinstance(channel, TEXT_CHANNEL_TYPES)

    def _is_staff(self, member: discord.Member) -> bool:
        if self.settings.staff_role_ids and any(role.id in self.settings.staff_role_ids for role in member.roles):
            return True
        return any(role.name.lower() in self.settings.staff_role_names for role in member.roles)

    def _is_on_cooldown(self, user_id: int, channel_id: int, category_key: str, now: float) -> bool:
        last_user = self._user_replied_at.get(user_id)
        if last_user is not None and now - last_user < self.settings.user_cooldown_seconds:
            return True
        last_category = self._category_replied_at.get((channel_id, category_key))
        if last_category is not None and now - last_category < self.settings.category_cooldown_seconds:
            return True
        return False

    def _record(self, user_id: int, channel_id: int, category_key: str, now: float) -> None:
        self._user_replied_at[user_id] = now
        self._category_replied_at[(channel_id, category_key)] = now

    def _prune(self, now: float) -> None:
        if len(self._user_replied_at) > 5000:
            window = max(self.settings.user_cooldown_seconds, self.settings.category_cooldown_seconds)
            self._user_replied_at = {k: v for k, v in self._user_replied_at.items() if now - v < window}
            self._category_replied_at = {k: v for k, v in self._category_replied_at.items() if now - v < window}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    load_dotenv()
    try:
        settings = Settings.from_env()
    except ValueError as exc:
        raise SystemExit(f"Configuration error: {exc}")

    bot = SsnBot(settings)
    bot.run(settings.token, log_handler=None)


if __name__ == "__main__":
    main()
