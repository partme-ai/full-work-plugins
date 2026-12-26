// 同一检出可含未发布的下一版。公开市场只从 catalog 指定的不可变标签读取内容。
import { execFileSync } from 'node:child_process'
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

export function releaseSource(repo, plugin) {
  const file = join(repo, 'plugin.json')
  if (!existsSync(file)) return repo
  const local = JSON.parse(readFileSync(file, 'utf8'))
  if (local.name !== plugin.id || local.version === plugin.version || !existsSync(join(repo, 'zcode.lock.json'))) return repo
  // 仅隔离显式跟踪上游的开发版本。未知版本漂移或宿主清单不一致仍然失败。
  if (!/^\d+\.\d+\.\d+$/.test(local.version) ||
      local.version.localeCompare(plugin.version, 'en', {numeric:true}) <= 0) {
    throw Error(plugin.id + ': unexpected development version')
  }
  execFileSync(process.platform === 'win32' ? 'python' : 'python3', [join(repo, 'scripts/validate-package.py')], {stdio:'inherit'})
  const ref = 'refs/tags/v' + plugin.version
  const archive = execFileSync('git', ['-C', repo, 'archive', '--format=tar', ref], {maxBuffer: 64 * 1024 * 1024})
  const snapshot = mkdtempSync(join(tmpdir(), 'full-work-release-'))
  process.once('exit', () => rmSync(snapshot, {recursive:true, force:true}))
  execFileSync('tar', ['-xf', '-', '-C', snapshot], {input:archive})
  const pinned = JSON.parse(readFileSync(join(snapshot, 'plugin.json'), 'utf8'))
  if (pinned.name !== plugin.id || pinned.version !== plugin.version) throw Error(plugin.id + ': release identity mismatch')
  console.log(plugin.id + ': checking ' + ref + ' separately from source ' + local.version)
  return snapshot
}
