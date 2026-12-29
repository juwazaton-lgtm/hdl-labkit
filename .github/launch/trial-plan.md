# First trial / 首轮自愿试用

**目标，尚未招募 / Target only.** Invite 6–10 volunteers learning digital logic, EDA, Verilog or FPGA basics. Seek both Windows and Ubuntu setups. No board needed. macOS is unverified.
计划邀请 6–10 位初学者，优先覆盖数字电路、EDA、Verilog 或 FPGA 入门及两种已验证系统。无需开发板。人数仅为计划。

## 节奏 / Schedule

- D1–2 · 维护者核对下载、反馈入口和群规，先征得管理员许可。仅在一个合适的学习群人工邀请一次，不索取名单或私信陌生人。Maintainer checks links and permissions, then may invite once in one class group. No cold messages.
- D3–5 · 自愿体验 15 分钟，可随时停止。前 5 分钟按[中文教程](https://juwazaton-lgtm.github.io/hdl-labkit/zh/#start)安装并检查环境，再用 5 分钟运行半加器、查看 3 ns 输出。最后任选双游标或写下卡点。Follow [setup](https://juwazaton-lgtm.github.io/hdl-labkit/#start), run the half-adder and inspect 3 ns. Optionally measure the detector or describe a blocker. Stop at any point.
- D6–7 · 维护者复现、整理匿名问题，先修阻塞再决定是否选一个技术社区补充邀请。达到上限或无力跟进就停止招募。Reproduce and summarize blockers before any further invitation. Pause at capacity or if follow-up falls behind.
- 不要求 Star、好评、实名、交作业或公开报告。GitHub 反馈会公开账号。可不提交，未经单独许可不转帖、不引用。No stars, endorsements or reports required. GitHub displays account identities publicly. Never reuse quotes or screenshots without separate permission.

## 反馈与贡献 / Feedback and contribution

[使用反馈 / Trial](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=first-run.yml) · [缺陷 / Bug](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=bug.yml) · [建议 / Request](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=feature.yml)

只写已知系统和版本、最后一步、预期与实际。可提供一行脱敏错误。不要上传原始日志、路径、学校、账号、课程文件或密钥。
Give known versions, last step, expected and actual behavior. Omit raw output, personal details, credentials and coursework. Never run untrusted submissions.

| 优先级 / Priority | 判定 / Trigger | 维护者处理 / Maintainer action |
|---|---|---|
| P0 | 信息外泄、文件损失 / exposure or data loss | 立即暂停招募，停止转发并私下处置，凭据先撤销。Pause, contain privately, revoke exposed secrets. |
| P1 | 无法安装、仿真错误 / setup blocked or wrong result | 用干净环境和内置实验复现，记录版本与最短步骤。Reproduce with bundled inputs, record versions and steps. |
| P2 | 教程、GUI、波形操作困惑 / docs, editor or viewer friction | 标注具体步骤，补一项可验证的改进。Identify the step and one observable acceptance criterion. |
| P3 | 新需求 / feature | 明确使用场景，先讨论范围。Clarify use case and scope first. |

Search for duplicates, link the canonical issue, and separate observed facts from hypotheses. Offer a small [first contribution](https://github.com/juwazaton-lgtm/hdl-labkit/blob/main/CONTRIBUTING.md) with a file and a check. Link the PR, retest the original steps and invite optional confirmation. Record unverified outcomes as such.
先查重并链接主问题。区分观察与猜测。给新贡献者一个文件和一项检查，例如修正入门步骤并在空目录重跑。关联 PR、复测原步骤并邀请自愿回访，未确认须注明。

## 记录口径 / Counting rules

[Actions](actions.csv) 每次实际发布一行，用非个人编号关联。仅保留获准公开的链接，私群留空。One row per actual post with an opaque ID. No private links, participant lists or message content.
[Metrics](metrics.csv) 每个 UTC 时间窗、来源和指标各一行。保留可复核的汇总证据编号，未知留空，只有实测为零才填 0。One row per UTC window, scope and metric. Reference aggregate evidence only. Leave unknowns blank. Use zero only when observed.

| metric | 定义 / Definition |
|---|---|
| repo_unique_visitors | GitHub Traffic 的仓库独立访客，按原窗口记录，不累加重叠窗口。Use the reported window, never sum overlapping uniques. |
| site_visitors | 官网无访客统计时留空，不以仓库访客或帖子浏览量替代。Leave blank without direct site data. No tracking added. |
| asset_downloads | 按版本和附件记录两次累计数之差。Use end minus start per release asset. Missing baseline or reset means unknown. Downloads do not count people. |
| feedback | 按首次报告时间去重的真实问题数，排除内部测试和重复项。Count distinct first-hand issues once, excluding tests and duplicates. |
| external_pr_merged | 按合并时间和 PR 编号去重，排除维护者和机器人。Count distinct merged outside PRs by merge date, excluding maintainers and bots. |

Do not attribute repository totals to a post. Leave action ID blank without direct evidence. Never commit raw exports. 仓库总量不能归因到单篇帖子。缺乏直接证据时不填活动编号，不提交原始导出。
