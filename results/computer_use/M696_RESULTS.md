# M696 结果：真实应用数据扩展 round 4 采集会话 **696-capture-ok**——20 新截图 / 1050 标注 / 8 应用（VS Code / Firefox 新应用首次成功 UIA 标注；LibreOffice Impress/Draw 新增；NPP/VLC/Sumatra 更多状态）；沿用旧 vocab80 匹配 140 条（Impress 62/Draw 57/VLC 9/Sumatra 6/NPP 5/Obsidian 1；VS Code/Firefox 因英文 UI 0 匹配）；采集 114.5s、0 训练、清理核对通过

> 日期：2026-12-29（M695 微调负结果后按 §5 换路到真实数据/应用覆盖；预注册 `M696_PREREG.md`；696-capture-ok = 桌面√ + ≥2 应用 + JSON/MD + 清理）
> 成本：**1 采集会话**（114.5s）；0 训练；桌面探测 OK（2560×1440）。

## 1. 采集结果（`experiments/computer_use/m696_real_collection_round4.py` → `results/computer_use/m696_real_dataset.json`，截图在 `artifacts/computer_use/m5v/noncanvas_ground/m696_screens/`）
| 应用 | 截图 | 标注 | 状态（控件数） |
|---|---:|---:|---|
| **vscode（新）** | 3 | 207 | main 3、command_palette 90、settings_ui 114（Save As 原生对话框未弹出） |
| **firefox（新）** | 2 | 129 | preferences_page 58、addons_page 71（应用菜单未捕获；UIA 英文控件成功） |
| **obsidian（holdout）** | 1 | 4 | main 4（`--force-renderer-accessibility` 仍近零，路线继续阻塞） |
| **libreoffice_impress（新）** | 2 | 233 | main 119、menu_insert 114 |
| **libreoffice_draw（新）** | 3 | 177 | main 67、properties_dialog 29、menu_insert 81 |
| **notepadpp** | 4 | 134 | main 21、replace_dialog 52、menu_Settings 26、preferences_dialog 35 |
| **vlc** | 2 | 100 | main 13、preferences_dialog 87 |
| **sumatrapdf（holdout）** | 3 | 66 | main 22、find_bar 22、goto_page_dialog 22 |
| **合计** | **20** | **1050** | 8 应用、20 状态 |
- 匹配投影（当前 M687 冻结 checkpoint vocab80）：总匹配 **140**：impress 62、draw 57、vlc 9、sumatrapdf 6、notepadpp 5、obsidian 1、**vscode 0、firefox 0**。原因：VS Code/Firefox 为英文 UI（高频未匹配标签 File 7、Edit 7、View 7、Search 7、More Actions... 7、Run 5、Tools 5、Settings 5、Close 4、New Chat 4、Help 4、Extensions 4），而现有 vocab80 仅中文应用标签；Impress/Draw 中文标签与旧词表高度匹配（119 条）。
- 清理核对：无残留 firefox/Code/soffice/vlc/SumatraPDF/Obsidian/notepad 进程；无 `m696_*` 临时 profile 目录残留；20 张截图均 2560×1440 有效；未触碰 explorer.exe/GIMP/QGIS；仅记录自己启动的 scratch 窗口。

## 2. 结论
- 真实数据/应用覆盖显著扩展：截图 77→**97**（+26%）、标注 4212→**5262**（+25%）；新增两个真实 UIA 可读的新应用（VS Code、Firefox，共 336 标注）与 Impress/Draw（410 标注）；SumatraPDF holdout 新增 3 状态 66 标注（旧词表匹配 6）。
- 关键发现：**多语言词表是下一步必需**——VS Code/Firefox 英文界面与旧中文 vocab80 完全不匹配；若把 VS Code 纳入 train、Firefox 作为第二 holdout（英文跨应用测试），扩展词表（旧 vocab80 并集新 train 应用英文/中文标签）才能同时利用 336 条英文标注并评测跨应用英文泛化。
- Obsidian 4 次近零 UIA（含 `--force-renderer-accessibility`）→ 按 §5 放弃该应用采集；Explorer/Obsidian/FreeCAD 均 0 控件保持阻塞。
- 诚实边界：单次采集；未训练，模型指标未变（M687 仍最佳 12.61%）；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M697，1 训练 ≤90min，0 采集）
- 合并 97 截图（77+20）做 **crop v9（多语言词表 + 新应用数据）**：
  - Holdout = {**sumatrapdf**, **firefox**, explorer, obsidian, freecad}（Firefox 作为第二 leave-one-app-out 应用，测试英文跨应用泛化）；Train = Writer/Calc/VLC/NPP/Impress/Draw/**VS Code**（+更多）。
  - 词表 vocab_new = M687 旧 vocab80 ∪ 从 train 应用（含英文 VS Code）选出的其他标签（count≥2、len≤14、去捷径，中英混合）直到总 160；保证旧 111 holdout 标注与旧 80 词仍在词表内。
  - 模型 `GuiGroundV5(V=len(vocab_new))`（~197k 参数，头部随 V 略增），同 M687 协议（每 epoch 最多 1400 标注、温和增强、35 epochs、batch32、Adam lr1e-3、seed0）。
  - 评估：① 旧 M687 holdout SumatraPDF 111 标注/333 裁剪（完全同 M687 协议，直接对比 12.61%）；② 新词表下 holdout SumatraPDF 全部匹配标注裁剪；③ holdout Firefox 全部匹配标注裁剪（英文跨应用）；④ train sanity 400 标注/1200 裁剪；输出 JSON/MD，更新 docs/state，commit/push。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M696 真实应用采集 round 4 **696-capture-ok**（20 截图/1050 标注/8 应用 114.5s 0 训练；旧 vocab80 匹配 140：Impress 62/Draw 57/VLC 9/Sumatra 6/NPP 5/Obsidian 1；VS Code/Firefox 英文 0 匹配→需多语言词表；清理核对通过；下一步 M697 crop v9 多语言词表+Firefox 第二 holdout） |
