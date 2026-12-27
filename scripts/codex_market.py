#!/usr/bin/env python3
"""在本次 Codex CLI 进程中优先加载已安装的 Full Work 市场技能。"""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from ci.craft_windows import NativeHost


def market_paths(rows, cache):
    """同一条路径有重复记录时优先保留禁用设置。"""
    excluded = set()
    active = set()
    for row in rows:
        path = Path(row.get('path') or '')
        if not path.is_absolute() or path.name != 'SKILL.md' or '..' in path.parts:
            raise ValueError('技能清单路径不完整，无法核对启用项')
        if not row.get('enabled', True):
            excluded.add(path)
        elif path.is_relative_to(cache):
            active.add(path)
        elif row.get('scope') != 'system' and '.system' not in path.parts:
            excluded.add(path)
    active -= excluded
    if not active:
        raise ValueError('未发现启用的 full-work-plugins 技能，请先从市场安装并重启 Codex')
    return active, excluded


def scope(rows, cache):
    """保留整座市场、系统技能和已有禁用项，不依据任务选择具体技能。"""
    active, excluded = market_paths(rows, cache)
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


def prompt_coverage(rows, cache, messages):
    """对照同一个工作目录的启用清单和默认会话提示，只比较本市场的插件限定名。"""
    paths, disabled = market_paths(rows, cache)
    # 清单中主动禁用的技能也说明安装包已展开，不能把它们误报为下载失败。
    discovered = set()
    for path in paths | disabled:
        if path.is_relative_to(cache):
            parts = path.relative_to(cache).parts
            if len(parts) == 5 and parts[2] == 'skills' and parts[3] != parts[0] + '-setup':
                discovered.add(parts[:2])
    active = set()
    for path in paths:
        parts = path.relative_to(cache).parts
        if len(parts) != 5 or parts[2] != 'skills' or parts[-1] != 'SKILL.md' or '..' in parts:
            raise ValueError('无法识别本市场的技能缓存路径')
        if (parts[0].endswith('craft') and parts[3] == parts[0] + '-setup'
                and parts[:2] not in discovered):
            raise ValueError(f'{parts[0]} 仅发现安装引导，请更新市场与插件，待编辑器启动后新建会话复查')
        active.add(f'{parts[0]}:{parts[3]}')
    visible = set()
    for message in messages:
        if message.get('role') != 'developer':
            continue
        for item in message.get('content', []):
            for block in re.findall(r'<skills_instructions>(.*?)</skills_instructions>',
                                    item.get('text', ''), re.S):
                heading = '### Available skills'
                if heading not in block:
                    continue
                catalog = re.split(r'\n#{1,6} ', block.split(heading, 1)[1], maxsplit=1)[0]
                visible.update(re.findall(
                    r'^- ([\w.-]+:[\w.-]+)(?=: | \[r\d+\]|\s*$)', catalog, re.M))
    if not visible:
        raise ValueError('未识别到带插件名的默认会话技能清单，请检查 Codex 版本或目录配置')
    return len(active), sorted(active - visible)


def check_prompt(cli, rows, cache):
    """不加配置覆盖，也不打印可能含有工作区信息的提示正文。"""
    try:
        result = subprocess.run([cli, 'debug', 'prompt-input'], capture_output=True, timeout=120)
    except subprocess.TimeoutExpired as exc:
        raise ValueError('Codex 生成提示清单超时') from exc
    if result.returncode:
        raise ValueError('Codex 无法生成提示清单，请检查 debug prompt-input 是否可用')
    count, missing = prompt_coverage(rows, cache, json.loads(result.stdout))
    print(f'当前目录默认提示可见 {count - len(missing)}/{count} 个市场入口，包含安装引导。')
    if missing:
        print('未列出 ' + '、'.join(missing))
        raise ValueError('请核对目录预算、隐式调用设置和技能路径压缩支持')


def main(args):
    if args in (['--help'], ['-h']):
        print('用法  python3 scripts/codex_market.py [--check | --check-prompt [Codex 可执行文件] | exec ...]')
        print('--check 列出启用数量，--check-prompt 对照默认会话可见清单。两者均不发送模型请求。')
        print('启动会话时仅本次保留本市场和系统技能。检查不会过滤技能，脚本不会修改全局设置。')
        return
    inspect_prompt = args[:1] == ['--check-prompt']
    if inspect_prompt and len(args) > 2:
        raise ValueError('--check-prompt 最多接受一个 Codex 可执行文件路径')
    cli = shutil.which(args[1] if inspect_prompt and len(args) == 2 else 'codex')
    if not cli:
        raise ValueError('找不到 Codex CLI')
    home = Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex')
    cache = home.expanduser().resolve() / 'plugins/cache/full-work-plugins'
    rows = inventory(cli)
    if inspect_prompt:
        return check_prompt(cli, rows, cache)
    count, options = scope(rows, cache)
    if args == ['--check']:
        print(f'本市场已启用 {count} 个技能入口，包含安装引导。是否实际触发需另行验证。')
        return
    os.execv(cli, [cli, *options, *args])


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except (ValueError, OSError, TimeoutError) as exc:
        sys.exit(str(exc))
