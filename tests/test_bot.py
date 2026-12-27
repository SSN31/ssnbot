import unittest
from unittest.mock import MagicMock

import discord

from bot import SsnBot
from config import Settings


def text_channel(channel_id):
    channel = MagicMock(spec=discord.TextChannel)
    channel.id = channel_id
    return channel


class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.settings = Settings.from_env({"DISCORD_TOKEN": "x", "FAQ_CHANNEL_ID": "100"})
        self.bot = SsnBot(self.settings)

    def test_all_text_channels_watched_except_faq(self):
        self.assertTrue(self.bot._is_monitored(text_channel(200)))
        self.assertFalse(self.bot._is_monitored(text_channel(100)))

    def test_configured_channels_only(self):
        settings = Settings.from_env(
            {"DISCORD_TOKEN": "x", "FAQ_CHANNEL_ID": "100", "SUPPORT_CHANNEL_IDS": "200"}
        )
        bot = SsnBot(settings)
        self.assertTrue(bot._is_monitored(text_channel(200)))
        self.assertFalse(bot._is_monitored(text_channel(201)))

    def test_threads_follow_parent_channel(self):
        settings = Settings.from_env(
            {"DISCORD_TOKEN": "x", "FAQ_CHANNEL_ID": "100", "SUPPORT_CHANNEL_IDS": "200"}
        )
        bot = SsnBot(settings)

        supported_thread = MagicMock(spec=discord.Thread)
        supported_thread.id = 300
        supported_thread.parent_id = 200
        self.assertTrue(bot._is_monitored(supported_thread))

        faq_thread = MagicMock(spec=discord.Thread)
        faq_thread.id = 301
        faq_thread.parent_id = 100
        self.assertFalse(bot._is_monitored(faq_thread))


class CooldownTests(unittest.TestCase):
    def setUp(self):
        self.settings = Settings.from_env(
            {"DISCORD_TOKEN": "x", "USER_COOLDOWN_SECONDS": "600", "CATEGORY_COOLDOWN_SECONDS": "30"}
        )
        self.bot = SsnBot(self.settings)

    def test_user_cooldown_blocks_other_categories(self):
        self.bot._record(1, 10, "ban_settings", 1000.0)
        self.assertTrue(self.bot._is_on_cooldown(1, 10, "rlc_fix", 1000.0 + 200))
        self.assertFalse(self.bot._is_on_cooldown(1, 10, "rlc_fix", 1000.0 + 601))

    def test_category_cooldown_blocks_other_users(self):
        self.bot._record(1, 10, "ban_settings", 1000.0)
        self.assertTrue(self.bot._is_on_cooldown(2, 10, "ban_settings", 1010.0))
        self.assertFalse(self.bot._is_on_cooldown(2, 10, "rlc_fix", 1010.0))
        self.assertFalse(self.bot._is_on_cooldown(2, 10, "ban_settings", 1031.0))

    def test_category_cooldown_is_per_channel(self):
        self.bot._record(1, 10, "ban_settings", 1000.0)
        self.assertFalse(self.bot._is_on_cooldown(2, 11, "ban_settings", 1010.0))


if __name__ == "__main__":
    unittest.main()
