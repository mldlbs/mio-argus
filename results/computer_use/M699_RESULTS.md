# M699 结果：离线通用 OCR（RapidOCR）全屏文字框定位评估 **699-ok（blocking-instrument，0 训练/0 采集）**——RapidOCR 离线可用（加载 0.67s、3.06s/屏、45.5 框/屏）；holdout SumatraPDF 全屏 top1 **5/111=4.50%**（覆盖 100/111=90.1%，conditional 5.0%；oracle 5–6/111；M691 滑窗 2/111=1.80%，M687 crop-oracle 42/333=12.61%）；train sanity strict 覆盖仅 13/351=3.70%（conditional 命中 84.6%）、loose 覆盖 89/351=25.36%（top1 19/351=5.41%）→ 小字体中文召回不足；并发现 open_dialog 的 96/111 标注为 UIA 重复标签假象（同一文本 24 份网格框）

> 日期：2026-12-29（M698 crop 平台 + M691 滑窗 1.8% → 评估 H' 允许的 generic OCR 输入可行性；预注册 `M699_PREREG.md`）
> 成本：**0 训练/0 采集**；评估 44.2s（CPU，14 屏去重 OCR 缓存）；模型为通用 OCR 引擎 `rapidocr_onnxruntime`（ch_PP-OCRv4_det 4.75MB + rec 10.86MB + cls 0.59MB = 16.2MB；外部 generic OCR 输入，非学习策略参数）。

## 1. 设置（`experiments/computer_use/m699_rapidocr_fullscreen_eval.py` → `results/computer_use/m699_rapidocr_fullscreen_eval.json`）
- 离线加载 `RapidOCR()`（0.67s）；探针 1 屏 9 框 2.96s；14 屏评估均 3.06s/屏、45.5 框/屏。
- 屏幕与 M691 相同：holdout SumatraPDF 6 屏（M679+M683+M686，旧 vocab80 匹配 111 标注）+ train sanity 8 屏（Calc/Writer 各 4，351 标注）。
- 匹配：norm_label 规范化；**strict** = 去空白大小写不敏感相等；**loose** = strict 或互相子串；top1 = OCR 置信度最高框中心；oracle = 任一匹配框中心落入 GT 框；报告 coverage、conditional hit、overall top1-in-box、chance、标签分布。

## 2. 结果
| 评估 | strict | loose | 对照 |
|---|---:|---:|---|
| **holdout SumatraPDF 111（覆盖）** | 100/111 = **0.9009** | 100/111 = 0.9009 | — |
| **holdout top1-in-box** | **5/111 = 0.0450**（conditional 5/100=5.0%） | **5/111 = 0.0450**（conditional 5.0%） | M691 滑窗 raw_max 2/111=0.0180（OCR 2.5×）；M687 crop-oracle 42/333=0.1261；chance 0.0007865（57×） |
| holdout oracle / conditional | 5/111=0.0450（5.0%） | 6/111=0.0541（6.0%） | 命中词：名称1/修改日期1/类型1/大小1/图库1 |
| **train sanity 351（覆盖）** | **13/351 = 0.0370** | **89/351 = 0.2536** | — |
| **train top1-in-box** | 11/351 = 0.0313（conditional **11/13=0.8462**） | 19/351 = 0.0541（conditional 19/89=0.2135） | M691 滑窗 261/351=0.7436；chance 0.0003944 |
| train oracle | 11/351=0.0313 | 23/351=0.0655（conditional 0.2584） | strict 命中：A1 6/打开2/帮助2/根据选中内容新建样式1 |

## 3. 关键发现
1. **OCR 离线可行且快**：RapidOCR 0.67s 加载、3.06s/屏、45.5 框/屏；对 holdout 对话框列头等高覆盖（90.1%）。但 2560×1440 下小字体中文 UI 标签召回低（train strict 3.7%、loose 25.4%），而 strict 命中时 conditional 准确率 84.6%（11/13）→ 瓶颈是**检测/识别召回**，不是匹配；需上采样/分块 OCR 预处理。
2. **Holdout 标注存在 UIA 重复标签假象（重要数据质量问题）**：open_dialog 111 标注中 **96/111=86.5%** 是 4 个列头标签各重复 24 份（名称/修改日期/类型/大小，rect x=204/440/584/704, y=152+21k），而 OCR 在屏幕上只识别到每个列头一次（真实文件行文字是文件名/日期/类型/大小值）。全屏文本匹配只能点中 24 个同文本 GT 框中的 1 个（top1 1/24=4.2% 结构上限），oracle 亦受同样的“匹配框只有一个真列头”影响（5–6/111）。这质疑历史 crop 评测（M687/M694/M698 等 legacy 111 标注/333 裁剪）的 GT 质量：96/111 标注框实际是重复列头文本的行单元格框，需要去重审计并报告去重后指标。
3. OCR 全屏 4.5% > M691 滑窗 1.8%（2.5×）但远低于 crop-oracle 12.6%，且主要受重复标注结构与召回限制；不宣称通用 GUI 已解或 10¹⁰。

## 4. 下一步（M700，blocking-instrument；0 训练/0 采集）
- **OCR 召回预处理 + GT 去重审计**：
  1. 对同 14 屏测试 RapidOCR 预处理：native（M699 基线）/ 1.5× 上采样 / 2× 上采样 / 2×2 分块（每块 1280×720 放大 1.5×~2×，合并框与文本），比较每屏耗时、框数、train sanity strict/loose coverage 与 conditional top1、holdout coverage/top1（同时报全体 111 与去重后唯一标注子集）。
  2. GT 去重审计：统计各数据集（M679–M699）每屏 exact (text,role) 重复与同文本多框占比，列出 open_dialog 等重复重灾区；构建 **dedup eval annotation set**（每屏同一文本仅保留首个/或在评测中去掉重复文本的多重标注，同时报告保留全部 vs 去重后 legacy crop 评测口径——仅评估，不改动原数据集；若需重评 M687 crop 模型则用冻结模型 0 训练）。
  3. 判定：`700-ok` = 预处理 sweep + 去重审计 + JSON/MD + check_status_numbers；若 2×/分块把 train strict coverage 提到 ≥60% 且 conditional ≥70% → 下一步构建 OCR 候选框+学习/规则排序全屏 grounding 及闭环 live 试点。

## 5. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M699：离线 RapidOCR 全屏定位评估 **699-ok**（blocking-instrument 0 训练/0 采集 44.2s；holdout SumatraPDF 111 top1 5/111=4.50% 覆盖 90.1% vs M691 滑窗 1.8%；train strict 覆盖 3.7%/conditional 84.6%、loose 覆盖 25.4%；发现 open_dialog 96/111 标注为 24×重复列头 UIA 假象；下一步 M700 OCR 上采样/分块召回 + GT 去重审计） |
