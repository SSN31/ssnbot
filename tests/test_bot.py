import unittest

from bot import SsnBot
from config import Settings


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
