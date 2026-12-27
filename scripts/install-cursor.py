#!/usr/bin/env python3
"""为 Cursor CLI 安装项目级技能与本地 MCP 入口，保留用户已有文件。"""
import argparse
import json
import shutil
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def install(market, workspace, mcp_only):
    market = market.resolve(strict=True)
    workspace = workspace.resolve(strict=True)
    cursor = workspace / '.cursor'
    output = cursor / 'mcp.json'
    skills = cursor / 'skills'
    if not workspace.is_dir() or cursor.is_symlink() or output.exists() or output.is_symlink():
        raise ValueError(f'请使用有效项目目录并保留已有配置，未写入 {output}')
    if not mcp_only and (skills.is_symlink() or (skills.exists() and not skills.is_dir())):
        raise ValueError(f'技能目录不可用 {skills}')
    plugins = read(market / '.cursor-plugin/marketplace.json')['plugins']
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
        plugin = read(root / '.cursor-plugin/plugin.json')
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
        for key, server in plugin.get('mcpServers', {}).items():
            launcher = root / 'ui/bootstrap.mjs'
            if (key != name + '-editor' or key in servers or server['command'] != 'node' or
                    server['args'] != ['${CURSOR_PLUGIN_ROOT}/ui/bootstrap.mjs'] or
                    not launcher.is_file() or launcher.resolve() != launcher):
                raise ValueError(f'无效的编辑器入口 {key}')
            servers[key] = dict(command=node, args=[str(launcher)], env={'CRAFT_WORKSPACE_ROOT': str(workspace)})
    if not servers:
        raise ValueError('未找到可用的 Craft 编辑器')
    # 完成所有路径和冲突检查之后才写入。独占新文件，避免覆盖并发写入的配置。
    cursor.mkdir(exist_ok=True)
    with output.open('x', encoding='utf-8') as f:
        json.dump({'mcpServers': servers}, f, ensure_ascii=False, indent=2)
        f.write('\n')
    for dest, source in copies.items():
        shutil.copytree(source, dest)
    print(f'{len(plugins)} 个插件，{len(copies)} 个项目技能，{len(servers)} 个编辑器。配置已写入 {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--market', type=Path, default=Path(__file__).resolve().parent, help='轻量包根目录')
    parser.add_argument('--workspace', type=Path, required=True, help='目标项目目录')
    parser.add_argument('--mcp-only', action='store_true', help='已加载本地插件时只配置编辑器')
    args = parser.parse_args()
    try:
        install(args.market, args.workspace, args.mcp_only)
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))
