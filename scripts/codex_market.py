#!/usr/bin/env python3
"""在本次 Codex CLI 进程中优先加载已安装的 Full Work 市场技能。"""
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

from ci.craft_windows import NativeHost


def scope(rows, cache):
    """保留整座市场、系统技能和已有禁用项，不依据任务选择具体技能。"""
    excluded = set()
    active = set()
    for row in rows:
        path = Path(row.get('path') or '')
        if not path.is_absolute() or path.name != 'SKILL.md' or '..' in path.parts:
            raise ValueError('技能清单路径不完整，无法建立临时会话')
        if not row.get('enabled', True):
            excluded.add(path)
        elif path.is_relative_to(cache):
            active.add(path)
        elif row.get('scope') != 'system' and '.system' not in path.parts:
            excluded.add(path)
    active -= excluded
    if not active:
        raise ValueError('未发现启用的 full-work-plugins 技能，请先从市场安装并重启 Codex')
    entries = ['{path=' + json.dumps(str(path), ensure_ascii=False) + ',enabled=false}'
               for path in sorted(excluded)]
    options = ['-c', 'skills.max_context_tokens=10000']
    if entries:
        options.extend(['-c', 'skills.config=[' + ','.join(entries) + ']'])
    return len(active), options


def inventory(cli):
    with tempfile.TemporaryDirectory(prefix='codex-market-') as work:
        host = NativeHost([cli], os.environ.copy(), Path(work))
        try:
            host.call('initialize', {
                'clientInfo': {'name': 'full_work_plugins', 'version': '1.0.0'},
                'capabilities': {'experimentalApi': True},
            })
            host.process.stdin.write('{"method":"initialized"}\n')
            host.process.stdin.flush()
            result = host.call('skills/list', {'cwds': [str(Path.cwd())], 'forceReload': True})
            if len(result['data']) != 1 or result['data'][0].get('errors'):
                raise ValueError('Codex 技能清单包含加载错误，已停止启动')
            return result['data'][0]['skills']
        finally:
            host.close()


def main(args):
    if args in (['--help'], ['-h']):
        print('用法  python3 scripts/codex_market.py [--check | exec ... | 其他 Codex 参数]')
        print('仅本次调用保留本市场和系统技能。不会修改全局配置或安装任何内容。')
        return
    cli = shutil.which('codex')
    if not cli:
        raise ValueError('找不到 Codex CLI')
    home = Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex')
    cache = home.expanduser().resolve() / 'plugins/cache/full-work-plugins'
    count, options = scope(inventory(cli), cache)
    if args == ['--check']:
        print(f'本市场已启用 {count} 个技能入口，包含安装引导。是否实际触发需另行验证。')
        return
    os.execv(cli, [cli, *options, *args])


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except (ValueError, OSError, TimeoutError) as exc:
        sys.exit(str(exc))
