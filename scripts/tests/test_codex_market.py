"""Codex 的临时市场会话不改变用户配置。"""
from pathlib import Path
import sys
import tomllib
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import codex_market as market


class CodexMarketTest(unittest.TestCase):
    home = Path(__file__).resolve().parent / 'test-home'
    cache = home / '.codex/plugins/cache/full-work-plugins'

    def row(self, where, scope='user', enabled=True):
        return dict(path=str(where / 'SKILL.md'), scope=scope, enabled=enabled)

    def test_scope_does_not_select_individual_tasks_or_reenable_disabled_skills(self):
        target = self.cache / 'demo/2.0/skills'
        external = self.cache.parent / 'other/demo/1.0/skills/example'
        local = self.home / 'custom "skills"/示例'
        disabled = target / 'disabled'
        paths = [self.row(target / 'one'), self.row(target / 'two'),
                 self.row(external), self.row(external), self.row(local),
                 self.row(self.home / 'builtin/core', 'system'), self.row(disabled, enabled=False)]
        count, options = market.scope(paths, self.cache)
        self.assertEqual(count, 2)
        doc = tomllib.loads('\n'.join(options[1::2]))
        self.assertEqual(doc['skills']['max_context_tokens'], 10000)
        entries = doc['skills']['config']
        self.assertEqual(len(entries), 3)
        self.assertEqual({p['path'] for p in entries},
                         {str(p / 'SKILL.md') for p in [disabled, external, local]})
        self.assertTrue(all(p['enabled'] is False for p in entries))

    def test_empty_and_similar_markets_fail_before_launch(self):
        for paths in ([], [self.row(self.cache.parent / 'full-work-plugins-old/demo/1/skills/a')],
                      [self.row(self.cache / 'demo/1/skills/a', enabled=False)]):
            with self.assertRaises(ValueError):
                market.scope(paths, self.cache)

    def test_incomplete_inventory_is_rejected(self):
        with self.assertRaises(ValueError):
            market.scope([self.row(self.cache / 'demo/1/skills/a'), {'path': 'relative/SKILL.md'}],
                         self.cache)
