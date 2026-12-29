"""共享配置一致性测试：时间窗与关键词只能从 src.config 取默认值。"""

import unittest
from datetime import date, datetime, timezone

from src import config
from src import main as main_module
from src.fetch import bilibili as bilibili_module
from src.fetch import github as github_module
from src.fetch import hackernews as hackernews_module


class ConfigTests(unittest.TestCase):
    def test_window_constants_match_utc_midnight(self):
        start = int(datetime(2026, 9, 24, tzinfo=timezone.utc).timestamp())
        end = int(datetime(2026, 12, 24, tzinfo=timezone.utc).timestamp())
        self.assertEqual(config.WINDOW_START_DATE, date(2026, 9, 24))
        self.assertEqual(config.WINDOW_END_DATE, date(2026, 12, 24))
        self.assertEqual(config.WINDOW_START_TS, start)
        self.assertEqual(config.WINDOW_END_TS, end)

    def test_is_in_window_is_left_closed_right_open(self):
        start = config.WINDOW_START_TS
        end = config.WINDOW_END_TS
        self.assertFalse(config.is_in_window(start - 1))
        self.assertTrue(config.is_in_window(start))
        self.assertTrue(config.is_in_window(end - 1))
        self.assertFalse(config.is_in_window(end))

    def test_fetch_modules_and_main_share_the_same_defaults(self):
        self.assertEqual(
            github_module.DEFAULT_START_DATE, config.WINDOW_START_DATE
        )
        self.assertEqual(github_module.DEFAULT_END_DATE, config.WINDOW_END_DATE)
        self.assertEqual(
            github_module.DEFAULT_SEARCH_TERMS, config.GITHUB_SEARCH_TERMS
        )
        self.assertEqual(
            github_module.DEFAULT_KEYWORD, config.GITHUB_DEFAULT_KEYWORD
        )
        self.assertEqual(
            hackernews_module.WINDOW_START_TS, config.WINDOW_START_TS
        )
        self.assertEqual(hackernews_module.WINDOW_END_TS, config.WINDOW_END_TS)
        self.assertEqual(
            hackernews_module.DEFAULT_QUERIES,
            config.HACKERNEWS_SEARCH_QUERIES,
        )
        self.assertEqual(
            bilibili_module.BILIBILI_SEARCH_QUERIES,
            config.BILIBILI_SEARCH_QUERIES,
        )
        self.assertEqual(main_module.WINDOW_START_TS, config.WINDOW_START_TS)
        self.assertEqual(main_module.WINDOW_END_TS, config.WINDOW_END_TS)


if __name__ == "__main__":
    unittest.main()
