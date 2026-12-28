# M698 结果：crop v10 控制变量消融（旧中文 vocab80 固定 V=80 + 97 截图新匹配数据 2009 train） **698-ok（略低于 M687，但与 M697 相比大幅恢复）**——legacy holdout SumatraPDF **38/333=11.41%**（M687 42/333=12.61%，−9.5% rel/4 hits，噪声内）；旧词表 SumatraPDF 全匹配 42/351=11.97%；train sanity 901/1200=75.08%（≈M687 75.58%）；1 训练 251.4s（4.19min）、0 采集

> 日期：2026-12-29（M697 将数据 77→97 与词表 80→160 同时变化，legacy holdout 12.61%→6.91%；本步固定 V=80 旧词表 + 新数据做控制变量消融；预注册 `M698_PREREG.md`；698-ok = 训练+评估+JSON/MD+check_status_numbers）
> 成本：**1 次训练**（train 251.4s=4.19min；eval 4.1s；总 260.0s=4.33min）；0 采集；模型 `GuiGroundV5(80)` 197,360 参数（<10⁸）；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m698_crop_v10.pt`（gitignored）。

## 1. 设置（`experiments/computer_use/m698_crop_v10_oldvocab97.py` → `results/computer_use/m698_crop_v10.json`）
- 数据：合并 97 截图（M679+M683+M685+M686+M696），词表固定 M687 checkpoint 旧中文 **vocab80**（V=80，索引不变）；Holdout={sumatrapdf, firefox, explorer, obsidian, freecad}；匹配 **2127**：
  - train **2009**：Writer 1040、Calc 613、VLC 227、Impress 62、Draw 57、NPP 10（VS Code/Firefox 英文 0 匹配自然不入）；
  - holdout **118**：SumatraPDF 117（旧 111+M696 新 6）、Obsidian 1（Firefox 0）。
- 模型/训练同 M687：`GuiGroundV5(80)` 197,360 参数；35 epochs、每 epoch ≤1400 标注随机偏移+温和增强（scale 0.9–1.1/亮度对比/噪声/模糊）、batch32、Adam lr1e-3、seed0；BCE 0.02789（M687 0.02906）。
- 评估：(a) legacy 旧 4 数据集 holdout SumatraPDF 111 标注/333 裁剪（RandomState(29)，与 M687 完全同裁剪）；(b) 旧词表 holdout SumatraPDF 全匹配 117 标注/351 裁剪；(c) train sanity 400 标注/1200 裁剪。

## 2. 结果
| 评估 | M698 v10（97 截图, V=80, 2009 train） | M697 v9（97 截图, V=160, 2937 train） | M687 v5（77 截图, V=80, 1876 train） |
|---|---:|---:|---:|
| **legacy holdout SumatraPDF 333 裁剪** | **38/333 = 0.1141**（随机 0.019662，5.80×） | 23/333=0.0691 | **42/333=0.1261**（最佳） |
| 命中词（legacy） | 打开17、修改日期7、大小3、名称6、类型2、帮助3 | 名称6/修改日期5/打开4/类型4/帮助3/大小1 | 打开16/修改日期13/名称7/帮助3/类型2/大小1 |
| **旧词表 holdout SumatraPDF 351 裁剪** | **42/351 = 0.1197**（随机 0.018907，6.33×；命中打开25） | 21/375=0.0560（V=160） | — |
| **train sanity 1200 裁剪** | **901/1200 = 0.7508**（Calc 268/384=0.698、Draw 23/24=0.958、Impress 15/15=1.0、Writer 522/651=0.802、NPP 0/3、VLC 73/123=0.594） | 863/1200=0.7192 | 907/1200=0.7558 |
- 结论：① 固定旧 V=80 词表后，legacy holdout 从 M697 的 6.91% 恢复到 **11.41%**（新数据 351 裁剪 11.97%）、train sanity 恢复到 75.08% → 证实 **M697 的大幅下滑主因是词表翻倍到 160 的稀释/噪声标签（英文+`?`/`＋`/`▼`/`✕`/new 1 等），而非新数据本身**；② 但仅加 133 条新中文匹配标注（2009 vs 1876）仍略低于 M687 12.61%（38 vs 42 hits，−9.5% rel，小样本噪声内），尚未突破 crop 定位平台；③ 连续负结果（容量/正则/增强/Web 合成/冻结与微调预训练/多语言词表/数据+26%）表明：**197k 从零视觉 crop 学习器 + 当前小规模真实数据在 crop-oracle 口径下已到平台（~12%）**；换路方向 → 利用**离线通用 OCR**（H' 允许 generic OCR 输入；系统 python 已有 `rapidocr_onnxruntime`）提供全屏文字候选框，检验全屏 instruction-conditioned 定位能否从 M691 滑窗的 1.8% 提升到可用水平，或与学习排序器结合。
- 诚实边界：legacy 333 裁剪来自 SumatraPDF 111 标注（单 holdout 应用）；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M699，blocking-instrument；0 训练/0 采集）
- **离线通用 OCR 全屏定位可行性评估**：
  1. 探针：系统 python `rapidocr_onnxruntime` 离线识别一张真实 2560×1440 截图（记录检测框数、识别文本样例、耗时、模型参数/文件大小）；确认离线可用。
  2. 在 holdout SumatraPDF 6 张屏幕（111 旧词表匹配标注）+ train sanity 8 张屏幕（351 标注）上运行 RapidOCR：对每标注，按规范化文本匹配 OCR 候选框（exact norm_label / 去空格 / 子串 / 大小写不敏感），取匹配框中心作为点击；计算 full-screen top1-in-box（标注级：有匹配则命中其框，否则 miss；报告 coverage=有匹配标注比例、conditional accuracy=匹配中命中率、overall），对比 M691 滑窗 raw_max holdout 2/111=1.80%、train 261/351=74.36%，以及随机面积下界；并记录每屏 OCR 耗时/候选数。
  3. 判定：`699-ok` = OCR 离线探针 + 上述屏幕全屏定位评估 + JSON/MD + check_status_numbers；若 holdout overall 显著高于 1.8%（如 ≥10%）且耗时合理 → 下一步构建 OCR 候选框 + 学习排序/反馈闭环全屏策略（≤10⁸ 学习部分）；若低则记录负边界并分析 OCR 漏检/中文识别问题（如缩放预处理）。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M698：crop v10 消融（旧 V=80+97 截图 2009 train） **698-ok**（legacy holdout 38/333=11.41% vs M697 6.91%/M687 12.61%；新数据 SumatraPDF 42/351=11.97%；train 901/1200=75.08%；251.4s=4.19min 1 训练 0 采集；证明 M697 下滑主因是词表稀释；下一步 M699 离线 RapidOCR 通用 OCR 全屏定位评估） |
