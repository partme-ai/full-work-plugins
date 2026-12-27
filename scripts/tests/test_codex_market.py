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

    def test_prompt_checks_active_market_entries_and_ignores_user_text(self):
        rows = [self.row(self.cache / 'paper/1.0/skills' / key)
                for key in ('open', 'save', 'proof', 'merge')]
        rows += [self.row(self.cache / 'paper/1.0/skills/disabled', enabled=False),
                 self.row(self.home / 'plugins/another/1.0/skills/merge')]
        body = ('<skills_instructions>\n### Available skills\n'
                '- paper:open: (file: r2/open/SKILL.md)\n'
                '- paper:save [r2]\n- paper:proof\n- another:merge [r3]\n'
                '- paper:merge-more [r2]\n</skills_instructions>')
        messages = [{'role': 'developer', 'content': [{'text': body}]},
                    {'role': 'user', 'content': [{'text': '- paper:merge [r2]'}]}]
        self.assertEqual(market.prompt_coverage(rows, self.cache, messages),
                         (4, ['paper:merge']))

    def test_prompt_rejects_an_unrecognized_format_and_empty_market(self):
        row = self.row(self.cache / 'paper/1.0/skills/open')
        with self.assertRaises(ValueError):
            market.prompt_coverage([row], self.cache, [{'role': 'user', 'content': []}])
        with self.assertRaises(ValueError):
            market.prompt_coverage([], self.cache, [])

    def test_setup_alone_does_not_prove_the_catalog_was_loaded(self):
        path = self.cache / 'cadcraft/1.0/skills'
        rows = [self.row(path / 'cadcraft-setup')]
        body = '<skills_instructions>### Available skills\n- cadcraft:cadcraft-setup [r1]\n</skills_instructions>'
        messages = [{'role': 'developer', 'content': [{'text': body}]}]
        with self.assertRaisesRegex(ValueError, '安装引导'):
            market.prompt_coverage(rows, self.cache, messages)
        # 显式禁用其余技能不等于未安装。
        rows.append(self.row(path / 'cadcraft-editor', enabled=False))
        self.assertEqual(market.prompt_coverage(rows, self.cache, messages), (1, []))

    def test_prompt_respects_disabled_duplicates_and_stops_at_next_heading(self):
        path = self.cache / 'paper/1.0/skills'
        rows = [self.row(path / 'open'), self.row(path / 'hidden'),
                self.row(path / 'hidden', enabled=False), self.row(path / 'save')]
        body = ('<skills_instructions>\n### Available skills\n- paper:open [r2]\n'
                '### Examples\n- paper:save [r2]\n</skills_instructions>')
        messages = [{'role': 'developer', 'content': [{'text': body}]}]
        self.assertEqual(market.prompt_coverage(rows, self.cache, messages), (2, ['paper:save']))
