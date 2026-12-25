# M619 预注册（H' 纯学习两轮迭代闭环 live：five-seed 翻转等变集成同一策略重截图预测残差第 2 轮；GIMP 留出 20 任务；0 训练/0 采集；~10 分钟 live）

> 日期：2026-12-26（今日训练 2/3 次（周六非工作日）、22.99 分钟；采集 0、cap null；本步 **0 训练、0 采集**，1 次 live 评测；墙钟 ≤30 分钟）
> 背景：M617 five-seed TTA 单轮纯前馈 live ≤1 键 6/20=0.30、审计中位 2 px/max 4 px、275 键、452.1s；离线 five 7/20=0.35；M612 显示残差 1–3 键主要来自开环取整/边界。本步测试**同一学习策略迭代修正自身残差**（纯学习闭环，无手工通用反馈 round 规则）：
> - `experiments/computer_use/m619_gimp_five_seed_iterative_learned_live.py`：fresh GIMP seed60 XCF 20 任务（eval-only 不调参）；每任务：初始截图+target_template → 冻结 M550 检测器得 c_cur,c_tgt；通用 k=5/10 探测 px_per_key（M565 协议，仅截图）；**Pass 1**：five-seed TTA（M615 主配置 5 个 checkpoint）由探测后当前截图+target_template 预测 d1 → `keys1=clamp(round(d1*392/px_per_key), ±30)` 按键 → Ctrl+S → 截图重测 c_cur；若 `|c_cur−c_tgt| ≤ 1.0*px_per_key/392` 成功；**Pass 2**：否则同一 five-seed TTA 由新截图+target_template 再预测 d2 → `keys2=clamp(round(d2*392/px_per_key), ±15)` 按键 → Ctrl+S → 截图重测；最多 2 轮学习动作，**不使用手工通用反馈规则/无 headless oracle 在环内**；成功判据=尺度不变 ≤1 键（同时报 ≤0.5 键）；结束 read_offsets 仅审计 XCF 误差 px；记录 success/20、≤0.5 键、审计误差中位/max、每轮 d_pred/keys/c_after、总键、px_per_key、耗时、残留 pid、QGIS canonical；
> - 对照 M617 单轮（6/20=0.30、审计中位 2 px/max 4、275 键、452.1s）与离线 five 7/20=0.35；**判定 619-live-ok = 20 任务全部执行并保存 JSON/MD（成功/失败如实）**；kill criteria：成功 <5/20 或比 M617 更差 → 记录边界不调参；0 训练/0 采集；桌面已探测 OK、无残留、QGIS canonical ok；仅清理自有 GIMP pid；新 scratch `m619_live_xcf`/`m619_shots`。
> `moves:` H' 纯学习控制器：two-pass 迭代学习闭环（five-seed TTA 重截图预测残差第 2 轮）GIMP 留出 20 任务 live（0 采集/0 训练）。
> `expected_delta:` m619 JSON + M619_RESULTS.md：two-pass live 成功/20（≤1 键、≤0.5 键）、审计误差、两轮 d_pred/keys/总键/耗时；对照 M617 6/20/中位 2 px/275 键/452.1s 与离线 five 7/20；判定 619-live-ok；GOAL v3.37；changelog v3.64；0 训练/0 采集。
> `stop_rule:` ≤30 分钟 live；0 训练、0 采集；仅自有 GIMP pid 清理；恢复/核验 QGIS canonical；不重训 Florence；反馈仅截图+冻结 M550 检测器，headless XCF read 仅结束审计；GIMP 仅评估不调参；中断保存部分 JSON；桌面需可用。

## 1. 判定（锁定）
- **619-live-ok**：20/20 任务执行并保存 JSON/MD（成功/失败如实）；
- **partial**：部分执行；**fail**：无法执行。

## 2. 边界
- 纯学习两轮迭代闭环（非手工通用反馈规则）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 或任意界面已解。
