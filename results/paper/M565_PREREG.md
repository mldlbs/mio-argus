# M565 预注册（H' Phase-2 选项 C：GIMP 留出 20 任务 live 稳健探测 + 尺度不变判据通用视觉伺服——k=5/10 探测，成功 ≤1.0×px_per_key/392；0 训练/0 采集）

> 日期：2026-12-24（今日训练 6.36/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**，仅 live 评测；墙钟 ≤30 分钟）
> 背景：M562 live 通用伺服在固定 tol=0.004 得 20/20 但审计误差中位 5.5 px（严格≤1 px 仅 2/20）、1 键探测噪声大（px/key 0.0085–0.4704 vs 真~0.211）；M564 设计尺度不变成功判据（≤1.0×px_per_key/392 即 ≤1 键）与稳健 k=5→10 探测。本步 `experiments/computer_use/m565_gimp_robust_visual_servoing_live.py` 在 GIMP 留出 20 任务 live 复测：fresh XCF；反馈环仅截图+冻结 M550 检测器+通用探测/按键（无 headless XCF read 作反馈，仅结束审计）；若初始 |c_tgt−c_cur|≤...（先探测确定 px_per_key）：向目标方向按 5 键→测 d5，若 d5<0.6 图像像素再按 5 键测累计 d10→px_per_key=d10/10，否则 d5/5；成功判据 `|c_cur−c_tgt| ≤ 1.0*px_per_key/392`（同时报告 ≤0.5×）；每轮剩余键数=clamp(round((c_tgt−c_cur)*392/px_per_key), ±15)，最多 8 轮；记录 success/20、≤0.5 键数、审计 XCF 误差 px、px_per_key/探测稳定性、轮数、耗时、残留/QGIS canonical；**判定 565-live-ok = 20 任务全部执行并保存 JSON（成功/失败如实）**；0 训练/0 采集；GIMP 仅冻结评估不调参。
> `moves:` H' Phase-2 选项 C：GIMP 留出 20 任务 live 稳健探测 + 尺度不变成功判据评估（0 采集/0 训练）。
> `expected_delta:` live success/20（≤1 键尺度不变判据；对照 M562 回顾 2/20）、≤0.5 键数、审计 px 误差、px_per_key 探测分布/稳定性、轮数/耗时；m565 JSON + M565_RESULTS；changelog v3.10；GOAL v2.82；**判定 565-live-ok**；0 训练/0 采集。
> `stop_rule:` ≤30 分钟 live；0 训练/0 采集；临时/scratch 仅 `artifacts/computer_use/m5v/`；仅终止自有 GIMP pid；QGIS canonical 恢复/核验；不重训 Florence；GIMP 仅冻结评估不调参；反馈环不得使用 headless XCF read/oracle；中断保存部分 JSON。

## 1. 判定（锁定）
- **565-live-ok**：20/20 任务执行并保存 JSON（成功/失败如实）；
- **partial**：部分；**fail**：无法执行。

## 2. 边界
- live 评估（0 训练/0 采集）；GIMP 留出冻结评估不调参；手工视觉伺服非 10⁷–10⁸ 学习策略；单模板 Task A/高饱和对象；若 live 成功 <10/20 或探测不稳定 >30% 按 M564 kill criteria 记录边界；不宣称 H' 或任意界面已解。
