# M683 预注册（真实多应用/新状态截图标注扩容 + M682 crop 模型零样本迁移复测；0 训练/0 采集）

> 日期：2026-12-28（M682 首次非捷径真实 crop 信号：holdout SumatraPDF 17/336=0.051 vs 随机 0.0196，train 46% 过拟合；本步扩新状态/新应用并复测 M682 迁移，0 训练）
> - `experiments/computer_use/m683_real_dataset_expand_newapps.py`：
>   1. **安全捕获新状态/应用**（菜单→Esc、对话框→Cancel/Esc、无文件/状态变更；只杀自启 pids；Explorer 仅 WM_CLOSE 新窗）：
>      - Notepad++：Settings 菜单→Preferences 对话框（若能打开则捕获并取消）。
>      - VLC：修复括号标签匹配，捕获 媒体/播放/音频/视频/字幕/视图/帮助 7 个菜单弹出态。
>      - LibreOffice Writer：文件→属性 对话框、工具→选项 对话框（捕获后 Cancel/Esc）。
>      - LibreOffice Calc：文件→属性 对话框（若可用）。
>      - SumatraPDF：点击放大按钮后的 zoom 状态。
>      - Explorer：扫描捕获目录窗口（重试 UIA 控件）。
>      - **新开源非画布应用**：Obsidian（隔离 profile 启动，捕获主/首启窗口）；FreeCAD（启动捕获主窗口/UIA）。若超时/窗口未找到如实记 blocker。
>      截图+UIA 标注存 `artifacts/computer_use/m5v/noncanvas_ground/m683_screens/` 与 `results/computer_use/m683_real_dataset.json`。
>   2. **M682 crop 模型零样本复测（权重冻结，0 训练）**：加载 `policy_gui_ground_m682_crop.pt`（GuiGroundV2 vocab=60，54,252 参数）；对 M683 新状态/新应用中与 M682 60 词词表匹配的标注，各生成 3 个 512×288 原生随机偏移裁剪（同 M682 协议），top1-in-box 命中；报告总体/按 app（train_seen 应用 vs 新应用 Obsidian/FreeCAD/Explorer）、命中词分布、随机面积下界；不调参/不训练。
> - **判定**：`683-ok` = 新状态/应用数据（≥10 新状态）+ M682 crop 迁移评估 + JSON/MD + check_status_numbers；0 训练/0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 1. 边界
- 0 训练/0 采集；安全 UI 探索（对话框取消、无状态变更）；只杀自启 pids；Explorer 仅 WM_CLOSE 新窗；新应用用临时 profile（若支持）；不调参；不宣称通用 GUI 已解。

## 2. 判定
- **683-ok**：dataset + M682 迁移 eval + JSON/MD + check_status_numbers；**partial**：缺项。
