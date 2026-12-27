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
