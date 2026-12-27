#!/usr/bin/env python3
"""从市场同步 Cursor CLI 或 TRAE IDE 项目技能和 MCP 入口，保留用户已有文件。"""
import argparse
import json
import shutil
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def install(market, workspace, mcp_only, host='cursor'):
    market = market.resolve(strict=True)
    workspace = workspace.resolve(strict=True)
    if host not in ('cursor', 'trae') or workspace == Path.home().resolve():
        raise ValueError('请选择受支持的客户端和独立的项目目录')
    project = workspace / f'.{host}'
    output = project / 'mcp.json'
    skills = project / 'skills'
    if not workspace.is_dir() or project.is_symlink() or output.exists() or output.is_symlink():
        raise ValueError(f'请使用有效项目目录并保留已有配置，未写入 {output}')
    if not mcp_only and (skills.is_symlink() or (skills.exists() and not skills.is_dir())):
        raise ValueError(f'技能目录不可用 {skills}')
    # TRAE IDE 读取项目的 mcpServers，不能向当前用户配置调用 IDE 的注册命令。
    source = 'claude' if host == 'trae' else 'cursor'
    catalog = read(market / f'.{source}-plugin/marketplace.json')
    plugins = catalog['plugins']
    if host == 'trae' and catalog.get('name') != 'full-work-local':
        raise ValueError('请使用从 Full Work 市场同步的轻量包')
    if len({entry['name'] for entry in plugins}) != len(plugins):
        raise ValueError('市场包含重名插件')
    servers, copies = {}, {}
    node = shutil.which('node')
    if not node:
        raise ValueError('请先安装 Node.js 24')
    for entry in plugins:
        name = entry['name']
        root = market / 'plugins' / name
        if (not name or name in {'.', '..'} or Path(name).name != name or
                entry['source'] != './plugins/' + name or root.resolve() != root):
            raise ValueError(f'无效的插件路径 {name}')
        manifest = root / f'.{host}-plugin/plugin.json'
        if manifest.resolve() != manifest:
            raise ValueError(f'插件清单包含符号链接 {name}')
        plugin = read(manifest)
        if (plugin['name'], plugin['version']) != (name, entry['version']):
            raise ValueError(f'清单不一致 {name}')
        if not mcp_only:
            files = sorted((root / 'skills').glob('*/SKILL.md'))
            if not files:
                raise ValueError(f'插件缺少技能 {name}')
            for file in files:
                dest = skills / file.parent.name
                if dest in copies or dest.exists() or dest.is_symlink():
                    raise ValueError(f'技能重名，未覆盖 {dest}')
                if file.resolve() != file or any(f.is_symlink() for f in file.parent.rglob('*')):
                    raise ValueError(f'技能目录包含符号链接 {file.parent}')
                copies[dest] = file.parent
        launcher = root / 'ui/bootstrap.mjs'
        definitions = plugin.get('mcpServers', {})
        if host == 'trae':
            expected = {}
            if launcher.exists() or name.endswith('craft'):
                expected[name + '-editor'] = dict(type='stdio', command='node', args=['ui/bootstrap.mjs'], cwd='./')
            if definitions != expected or plugin.get('skills') != './skills/':
                raise ValueError(f'无效的 TRAE 技能或编辑器入口 {name}')
        for key, server in definitions.items():
            if (key != name + '-editor' or key in servers or server['command'] != 'node' or
                    (host == 'cursor' and server['args'] != ['${CURSOR_PLUGIN_ROOT}/ui/bootstrap.mjs']) or
                    not launcher.is_file() or launcher.resolve() != launcher):
                raise ValueError(f'无效的编辑器入口 {key}')
            servers[key] = dict(command=node, args=[str(launcher)], env={'CRAFT_WORKSPACE_ROOT': str(workspace)})
    if not servers:
        raise ValueError('未找到可用的 Craft 编辑器')
    # 完成所有路径和冲突检查之后才写入。独占新文件，避免覆盖并发写入的配置。
    project.mkdir(exist_ok=True)
    with output.open('x', encoding='utf-8') as f:
        json.dump({'mcpServers': servers}, f, ensure_ascii=False, indent=2)
        f.write('\n')
    for dest, source in copies.items():
        shutil.copytree(source, dest)
    print(f'{len(plugins)} 个插件，{len(copies)} 个项目技能，{len(servers)} 个编辑器。配置已写入 {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--market', type=Path, default=Path(__file__).resolve().parent, help='轻量包根目录')
    parser.add_argument('--host', choices=('cursor', 'trae'), default='cursor', help='目标客户端，默认 cursor')
    parser.add_argument('--workspace', type=Path, required=True, help='目标项目目录')
    parser.add_argument('--mcp-only', action='store_true', help='已加载本地插件时只配置编辑器')
    args = parser.parse_args()
    try:
        install(args.market, args.workspace, args.mcp_only, args.host)
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))
