"""从已发布市场同步，保证 Gemini 整包和市场指向同一份内容。"""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

script = Path(__file__).resolve().parents[1] / 'sync-market-release.py'
spec = importlib.util.spec_from_file_location('sync_market', script)
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


class MarketSync(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.target = root / '插件 市场'
        self.archive = root / 'market.zip'
        self.versions = {'office': '0.1.0', 'drawing': '1.0.1'}
        self.items = {}
        entries = []
        for name, version in self.versions.items():
            entries.append(dict(name=name, version=version, source='./plugins/' + name))
            manifest = dict(name=name, version=version)
            rel = 'plugins/' + name + '/'
            if name == 'drawing':
                manifest['mcpServers'] = {'drawing-editor': dict(command='node', args=['${extensionPath}/ui/bootstrap.mjs'])}
                self.items[rel + 'ui/bootstrap.mjs'] = 'console.log("test")'
            self.items[rel + 'gemini-extension.json'] = json.dumps(manifest)
            self.items[rel + 'plugin.json'] = json.dumps(dict(name=name, version=version))
            self.items[rel + 'skills/' + name + '-use/SKILL.md'] = name
            self.items[rel + 'skills/' + name + '-use/references/guide.md'] = '原始说明'
        self.items['.claude-plugin/marketplace.json'] = json.dumps(dict(name='full-work-local', plugins=entries))
        for host in ('cursor', 'codebuddy'):
            self.items[f'.{host}-plugin/marketplace.json'] = self.items['.claude-plugin/marketplace.json']

    def test_desktop_marketplaces_must_resolve_the_same_qualified_plugins(self):
        for host in ('cursor', 'codebuddy'):
            key = f'.{host}-plugin/marketplace.json'
            original = self.items[key]
            for change in ('name', 'source', 'version', 'missing', 'duplicate'):
                with self.subTest(host=host, change=change):
                    catalog = json.loads(original)
                    if change == 'name':
                        catalog['name'] = 'different-market'
                    elif change == 'missing':
                        catalog['plugins'].pop()
                    elif change == 'duplicate':
                        catalog['plugins'].append(catalog['plugins'][0])
                    else:
                        catalog['plugins'][0][change] = 'wrong'
                    self.items[key] = json.dumps(catalog)
                    with self.assertRaisesRegex(ValueError, host):
                        sync.unpack(self.archive, self.pack(), self.versions, self.target, False)
                    self.assertFalse(self.target.exists())
            self.items[key] = original

    def pack(self):
        with ZipFile(self.archive, 'w') as out:
            for key, data in self.items.items():
                out.writestr('full-work-local/' + key, data)
        return hashlib.sha256(self.archive.read_bytes()).hexdigest()

    def test_one_extension_preserves_skills_and_launchers(self):
        sync.unpack(self.archive, self.pack(), self.versions, self.target, True)
        root = self.target / 'gemini'
        entry = json.loads((root / 'gemini-extension.json').read_text())
        self.assertEqual(entry['name'], 'full-work-plugins')
        self.assertEqual(entry['mcpServers']['drawing-editor']['args'],
                         ['${extensionPath}/plugins/drawing/ui/bootstrap.mjs'])
        self.assertTrue((root / 'plugins/drawing/ui/bootstrap.mjs').is_file())
        self.assertEqual(len(list(root.glob('skills/*/SKILL.md'))), 2)
        self.assertEqual((root / 'skills/office-use/references/guide.md').read_text(), '原始说明')
        self.assertTrue((self.target / 'full-work-local/plugins/office/skills/office-use/SKILL.md').is_file())
        with self.assertRaises(FileExistsError):
            sync.unpack(self.archive, self.pack(), self.versions, self.target, True)

    def test_no_partial_output_on_checksum_drift_or_collision(self):
        digest = self.pack()
        for checksum, versions in [('0' * 64, self.versions), (digest, {'office': '0.0.1'})]:
            with self.assertRaises(ValueError):
                sync.unpack(self.archive, checksum, versions, self.target, True)
            self.assertFalse(self.target.exists())
        self.items['plugins/drawing/skills/office-use/SKILL.md'] = 'collision'
        with self.assertRaises(ValueError):
            sync.unpack(self.archive, self.pack(), self.versions, self.target, True)
        self.assertFalse(self.target.exists())

    def test_plain_sync_and_unknown_launcher(self):
        sync.unpack(self.archive, self.pack(), self.versions, self.target, False)
        self.assertFalse((self.target / 'gemini').exists())
        self.assertTrue((self.target / 'full-work-local/plugins/drawing/ui/bootstrap.mjs').is_file())
        path = 'plugins/drawing/gemini-extension.json'
        self.items[path] = self.items[path].replace('"node"', '"unexpected"')
        other = self.target.parent / 'other'
        with self.assertRaises(ValueError):
            sync.unpack(self.archive, self.pack(), self.versions, other, True)
        self.assertFalse(other.exists())

    def test_reject_escaping_path(self):
        self.items['../escaped'] = 'x'
        with self.assertRaises(ValueError):
            sync.unpack(self.archive, self.pack(), self.versions, self.target, False)
        self.assertFalse(self.target.exists())
