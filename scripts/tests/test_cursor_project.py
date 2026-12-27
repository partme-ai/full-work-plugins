"""从轻量包生成 Cursor CLI 的项目入口。"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'install-cursor.py'


class CursorProject(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name) / '轻量 包'
        self.workspace = Path(temp.name) / '测试 项目'
        self.cursor = self.workspace / '.cursor'
        self.cursor.mkdir(parents=True)
        self.entries = []
        for name in ['sample', 'drawing']:
            plugin = self.base / 'plugins' / name
            skill = plugin / 'skills' / (name + '-use')
            skill.mkdir(parents=True)
            (skill / 'SKILL.md').write_text(name)
            self.entries.append(dict(name=name, source='./plugins/' + name, version='1.0.0'))
            manifest = dict(name=name, version='1.0.0', skills='./skills/')
            if name == 'drawing':
                (plugin / 'ui').mkdir()
                (plugin / 'ui/bootstrap.mjs').touch()
                manifest['mcpServers'] = {'drawing-editor': dict(command='node', args=['${CURSOR_PLUGIN_ROOT}/ui/bootstrap.mjs'])}
            (plugin / '.cursor-plugin').mkdir()
            (plugin / '.cursor-plugin/plugin.json').write_text(json.dumps(manifest))
        (self.base / '.cursor-plugin').mkdir()
        (self.base / '.cursor-plugin/marketplace.json').write_text(json.dumps(dict(plugins=self.entries)))

    def invoke(self, *flags):
        return subprocess.run([sys.executable, SCRIPT, '--market', self.base, '--workspace', self.workspace, *flags],
                              env={**os.environ, 'HOME': str(self.workspace.parent)}, capture_output=True, text=True)

    def trae_market(self):
        (self.base / '.claude-plugin').mkdir()
        (self.base / '.claude-plugin/marketplace.json').write_text(json.dumps(
            dict(name='full-work-local', plugins=self.entries)))
        for item in self.entries:
            folder = self.base / 'plugins' / item['name'] / '.trae-plugin'
            folder.mkdir()
            manifest = dict(name=item['name'], version=item['version'], skills='./skills/')
            if item['name'] == 'drawing':
                manifest['mcpServers'] = {'drawing-editor': dict(
                    type='stdio', command='node', args=['ui/bootstrap.mjs'], cwd='./')}
            (folder / 'plugin.json').write_text(json.dumps(manifest))
        return self.workspace / '.trae'

    def test_trae_install_only_in_project(self):
        target = self.trae_market()
        profile = self.workspace.parent / 'Library/Application Support/Trae/User/mcp.json'
        profile.parent.mkdir(parents=True)
        profile.write_text('{"mcpServers":{"existing":{}}}')
        result = self.invoke('--host', 'trae')
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(2, len(list(target.glob('skills/*/SKILL.md'))))
        config = json.loads((target / 'mcp.json').read_text())
        server = config['mcpServers']['drawing-editor']
        self.assertEqual(server['args'], [str(self.base.resolve() / 'plugins/drawing/ui/bootstrap.mjs')])
        self.assertEqual(server['env']['CRAFT_WORKSPACE_ROOT'], str(self.workspace.resolve()))
        self.assertEqual('{"mcpServers":{"existing":{}}}', profile.read_text())
        self.assertFalse(list(self.cursor.iterdir()))

    def test_trae_rejects_existing_config_and_symlinks(self):
        target = self.trae_market()
        target.mkdir()
        config = target / 'mcp.json'
        config.write_text('original')
        self.assertNotEqual(0, self.invoke('--host', 'trae').returncode)
        self.assertEqual('original', config.read_text())
        self.assertFalse((target / 'skills').exists())
        config.unlink()
        target.rmdir()
        target.symlink_to(self.cursor, target_is_directory=True)
        self.assertNotEqual(0, self.invoke('--host', 'trae').returncode)
        self.assertFalse(list(self.cursor.iterdir()))

    def test_trae_requires_matching_launcher_and_manifest(self):
        target = self.trae_market()
        path = self.base / 'plugins/drawing/.trae-plugin/plugin.json'
        manifest = json.loads(path.read_text())
        for invalid in ({'version': '9.0'}, {'mcpServers': {}},
                        {'mcpServers': {'drawing-editor': dict(command='node', args=['../other.mjs'])}}):
            path.write_text(json.dumps({**manifest, **invalid}))
            self.assertNotEqual(0, self.invoke('--host', 'trae').returncode)
            self.assertFalse(target.exists())

    def test_project_skills_and_explicit_editor(self):
        p = self.invoke()
        self.assertEqual(0, p.returncode, p.stderr)
        self.assertEqual(len(list(self.cursor.glob('skills/*/SKILL.md'))), 2)
        server = json.loads((self.cursor / 'mcp.json').read_text())['mcpServers']['drawing-editor']
        self.assertEqual(server['args'], [str(self.base.resolve() / 'plugins/drawing/ui/bootstrap.mjs')])
        self.assertEqual(server['env']['CRAFT_WORKSPACE_ROOT'], str(self.workspace.resolve()))

    def test_existing_config_and_skill_are_untouched(self):
        dest = self.cursor / 'mcp.json'
        dest.write_text('// user config')
        self.assertNotEqual(0, self.invoke().returncode)
        self.assertEqual('// user config', dest.read_text())
        self.assertFalse((self.cursor / 'skills').exists())
        dest.unlink()
        conflict = self.cursor / 'skills/drawing-use'
        conflict.mkdir(parents=True)
        self.assertNotEqual(0, self.invoke().returncode)
        self.assertFalse((self.cursor / 'skills/sample-use').exists())
        self.assertFalse(dest.exists())
        self.assertEqual(0, self.invoke('--mcp-only').returncode)
        self.assertFalse((self.cursor / 'skills/sample-use').exists())

    def test_incomplete_package_fails_before_writing(self):
        (self.base / 'plugins/drawing/ui/bootstrap.mjs').unlink()
        self.assertNotEqual(0, self.invoke().returncode)
        self.assertFalse(list(self.cursor.iterdir()))


if __name__ == '__main__':
    unittest.main()
