#!/usr/bin/env python3
"""在本地验收目录检查宿主入口。不会安装插件或向模型发送请求。"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from threading import Timer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def run(*cmd, env=None, cwd=None):
    result = subprocess.run(cmd, env=env, cwd=cwd, capture_output=True,
                            text=True, encoding='utf-8', timeout=60)
    if result.returncode:
        raise RuntimeError(f'{cmd[0]} failed: {result.stderr[-500:]} {result.stdout[-500:]}')
    return result.stdout


def check_desktop_catalogs(base, versions):
    expected = {name: (version, './plugins/' + name) for name, version in versions.items()}
    for host in ('claude', 'codebuddy', 'cursor'):
        path = base / f'.{host}-plugin/marketplace.json'
        index = read(path)
        entries = index['plugins']
        actual = {row['name']: (row['version'], row['source']) for row in entries}
        if index['name'] != 'full-work-local' or len(entries) != len(expected) or actual != expected:
            raise ValueError(f'{path}: inconsistent local package list')


def check_claude(base, versions, temp):
    # --plugin-dir 的作用范围仅限本次命令，不写入常用宿主配置。
    home, workspace = temp/'claude', temp/'workspace'
    home.mkdir()
    workspace.mkdir()
    env = dict(os.environ, HOME=str(home), CLAUDE_CONFIG_DIR=str(home),
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1', DISABLE_AUTOUPDATER='1')
    args = ['claude']
    for name in versions:
        args.extend(['--plugin-dir', base/'plugins'/name])
    loaded = json.loads(run(*args, 'plugin', 'list', '--json', env=env, cwd=workspace))
    actual = {p['id']:p['version'] for p in loaded if p['enabled'] and p['scope'] == 'session'}
    if actual != {name+'@inline':version for name, version in versions.items()}:
        raise ValueError('Claude session plugin list mismatch')
    lines = run(*args, 'mcp', 'list', env=env, cwd=workspace).splitlines()
    for name in versions:
        if (base/'plugins'/name/'.mcp.json').exists() and not any(
                f'plugin:{name}:{name}-editor:' in line and 'Connected' in line for line in lines):
            raise ValueError(f'{name}: Claude did not connect to the editor')
    print(f'Claude loaded {len(actual)} session plugins and connected to their MCP servers')


def check_mcp(folder, name, version, work):
    # 使用各清单自己的参数，在新目录中启动。验证协议发现，不触发运行包下载。
    manifests = ['kimi.plugin.json', '.codex-plugin/mcp.json', '.mcp.json', 'mcp.json',
                 '.zcode-plugin/plugin.json', '.codebuddy-plugin/plugin.json', '.trae-plugin/plugin.json',
                 '.cursor-plugin/plugin.json', 'gemini-extension.json']
    paths = [folder / f for f in manifests] + [folder.parents[1] / 'antigravity' / name / 'mcp_config.json']
    buddy = work / (name + '-workbuddy.json')
    run(sys.executable, '-B', folder/'scripts/configure_editor_host.py', '--host', 'workbuddy',
        '--workspace', work, '--output', buddy)
    paths.append(buddy)
    calls = [
        ('initialize', dict(protocolVersion='2025-06-18', capabilities={}, clientInfo=dict(name='full-work', version='1'))),
        ('tools/list', {}), ('resources/list', {})
    ]
    expected = read(folder / 'ui/catalog.lock.json')['tools']
    for path in paths:
        native = path.name == 'mcp_config.json'
        root = path.parent if native else folder
        server = read(path)['mcpServers']['editor' if native else name + '-editor']
        def expand(value):
            for token in ('PLUGIN_ROOT', 'extensionPath', 'CLAUDE_PLUGIN_ROOT', 'ZCODE_PLUGIN_ROOT',
                          'CURSOR_PLUGIN_ROOT', 'CODEBUDDY_PLUGIN_ROOT'):
                value = value.replace('${' + token + '}', str(root))
            return value.replace('${ZCODE_PROJECT_DIR}', str(work))
        arg, = map(expand, server['args'])
        cwd = expand(server.get('cwd', str(work)))
        env = {key:expand(value) for key, value in server.get('env', {}).items()}
        if path == buddy and (env.get('CRAFT_WORKSPACE_ROOT') != str(work) or cwd != str(work)):
            raise ValueError(f'{name}: wrong WorkBuddy workspace')
        if path.name == 'kimi.plugin.json' and not cwd.startswith('./'):
            raise ValueError(f'{name}: Kimi cwd must be relative to the plugin')
        command = server['command']
        if command != (shutil.which('node') if path == buddy else 'node') or (root / cwd / arg).resolve() != root / 'ui/bootstrap.mjs':
            raise ValueError(f'{path}: unexpected launcher')
        # 完整收取每个响应后才关闭 stdin，避免大工具列表在进程退出时截断。
        with subprocess.Popen([command, arg], cwd=root / cwd, env={**os.environ, **env}, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, text=True, encoding='utf-8') as child:
            timer = Timer(30, child.kill)
            timer.start()
            replies = {}
            try:
                for seq, (method, params) in enumerate(calls, 1):
                    if seq == 2:
                        child.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n')
                    request = dict(jsonrpc='2.0', id=seq, method=method, params=params)
                    child.stdin.write(json.dumps(request) + '\n')
                    child.stdin.flush()
                    response = json.loads(child.stdout.readline())
                    if response.get('id') != seq or 'error' in response:
                        raise ValueError(f'{path}: invalid reply for {method}')
                    replies[seq] = response['result']
            finally:
                child.stdin.close()
                child.wait()
                timer.cancel()
        if (replies[1]['serverInfo']['version'] != version or replies[2]['tools'] != expected or
                not any(r['uri'] == f'ui://{name}/panel.html' for r in replies[3]['resources'])):
            raise ValueError(f'{path}: MCP contract mismatch')


def check(base, temp):
    env = dict(os.environ, CODEX_HOME=str(temp/'codex'), GEMINI_CLI_HOME=str(temp/'gemini'),
               PYTHONDONTWRITEBYTECODE='1')
    (temp/'codex').mkdir()
    (temp/'gemini').mkdir()
    agy = shutil.which('agy') or Path.home()/'.gemini/bin/agy'
    qoder = shutil.which('qodercli') or 'qoderclicn'
    # 官方验证器按脚本路径定位市场，在临时目录校验打包后的完整副本。
    validator = ROOT.parent/'research/zcode-plugins/scripts/validate.py'
    stage = temp / 'zcode'
    shutil.copytree(base / 'plugins', stage / 'plugins')
    shutil.copy2(base / 'marketplace.json', stage)
    (stage / 'scripts').mkdir()
    print(run(sys.executable, '-B', shutil.copy2(validator, stage / 'scripts')).strip())
    run('claude', 'plugin', 'validate', '--strict', base/'.claude-plugin/marketplace.json')
    run('codex', 'plugin', 'marketplace', 'add', base, env=env)
    listings = json.loads(run('codex', 'plugin', 'list', '--marketplace', 'full-work-local',
                              '--available', '--json', env=env))['available']
    versions = {entry['name']:entry['version'] for entry in listings}
    kimi = {item['id']:item for item in read(base/'kimi-marketplace.json')['plugins']}
    if versions != {e['name']:e['version'] for e in read(base/'marketplace.json')['plugins']} or set(kimi) != set(versions):
        raise ValueError('Codex/ZCode/Kimi catalog mismatch')
    check_desktop_catalogs(base, versions)
    check_claude(base, versions, temp)
    total = 0
    for name, version in versions.items():
        package = base/'plugins'/name
        for host in ('codebuddy', 'trae', 'cursor'):
            manifest = read(package / f'.{host}-plugin/plugin.json')
            if (manifest['name'], manifest['version']) != (name, version):
                raise ValueError(f'{name}: {host} manifest mismatch')
        skills = list(package.glob('skills/*/SKILL.md'))
        mcp = int((package/'mcp.json').exists())
        if (base / kimi[name]['source']).resolve() != package or not skills:
            raise ValueError(f'{name}: invalid local package')
        run(sys.executable, ROOT.parent/'scripts/validate_portable_plugin.py', '--root', package)
        run('claude', 'plugin', 'validate', '--strict', package/'.claude-plugin/plugin.json')
        run('gemini', 'extensions', 'validate', package, env=env)
        run(qoder, 'plugin', 'validate', package)
        stats = json.loads(run(agy, 'plugin', 'validate', '--strict', '--json', base/'antigravity'/name))
        if stats['name'] != name or stats['components']['skills'] != len(skills) or stats['components']['mcpServers'] != mcp:
            raise ValueError(f'{name}: Antigravity component mismatch')
        if mcp:
            check_mcp(package, name, version, temp)
        print(f'{name} {version}: {len(skills)} skills, {mcp} MCP', flush=True)
        total += len(skills)
    print(f'Validated {len(versions)} plugins and {total} skills')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('marketplace', type=Path)
    with tempfile.TemporaryDirectory(prefix='Full Work 验证 ') as temp:
        check(parser.parse_args().marketplace.resolve(), Path(temp).resolve())
