# M617 预注册（live 纯前馈验证主配置 five-seed 翻转等变集成——GIMP 留出 20 任务；0 训练/0 采集；~8–10 分钟 live）

> 日期：2026-12-26（今日训练 2/3 次（周六非工作日）、22.99 分钟；采集 0、cap null；本步 **0 训练、0 采集**，1 次 live 评测；墙钟 ≤30 分钟）
> 背景：M615 预注册主配置 five 01234 TTA（5×13.7M=68.5M，seed0=M574 + m609 seed1/2 + m615 seed3/4），GIMP 留出离线视觉 0.388 px/键当量 1.894/≤1 键 0.35/clamp hit±1 0.70/clamp MAE 1.35（vs M611 triple-TTA live 5/20=0.25、审计中位 3 px、297 键、455.8s；离线 triple 0.556 px）。本步 live 纯前馈验证同一主配置（不按 GIMP 选其他 post-hoc 配置）：
> - `experiments/computer_use/m617_gimp_five_seed_ensemble_live.py`（基于 m611）：fresh GIMP seed60 XCF 20 任务（eval-only 不调参）；每任务：初始截图 + target_template → 冻结 M550 检测器得 c_cur,c_tgt；通用 k=5/10 稳健探测得 px_per_key（M565 协议，仅截图、无 headless oracle 在环内）；加载 5 个 checkpoint（M574 seed0、m609 seed1/2、m615 seed3/4）对探测后当前截图+target_template 各做 plain+翻转 TTA（0.5*(f(x)−f(flip(x)))）平均得 d_pred；`keys = clamp(round(d_pred*392/px_per_key), ±30)`；一次性按方向键 → Ctrl+S → 截图重测（纯前馈，无多轮反馈修正/失败不重试）；成功判据=尺度不变 `|c_cur−c_tgt| ≤ 1.0*px_per_key/392`（≤1 键；同时报 ≤0.5 键）；结束 read_offsets 仅审计 XCF 误差 px；记录 success/20、≤0.5 键、审计误差中位/max、px_per_key、pred_keys/总键、耗时、残留 pid、QGIS canonical；
> - 对照 M611 triple-TTA live（5/20=0.25、≤0.5 键 4/20、审计中位 3/max 6 px、297 键、455.8s）与离线 five 7/20=0.35；**判定 617-live-ok = 20 任务全部执行并保存 JSON/MD（成功/失败如实）**；kill criteria：成功 <5/20 → 记录边界不调参；0 训练/0 采集；桌面已探测 OK、无残留、QGIS canonical ok；仅清理自有 GIMP pid；新 scratch `m617_live_xcf`/`m617_shots`。
> `moves:` H' 端到端 live：主配置 five-seed 翻转等变集成 GIMP 留出 20 任务纯前馈评估（0 采集/0 训练）。
> `expected_delta:` m617 JSON + M617_RESULTS.md：live 成功/20（≤1 键、≤0.5 键）、审计 XCF 误差、pred_keys/px_per_key/耗时/环境；对照 M611 5/20 与离线 five 7/20；判定 617-live-ok；GOAL v3.35；changelog v3.62；0 训练/0 采集。
> `stop_rule:` ≤30 分钟 live；0 训练、0 采集；仅自有 GIMP pid 清理；恢复/核验 QGIS canonical；不重训 Florence；反馈仅截图+冻结 M550 检测器，headless XCF read 仅结束审计；GIMP 仅评估不调参；中断保存部分 JSON；桌面需可用。

## 1. 判定（锁定）
- **617-live-ok**：20/20 任务执行并保存 JSON/MD（成功/失败如实）；
- **partial**：部分执行；**fail**：无法执行。

## 2. 边界
- 学习策略 live 端到端评估（0 训练/0 采集）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 或任意界面已解。
