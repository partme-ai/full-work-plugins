import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";

const root = path.resolve(import.meta.dirname, "../..");
const read = (file) => JSON.parse(fs.readFileSync(path.join(root, file), "utf8"));
const catalog = read("catalog.json");

test("Codex 市场显示办公提效工具双语名称并保持订阅 ID", () => {
  const market = read(".agents/plugins/marketplace.json");
  assert.equal(market.name, "full-work-plugins");
  assert.equal(catalog.displayName, "Full Work Plugins（办公提效工具）");
  assert.equal(market.interface?.displayName, catalog.displayName);
});

test("office releases and Craft candidates have one owner and pinned sources", () => {
  const published = new Set(catalog.plugins.map((plugin) => plugin.id));
  const candidates = new Set();
  for (const candidate of catalog.candidatePlugins ?? []) {
    assert.ok(!published.has(candidate.id), `${candidate.id}: candidate is published`);
    assert.ok(!candidates.has(candidate.id), `${candidate.id}: duplicate candidate`);
    candidates.add(candidate.id);
    assert.equal(candidate.status, "release_candidate_installable");
    assert.equal(candidate.line, "full-work");
    assert.equal(candidate.repository, `full-work-plugins/${candidate.localDirectory}`);
  }
  for (const [file, key] of [
    [".agents/plugins/marketplace.json", "name"],
    ["marketplace.json", "name"],
    ["kimi-marketplace.json", "id"],
    ["cn-marketplace/marketplace.json", "name"],
    ["atomgit-marketplace/marketplace.json", "name"],
  ]) {
    const actual = new Set(read(file).plugins.map((plugin) => plugin[key]));
    assert.deepEqual(actual, new Set([...published, ...candidates]), file);
  }
  for (const plugin of catalog.plugins) {
    for (const file of ["cn-marketplace/marketplace.json", "atomgit-marketplace/marketplace.json"]) {
      const entry = read(file).plugins.find((item) => item.name === plugin.id);
      assert.equal(entry.source.url, `https://github.com/${plugin.repository}.git`);
      assert.equal(entry.source.ref, `v${plugin.version}`);
      assert.ok(entry.icon.startsWith(`https://cdn.jsdelivr.net/gh/${plugin.repository}@v${plugin.version}/`));
    }
  }
  for (const candidate of catalog.candidatePlugins) {
    const card = read(".agents/plugins/marketplace.json").plugins.find(item => item.name === candidate.id);
    assert.deepEqual(card.source, { source: "local", path: `./plugins/${candidate.id}` });
    assert.equal(card.interface.displayName, candidate.localizations["zh-CN"].displayName);
    assert.equal(card.interface.logo, `https://cdn.jsdelivr.net/gh/${candidate.repository}@v${candidate.version}/${candidate.logo}`);
    const shell = path.join(root, "plugins", candidate.id);
    assert.ok(fs.existsSync(path.join(shell, "assets", "official-logo.png")));
    assert.ok(fs.existsSync(path.join(shell, "scripts", "remote-runtime.mjs")));
    assert.ok(fs.existsSync(path.join(shell, "skills")));
    assert.ok(!fs.existsSync(path.join(shell, "ui", "dist")), `${candidate.id}: full runtime must stay remote`);
    const runtime = JSON.parse(fs.readFileSync(path.join(shell, "runtime.json"), "utf8"));
    const release = read("docs/craft-marketplace-candidate-releases.json").find(item => item.plugin === candidate.id);
    assert.equal(runtime.sha256, release.archiveSha256);
  }
});

test("Codex discovers office Craft skills and invocation policies before starting MCP", () => {
  const expected = {
    cadcraft: [12, 0], deckcraft: [10, 0], designcraft: [16, 16],
    gridcraft: [11, 0], pdfcraft: [20, 7], photocraft: [22, 0],
    soundcraft: [10, 0], vectorcraft: [25, 14], wordcraft: [16, 6],
  };
  for (const [name, [skills, policies]] of Object.entries(expected)) {
    const dir = path.join(root, "plugins", name, "skills");
    const entries = fs.readdirSync(dir, { withFileTypes: true })
      .filter(item => item.isDirectory() && item.name !== name + "-setup");
    assert.equal(entries.length, skills, name);
    let count = 0;
    for (const entry of entries) {
      const skill = path.join(dir, entry.name);
      const body = fs.readFileSync(path.join(skill, "SKILL.md"), "utf8");
      assert.ok(body.includes('name: ' + entry.name), entry.name);
      if (fs.existsSync(path.join(skill, "agents/openai.yaml"))) count++;
    }
    assert.equal(count, policies, name);
  }
});

test("Codex office cards use Chinese names, descriptions, and brand icons", () => {
  const cards = read(".agents/plugins/marketplace.json").plugins;
  assert.equal(cards.length, 17);
  for (const plugin of catalog.plugins) {
    const card = cards.find((item) => item.name === plugin.id);
    assert.ok(card, plugin.id);
    assert.equal(card.interface.displayName, plugin.localizations["zh-CN"].displayName);
    assert.equal(card.interface.shortDescription, plugin.localizations["zh-CN"].shortDescription);
    assert.equal(card.description, plugin.localizations["zh-CN"].description);
    assert.equal(card.icon, `https://cdn.jsdelivr.net/gh/${plugin.repository}@v${plugin.version}/assets/logo.png`);
    assert.equal(card.interface.logo, card.icon);
    assert.deepEqual(card.source, { source: "local", path: `./plugins/${plugin.id}` });
    const bundle = path.join(root, "plugins", plugin.id);
    const manifest = JSON.parse(fs.readFileSync(path.join(bundle, "plugin.json"), "utf8"));
    const ui = manifest.extensions["com.openai"].interface;
    assert.equal(ui.displayName, plugin.localizations["zh-CN"].displayName);
    assert.equal(ui.shortDescription, plugin.localizations["zh-CN"].shortDescription);
    assert.ok(fs.statSync(path.join(bundle, "assets", "logo.png")).size > 0);
  }
});

test("local ZCode distribution embeds office packages and leaves Craft remote", () => {
  const publicMarket = read("marketplace.json");
  for (const plugin of catalog.plugins) {
    const entry = publicMarket.plugins.find(item => item.name === plugin.id);
    assert.equal(entry.source, `./plugins/${plugin.id}`);
    assert.equal(entry.displayName, plugin.localizations["zh-CN"].displayName);
    assert.equal(entry.description, plugin.localizations["zh-CN"].description);
    assert.equal(entry.category, "productivity");
    assert.deepEqual(entry.componentTypes, ["skill"]);
  }
  const distribution = read("dist/local-marketplace/marketplace.json");
  for (const plugin of catalog.plugins) {
    const entry = distribution.plugins.find(item => item.name === plugin.id);
    assert.equal(entry.source, `./plugins/${plugin.id}`);
    assert.ok(fs.existsSync(path.join(root, "dist/local-marketplace/plugins", plugin.id, "plugin.json")));
  }
  for (const plugin of catalog.candidatePlugins) {
    const entry = distribution.plugins.find(item => item.name === plugin.id);
    const release = read("docs/craft-marketplace-candidate-releases.json").find(item => item.plugin === plugin.id);
    if (release.maximumZipEntryBytes > 50 * 1024 * 1024) {
      assert.deepEqual(entry.source, { source: "github", repo: plugin.repository, ref: `v${plugin.version}` });
    } else {
      assert.equal(entry.source.source, "url");
      assert.equal(entry.source.sha256, release.archiveSha256);
    }
    assert.ok(fs.existsSync(path.join(root, "dist/local-marketplace/plugins", plugin.id, "plugin.json")));
  }
});

test("host catalogs point to installable versions in the current organization", () => {
  const plugins = [...catalog.plugins, ...catalog.candidatePlugins];
  const claudeCatalog = read(".claude-plugin/marketplace.json");
  assert.equal(claudeCatalog.description, catalog.description);
  const claude = claudeCatalog.plugins;
  const native = read("antigravity/marketplace.json").plugins;
  assert.equal(claude.length, plugins.length);
  assert.equal(native.length, plugins.filter(item => item.antigravitySha256).length);
  assert.ok(native.length >= 13);
  for (const plugin of plugins) {
    const {id, repository, version} = plugin;
    assert.equal(repository, "full-work-plugins/" + plugin.localDirectory);
    const source = claude.find(entry => entry.name === id).source;
    assert.equal(source.repo, repository);
    assert.equal(source.ref, "v" + version);
    const base = "https://github.com/" + repository + "/releases/download/v" + version + "/";
    for (const file of ["kimi-marketplace.json", "cn-marketplace/kimi-marketplace.json", "atomgit-marketplace/kimi-marketplace.json"]) {
      assert.equal(read(file).plugins.find(entry => entry.id === id).source, base + id + "-plugin-" + version + ".zip");
    }
    if (plugin.antigravitySha256) {
      const agy = native.find(entry => entry.name === id);
      assert.equal(agy.version, version);
      assert.equal(agy.source.url, base + id + "-antigravity-" + version + ".zip");
      assert.match(agy.source.sha256, /^[a-f0-9]{64}$/);
      assert.equal(agy.source.sha256, plugin.antigravitySha256);
    }
  }
});
