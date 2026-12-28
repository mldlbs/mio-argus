# M702 结果：crop v11 去重 GT 重训 **702-ok（负结果：legacy 10.21%，唯一标签 16.67% 明显低于 M687 41.67%；M687 仍最佳）**——按屏 dedup-first 去掉 393/2009（19.6%）UIA 重复训练标注后 train dedup sanity 升到 86.92%，但 honest holdout dedup_first 13/51=25.49%（M687 33.33%）、unique 6/36=16.67%（M687 41.67%）、dup 28/297=9.43%（≈M687 9.09%）；1 训练 251.1s（4.18min）、0 采集

> 日期：2026-12-29（M700 发现 17.39% 重复 GT 标注、M687 unique 41.67% vs dup 9.09%；本步按屏 dedup-first 重训并诚实拆分评估；预注册 `M702_PREREG.md`）
> 成本：**1 次训练**（train 251.1s=4.18min；eval 3.4s；总 259.1s=4.32min）；0 采集；模型 `GuiGroundV5(80)` 197,360 参数；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m702_crop_v11_dedup.pt`（gitignored）。

## 1. 设置（`experiments/computer_use/m702_crop_v11_dedup.py` → `results/computer_use/m702_crop_v11_dedup.json`）
- 数据：合并 97 截图，旧中文 vocab80 固定 V=80；holdout {sumatrapdf,firefox,explorer,obsidian,freecad}（old80 匹配 118：SumatraPDF 117/Obsidian 1）；train_all 2009 标注按屏 **dedup-first** 去重（同屏同 norm_label 保留首次）→ 去掉 **393 条（19.6%）** UIA 网格重复副本，**train_dedup=1616**（VLC 169、Writer 865、Calc 469、NPP 4、Impress 56、Draw 53）。
- 模型/训练同 M687：`GuiGroundV5(80)` 197,360 参数；35 epochs、≤1400 标注/epoch、batch32、Adam lr1e-3、seed0、温和增强；BCE 0.01845（明显低于 M687 0.02906，去噪后更易拟合）。
- 评估：(a) legacy M687 holdout 111 标注/333 裁剪（完全同协议）按重复/唯一标签拆分；(b) 旧词表 holdout SumatraPDF 全匹配按屏 dedup-first（23 标注/69 裁剪）；(c) train dedup sanity 400 标注/1200 裁剪。

## 2. 结果
| 评估 | M702 v11 dedup（1616 train） | M687 v5（1876 train） |
|---|---:|---:|
| **legacy holdout SumatraPDF 333 裁剪总体** | **34/333 = 0.1021**（随机 0.019662，5.19×） | **42/333=0.1261**（最佳） |
| 重复标签标注 | 28/297 = 0.0943 | 27/297 = 0.0909 |
| **唯一标签标注** | **6/36 = 0.1667** | **15/36 = 0.4167** |
| dedup_first | 13/51 = 0.2549 | 17/51 = 0.3333 |
| non_first | 21/282 = 0.0745 | 25/282 = 0.0887 |
| 按词（命中/裁剪） | 名称 9/72、类型 9/72、修改日期 6/72、打开 4/24、帮助 3/3、图库 3/3、大小 0/72、打印 0/15 | 修改日期 13/72、打开 16/24、名称 7/72、帮助 3/3、类型 2/72、大小 1/72、图库 0/3、打印 0/15 |
| **旧词表 SumatraPDF dedup-first 69 裁剪** | **14/69 = 0.2029**（随机 0.007724，26.3×；帮助3/打开3/图库3/名称2/类型2/修改日期1） | — |
| **train dedup sanity 1200 裁剪** | **1043/1200 = 0.8692**（Calc 319/363=0.879、Draw 27/30=0.9、Impress 20/24=0.833、Writer 585/678=0.863、NPP 0/6、VLC 92/99=0.929） | — |
- 结论：① 去重训练把训练拟合推高（86.92%，BCE 0.01845），并在重复列头词（名称/类型/图库/帮助）上略有改善（9/9/3/3 vs M687 7/2/0/3），但**唯一标签整体与 overall 明显下降**（unique 6/36=16.7% vs 41.7%；打开暴跌 16/24→4/24；修改日期 13→6；大小 1→0）→ **去重训练无法提升诚实 holdout，M687 仍是 crop 最佳**；② 结合 M687–M702：crop 学习器在 97 截图/197k 从小规模数据上已到平台，且 legacy 指标受 86.5% 重复 GT 污染；OCR 路线（M699–M701）召回不足已记录边界；**按 stop_rule 转向 live UIA/闭环通用 GUI 路线**。
- 诚实边界：holdout 仅 SumatraPDF 111 标注（唯一标签仅 12 条/36 裁剪）；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M703，0 训练；live 桌面评估；需已解锁桌面）
- **非画布通用 GUI live 闭环扩展（新应用/新任务族，冻结 M220 7.7k UIA 排序器 + 通用 UIA/窗口/像素/文件/标题反馈；0 训练/1 采集级 live 会话）**：
  1. **LibreOffice Impress**（新应用，M696 UIA 可读 119 控件）：启动临时 profile → 新建 Impress 文档 → 输入文本 `M703_OK` → Ctrl+S 保存为临时 `.odp` → 验证 content.xml 含 M703_OK；3 trials，要求恢复/关闭临时文件。
  2. **Firefox 设置页**（新状态，M696 UIA 58 控件）：本地 HTML 表单扩展或 about:preferences 搜索框输入关键字→UIA 验证出现预期选项/清除；或沿用本地 HTML 表单（已 M674 8/9 路径）→ 改为 Preferences 搜索框任务更贴近真实应用；3 trials。
  3. **VS Code 命令面板**（新任务族，UIA 90–114 控件）：Ctrl+Shift+P → 输入 "Toggle Word Wrap" / "Save As" 等命令 → 验证状态（设置/文件对话框/编辑器行为）→ 取消并严格恢复（用通用 UIA 稳定等待解决 M675 异步 Chat/Copilot 残留）；3 trials。
  - 通用反馈：UIA 差异/像素 diff/文件内容/标题；失败诊断记录；仅自己启动进程/临时 profile 清理；不触碰 explorer.exe/GIMP/QGIS；预注册判据（每任务 ≥2/3 且恢复 3/3 为通道成功）。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M702：crop v11 去重 GT 重训 **702-ok（负结果）**（train 1616 去重 393/2009；legacy 34/333=10.21% vs M687 12.61%；unique 6/36=16.67% vs 41.67%；dedup_first 13/51=25.49% vs 33.33%；SumatraPDF dedup 14/69=20.29%；train dedup 1043/1200=86.92%；251.1s=4.18min 1 训练 0 采集；M687 仍最佳，下一步 M703 live UIA/闭环新应用任务） |
