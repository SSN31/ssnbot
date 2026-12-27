"""Keyword intent routing for SSNBOT.

Decides whether a message is a help request and, if so, which FAQ post answers it.
Every category is a weighted set of regex patterns; a category wins when its score
reaches MIN_SCORE and either the message reads like a question/help request or a
strong (weight >= 2) phrase matched. Highest score wins; ties go to the earlier
category in CATEGORIES.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Category:
    key: str
    title: str
    patterns: tuple[tuple[re.Pattern[str], int], ...]
    reply_template: str


def _patterns(*specs: tuple[str, int]) -> tuple[tuple[re.Pattern[str], int], ...]:
    return tuple((re.compile(pattern, re.IGNORECASE), weight) for pattern, weight in specs)


MIN_SCORE = 2

HELP_CUE_RE = re.compile(
    r"\?|"
    r"\b(?:how do i|how to|how can i|what is|what are|what should|which|where do i|why is|why does|why am i|"
    r"anyone|anybody|any help|some help|help|help me|fix|please|pls|plz|issue|problem|stuck|broken|"
    r"not working|doesn'?t work|doesnt work|won'?t work|won'?t open|won'?t start|"
    r"crash(?:ing|es)?|error(?:s)?)\b",
    re.IGNORECASE,
)

CATEGORIES: tuple[Category, ...] = (
    Category(
        key="ban_settings",
        title="How not to get Banned in Rocket League",
        patterns=_patterns(
            (r"\bbest (?:settings|config|configuration)\b", 2),
            (r"\b(?:advanced|premium|pro) (?:settings|config)\b", 2),
            (r"\bhumani[sz](?:e|ed|ing|ation)\b", 2),
            (r"\bhow (?:to |do i |can i )?(?:not )?(?:to )?get banned\b", 3),
            (r"\b(?:avoid|prevent|stop)(?:ing)? (?:a |getting |to get )?(?:ban|banned)\b", 3),
            (r"\b(?:not get|not getting|never get|never getting) (?:banned|ban)\b", 3),
            (r"\bban (?:safe|safety|risk|proof)\b", 2),
            (r"\b(?:get|getting|got) banned\b", 2),
            (
                r"\bmy (?:[a-z0-9']+ ){0,2}(?:car|bot|aim|shots?|player|battle bus|hitbox|ball|game) "
                r"(?:is |keeps? )?shak(?:e|es|ing|y)\b",
                2,
            ),
            (r"\bshak(?:e|es|ing|y)\b", 1),
            (r"\bwhiff(?:s|ing|ed)?\b", 2),
            (r"\b(?:bot|it) (?:isn'?t|is not|ain'?t|not) playing (?:well|good|right)\b", 3),
            (r"\bnot playing (?:well|good)\b", 2),
            (r"\b(?:plays?|playing) (?:like )?(?:trash|shit|garbage|ass|bad|terrible|poorly|awful)\b", 2),
            (
                r"\bmiss(?:es|ing|ed)? (?:everything|every (?:shot|ball|hit|aerial)|easy (?:shots?|balls?|hits?)|"
                r"shots?|balls?|hits?)\b",
                2,
            ),
        ),
        reply_template=(
            "{user} this is covered in our FAQ post {target} - it walks through the safest settings, "
            "humanisation and ban-safety tips."
        ),
    ),
    Category(
        key="rlc_fix",
        title="RLC Not Working FIX!",
        patterns=_patterns(
            (
                r"\b(?:rlc|bot|ssnbot)\b.{0,30}\b(?:not working|isn'?t working|stopped working|not opening|"
                r"not starting|not injecting|not launching|not loading|not responding|broken|crash(?:ing|es|ed)?|"
                r"error(?:s)?|fail(?:s|ing|ed)?|stuck|frozen|freez(?:e|ing))\b",
                3,
            ),
            (
                r"\b(?:rlc|bot|ssnbot|it|this|nothing)\b.{0,10}\b(?:won'?t|doesn'?t|will not|does not|can'?t|"
                r"cannot|isn'?t|is not|not) (?:open|start|launch|inject|work|working|run|load|connect|respond)\b",
                2,
            ),
            (r"\b(?:not|isn'?t|isnt|ain'?t) (?:working|responding)\b", 2),
            (r"\bget (?:the |this )?(?:bot|rlc|it) (?:to )?(?:work|working|start|open|run|launch|inject)\b", 2),
            (
                r"\b(?:rlc|bot|ssnbot)\b.{0,30}\b(?:help|anyone|any help|please|pls|plz|anybody)\b|"
                r"\b(?:help|anyone|any help|please|pls|plz|anybody)\b.{0,30}\b(?:rlc|bot|ssnbot)\b",
                2,
            ),
            (r"\brlc\s+(?:fix|error(?:s)?|crash(?:ing|es)?|broken|issue|problem)\b", 2),
            (r"\bd[\s-]?control\b", 2),
            (r"\b(?:not|isn'?t) injecting\b", 3),
            (r"\binject(?:or|ion|ing)?\b.{0,15}\b(?:fail(?:s|ed|ing)?|error(?:s)?|broken|not working)\b", 2),
            (r"\b(?:bot|rlc)\b.{0,15}\b(?:stuck|freez(?:e|ing)|frozen|broken|dead|down|useless)\b", 2),
            (r"\b(?:keeps? )?crash(?:ing|es|ed)?\b", 2),
            (r"\berror(?:s)?\b", 2),
            (r"\bfix\b", 1),
            (r"\b(?:rlc|bot|ssnbot)\b", 1),
        ),
        reply_template="{user} check out {target} for fixes when RLC won't open, inject or keeps crashing.",
    ),
    Category(
        key="controls",
        title="ROCKET LEAGUE CONTROLS",
        patterns=_patterns(
            (r"\bwhat (?:are (?:the )?)?controls\b", 3),
            (r"\bcontrols\b", 1),
            (r"\b(?:what are the |the )?key ?binds?\b", 2),
            (r"\bkey ?bindings?\b", 2),
            (
                r"\b(?:change|set|configure|rebind|edit) (?:my |the )?(?:controls|keys|key ?binds?|key ?bindings?)\b",
                2,
            ),
            (r"\b(?:what|which) resolution\b", 2),
            (r"\bresolution\b", 2),
            (r"\b(?:what|which) keys\b", 2),
            (r"\b(?:graphics|video|camera) settings\b", 2),
            (r"\bcamera\b", 1),
            (r"\b(?:graphics|video)\b", 1),
            (r"\b(?:fps|frame ?rate|refresh rate)\b", 1),
        ),
        reply_template="{user} the controls, resolution and graphics settings are all covered in {target}.",
    ),
)


def match_category(text: str) -> Category | None:
    """Return the FAQ category that answers `text`, or None when it is not a help request."""
    normalized = text.replace("\u2019", "'").lower()
    if not normalized.strip():
        return None

    help_cue = bool(HELP_CUE_RE.search(normalized))
    best: tuple[int, Category] | None = None

    for category in CATEGORIES:
        score = 0
        strong_match = False
        for pattern, weight in category.patterns:
            if pattern.search(normalized):
                score += weight
                if weight >= 2:
                    strong_match = True
        if score < MIN_SCORE or not (help_cue or strong_match):
            continue
        if best is None or score > best[0]:
            best = (score, category)

    return best[1] if best else None


def build_reply(category: Category, user_mention: str, target_mention: str) -> str:
    return category.reply_template.format(user=user_mention, target=target_mention)


if __name__ == "__main__":
    import sys

    for line in sys.argv[1:]:
        matched = match_category(line)
        print(f"{line!r} -> {matched.key if matched else 'no match'}")
