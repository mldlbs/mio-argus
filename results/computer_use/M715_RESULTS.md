# M715 结果：冻结 M687 全屏滑窗定位在 M696 20 张新截图零样本评估 **715-ok（blocking-instrument；0 训练/0 采集，7.7s）**——**总体 75/140=53.57%**（chance 0.0003852，139× chance；unique 70/115=60.87%，dup 5/25=20.00%）；按 app：VLC 8/9=88.89%、Draw 33/57=57.89%、Impress 34/62=54.84%、NPP 0/5、Sumatra 新状态 0/6、Obsidian 0/1；对比 M691 legacy holdout 2/111=1.80% 与 M714 同屏 crop-oracle 75.00%

> 日期：2026-12-29（M714 零样本 crop 75% 后测量全屏 2560×1440 滑窗保持度；预注册 `M715_PREREG.md`；复用 M691 协议：512×288 窗、stride 128×96、221 窗/屏、raw_logit max 聚合、全局 argmax）
> 成本：0 训练/0 采集；离线 eval 7.7s（12 张有匹配标注屏幕，每屏 0.55–0.80s）。

## 1. 结果（`experiments/computer_use/m715_fullscreen_sliding_m696.py` → `results/computer_use/m715_fullscreen_sliding_m696.json`）
| 子集 | 命中 | 命中率 | chance area | 相对 chance |
|---|---:|---:|---:|---:|
| **总体（140 标注；12 屏有旧词表匹配）** | **75/140** | **0.5357** | 0.0003852 | 139× |
| **unique 标签标注（115）** | 70/115 | **0.6087** | 0.0003696 | 165× |
| duplicate 标签标注（25） | 5/25 | 0.2000 | 0.0004566 | 44× |
| Impress（新应用，零样本） | 34/62 | 0.5484 | — | — |
| Draw（新应用，零样本） | 33/57 | 0.5789 | — | — |
| VLC（新状态） | 8/9 | 0.8889 | — | — |
| NPP（新对话框状态） | 0/5 | 0.0000 | — | — |
| SumatraPDF（holdout 新状态） | 0/6 | 0.0000 | — | — |
| Obsidian | 0/1 | 0.0000 | — | — |
- 屏幕：Impress main 17/28、menu_insert 17/34；Draw main 15/24、properties 1/2、menu_insert 17/31；VLC main 8/9；NPP replace 0/2、prefs 0/3；Sumatra main/find/goto 各 0/2；Obsidian 0/1。命中词包括 样式/文件/编辑/插入/格式/工具/窗口/打开/帮助（各 4–5 次）、线条/图表/超链接/粘贴/图库/视图（各 3）等。
- 结论：① **M687（197k 参数、从未见过 M696 截图）全屏滑窗在 M696 新屏上总体 53.57%（unique 60.87%，139× chance）**——同视觉风格 LibreOffice 新应用 Impress/Draw 55–58%、VLC 新状态 88.9%，说明 screenshot-only 全屏定位对领域内新屏可迁移；② 先前 M691 legacy holdout 1.80% 是受 open_dialog 96/111 重复网格 GT 与 Sumatra 风格差异主导的悲观口径；③ **跨应用新风格仍失败**：NPP 新对话框 0/5、SumatraPDF 新状态 0/6、Obsidian 0/1（共 0/12）——全屏与 crop-oracle 都在这些风格上弱（crop NPP 20%/Sumatra 44%），且全屏更易被错误峰值压垮；④ 全屏 53.57% 仍低于 crop-oracle 75.00%（损失 ~21.4pp），重复标签子集 20% 持续偏低。
- 诚实边界：M696 仅 140/1050 标注匹配旧词表；12/20 屏有匹配；crop/全屏都是静态定位，不含动作闭环；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M716，blocking-instrument；0 训练/0 采集）
- **M696 全屏定位模型/协议消融**：同 12 屏 140 标注评估：① M698（97 屏 2009 train，含 M696 train-app 截图）与 M702（dedup 1616 train）全屏滑窗（对照 M687 53.57%，量化训练数据含新屏的收益与 M702 跨应用崩塌）；② M687 加密滑窗 stride 64×48（825 窗/屏，检验是否窗密度问题）；③ M687 其他聚合（per-cell 80 词 softmax prob_max、top2 margin_max，复用 M692）在全屏 M696 上的表现；④ 输出 JSON/MD；耗时预计 ≤120s（4 模型/变体×12 屏×~2–6s）；0 训练/0 采集；判据 `716-ok` = 评估+JSON/MD+check_status_numbers。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M715：冻结 M687 全屏滑窗 M696 新屏零样本 **715-ok**（7.7s 0 训练/0 采集；总体 75/140=53.57% unique 70/115=60.87% chance 139×；VLC 88.9%/Draw 57.9%/Impress 54.8%；NPP 0/5/Sumatra 0/6/Obsidian 0/1；对比 M691 legacy 1.80%、M714 crop-oracle 75.00%；下一步 M716 全屏模型/协议消融） |
