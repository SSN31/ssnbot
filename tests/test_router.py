import unittest

from router import build_reply, match_category


class MatchCategoryTests(unittest.TestCase):
    def assertRoute(self, text, expected_key):
        category = match_category(text)
        actual = category.key if category else None
        self.assertEqual(actual, expected_key, msg=repr(text))

    def test_ban_settings(self):
        for text in (
            "what are the best settings?",
            "is humanisation safe to use?",
            "how not to get banned in rocket league",
            "how to avoid getting banned",
            "are premium settings better?",
            "my car is shaking after the update",
            "why am i whiffing everything?",
            "the bot isnt playing well for me",
            "Whats the humanization setting everyone uses?",
        ):
            self.assertRoute(text, "ban_settings")

    def test_rlc_fix(self):
        for text in (
            "rlc not working after update",
            "my bot won't open",
            "dControl keeps crashing",
            "help rlc is not injecting",
            "how do i fix dcontrol error",
            "rlc keeps crashing on launch",
            "bot doesn't start anything",
        ):
            self.assertRoute(text, "rlc_fix")

    def test_controls(self):
        for text in (
            "what controls does the bot use?",
            "what are the controls",
            "what resolution should i use",
            "best camera settings?",
            "how do i change my keybinds",
            "what graphics settings should i run",
        ):
            self.assertRoute(text, "controls")

    def test_rlc_fix_casual_phrasings(self):
        for text in (
            "Hey, RLC isn't working. It keeps giving me errors when I try to launch it. Any help?",
            "bot not working",
            "help its not working",
            "help rlc",
            "any help with rlc please",
            "bro the bot wont open",
            "my bot keeps crashing when i try to launch",
            "ssnbot is broken",
            "how do i get the bot to work",
            "RLC stopped working",
            "it keeps giving me errors",
        ):
            self.assertRoute(text, "rlc_fix")

    def test_ban_settings_casual_phrasings(self):
        for text in (
            "why does my bot miss everything",
            "my bot plays like trash",
            "how do i stop getting banned",
        ):
            self.assertRoute(text, "ban_settings")

    def test_controls_casual_phrasings(self):
        for text in (
            "what keys do i press",
            "whats the best resolution",
        ):
            self.assertRoute(text, "controls")

    def test_casual_chat_ignored(self):
        for text in (
            "hi guys",
            "gg that was a nice shot",
            "just got home from work",
            "i love this bot",
            "banana",
            "whats up",
            "the weather is nice today",
            "glhf everyone",
            "",
        ):
            self.assertRoute(text, None)

    def test_reply_tags_target(self):
        category = match_category("rlc not working")
        reply = build_reply(category, "<@1>", "<#22>")
        self.assertIn("<@1>", reply)
        self.assertIn("<#22>", reply)


if __name__ == "__main__":
    unittest.main()
