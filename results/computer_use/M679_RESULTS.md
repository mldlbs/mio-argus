# M679 结果：真实多应用截图/UIA 标注集扩容 + M678 合成-only 模型真实域差与分辨率诊断 **679-ok**——34 截图/2533 标注（5 应用有标注 + Explorer UIA 0）；词表匹配 318 条，512/1024/1280 三分辨率零样本 **0/318**（随机面积下界 0.000364）；0 训练/0 采集

> 日期：2026-12-28（M678 合成 holdout 0.748 达标但 M676 真实 0/93；本步安全扩容真实标注集并做分辨率/域差诊断）　预注册：`M679_PREREG.md`（679-ok = ≥25 状态/≥1000 标注 + 3 分辨率评估 + JSON/MD + check_status_numbers）
> 成本：**0 训练、0 采集**（仅本地安全截图捕获 + 冻结模型评估）；elapsed 127.9s；无残留 GUI 进程。

## 1. 扩容真实数据集（`experiments/computer_use/m679_real_dataset_expand.py` → `results/computer_use/m679_real_dataset.json`）
- **34 张 2560×1440 截图 / 2533 个 UIA 自动标注框**（安全菜单→Esc、对话框→Cancel/Esc、SumatraPDF 下一页；Explorer 仅 WM_CLOSE 新窗；只杀自启 pid）：
  - 截图分布：LibreOffice Writer 10（main+8 菜单+saveas_dialog）、Notepad++ 9（main+8 菜单）、Calc 7（main+5 菜单+saveas_dialog）、VLC 4（main/tools_menu/preferences/open_dialog；其余菜单因标签带括号匹配失败未捕获）、SumatraPDF 3（main/page2/open_dialog）、Explorer 1（UIA 仍 **0 控件**缺口）；
  - 标注分布：Writer 1009、Calc 769、Notepad++ 322、VLC 235、SumatraPDF 198、Explorer 0；
  - 角色：Button 916、MenuItem 717、Edit 360、SplitButton 263、ListItem 126、ComboBox 58、TreeItem 38、CheckBox 30、TabItem 21、RadioButton 4；
  - **词表（46 词）匹配标注 318 条**（仅这些可用于 M678 当前模型评估；其余 2215 条为词表外真实标签）。
- 截图存 `artifacts/computer_use/m5v/noncanvas_ground/m679_screens/`（gitignored）。

## 2. 冻结 M678 合成-only 模型真实评估（0 训练/不调参）
| 输入分辨率 | 词表匹配 n | 命中 | 命中率 | 随机面积下界 | holdout_apps(Sumatra+Explorer) | train_apps |
|---|---:|---:|---:|---:|---:|---:|
| 512×288 | 318 | **0** | 0.000 | 0.000364 | 0/13 | 0/305 |
| 1024×576 | 318 | **0** | 0.000 | 0.000364 | 0/13 | 0/305 |
| 1280×720 | 318 | **0** | 0.000 | 0.000364 | 0/13 | 0/305 |

- 结论：提高输入分辨率（最多 2.5×线性）不能挽救合成-only 模型；512×288 下真实控件框高度仅 ~3–5px、文字 2–3px，合成数据（512 画布直接绘制 9–15px 文字、简化布局/固定主题）与真实 2560×1440 桌面（Windows 原生控件、中文/英文混合、阴影/DPI/缩放）存在严重域差距；且 46 词表仅覆盖 318/2533 真实标注，词表覆盖不足。
- **诚实边界**：M678 合成 0.748 仅在合成 holdout 成立；真实零样本跨分辨率 0/318；Explorer UIA 采集 0；不能宣称 screenshot-only 通用 GUI 已解或 10¹⁰；下一步需真实域微调/域随机化 + 更大真实标注与词表覆盖。

## 3. 下一步（M680）
- 真实域微调尝试（1 次训练 ≤90min，预注册）：从 M678 checkpoint 出发，在 M679 真实 train_apps（Writer/Calc/Notepad++/VLC）318 词表匹配标注 + 合成 rehearsal（防遗忘）上以 1024×576（cell=4px，真实框高 ~10px）微调 GuiGroundV2（冻结/微调主干+46 词头），评估真实 holdout_apps（SumatraPDF 13 条）与 train_apps 命中（不真实调参；t 若仍 0 记录域差距负边界并规划更大真实数据/词表 + 合成域随机化）。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M679：真实标注扩容 **679-ok**（34 截图/2533 标注/318 词表匹配；三种分辨率零样本 0/318；0 训练/0 采集 127.9s；VLC 菜单标签括号匹配缺口与 Explorer UIA 0 记录） |
