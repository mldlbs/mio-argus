# M562 预注册（H' Phase-2 选项 C：GIMP 留出 20 任务 live 通用视觉伺服评估——冻结 M550 检测器 + 一键探测 + 多轮闭环；反馈环仅截图；0 训练/0 采集）

> 日期：2026-12-24（今日训练 6.36/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**，仅 live 评测；墙钟 ≤30 分钟）
> 背景：M561 离线模拟显示冻结 M550 检测器 + 模拟一键探测 px/key + 视觉伺服在 GIMP 留出 20 任务 dose exact 1.00/MAE 0.00（模拟单轮 clamp 下 sim_success 0.85，未过项均需 >15 键）。本步在 GIMP 留出 20 任务上做 **live 闭环**：`experiments/computer_use/m562_gimp_generic_visual_servoing_live.py`，每次重新生成 fresh XCF（seed60 任务同 M551；仅在 scratch）→ GUI 打开（复用 m551 setup_gimp：窗口/对话框/focus/red 检测）→ 反馈环**只用 392×248 截图 + 冻结 M550 检测器（忽略贴边饱和连通块，tol=0.004）**：c_cur=当前对象中心，c_tgt=目标模板 screenshot 的对象中心；若 |c_cur−c_tgt|≤0.004 成功；否则按方向键 1 键探测→截图→c_after→px_per_key=|c_after−c_cur|*392/探测键数（若测得 0 则同方向再按 1 键重试一次，用 2 键位移/2）；剩余键数=clamp(round((c_tgt−c_after)*392/px_per_key), −15, 15) → 按方向键→Ctrl+S 等待→截图重测；最多 8 轮；成功=通用检测器中心匹配 ≤0.004（**反馈环禁止使用 headless XCF read/oracle**；结束时 read_offsets 仅审计对照）；记录每轮 c/px_per_key/键数、总成功/20、轮数、耗时、残留 pid、QGIS canonical；**判定 562-live-ok = 20 任务全部执行并保存 JSON（成功/失败如实记录）**；0 训练/0 采集；≤30 分钟 live。
> `moves:` H' Phase-2 选项 C：GIMP 留出 20 任务 live 通用视觉反馈控制器评估（0 采集/0 训练，反馈仅截图+通用检测/差分）。
> `expected_delta:` live 成功/20（对照 M555 小策略离线 exact 0.10、M557 VLM 0.05、M561 模拟 dose exact 1.0/sim_success 0.85）+ 轮数/px_per_key/耗时/审计 x；m562 JSON + M562_RESULTS；changelog v3.07；GOAL v2.79；**判定 562-live-ok**；0 训练/0 采集。
> `stop_rule:` ≤30 分钟 live；0 训练/0 采集；临时/scratch 仅 `artifacts/computer_use/m5v/`；仅终止自有 GIMP pid；QGIS canonical 恢复/核验；不重训 Florence；GIMP 仅冻结评估不调参；反馈环不得使用 headless XCF read/oracle；中断保存部分 JSON。

## 1. 判定（锁定）
- **562-live-ok**：20/20 任务执行并保存 JSON（成功/失败如实）；
- **partial**：部分；**fail**：无法执行。

## 2. 边界
- live 评估（0 训练/0 采集）；GIMP 留出冻结评估未调参；手工视觉伺服非 10⁷–10⁸ 学习策略；单模板 Task A/高饱和对象；px_per_key 一键探测可能受检测噪声影响（如实记录）；不宣称 H' 或任意界面已解。
