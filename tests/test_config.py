import unittest

from config import Settings

ENV = {
    "DISCORD_TOKEN": "token",
    "FAQ_CHANNEL_ID": "100",
    "BAN_SETTINGS_THREAD_ID": "101",
    "FIX_THREAD_ID": "102",
    "CONTROLS_THREAD_ID": "103",
    "SUPPORT_CHANNEL_IDS": "200, 201",
    "STAFF_ROLE_IDS": "300, 301",
    "USER_COOLDOWN_SECONDS": "120",
    "CATEGORY_COOLDOWN_SECONDS": "15",
    "DRY_RUN": "true",
}


class SettingsTests(unittest.TestCase):
    def test_from_env(self):
        settings = Settings.from_env(ENV)
        self.assertEqual(settings.faq_channel_id, 100)
        self.assertEqual(settings.thread_ids, {"ban_settings": 101, "rlc_fix": 102, "controls": 103})
        self.assertEqual(settings.support_channel_ids, frozenset({200, 201}))
        self.assertEqual(settings.staff_role_ids, frozenset({300, 301}))
        self.assertEqual(settings.user_cooldown_seconds, 120)
        self.assertEqual(settings.category_cooldown_seconds, 15)
        self.assertTrue(settings.dry_run)

    def test_defaults(self):
        settings = Settings.from_env({"DISCORD_TOKEN": "token"})
        self.assertIsNone(settings.faq_channel_id)
        self.assertEqual(settings.thread_ids, {})
        self.assertEqual(settings.user_cooldown_seconds, 600)
        self.assertEqual(settings.category_cooldown_seconds, 30)
        self.assertIn("staff", settings.staff_role_names)
        self.assertIn("helper", settings.staff_role_names)
        self.assertFalse(settings.dry_run)

    def test_missing_token_raises(self):
        with self.assertRaises(ValueError):
            Settings.from_env({})

    def test_bad_id_raises(self):
        with self.assertRaises(ValueError):
            Settings.from_env({"DISCORD_TOKEN": "token", "FAQ_CHANNEL_ID": "not-an-id"})

    def test_negative_cooldown_raises(self):
        with self.assertRaises(ValueError):
            Settings.from_env({"DISCORD_TOKEN": "token", "USER_COOLDOWN_SECONDS": "-5"})


if __name__ == "__main__":
    unittest.main()
