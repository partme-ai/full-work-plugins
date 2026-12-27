// 在完整工作区运行。只读取 ZCode 提交对象，避免本地研究改动混入对齐结果。
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
import test from 'node:test'

const market = resolve(import.meta.dirname, '../..')
const read = file => JSON.parse(readFileSync(file, 'utf8'))
const catalog = read(join(market, 'catalog.json'))
const upstream = resolve(market, '../research/zcode-plugins')
const git = (...args) => execFileSync('git', ['-C', upstream, ...args], {encoding:'utf8'}).trim()
const head = git('rev-parse', 'HEAD')
const entries = JSON.parse(git('show', head + ':marketplace.json')).plugins
const matches = [...catalog.plugins, ...catalog.candidatePlugins].filter(p => entries.some(e => e.name === p.id))
assert.ok(matches.length >= 13)
for (const {id, localDirectory} of matches) {
  const entry = entries.find(e => e.name === id)
  const root = [ 'full-work', 'full-aigc' ].map(org =>
    resolve(market, '..', org + '-plugins-repositories', localDirectory)).find(dir => existsSync(join(dir, '.git')))
  const json = file => read(join(root, file))
  const ui = entry.componentTypes?.includes('ui')
  test(id + ' upstream and host contracts', async () => {
    const source = json('zcode.lock.json')
    assert.equal(source.commit, head)
    assert.equal(source.version, entry.version)
    assert.equal(source.path, entry.source.slice(2))
    assert.equal(source.tree, git('rev-parse', head + ':' + source.path))
    const pkg = json('plugin.json')
    // Codex 0.180.0 拒绝根清单 1.1.0。标准包由构建脚本单独生成。
    const schema = 'https://agent-plugins.org/schemas/1.0.0/'
    assert.equal(pkg.$schema, schema + 'plugin.schema.json')
    assert.ok(pkg.extensions['com.openai'].interface.displayName.trim())
    if (ui) assert.equal(json('mcp.json').$schema, schema + 'mcp.schema.json')
    else assert.equal(existsSync(join(root, 'mcp.json')), false)
    for (const file of ['.codex-plugin/plugin.json', 'kimi.plugin.json']) {
      assert.equal(json(file).$schema, undefined, file + ' uses a native format')
    }
    const ownMarket = json('.agents/plugins/marketplace.json').plugins[0]
    assert.equal(ownMarket.source.url, pkg.repository + '.git')
    assert.equal(ownMarket.source.ref, 'v' + pkg.version)
    assert.equal(ownMarket.version, pkg.version)
    assert.equal(pkg.name, id)
    assert.equal(pkg.repository, 'https://github.com/full-work-plugins/' + localDirectory)
    const base = pkg.version.split('-')[0]
    if (ui) assert.equal(base, entry.version)
    else assert.ok(base.localeCompare(entry.version, 'en', { numeric:true }) >= 0)
    const skills = readdirSync(join(root, 'skills')).filter(n => existsSync(join(root, 'skills', n, 'SKILL.md'))).sort()
    assert.ok(skills.length >= 2)
    for (const file of ['.codex-plugin/plugin.json', '.zcode-plugin/plugin.json', 'kimi.plugin.json',
      '.claude-plugin/plugin.json', '.antigravity-plugin/plugin.json', 'gemini-extension.json',
      '.cursor-plugin/plugin.json', '.trae-plugin/plugin.json', '.codebuddy-plugin/plugin.json']) {
      const host = json(file)
      assert.equal(host.name, id, file)
      assert.equal(host.version, pkg.version, file)
    }
    for (const file of ['package.json', 'dsh/package.json']) assert.equal(json(file).version, pkg.version, file)
    const z = json('.zcode-plugin/plugin.json')
    assert.deepEqual(z.description_i18n, entry.description_i18n)
    for (const host of [z, json('kimi.plugin.json'), json('.codex-plugin/plugin.json')]) {
      assert.equal(host.skills, './skills/')
    }
    for (const key of ['homepage','privacyPolicy','termsOfService','examplePrompts_i18n']) {
      if (!entry[key]) continue
      assert.deepEqual(source[key], entry[key])
      assert.deepEqual(z[key], entry[key])
    }
    const servers = file => json(file).mcpServers
    if (ui) {
      const listing = catalog.candidatePlugins.find(p => p.id === id)
      if (listing?.version === pkg.version) {
        const title = json('kimi.plugin.json').interface.displayName
        assert.equal(listing.displayName, title)
        assert.equal(listing.localizations['zh-CN'].displayName, title)
      }
      const name = id + '-editor'
      assert.equal(source.uiTree, git('rev-parse', head + ':ui-plugins/' + id))
      const surface = z.ui.surfaces[0]
      assert.equal(surface.server, name)
      assert.equal(surface.resourceUri, 'ui://' + id + '/panel.html')
      const runtime = json('ui/runtime.lock.json')
      assert.equal(runtime.version, pkg.version)
      assert.ok(runtime.url.startsWith(pkg.repository + '/releases/download/'))
      const releaseRepo = 'full-work-plugins/' + localDirectory
      const {selectEditor} = await import(pathToFileURL(join(root, 'ui/editor-update.mjs')))
      const requested = []
      const selected = await selectEditor({name:id, mode:'enhanced', offline:false,
        bundled:root, bundledVersion:pkg.version,
        fetcher:async url => { requested.push(url); return new Response('', {status:404}) }})
      assert.equal(selected.source, 'bundled')
      assert.deepEqual(requested, ['https://api.github.com/repos/' + releaseRepo + '/releases/latest'])
      assert.equal(json('ui/source.lock.json').releaseRepository, releaseRepo)
      assert.equal(json('kimi.plugin.json').mcpServers[name].cwd, './')
      for (const tool of json('ui/catalog.lock.json').tools) {
        assert.ok(('mcp_' + id + '_editor_' + tool.name).length <= 64, tool.name)
      }
      for (const [file, prefix] of Object.entries({
        '.cursor-plugin/plugin.json':'${CURSOR_PLUGIN_ROOT}/',
        '.codebuddy-plugin/plugin.json':'${CODEBUDDY_PLUGIN_ROOT}/',
        '.trae-plugin/plugin.json':'',
        'mcp.json':'${PLUGIN_ROOT}/', 'mcp_config.json':'${PLUGIN_ROOT}/',
        '.mcp.json':'${CLAUDE_PLUGIN_ROOT}/', '.zcode-plugin/plugin.json':'${ZCODE_PLUGIN_ROOT}/',
        '.codex-plugin/mcp.json':'', 'kimi.plugin.json':'', 'gemini-extension.json':'${extensionPath}/'
      })) {
        const server = servers(file)[file === 'mcp_config.json' ? 'editor' : name]
        assert.equal(server.command, 'node')
        assert.deepEqual(server.args, [prefix + 'ui/bootstrap.mjs'], file)
      }
    } else {
      assert.deepEqual(skills, [id+'-setup',id+'-use'])
      const icon = readFileSync(join(root, 'assets/logo.png'))
      assert.ok(readFileSync(join(root, 'dsh/icon.png')).equals(icon), id + ' DSH icon mismatch')
      assert.equal(createHash('sha256').update(icon).digest('hex'), source.iconSha256)
      assert.equal(git('hash-object', join(root, 'assets/logo.png')), git('rev-parse', head + ':assets/' + id + '/icon.png'))
      for (const file of ['.codex-plugin/plugin.json','kimi.plugin.json']) {
        const ui = json(file).interface
        assert.deepEqual(ui.defaultPrompt, entry.examplePrompts_i18n['zh-CN'].slice(0,3))
        assert.equal(ui.websiteURL, entry.homepage)
        assert.equal(ui.privacyPolicyURL, entry.privacyPolicy)
        assert.equal(ui.termsOfServiceURL, entry.termsOfService)
      }
    }
    let provider
    process.env.DSH_PLUGIN_DATA = root
    const dsh = await import(pathToFileURL(join(root, 'dsh/lib/index.js')))
    dsh.apply({skills:{registerProvider(fn){provider=fn()}}})
    const loaded = (await provider.list()).filter(item => !item.synthetic && !item.command)
    assert.deepEqual(loaded.map(s => s.name).sort(), skills)
    for (const item of loaded) {
      const skill = await provider.get(item)
      assert.equal(skill.source, 'agent-plugin:' + id)
      assert.ok(skill.content.trim())
    }
  })
}
