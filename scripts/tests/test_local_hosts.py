"""轻量包不能携带大体积编辑器目录，桌面宿主应解析到同一组插件。"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

source = Path(__file__).resolve().parents[1] / 'build-source-marketplace.py'
spec = importlib.util.spec_from_file_location('source_marketplace', source)
market = importlib.util.module_from_spec(spec)
spec.loader.exec_module(market)
spec = importlib.util.spec_from_file_location('verify_source', source.with_name('verify-source-marketplace.py'))
verify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)


class DesktopDistribution(unittest.TestCase):
    def test_portable_export_preserves_legacy_package_and_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'source'
            out = Path(tmp) / 'portable'
            legacy = 'https://agent-plugins.org/schemas/1.0.0/'
            current = 'https://agent-plugins.org/schemas/1.1.0/'
            plugin = {'$schema': legacy + 'plugin.schema.json', 'name': 'sample',
                      'extensions': {'com.openai': {'interface': {'displayName': '示例'}}}}
            market.write(src / 'plugin.json', plugin)
            market.write(src / 'mcp.json', {'$schema': legacy + 'mcp.schema.json', 'mcpServers': {}})
            market.write(src / '.codex-plugin/plugin.json', {'name': 'sample'})
            skill = src / 'skills/check/SKILL.md'
            skill.parent.mkdir(parents=True)
            skill.write_text('原始内容')
            market.export_portable(src, out)
            self.assertEqual(market.read(src / 'plugin.json'), plugin)
            self.assertEqual(market.read(out / 'plugin.json')['displayName'], '示例')
            self.assertEqual(market.read(out / 'plugin.json')['$schema'], current + 'plugin.schema.json')
            self.assertEqual(market.read(out / 'mcp.json')['$schema'], current + 'mcp.schema.json')
            self.assertEqual((out / 'skills/check/SKILL.md').read_bytes(), skill.read_bytes())
            self.assertFalse((out / '.codex-plugin').exists())
            with self.assertRaises(FileExistsError):
                market.export_portable(src, out)

    def test_skills_only_export_rejects_symlinks_and_unknown_versions(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'source'
            plugin = {'$schema': 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json',
                      'name': 'demo', 'extensions': {'com.openai': {'interface': {'displayName': '示例'}}}}
            market.write(src / 'plugin.json', plugin)
            market.write(src / 'skills/check/examples/input.json', {})
            market.export_portable(src, Path(tmp) / 'ok')
            self.assertFalse((Path(tmp) / 'ok/mcp.json').exists())
            link = src / 'skills/check/escape'
            link.symlink_to(Path(tmp))
            with self.assertRaises(ValueError):
                market.export_portable(src, Path(tmp) / 'bad')
            link.unlink()
            plugin['$schema'] = 'https://example.org/unsupported.json'
            market.write(src / 'plugin.json', plugin)
            with self.assertRaises(ValueError):
                market.export_portable(src, Path(tmp) / 'unsupported')

    def test_host_catalogs_resolve_the_same_packages(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            item = dict(name='sample', version='0.1.3', source='./plugins/sample', description='测试')
            header = dict(name='full-work-local', owner={'name': 'PartMe.AI'}, description='测试')
            market.write_desktop_catalogs(base, header, [item])
            for key in ('claude', 'codebuddy', 'cursor'):
                index = json.loads((base / f'.{key}-plugin/marketplace.json').read_text())
                self.assertEqual(index['plugins'], [item])
                self.assertEqual(index['name'], 'full-work-local')
            self.assertEqual(index['metadata']['description'], '测试')
            verify.check_desktop_catalogs(base, {'sample': '0.1.3'})
            path = base / '.cursor-plugin/marketplace.json'
            index['plugins'].append(item)
            market.write(path, index)
            with self.assertRaisesRegex(ValueError, 'cursor'):
                verify.check_desktop_catalogs(base, {'sample': '0.1.3'})
            index['plugins'] = [dict(item, source='./plugins/other')]
            market.write(path, index)
            with self.assertRaisesRegex(ValueError, 'cursor'):
                verify.check_desktop_catalogs(base, {'sample': '0.1.3'})

    def test_minimax_rejects_oversize_files_and_excessive_file_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with (root / 'runtime').open('wb') as f:
                f.truncate(16 * 1024 * 1024)
                market.validate_local_size(root)
                f.truncate(16 * 1024 * 1024 + 1)
            with self.assertRaisesRegex(ValueError, 'runtime'):
                market.validate_local_size(root)
            (root / 'runtime').unlink()
            for n in range(1025):
                (root / str(n)).touch()
            with self.assertRaisesRegex(ValueError, '1024'):
                market.validate_local_size(root)

    def test_total_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for n in range(5):
                with (root / str(n)).open('wb') as f:
                    f.truncate(14 * 1024 * 1024)
            with self.assertRaisesRegex(ValueError, '64 MiB'):
                market.validate_local_size(root)


if __name__ == '__main__':
    unittest.main()
