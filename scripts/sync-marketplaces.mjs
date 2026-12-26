#!/usr/bin/env node

import fs from "node:fs";
import { releaseSource } from "./release-source.mjs";
import path from "node:path";
import process from "node:process";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const workspace = path.resolve(root, "..", "full-work-plugins-repositories");
const catalog = JSON.parse(fs.readFileSync(path.join(root, "catalog.json"), "utf8"));
const mode = process.argv.includes("--write") ? "write" : "check";
const localeArg = process.argv.find((argument) => argument.startsWith("--locale="));
const locale = localeArg ? localeArg.slice("--locale=".length) : "en";
if (!["en", "zh-CN"].includes(locale)) throw new Error(`unsupported --locale=${locale}`);
const localized = (plugin, field) =>
  locale === "zh-CN"
    ? (plugin.localizations?.["zh-CN"]?.[field] ?? plugin[field])
    : plugin[field];
// Codex 市场卡片面向中文办公用户，使用中文名称与简介；其他渠道仍按 --locale 生成。
const codexLocalized = (plugin, field) => plugin.localizations?.["zh-CN"]?.[field] ?? plugin[field];
const remoteMode = process.argv.includes("--remote");
const remotePluginIds = new Set(
  process.argv
    .filter((argument) => argument.startsWith("--plugin="))
    .map((argument) => argument.slice("--plugin=".length))
);

const releaseRef = (plugin) => `v${plugin.version}`;

const rawLogo = (plugin) =>
  `https://cdn.jsdelivr.net/gh/${plugin.repository}@${releaseRef(plugin)}/${plugin.logo}`;

const githubReleaseSource = (plugin) =>
  `https://github.com/${plugin.repository}/releases/download/${releaseRef(plugin)}/${plugin.id}-plugin-${plugin.version}.zip`;

const candidates = (catalog.candidatePlugins ?? []).filter(plugin => plugin.status === "release_candidate_installable");
const marketplacePlugins = [...catalog.plugins, ...candidates];
const craftReleases = JSON.parse(fs.readFileSync(path.join(root, "docs/craft-marketplace-candidate-releases.json"), "utf8"));
const zcodeSource = (plugin) => {
  if (catalog.plugins.some(published => published.id === plugin.id)) return `./plugins/${plugin.id}`;
  const release = craftReleases.find(entry => entry.plugin === plugin.id && entry.version === plugin.version);
  if (!release) return { source: "github", repo: plugin.repository, ref: releaseRef(plugin) };
  if (release.maximumZipEntryBytes > 50 * 1024 * 1024) return { source: "github", repo: plugin.repository, ref: releaseRef(plugin) };
  return { source: "url", type: "zip", url: `https://github.com/${plugin.repository}/releases/download/${releaseRef(plugin)}/${release.archive}`, sha256: release.archiveSha256, path: `${plugin.id}-plugin` };
};

const codex = {
  name: catalog.name,
  description: catalog.description,
  owner: { name: "PartMe.AI", url: "https://github.com/partme-ai" },
  plugins: marketplacePlugins.map((plugin) => ({
    name: plugin.id,
    source: { source: "local", path: `./plugins/${plugin.id}` },
    policy: { installation: "AVAILABLE", authentication: "ON_USE" },
    category: plugin.codexCategory ?? plugin.category,
    line: plugin.line,
    ...(plugin.componentTypes ? { componentTypes: plugin.componentTypes } : {}),
    version: plugin.version,
    description: codexLocalized(plugin, "description"),
    icon: rawLogo(plugin),
    interface: {
      displayName: codexLocalized(plugin, "displayName"),
      shortDescription: codexLocalized(plugin, "shortDescription"),
      logo: rawLogo(plugin)
    }
  })),
  interface: { displayName: catalog.displayName }
};

const zcode = {
  name: catalog.name,
  displayName: catalog.displayName,
  description: catalog.description,
  plugins: marketplacePlugins.map((plugin) => ({
    name: plugin.id,
    source: zcodeSource(plugin),
    // ZCode 列表以 displayName 为准；缺失时会退化成插件 id，因此每条都必须写。
    displayName: codexLocalized(plugin, "displayName"),
    description: codexLocalized(plugin, "description"),
    version: plugin.version,
    category: plugin.category === "Productivity" ? "productivity" : plugin.category,
    line: plugin.line,
    ...(plugin.componentTypes ? { componentTypes: plugin.componentTypes.map(type => type === "skills" ? "skill" : type) } : {}),
    tags: plugin.tags,
    icon: rawLogo(plugin),
    strict: true
  }))
};

const kimi = {
  version: "2",
  displayName: catalog.displayName,
  plugins: marketplacePlugins.map((plugin) => ({
    id: plugin.id,
    displayName: plugin.displayName,
    icon: rawLogo(plugin),
    source: githubReleaseSource(plugin)
  }))
};

// Claude 直接读取独立仓的固定标签，避免将 Codex 轻量入口当作完整插件安装。
const claude = {
  description: catalog.description,
  name: catalog.name,
  owner: codex.owner,
  plugins: marketplacePlugins.map(plugin => ({
    name: plugin.id,
    version: plugin.version,
    description: codexLocalized(plugin, "description"),
    source: { source: "github", repo: plugin.repository, ref: releaseRef(plugin) }
  }))
};

// Antigravity 只收录具有原生 ZIP 和已核验摘要的版本。
const antigravity = {
  name: catalog.name,
  plugins: marketplacePlugins.filter(plugin => plugin.antigravitySha256).map(plugin => ({
    name: plugin.id,
    version: plugin.version,
    description: codexLocalized(plugin, "description"),
    source: {
      url: `https://github.com/${plugin.repository}/releases/download/${releaseRef(plugin)}/${plugin.id}-antigravity-${plugin.version}.zip`,
      sha256: plugin.antigravitySha256
    }
  }))
};

const outputs = new Map([
  [path.join(root, ".claude-plugin/marketplace.json"), claude],
  [path.join(root, "antigravity/marketplace.json"), antigravity],
  [path.join(root, ".agents/plugins/marketplace.json"), codex],
  [path.join(root, "marketplace.json"), zcode],
  [path.join(root, "kimi-marketplace.json"), kimi]
]);

const errors = [];
const format = (value) => `${JSON.stringify(value, null, 2)}\n`;

if (remotePluginIds.size > 0) {
  const knownPluginIds = new Set(catalog.plugins.map((plugin) => plugin.id));
  for (const pluginId of remotePluginIds) {
    if (!knownPluginIds.has(pluginId)) errors.push(`unknown --plugin id: ${pluginId}`);
  }
  for (const [file, generated] of outputs) {
    if (!fs.existsSync(file)) {
      errors.push(`${path.relative(root, file)} is required for filtered synchronization`);
      continue;
    }
    const current = JSON.parse(fs.readFileSync(file, "utf8"));
    const identityKey = path.basename(file) === "kimi-marketplace.json" ? "id" : "name";
    const replacements = new Map(
      generated.plugins
        .filter((entry) => remotePluginIds.has(entry[identityKey]))
        .map((entry) => [entry[identityKey], entry])
    );
    current.plugins = current.plugins.map((entry) =>
      replacements.get(entry[identityKey]) ?? entry
    );
    for (const [id, entry] of replacements) {
      if (!current.plugins.some((existing) => existing[identityKey] === id)) current.plugins.push(entry);
    }
    const positions = new Map(catalog.plugins.map((plugin, index) => [plugin.id, index]));
    current.plugins.sort((a, b) => positions.get(a[identityKey]) - positions.get(b[identityKey]));
    outputs.set(file, current);
  }
}

const validateRemoteRelease = (plugin) => {
  if (!remoteMode) return;
  if (remotePluginIds.size > 0 && !remotePluginIds.has(plugin.id)) return;
  const ref = releaseRef(plugin);
  const repositoryUrl = `https://github.com/${plugin.repository}.git`;
  let output = "";
  try {
    output = execFileSync(
      "git",
      ["ls-remote", repositoryUrl, `refs/tags/${ref}`, `refs/tags/${ref}^{}`],
      { encoding: "utf8" }
    );
  } catch (error) {
    errors.push(`${plugin.id}: cannot resolve remote tag ${ref}: ${error.message}`);
    return;
  }
  const lines = output.trim().split("\n").filter(Boolean);
  const peeled = lines.find((line) => line.endsWith(`refs/tags/${ref}^{}`));
  const direct = lines.find((line) => line.endsWith(`refs/tags/${ref}`));
  const sha = (peeled ?? direct)?.split(/\s+/)[0];
  if (!sha) {
    errors.push(`${plugin.id}: missing remote tag ${ref}`);
    return;
  }
  try {
    const publishedTag = execFileSync(
      "gh",
      ["api", `repos/${plugin.repository}/releases/tags/${ref}`, "--jq", ".tag_name"],
      { encoding: "utf8" }
    ).trim();
    if (publishedTag !== ref) {
      errors.push(`${plugin.id}: GitHub Release tag ${publishedTag || "<missing>"} differs from ${ref}`);
    }
  } catch (error) {
    // Public repositories can be verified without installing GitHub CLI.
    try {
      const probe = "const r=await fetch(process.argv[1],{headers:{'User-Agent':'full-work-marketplace'}});if(!r.ok)throw new Error('GitHub HTTP '+r.status);const d=await r.json();if(d.draft||d.prerelease)throw new Error('Release is not final');process.stdout.write(d.tag_name);";
      const publishedTag = execFileSync(process.execPath, ["--input-type=module", "-e", probe, `https://api.github.com/repos/${plugin.repository}/releases/tags/${ref}`], { encoding: "utf8", timeout: 30000 }).trim();
      if (publishedTag !== ref) errors.push(`${plugin.id}: published Release tag differs from ${ref}`);
    } catch (fallbackError) {
      errors.push(`${plugin.id}: missing published GitHub Release for ${ref}: ${fallbackError.message}`);
    }
  }
};

const validateSkills = (plugin, repo) => {
  const skillsRoot = path.join(repo, "skills");
  if (!fs.existsSync(skillsRoot)) {
    errors.push(`${plugin.id}: missing skills directory`);
    return;
  }
  const skillDirectories = fs.readdirSync(skillsRoot, { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .map((entry) => entry.name)
    .sort();
  if (skillDirectories.length === 0) errors.push(`${plugin.id}: skills directory is empty`);
  for (const skillName of skillDirectories) {
    const skillPath = path.join(skillsRoot, skillName, "SKILL.md");
    if (!fs.existsSync(skillPath)) {
      errors.push(`${plugin.id}: missing skills/${skillName}/SKILL.md`);
      continue;
    }
    const text = fs.readFileSync(skillPath, "utf8").replace(/\r\n/g, "\n");
    const frontmatter = text.match(/^---\n([\s\S]*?)\n---\n/);
    if (!frontmatter) {
      errors.push(`${plugin.id}: invalid frontmatter in skills/${skillName}/SKILL.md`);
      continue;
    }
    const declaredName = frontmatter[1].match(/^name:\s*["']?([^"'\n]+)["']?\s*$/m)?.[1]?.trim();
    const description = frontmatter[1].match(/^description:\s*(.+)$/m)?.[1]?.trim();
    if (declaredName !== skillName) {
      errors.push(`${plugin.id}: skill name ${declaredName ?? "<missing>"} differs from directory ${skillName}`);
    }
    if (!description) errors.push(`${plugin.id}: skill ${skillName} has no description`);
  }
};

for (const planningRepo of catalog.planningRepositories ?? []) {
  const repo = path.join(workspace, planningRepo.localDirectory);
  if (!fs.existsSync(repo)) {
    errors.push(`${planningRepo.name}: missing planning repository ${repo}`);
    continue;
  }
  for (const moduleName of planningRepo.modules ?? []) {
    const specification = path.join(repo, moduleName, "docs/superpowers/specs/plugin-design.md");
    if (!fs.existsSync(specification)) {
      errors.push(`${planningRepo.name}: missing ${moduleName} plugin design specification`);
    }
  }
  for (const manifest of ["plugin.json", ".codex-plugin/plugin.json", ".zcode-plugin/plugin.json", "kimi.plugin.json"]) {
    if (fs.existsSync(path.join(repo, manifest))) {
      errors.push(`${planningRepo.name}: planning-only repository must not publish ${manifest}`);
    }
  }
}

for (const [file, value] of outputs) {
  const expected = format(value);
  if (mode === "write") {
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, expected);
  } else if (!fs.existsSync(file) || fs.readFileSync(file, "utf8") !== expected) {
    errors.push(`${path.relative(root, file)} is not synchronized; run: node scripts/sync-marketplaces.mjs --write`);
  }
}

for (let index = 0; index < catalog.plugins.length; index += 1) {
  const plugin = catalog.plugins[index];
  const previous = catalog.plugins[index - 1];
  if (previous && previous.id.localeCompare(plugin.id, "en") > 0) {
    errors.push(`catalog order is not by id: ${previous.id} before ${plugin.id}`);
  }
  if (remotePluginIds.size > 0 && !remotePluginIds.has(plugin.id)) continue;

  const repo = releaseSource(path.join(workspace, plugin.localDirectory), plugin);
  const logo = path.join(repo, plugin.logo);
  if (!fs.existsSync(logo)) errors.push(`${plugin.id}: missing ${logo}`);
  validateSkills(plugin, repo);
  validateRemoteRelease(plugin);

  const repositoryMarketplacePath = path.join(repo, ".agents/plugins/marketplace.json");
  if (!fs.existsSync(repositoryMarketplacePath)) {
    errors.push(`${plugin.id}: missing ${repositoryMarketplacePath}`);
  } else {
    const repositoryMarketplace = JSON.parse(fs.readFileSync(repositoryMarketplacePath, "utf8"));
    const entry = repositoryMarketplace.plugins?.[0];
    if (!entry || repositoryMarketplace.plugins.length !== 1) {
      errors.push(`${plugin.id}: repository marketplace must contain exactly one plugin`);
    } else {
      if (entry.name !== plugin.id) errors.push(`${plugin.id}: repository marketplace name is ${entry.name}`);
      if (entry.description !== localized(plugin, "description")) errors.push(`${plugin.id}: repository marketplace description differs`);
      if (entry.version !== plugin.version) errors.push(`${plugin.id}: repository marketplace version differs`);
      if (entry.source?.ref !== `v${plugin.version}`) errors.push(`${plugin.id}: repository marketplace source is not pinned to v${plugin.version}`);
      const immutableLogoPrefix = `https://cdn.jsdelivr.net/gh/${plugin.repository}@v${plugin.version}/`;
      if (!entry.icon?.startsWith(immutableLogoPrefix)) errors.push(`${plugin.id}: repository marketplace icon is not release-pinned`);
      if (!entry.interface?.logo?.startsWith(immutableLogoPrefix)) errors.push(`${plugin.id}: repository marketplace logo is not release-pinned`);
      if (entry.category !== (plugin.codexCategory ?? plugin.category)) errors.push(`${plugin.id}: repository marketplace category is ${entry.category}`);
      if (entry.interface?.displayName !== localized(plugin, "displayName")) errors.push(`${plugin.id}: repository marketplace displayName differs`);
      if (entry.interface?.shortDescription !== localized(plugin, "shortDescription")) errors.push(`${plugin.id}: repository marketplace shortDescription differs`);
      if (repositoryMarketplace.interface?.displayName !== localized(plugin, "displayName")) errors.push(`${plugin.id}: marketplace displayName differs`);
    }
  }

  const codexManifestPath = path.join(repo, ".codex-plugin/plugin.json");
  const portableManifestPath = path.join(repo, "plugin.json");
  const codexManifest = fs.existsSync(codexManifestPath)
    ? JSON.parse(fs.readFileSync(codexManifestPath, "utf8"))
    : null;
  if (fs.existsSync(portableManifestPath)) {
    const portable = JSON.parse(fs.readFileSync(portableManifestPath, "utf8"));
    if (portable.$schema !== "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json") {
      errors.push(`${plugin.id}: plugin.json has an unsupported Agent Plugins schema`);
    }
    if (portable.name !== plugin.id) errors.push(`${plugin.id}: plugin.json name is ${portable.name}`);
    if (portable.version !== plugin.version) errors.push(`${plugin.id}: plugin.json version is ${portable.version}`);
    if (portable.description !== localized(plugin, "description")) errors.push(`${plugin.id}: plugin.json description differs`);
    const portableDisplayName = portable.extensions?.["com.openai"]?.interface?.displayName;
    const fallbackDisplayName = codexManifest?.interface?.displayName;
    if ((portableDisplayName ?? fallbackDisplayName) !== localized(plugin, "displayName")) {
      errors.push(`${plugin.id}: OpenAI displayName differs from catalog`);
    }
  }

  for (const relative of [".codex-plugin/plugin.json", ".zcode-plugin/plugin.json", "kimi.plugin.json"]) {
    const manifestPath = path.join(repo, relative);
    if (!fs.existsSync(manifestPath)) {
      errors.push(`${plugin.id}: missing ${manifestPath}`);
      continue;
    }
    const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
    const expectedDescription = localized(plugin, "description");
    if (manifest.name !== plugin.id) errors.push(`${plugin.id}: ${relative} name is ${manifest.name}`);
    if (manifest.description !== expectedDescription) errors.push(`${plugin.id}: ${relative} description differs`);
    if (relative === ".zcode-plugin/plugin.json" && manifest.displayName !== localized(plugin, "displayName")) {
      errors.push(`${plugin.id}: ${relative} displayName is ${manifest.displayName}`);
    }
    if (relative === ".zcode-plugin/plugin.json" && manifest.displayName_i18n) {
      for (const [language, label] of Object.entries(manifest.displayName_i18n)) {
        const expected = language === "en"
          ? plugin.displayName
          : plugin.localizations?.[language]?.displayName;
        if (!expected || label !== expected) {
          errors.push(`${plugin.id}: ${relative} displayName_i18n.${language} differs`);
        }
      }
    }
    if (relative === "kimi.plugin.json") {
      if (manifest.interface?.displayName !== localized(plugin, "displayName")) {
        errors.push(`${plugin.id}: ${relative} interface.displayName is ${manifest.interface?.displayName}`);
      }
      if (manifest.interface?.shortDescription !== localized(plugin, "shortDescription")) {
        errors.push(`${plugin.id}: ${relative} interface.shortDescription differs`);
      }
      for (const field of ["skills", "commands", "agents"]) {
        const values = Array.isArray(manifest[field]) ? manifest[field] : manifest[field] ? [manifest[field]] : [];
        for (const value of values) {
          if (typeof value !== "string" || !value.startsWith("./")) {
            errors.push(`${plugin.id}: ${relative} ${field} path must start with ./`);
          } else if (!fs.existsSync(path.join(repo, value))) {
            errors.push(`${plugin.id}: ${relative} ${field} path does not exist: ${value}`);
          }
        }
      }
      if (manifest.hooks && !Array.isArray(manifest.hooks)) {
        errors.push(`${plugin.id}: ${relative} hooks must be an array`);
      }
      for (const [serverName, server] of Object.entries(manifest.mcpServers ?? {})) {
        if (server.command?.startsWith("/")) {
          errors.push(`${plugin.id}: ${relative} MCP ${serverName} command must be on PATH or start with ./`);
        }
        if (server.cwd && !server.cwd.startsWith("./")) {
          errors.push(`${plugin.id}: ${relative} MCP ${serverName} cwd must start with ./`);
        }
      }
    }
    if (manifest.version !== plugin.version && !manifest.version.startsWith(`${plugin.version}+`)) {
      errors.push(`${plugin.id}: ${relative} version ${manifest.version} does not match ${plugin.version}`);
    }
  }
}

if (errors.length > 0) {
  console.error(errors.join("\n"));
  process.exit(1);
}

const selectedCount = remotePluginIds.size > 0 ? remotePluginIds.size : marketplacePlugins.length;
console.log(`${mode === "write" ? "Synchronized" : "Validated"} ${selectedCount} plugins across the generated host catalogs.`);
