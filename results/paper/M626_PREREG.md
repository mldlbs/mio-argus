# M626 预注册（H' five_12345 TTA 纯学习两轮迭代闭环 live：同一更强冻结集成策略重截图预测残差第 2 轮；GIMP 留出 20 任务；0 训练/0 采集；~8 分钟 live）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 1 cap null；本步 **0 训练、0 采集**，1 次 live 评测；墙钟 ≤30 分钟；距 last_run 29 分钟）
> 背景：M624 在全新独立 GIMP seed61 留出上确认 **five_12345 TTA（seeds1–5，5×13.7M=68.5M）复现最佳**：视觉 0.263 px/键 1.224/≤1 键 0.50（10/20）/clamp hit1 0.85/MAE 0.50；M619 用 five_01234 TTA 两轮纯学习闭环 live 为 ≤1 键 8/20=0.40、审计中位 2/max 3 px、282 键、467.5s；本步测试 five_12345 TTA 在 live 两轮闭环上是否进一步改善（仍远低于 M565 手工 18/20=0.90）。
> - `experiments/computer_use/m626_gimp_five12345_iterative_learned_live.py`（基于 m619，仅替换 ensemble 为 seeds1–5：CKPT1/CKPT2/CKPT3/CKPT4/CKPT5，5×13.7M=68.5M <1e8；其余协议完全同 M619）：fresh GIMP seed60 XCF 20 任务（eval-only 不调参）；每任务：初始截图+target_template → 冻结 M550 检测器 → 通用 k=5/10 探测 px_per_key（仅截图）；**Pass1**：five_12345 TTA 预测 d1 → `keys1=clamp(round(d1*392/pkk), ±30)` 按键 → Ctrl+S → 截图重测；若未达 `|c_cur−c_tgt| ≤ 1.0*pkk/392`，**Pass2**：同一 five_12345 TTA 由新截图+target_template 预测残差 d2 → `keys2=clamp(round(d2*392/pkk), ±15)` 按键 → Ctrl+S → 截图；最多 2 轮学习动作，**无手工通用反馈 round 规则/无 headless oracle 在环内**；结束 read_offsets 仅审计；记录 success/20、≤0.5 键、审计误差中位/max、≤1 px、pass2 使用、两轮 d_pred/keys、总键、px_per_key、耗时、残留/QGIS；
> - 对照 M619 five_01234 live（8/20=0.40、≤0.5 键 8/20、审计中位 2/max 3 px、≤1 px 8/20、282 键、467.5s）与 seed61 离线 five_12345 0.50；**判定 626-live-ok = 20 任务全部执行并保存 JSON/MD（成功/失败如实）**；kill criteria：成功 <5/20 或比 M619 更差 → 记录边界不调参；0 训练/0 采集；桌面已探测 OK、无残留、QGIS canonical ok；仅清理自有 GIMP pid；新 scratch `m626_live_xcf`/`m626_shots`。
> `moves:` H' 纯学习控制器 live 验证：冻结 five_12345 翻转等变集成+TTA（68.5M）两轮迭代学习闭环 GIMP 留出 20 任务（0 采集/0 训练）。
> `expected_delta:` m626 JSON + M626_RESULTS.md：two-pass live 成功/20（≤1 键、≤0.5 键）、审计误差、两轮 d_pred/keys/总键/耗时；对照 M619 8/20/中位 2 max 3 px/282 键/467.5s 与 seed61 离线 five_12345 0.50；判定 626-live-ok；GOAL v3.44；changelog v3.71；0 训练/0 采集。
> `stop_rule:` ≤30 分钟 live；0 训练、0 采集；仅自有 GIMP pid 清理；恢复/核验 QGIS canonical；不重训 Florence；反馈仅截图+冻结 M550 检测器，headless XCF read 仅结束审计；GIMP 仅评估不调参；中断保存部分 JSON；桌面需可用。

## 1. 判定（锁定）
- **626-live-ok**：20/20 任务执行并保存 JSON/MD（成功/失败如实）；
- **partial**：部分执行；**fail**：无法执行。

## 2. 边界
- 纯学习两轮迭代闭环（five_12345 为离线评估后选出的组合，已在此预注册冻结）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 或任意界面已解。
