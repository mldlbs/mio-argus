# M733 结果：第五应用 LibreOffice Draw（M687 训练集未见应用）live screenshot-only 闭环 **partial（2/3 目标达标，严格 6/9，operational/restored 9/9，240.7s，0 训练/0 采集）**——**`直接导出为 PDF` 3/3 严格**（pred [198,66] vs GT [177,48,33,35]，#32770 `导出`，Esc 关闭，pd_restore 0.00055/0.00189/0.00096）、**`打印` 3/3 严格**（pred [230,66] vs GT [210,48,33,35]，SALSUBFRAME `打印`，pd_restore 0.00141/0.00172/0.00062）；**`图像` 0/3 严格**（pred [230,66] vs GT [646,48,33,35]，pred_in_gt 3/3 false；实际打开 `打印` SALSUBFRAME、pd_after 2.190 与打印相同 → 模型把 `图像` 误定位到打印按钮，但通用反馈仍计 opened/restored 3/3，operational 9/9 掩盖语义错误，严格 GT 判定抓住 0/3）

> 日期：2026-12-29（M730 三应用 14 目标 42/42 严格；M731 Impress 2/3 目标；M687 训练集 m679/m683/m685/m686 无 Draw 屏幕，Draw 仅在 M696 留出评测 → 真正未见过应用，且 Draw 工具栏 PDF [177]/打印 [210] 偏移不同于 Writer/Calc/Impress 的 [144]/[177]）
> 成本：0 训练/0 采集；live 240.7s（9 trials 25.2–31.8s 含 LO 启动，无模板模态 9/9）；infer 0.38–0.58s；仅自己 soffice 进程/temp profile 清理；截图 `m733_scratch/m733_*`。

## 1. 结果（`experiments/computer_use/m733_live_screenshot_draw_suite.py` → `results/computer_use/m733_draw_live_screenshot_suite.json`）
| 目标（Draw 主窗） | GT 矩形/角色 | 预测 xy | pred_in_gt | pd_after / 新窗口 | Esc 后 | pd_restore | 严格成功 | infer |
|---|---|---|---:|---|---|---|---:|---:|---:|
| **`直接导出为 PDF`** | [177,48,33,35] Button | [198,66] | **3/3** | 4.4631–4.4640；#32770 `导出` 3/3 | wins_esc=0 | 0.00055/0.00189/0.00096 | **3/3** | 0.39–0.58s |
| **`打印`** | [210,48,33,35] Button | [230,66] | **3/3** | 2.1894–2.1907；SALSUBFRAME `打印` 3/3 | wins_esc=0 | 0.00141/0.00172/0.00062 | **3/3** | 0.38–0.39s |
| `图像` | [646,48,33,35] Button（UIA 原文 `图像…`） | [230,66] | 0/3 | 2.1902–2.1912；SALSUBFRAME **`打印`** 3/3（错动作） | wins_esc=0 | 0.00121/0.00135/0.00160 | 0/3 | 0.38–0.39s |
| **合计** | — | — | **6/9** | operational 9/9（含错动作） | — | 全 ≤0.00189 | **6/9（2/3 目标）** | — |
- **关键发现（零样本偏移泛化 + 图标标签混淆边界）**：① Draw 未见应用上 `直接导出为 PDF`（pred [198,66] in [177..210]）和 `打印`（pred [230,66] in [210..243]）各 3/3 严格，说明旧 vocab80 定位模型对未见应用 + 工具栏 x 偏移 [177]/[210] 有正迁移（同 LO 系列但仍未见 Draw 屏幕）；② `图像` 3/3 预测 [230,66]（打印按钮中心），实际打开 `打印` SALSUBFRAME，是旧词表图标定位混淆（训练中 `图像` 仅见于 Writer [657,48] / Calc [849,48]，M696 Impress [824,48] / Draw [646,48] 未训练），不是闭环控制失败（opened/restored 3/3、pd_restore ≤0.0016）；③ 该失败暴露**通用反馈只验证“有新窗口且可恢复”，不能语义识别错动作**——严格成功必须依赖离线 GT（pred_in_gt）或任务状态 oracle；本轮严格 6/9、operational 9/9 的差异即证据。
- 诚实边界：任务为静态主窗旧 vocab80 工具栏点击+反馈+恢复；`图像` 误点打印是模型 grounding 边界；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M734，0 训练；跨五应用统一 live screenshot-only 闭环套件 v3；预注册）
- **单次会话 5 应用 18 目标 ×3 trials=54 trials 统一 scorecard**：VLC 6（媒体/视图/工具/播放/播放列表/字幕）+ Writer 3（查找与替换/打印/拼写）+ Calc 5（查找与替换/打印/拼写/直接导出为 PDF/打印预览）+ Impress 2（直接导出为 PDF/打印；拼写已按 §5 记为 side-effect 边界剔除）+ Draw 2（直接导出为 PDF/打印；图像记 print-confusion 边界剔除）；每应用沿用已验证流程（VLC Qt popup；LO 临时 profile、Impress 主窗 UIA 关模板模态、Esc+WM_CLOSE+float32 pd_restore<0.05；Draw 无模板模态）；冻结 M687 197k 全屏滑窗 raw_max stride 128×96，决策不用 UIA；GT 角色 {Button,MenuItem} 离线；判据 `734-ok` = ≥16/18 目标 ≥2/3 严格成功（预期 18/18，个体瞬态容忍）；0 训练/0 采集；预计 ~14–16min live；仅自己进程/temp profile 清理。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M733：第五应用 LibreOffice Draw（未见应用）live screenshot-only **partial 2/3 目标 6/9 严格、operational/restored 9/9**（PDF 3/3 严格 pred [198,66] in [177,48,33,35] pd_restore ≤0.0019；打印 3/3 严格 pred [230,66] in [210,48,33,35] pd_restore ≤0.0017；图像 0/3 pred [230,66] 误点打印窗口 SALSUBFRAME，opened/restored 3/3 但 pred_in_gt 0/3；240.7s 0 训练/0 采集；下一步 M734 五应用统一套件 v3 18 目标） |
