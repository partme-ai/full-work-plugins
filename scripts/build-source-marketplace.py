#!/usr/bin/env python3
"""从独立仓构建本地验收包。固定版本市场和远端 Release 均保持原状。"""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZCODE = ROOT.parent / 'research/zcode-plugins'
NAME = 'full-work-local'
# 仅按清单带入新增入口。其他内容只复制已跟踪的运行文件，跳过开发缓存及验收记录。
HOSTS = ('.codebuddy-plugin/plugin.json', '.cursor-plugin/plugin.json',
         '.trae-plugin/plugin.json', '.antigravity-plugin/plugin.json',
         'gemini-extension.json', 'zcode.lock.json')
COMPONENTS = {'assets', 'skills', 'scripts', 'runtime', 'src', 'schemas', 'contracts', 'commands',
              'locale', 'dsh', 'hosts', 'com.anthropic.claude-code', '.codex-plugin', '.zcode-plugin'}
ROOT_FILES = {'LICENSE', 'NOTICE', 'THIRD-PARTY-NOTICES.md', 'package.json', 'plugin.json',
              'document-templates.json', 'ATTRIBUTION.md', 'THIRD_PARTY_NOTICES.md',
              'PRIVACY.md', 'TERMS.md', 'SECURITY.md',
              'kimi.plugin.json', 'mcp.json', '.mcp.json', 'cordis.patch.yml', 'skills.lock.json',
              'plugin-local-skills.json', 'scenario-candidates.json', 'source-release.lock.json',
              'project-status.json', '.claude-plugin/plugin.json', 'ui/bootstrap.mjs',
              'ui/zcode-parity.mjs', 'ui/runtime.lock.json', 'ui/catalog.lock.json'}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def write_desktop_catalogs(output, header, entries):
    # WorkBuddy 的内置插件管理器使用 CodeBuddy 市场。Grok Build 与 Cursor 使用同一种清单。
    for host in ('claude', 'codebuddy'):
        write(output / f'.{host}-plugin/marketplace.json', dict(**header, plugins=entries))
    write(output / '.cursor-plugin/marketplace.json', {
        'name': header['name'], 'owner': header['owner'],
        'metadata': {'description': header['description']}, 'plugins': entries,
    })


def validate_local_size(package):
    # MiniMax Code 0.7.1 跳过超限包，即使 plugin list 退出码为零。
    files = [p for p in package.rglob('*') if p.is_file()]
    if len(files) > 1024:
        raise ValueError(f'{package.name} 超过 MiniMax Code 的 1024 个文件限制')
    total = 0
    for path in files:
        size = path.stat().st_size
        if size > 16 * 1024 * 1024:
            raise ValueError(f'{path} 超过 MiniMax Code 的单文件 16 MiB 限制')
        total += size
    if total > 64 * 1024 * 1024:
        raise ValueError(f'{package.name} 超过 MiniMax Code 的总计 64 MiB 限制')


def export_portable(package, dest):
    """从已筛选的本地包导出 1.1.0。旧客户端直接安装原目录，保留原生清单。"""
    legacy = 'https://agent-plugins.org/schemas/1.0.0/'
    current = 'https://agent-plugins.org/schemas/1.1.0/'
    manifests = {}
    for kind in ('plugin', 'mcp'):
        path = package / (kind + '.json')
        if kind == 'mcp' and not path.exists():
            continue
        if path.is_symlink():
            raise ValueError(f'不允许链接清单 {path}')
        data = read(path)
        suffix = kind + '.schema.json'
        if data.get('$schema') != legacy + suffix:
            raise ValueError(f'未识别的兼容包版本 {path}')
        data['$schema'] = current + suffix
        manifests[path.name] = data
    manifest = manifests['plugin.json']
    manifest['displayName'] = manifest['extensions']['com.openai']['interface']['displayName']
    if not manifest['displayName'].strip():
        raise ValueError(f'{package.name} 缺少展示名称')
    # MCP 启动器、技能脚本、图标和许可证保留原始相对位置。
    files = []
    for path in package.rglob('*'):
        if path.is_symlink():
            raise ValueError(f'不允许链接到包外的资源 {path}')
        rel = path.relative_to(package)
        if path.is_file() and (rel.parts[0] in {'skills', 'ui', 'assets'} or
                               rel.name.startswith(('LICENSE', 'NOTICE', 'THIRD_PARTY', 'THIRD-PARTY')) or
                               rel.as_posix() in {'PRIVACY.md', 'TERMS.md', 'ATTRIBUTION.md', 'document-templates.json'}):
            files.append(rel)
    dest.mkdir(parents=True, exist_ok=False)
    for filename, data in manifests.items():
        write(dest / filename, data)
    for rel in files:
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(package / rel, dest / rel)
    validate_local_size(dest)


def copy_package(repo, package, native):
    tracked = subprocess.check_output(['git', '-C', repo, 'ls-files', '-z']).decode().split('\0')
    selected = set(HOSTS)
    if (repo / 'mcp.json').exists():
        selected.add('mcp_config.json')
    for name in tracked:
        if name in ROOT_FILES or name.split('/')[0] in COMPONENTS or name.startswith('README'):
            selected.add(name)
    for name in sorted(selected):
        source = repo / name
        if source.is_symlink() or not source.resolve().is_relative_to(repo.resolve()) or not source.is_file():
            raise ValueError(f'无效包文件 {source}')
        target = package / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        # Antigravity 原生包只放一份入口，避免重复解析其他宿主清单。
        if name == '.antigravity-plugin/plugin.json':
            dest = native / 'plugin.json'
        elif name.startswith(('.', 'commands/', 'com.anthropic.')) or name in {'mcp.json', 'plugin.json', 'kimi.plugin.json', 'gemini-extension.json'}:
            continue
        else:
            dest = native / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest)


def build(output, portable=False):
    catalog = read(ROOT / 'catalog.json')
    subprocess.run(['node', '--test', ROOT / 'scripts/tests/source-hosts.test.mjs'], check=True)
    upstream = json.loads(subprocess.check_output(['git', '-C', ZCODE, 'show', 'HEAD:marketplace.json']))
    entries = {entry['name']: entry for entry in upstream['plugins']}
    output.mkdir(parents=True, exist_ok=False)
    owner = {'name': 'PartMe.AI'}
    desc = 'Full Work 本地多宿主验收包'
    zcode, codex, claude, kimi = [], [], [], []
    for item in catalog['plugins'] + catalog['candidatePlugins']:
        name = item['id']
        if name not in entries:
            continue
        repo = next(d for org in ('full-work', 'full-aigc')
                    if ((d := ROOT.parent / (org+'-plugins-repositories') / item['localDirectory']) / '.git').exists())
        source = './plugins/' + name
        package = output / source
        copy_package(repo, package, output / 'antigravity' / name)
        validate_local_size(package)
        if portable:
            export_portable(package, output / 'portable-1.1' / name)
        pkg = read(package / 'plugin.json')
        panel = read(package / '.zcode-plugin/plugin.json')
        interface = pkg['extensions']['com.openai']['interface']
        version = pkg['version']
        basic = dict(name=name, version=version, source=source, description=pkg['description'])
        claude.append(basic)
        codex.append({**basic, 'source': {'source':'local', 'path':source}, 'interface':interface,
                      'category':item['category'], 'policy':{'installation':'AVAILABLE','authentication':'ON_USE'}})
        zcode.append({**basic, 'displayName':panel['displayName'], 'description_i18n':panel['description_i18n'],
                      'componentTypes':['skill','ui'] if 'ui' in panel else ['skill'],
                      'category':entries[name]['category'], 'icon':source+'/'+item['logo'],
                      **{k:panel[k] for k in ('homepage','termsOfService','privacyPolicy','examplePrompts_i18n',
                                              'displayName_i18n') if k in panel}})
        kimi.append(dict(id=name, displayName=interface['displayName'], source=source))
    header = dict(name=NAME, owner=owner, description=desc)
    write(output / 'marketplace.json', dict(**header, plugins=zcode, description_i18n={'en':'Full Work local packages','zh-CN':desc}))
    write(output / '.agents/plugins/marketplace.json', dict(**header, plugins=codex))
    write_desktop_catalogs(output, header, claude)
    # 保留现有 Cursor 命令，两个项目安装入口共用同一份实现。
    for script in ("install-cursor.py", "install-project.py"):
        shutil.copy2(ROOT / "scripts/install-cursor.py", output / script)
    write(output / 'kimi-marketplace.json', dict(version='2', displayName=desc, plugins=kimi))
    print(f'{len(codex)} plugins in {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='新的输出目录')
    parser.add_argument('--portable', action='store_true', help='另行导出 Agent Plugins 1.1.0 标准目录')
    args = parser.parse_args()
    build(args.output.resolve(), args.portable)
