#!/usr/bin/env python3
"""从本市场的固定 Release 同步整包，按需为 Gemini CLI 生成一个聚合扩展。"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
VERSION = '2026.12.27-rc.10'
SHA256 = '3a813975efb39dd34c7c3aa444cee2aa5f845197a682d1d563a53288cb55695e'
URL = (f'https://github.com/partme-ai/full-work-plugins/releases/download/v{VERSION}/'
       f'full-work-local-{VERSION}.zip')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def build_gemini(market, destination, entries):
    # Gemini 会跳过直接写入 extensions 的未登记目录，使用一次正式安装登记整个市场。
    destination.mkdir()
    servers = {}
    skills = destination / 'skills'
    for name, version in entries.items():
        package = market / 'plugins' / name
        manifest = read(package / 'gemini-extension.json')
        if (manifest['name'], manifest['version']) != (name, version):
            raise ValueError(f'Gemini 清单与市场不一致 {name}')
        for file in (package / 'skills').glob('*/SKILL.md'):
            target = skills / file.parent.name
            if target.exists():
                raise ValueError(f'市场内存在同名技能 {file.parent.name}')
            shutil.copytree(file.parent, target)
        for key, server in manifest.get('mcpServers', {}).items():
            if (key != name + '-editor' or key in servers or
                    server != {'command': 'node', 'args': ['${extensionPath}/ui/bootstrap.mjs']} or
                    not (package / 'ui/bootstrap.mjs').is_file()):
                raise ValueError(f'无法识别的 Gemini 编辑器入口 {name}')
            servers[key] = dict(command='node', args=['${extensionPath}/plugins/' + name + '/ui/bootstrap.mjs'])
    # 保留原插件路径、运行锁、脚本及许可声明。只在顶层聚合技能的发现入口。
    shutil.copytree(market / 'plugins', destination / 'plugins')
    manifest = dict(name='full-work-plugins', version=VERSION, mcpServers=servers,
                    description='Full Work Plugins 办公与创作市场')
    (destination / 'gemini-extension.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def unpack(archive, checksum, versions, target, gemini):
    if target.exists() or target.is_symlink():
        raise FileExistsError(f'目标已存在，未覆盖 {target}')
    if hashlib.sha256(archive.read_bytes()).hexdigest() != checksum:
        raise ValueError('市场 ZIP 摘要校验未通过')
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        staging = Path(tmp) / 'sync'
        market = staging / 'full-work-local'
        with ZipFile(archive) as package:
            for path in package.namelist():
                if not path.startswith('full-work-local/') or '..' in path.split('/') or '\\' in path:
                    raise ValueError(f'无效的市场包路径 {path}')
            package.extractall(staging)
        catalog = read(market / '.claude-plugin/marketplace.json')
        entries = {}
        for item in catalog['plugins']:
            name, version = item['name'], item['version']
            if (not name or not name.isascii() or not name.replace('-', '').isalnum() or
                    name in entries or versions.get(name) != version or item['source'] != './plugins/' + name):
                raise ValueError(f'市场条目不一致 {name}')
            plugin = read(market / 'plugins' / name / 'plugin.json')
            if (plugin['name'], plugin['version']) != (name, version):
                raise ValueError(f'插件版本不一致 {name}')
            entries[name] = version
        if (not entries or catalog['name'] != 'full-work-local' or
                set(entries) != {p.name for p in (market / 'plugins').iterdir()}):
            raise ValueError('市场包目录与清单不一致')
        # Grok Build 和 WorkBuddy 用市场名限定来源。核对独立清单，避免同名插件指向其他包。
        for host in ('cursor', 'codebuddy'):
            desktop = read(market / f'.{host}-plugin/marketplace.json')
            items = desktop['plugins']
            if (desktop['name'] != catalog['name'] or len(items) != len(entries) or
                    {item['name']: item['version'] for item in items} != entries or
                    any(item['source'] != './plugins/' + item['name'] for item in items)):
                raise ValueError(f'{host} 市场名称、版本或来源与兼容包不一致')
        if gemini:
            build_gemini(market, staging / 'gemini', entries)
        staging.rename(target)
        return len(entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', type=Path, help='尚不存在的目标目录')
    parser.add_argument('--gemini', action='store_true', help='额外生成 Gemini CLI 整库扩展')
    args = parser.parse_args()
    try:
        if args.target.exists() or args.target.is_symlink():
            parser.error('请使用尚不存在的目标目录')
        catalog = read(ROOT / '.claude-plugin/marketplace.json')
        versions = {p['name']: p['version'] for p in catalog['plugins']}
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / 'market.zip'
            with urlopen(URL, timeout=120) as source, archive.open('xb') as out:
                shutil.copyfileobj(source, out)
            count = unpack(archive, SHA256, versions, args.target, args.gemini)
        print(f'市场 v{VERSION} 校验通过，已同步 {count} 个插件到 {args.target}')
    except (BadZipFile, KeyError, OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
