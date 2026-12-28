# M683 结果：真实多应用/新状态截图标注扩容 + M682 crop 模型零样本迁移 **683-ok**——新增 16 截图/283 标注（VLC 7 菜单修复、NPP prefs、Writer/Calc 属性/选项对话框、Sumatra zoom）；M682 在新状态裁剪 **12/48=0.25**（随机 0.0155，16×；命中 `帮助`8/`打开`3/`视图`1）；Explorer/Obsidian/FreeCAD UIA 0；0 训练/0 采集

> 日期：2026-12-28（M682 首个真实 crop 信号 holdout 5.1%；本步扩新状态/新应用并复测冻结 M682 crop 迁移）　预注册：`M683_PREREG.md`（683-ok = ≥10 新状态 + M682 迁移评估 + JSON/MD + check_status_numbers）
> 成本：**0 训练、0 采集**（本地安全捕获 + 冻结模型评估）；elapsed 81.7s；无残留 GUI 进程。

## 1. 新状态/新应用数据集（`experiments/computer_use/m683_real_dataset_expand_newapps.py` → `results/computer_use/m683_real_dataset.json`）
- **16 张新截图 / 283 标注**（存 `artifacts/computer_use/m5v/noncanvas_ground/m683_screens/`）：
  - Notepad++ 2（Settings 菜单 26、Preferences 对话框 35）；VLC 7（媒体/播放/音频/视频/字幕/视图/帮助菜单，主窗标注各 13；**弹出菜单在独立 Qt 窗口、本轮未合并标注**—与 M679 相同的采集缺口，但菜单截图已保存）；
  - LibreOffice Writer 2（属性对话框 30、选项对话框 49）；LibreOffice Calc 1（属性对话框 30）；SumatraPDF 1（zoom_in 22）；
  - **Explorer main_retry 0、Obsidian main 0、FreeCAD main 0**：窗口均成功启动/截图，但 UIA 返回 0 控件（Electron/Qt/Explorer 该状态 UIA 不可用或未就绪）→ 新应用真实标注仍为 0 缺口。
- 新截图/标注不含 GIMP/QGIS；所有对话框取消/Esc、无状态/文件改变；只杀自启进程；Explorer 仅 WM_CLOSE 新窗；无残留。

## 2. M682 crop 模型零样本迁移（冻结核重，0 训练）
| 评估 | 命中 | 随机面积下界 | 倍数 |
|---|---:|---:|---:|
| **M683 新状态匹配 M682 60 词表裁剪（48）** | **12/48 = 0.250** | 0.015501 | 16.1× |
| └ Writer 6/18=0.333（属性/选项对话框）、Calc 3/6=0.500（属性对话框）、SumatraPDF 3/6=0.500（zoom_in）、Notepad++ 0/18 | | | |
| **新应用（Obsidian/FreeCAD/Explorer）** | n=0（UIA 0 控件，无匹配标注） | — | 未能评估 |
- 命中词：`帮助` 8、`打开` 3、`视图` 1（仍非角落捷径；例如 Writer/Calc 属性/选项对话框中的 `帮助` 按钮框内命中、Sumatra zoom `打开` 工具栏按钮命中）。说明 M682 crop 模型对**已见应用的新对话框/新状态**有一定迁移（25% vs 随机 1.6%），但新应用因 UIA 标注缺口未测；同时命中仅 48 裁剪（16 标注×3，样本很小）、词种类少（3 词），不能外推通用 GUI。
- **与 M682 对比**：M682 holdout SumatraPDF 5.1% vs 随机 2.0%（新应用）；M683 新状态（同应用新 dialog）25% vs 1.6%——迁移强于跨应用 holdout，但跨新应用泛化仍未验证（Obsidian/FreeCAD/Explorer 无标注）。
- 诚实边界：新应用 UIA 0；VLC 弹出菜单标注缺口；仅 48 裁剪；非全屏定位；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M684）
- 合并 M679+M683 真实标注（含新对话框/状态），训练更大 crop 模型 v2（词表扩到 ~80-100 高频真实标签、过滤捷径；训练 crops 从全部 train_apps 标注随机偏移采样；20 epochs，~1 分钟级）并在 holdout SumatraPDF 与应用内新状态裁剪上复测；同时尝试为新应用（Obsidian/FreeCAD）获取可用标注（例如窗口截图+简单 UI 文本检测/或无标注仅截图记录 blocker）；1 次训练 ≤90min，0 采集。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M683：真实新状态/新应用扩容 **683-ok**（16 截图/283 标注；VLC 7 菜单、NPP prefs、Writer/Calc 属性/选项、Sumatra zoom；Explorer/Obsidian/FreeCAD UIA 0；冻结 M682 crop 在新状态 12/48=0.25 vs 随机 0.0155；0 训练/0 采集 81.7s） |
