# 通过 GitHub 发布目录

[English](GITHUB-PUBLISHING.md) · 简体中文

## 谁能批准发布

Hagency 独立选品、签名。[仓库](https://github.com/hagency-org/hagency-app-hub)管理员在 `main` 上手动触发[发布工作流](../.github/workflows/publish-catalog.yml)。初次发起和重新运行的人都必须仍拥有管理员权限。按照[准入指南](SUBMITTING.zh-CN.md)审核固定提交和准确的 SHA-256。`app-hub-catalog` 环境仅允许 main 分支，禁止管理员绕过保护。为支持无人值守重签，环境没有额外的人工复核步骤。仅向可信维护者授予写权限，工作流和验证器变更会影响信任边界。

## 准备待审核候选

按[固定依赖指南](CODE-WALKTHROUGH.md#2-run-the-right-host)准备工作区。另行使用可信的 OctoSense 原版工具验证上游签名。同步脚本仅从同一个上游提交读取数据。使用 `app.id@version` 指定版本，或用 `app.id` 选择最新在架版本。检查 `source.json` 中记录的来源提交和发布日期。导入历史版本时要复查后续撤回情况。此命令只生成候选目录。

```sh
cargo build --locked --release -p octosense-app-hub
python3 tools/sync_from_octosense.py next-release APP_ID@VERSION \
  --upstream-hub /path/to/trusted/octosense/hub
target/release/hub catalog-prepare --base catalog-v2.json \
  --candidate catalog-candidates/next-release/catalog.json \
  --artifact-root catalog-candidates/next-release \
  --out /tmp/catalog-v2.payload.json
```

使用本地上游仓库时可追加 `--source PATH`。导入会验证上游目录、比对索引，通过 Hagency 准入、发布者连续性和分发包校验。候选目录必须按原顺序保留已有条目和组件。修改历史只允许提供理由后撤回。每个新增版本都需提供完整应用目录、包和索引。首次 `launch` 使用 `--genesis` 从空目录开始。之后 v2 证明丢失或损坏都不能重置历史。

## 签名、验证和发布

将已审核候选提交到 `main`，检查原生工具输出的准入记录、候选提交和 `payload_sha256`。基础目录或 UTC 日期变化后必须重新准备。试运行会真实签名并验签，保留线上目录。正式发布使用同一组审核值，把 `dry_run` 改为 `false`。

```sh
gh workflow run publish-catalog.yml --ref main -f candidate=next-release \
  -f candidate_commit=FULL_COMMIT_SHA -f catalog_sha256=PAYLOAD_SHA256 -f dry_run=true
```

两个任务都检查来源。签名任务复核待签数据和 main 提交，使用 GitHub OIDC 与 Sigstore 签发 `catalog-v2.payload.json`，在本机验签后以普通推送提交。并发变更会使发布终止。仓库不存储签名私钥。

## 每周重签与分发

每周一 UTC 03:00，`schedule` 不接受候选或摘要输入。工作流验签当前 v2 目录，序号加一，发布日期更新为当天 UTC 日期。签名任务会独立重新计算并逐字节比对。所有应用和组件字节保持不变，禁止修改产物和索引。当天已更新或来自未来的目录会中止任务。请关注失败或停用的定时任务，客户端仍执行 14 天安装期限。

[Pages](../.github/workflows/pages.yml) 在成功发布、分发文件变更或手动触发时读取 main。站点只含首页、目录、在架应用包和对应资源。自定义域名 `apphub.hagency.org` 需要先配置指向 `hagency-org.github.io` 的纯 DNS CNAME，再在 Pages 中绑定该域名。DNS 就绪前可使用[项目站点](https://hagency-org.github.io/hagency-app-hub/)。

## Hagency 验证什么

验证器校验载荷摘要、Sigstore 证书链与透明日志、签发方、公开仓库 ID `1516915385`、所有者 ID `264587974`、GitHub 托管运行器和 `app-hub-catalog` 环境。要求工作流身份为 `https://github.com/hagency-org/hagency-app-hub/.github/workflows/publish-catalog.yml@refs/heads/main`。证书和 SLSA 证明中的事件必须相同，只接受 `workflow_dispatch` 或 `schedule`。宿主应按目录身份隔离 v2 缓存。切换 URL 不改变信任身份，验证失败也不能回退旧版。

## 验证

[首发签名流程](https://github.com/hagency-org/hagency-app-hub/actions/runs/52569805273)通过 [0e65df0](https://github.com/hagency-org/hagency-app-hub/commit/0e65df0fdee193eea49d0fc9df624fee2a4f0fc9) 发布 Sequence 1。载荷 SHA-256 为 `ec16c631f90bbb78d5d71fa69026d089b96afe623af5354ff81d6a60fb1563d1`。可运行 `target/release/hub catalog-verify catalog-v2.json` 和 `python3 -m unittest discover -s tools`。目录校验不涉及服务商登录或真实账户操作。
