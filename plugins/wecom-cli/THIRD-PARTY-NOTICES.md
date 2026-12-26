# 来源与许可

- 本插件的 setup/CLI Skill 基于 [ZCode 插件市场的 `wecom-cli`](https://github.com/zai-org/zcode-plugins/tree/0cc58d6/plugins/wecom-cli) 改写，来源提交 `0cc58d6`，ZCode 仓库采用 Apache-2.0。原封装作者为 Z.ai。本插件由 PartMe.AI 维护，不是 Z.ai 官方发布。
- 被调用的 CLI 来源：[厂商项目](https://github.com/WecomTeam/wecom-cli)。本仓库不打包 CLI 二进制或凭证；厂商 CLI 的安装、版本与许可遵循其项目说明。
- 改写内容：独立插件目录、跨宿主 manifest、唯一 Skill 名称，以及去除依赖相邻 Skill 目录的相对引用。

- 图标来源：[ZCode wecom-cli](https://github.com/zai-org/zcode-plugins/blob/35fbf90512809331040e83ea07952b183cb78f8a/assets/wecom-cli/icon.png)，原始来源见[品牌资源](https://wwcdn.weixin.qq.com/node/ww/wwmng/style/images/index_share_logo$13c64306.png)。商标归原权利人所有。
- 对齐 [ZCode 0.1.1](https://github.com/zai-org/zcode-plugins/tree/35fbf90512809331040e83ea07952b183cb78f8a/plugins/wecom-cli) 的宿主配置和厂商链接，沿用本仓的身份检查、授权流程与写操作确认。
