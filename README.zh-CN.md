# Hagency App Hub

[English](README.md) · 简体中文

[小应用中心](https://apphub.hagency.org/) · [签名目录](https://apphub.hagency.org/catalog-v2.json) · [GitHub Pages 镜像](https://hagency-org.github.io/hagency-app-hub/)

Hagency 独立精选工作和日常生活小应用。我们与 [OctoSense App Hub](https://github.com/OctoSense-org/OctoSense-App-Hub) 共用 `octosense-app-contract` 格式、发行包和 GitHub 发布者证明。两个生态分别审核、签发自己的目录。迁移会保留原发布者身份，应用访问账户及宿主服务仍需相应授权。

## 在架应用

以下四款应用的发布者声明支持 macOS，均无需 Hub 智能体配置。

- **SkyPulse 0.1.0** — 搜索城市，查看逐小时天气和未来七天预报。
- **WanderAtlas 0.1.0** — 规划每日行程，核对行李清单并换算外币。
- **AuraFlow 0.1.0** — 离线记录饮水和心情，跟随节奏练习呼吸。
- **Paris Lumiere 0.1.0** — 探索巴黎街区和步行路线，查阅实用法语短句。

GitHub Notes 0.2.2、Google Calendar 0.2.1、Inbox Assistant 0.2.1 和 Repo Radar 0.1.2 仍在架，需要支持 Hub 智能体配置的宿主。可安装范围取决于签名目录和宿主兼容性。

## 下载兼容宿主

请使用信任本仓库 GitHub 身份并使用独立 v2 缓存的 Hagency 宿主。单纯切换网址无法跨生态切换信任。以往的 OctoSense 宿主信任上游目录。

## 仓库结构

- `catalog-v2.json` 保存原始签名字节及离线 Sigstore 证明。
- `index/` 存放准入记录，`artifacts/` 保存应用目录和分发包。
- `catalog-candidates/` 用于审核。Pages 仅发布分发产物。
- [第一个应用](docs/FIRST-APP.zh-CN.md) · [提交应用](docs/SUBMITTING.zh-CN.md) · [格式和准入](docs/PUBLISHING.zh-CN.md)

## 构建和测试

按[代码导读](docs/CODE-WALKTHROUGH.md#2-run-the-right-host)准备版本锁定的同级依赖。

```sh
python3 -m unittest discover -s tools
cargo test --locked -p octosense-app-contract -p octosense-app-policy -p octosense-app-hub
cargo build --locked --release -p octosense-app-hub
target/release/hub catalog-verify catalog-v2.json
```

## 应用发布流程

[发布指南](docs/GITHUB-PUBLISHING.zh-CN.md)介绍跨生态同步、审核与签名。管理员手动发布时必须指定候选提交和 SHA-256。每周一 UTC 03:00，受保护的工作流只能刷新已验签目录的日期并递增序号。安装仍受 14 天新鲜度限制。

## 信任锚

仅 `hagency-org/hagency-app-hub`（仓库 ID `1516915385`、所有者 ID `264587974`）的 `main` 分支可通过 `publish-catalog.yml` 在 `app-hub-catalog` 环境签发 Hagency 目录。证书中的触发事件必须与签名声明一致，并在许可范围内。校验失败时禁止降级到旧版。

## 代码导读

[工具链](docs/CODE-WALKTHROUGH.md)源自 [OctoSense 版本 c4799b8](https://github.com/OctoSense-org/OctoSense-App-Hub/tree/c4799b89c223292408d5a47121facf7299730276)。Rust 包遵循 [Apache-2.0](LICENSE)。历史验证记录和宿主指南描述上游实现。应用保留各自发布者的许可条款。
