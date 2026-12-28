# M679 预注册（真实多应用截图/UIA 标注集扩容 + M678 合成定位模型真实域差与分辨率诊断；0 训练/0 采集）

> 日期：2026-12-28（M678 合成 holdout 0.748 达标但真实零样本 0/93；本步扩容真实集并诊断分辨率/域差；M679 仅捕获+评估，0 训练）
> - `experiments/computer_use/m679_real_dataset_expand.py`：
>   1. **安全自动化捕获**（菜单打开后 Esc；对话框打开后 Cancel/Esc；不写文件/不改状态；只杀自启 pids；Explorer 仅 WM_CLOSE 自启新窗）：每 app 启动一次、循环打开各菜单并捕获截图+UIA 标注（合并弹出菜单窗口），再捕获关键对话框/页面：
>      - Notepad++：main + File/Edit/Search/View/Encoding/Language/Settings/Tools 菜单（8）+ Ctrl+O 打开对话框；~10 状态。
>      - VLC：main + 媒体/播放/音频/视频/字幕/视图/帮助菜单（7）+ 工具弹出菜单 + 偏好设置对话框 + Ctrl+O 打开对话框；~11 状态。
>      - LibreOffice Writer：main + 文件/编辑/视图/插入/格式/工具/表格/窗口菜单（8）+ 另存为对话框；~10 状态。
>      - LibreOffice Calc：main + 文件/编辑/视图/插入/格式菜单（5）+ 另存为对话框；~7 状态。
>      - SumatraPDF：main（第 1 页）+ 点击 `下一页 (N)` 后第 2 页状态 + Ctrl+O 打开对话框；~3 状态。
>      - Windows Explorer：scratch 目录窗口 main；1 状态（若 UIA 仍 0 则记录缺口）。
>      截图存 `artifacts/computer_use/m5v/noncanvas_ground/m679_screens/`（gitignored），标注清单写入 `results/computer_use/m679_real_dataset.json`；每状态记录 app/state/screenshot/n_controls/annotations(text,role,rect)。
>   2. **M678 合成-only 模型真实评估（权重冻结，0 训练）**：加载 `policy_gui_ground_m678.pt`（GuiGroundV2 53,342 参数），在扩容真实集上以 3 种输入分辨率 **512×288、1024×576、1280×720**（同 16:9，GT 框按比例缩放）评测词表匹配标注的 top1-in-box 命中率：总体/按 app/train_apps vs holdout_apps(SumatraPDF, Explorer)/随机框面积下界/命中例；比较分辨率影响（不调参、不训练真实数据）。
> - **判定**：`679-ok` = 扩容真实数据集（≥25 状态、≥1000 标注）+ 3 分辨率评估 + JSON/MD + check_status_numbers；0 训练；0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 1. 边界
- 0 训练/0 采集（仅本地安全屏幕捕获+冻结模型评估）；只杀自启 pids；Explorer 仅 WM_CLOSE 新窗；不改变应用状态；不调参；不宣称通用 GUI 已解或 10¹⁰。

## 2. 判定
- **679-ok**：dataset + 3-res eval + JSON/MD + check_status_numbers；**partial**：缺项。
