# M611 预注册（H' 端到端 live：M609 triple-TTA 学习策略在 GIMP 留出 20 任务纯前馈评估——通用 k=5/10 探测 px/key + 一次性预测按键 + 尺度不变 ≤1 键判据/审计；0 训练/0 采集）

> 日期：2026-12-25（今日训练 9 次/120.73 分钟，上限 600；采集 9、cap null；本步 **0 训练、0 采集**，1 次 live 评测；墙钟 ≤30 分钟）
> 背景：M609/M610 最佳学习策略（3×13.7M=41.1M 集成：M574 seed0 + m609 flip 增强 seed1/2；翻转 TTA）GIMP 留出离线视觉 0.556 px/键当量 2.686/≤1 键 0.40/clamp MAE 1.90（仍低于线程手工 M565 18/20=0.90）。本步做端到端 live 纯前馈验证：
> - `experiments/computer_use/m611_gimp_learned_ensemble_live.py`：fresh GIMP seed60 XCF 20 任务（m551 setup；eval-only 不调参）；每任务：初始截图 + target_template → 冻结 M550 边界忽略检测器得 c_cur,c_tgt；向目标方向通用 k=5 键探测（若 d5<0.6 图像像素再按 5 键测 d10）得 `px_per_key`（M565 协议，仅截图；无 headless oracle 在环内）；3 个 checkpoint 对探测后当前截图+target_template 各做 plain + 翻转 TTA（0.5*(f(x)−f(flip(x)))）后平均得 `d_pred`；`keys = clamp(round(d_pred*392/px_per_key), ±30)`；一次性按该方向键 → Ctrl+S → 截图重测 c_cur（**纯前馈，不做多轮反馈修正/失败不重试**）；成功判据=尺度不变 `|c_cur−c_tgt| ≤ 1.0*px_per_key/392`（≤1 键；同时报 ≤0.5 键）；结束 `read_offsets` 仅审计 XCF 误差 px（不用于反馈）；记录 success/20、≤0.5 键、审计误差中位/max、pred_keys/px_per_key/耗时/残留 pid/QGIS canonical；
> - **判定 611-live-ok = 20 任务全部执行并保存 JSON/MD（成功/失败如实）**；kill criteria：成功 <5/20 → 记录边界，不在 GIMP 调参；0 训练/0 采集；桌面会话已探测 OK、无残留、QGIS canonical ok；仅清理自有 GIMP pid；新 scratch 目录 `m611_live_xcf`/`m611_shots`。
> `moves:` H' 端到端 live：最佳学习 M609 triple-TTA 策略 GIMP 留出 20 任务纯前馈评估（0 采集/0 训练）。
> `expected_delta:` m611 JSON + M611_RESULTS.md：live 成功/20（≤1 键、≤0.5 键）、审计 XCF 误差、pred_keys/px_per_key/耗时/环境；对照离线 0.40 与 M565 手工 0.90；判定 611-live-ok；GOAL v3.29；changelog v3.56；0 训练/0 采集。
> `stop_rule:` ≤30 分钟 live；0 训练、0 采集；仅自有 GIMP pid 清理；恢复/核验 QGIS canonical；不重训 Florence；反馈仅截图 + 冻结 M550 检测器，headless XCF read 仅结束审计；GIMP 仅评估不调参；中断保存部分 JSON；桌面需可用。

## 1. 判定（锁定）
- **611-live-ok**：20/20 任务执行并保存 JSON/MD（成功/失败如实）；
- **partial**：部分执行；**fail**：无法执行。

## 2. 边界
- 学习策略 live 端到端评估（0 训练/0 采集）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；41.1M 集合仍 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 或任意界面已解。
