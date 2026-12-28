# M676 预注册（非画布通用 GUI screenshot-only 路径：多应用截图 + UIA 自动框标注数据集 + Qwen3-VL-8B 零样本点击定位基线；0 训练）

> 日期：2026-12-28（用户要求通用 GUI 不止画布/记事本；M672–M675 已 8 非画布应用 live 但策略为 7,745 参数 UIA 反馈；本步向 **10⁸ screenshot-only 通用 GUI 策略**迈第一步：构建多应用 screenshot→控件框自动标注数据集，并测本地 8B 通用模型零样本点击定位基线；0 训练）
> - `experiments/computer_use/m676_grounding_dataset.py`：
>   1. **安全状态捕获**（不写文件/不改应用状态；菜单打开后 Esc，对话框打开后 Cancel/Esc；只杀自启 pid；Explorer 仅 WM_CLOSE 自启新窗口）：Notepad++（主窗、File 菜单、打开文件对话框）；VLC（主窗、工具弹出菜单、偏好设置对话框、Ctrl+O 打开对话框）；LibreOffice Writer（主窗、文件菜单、另存为对话框）；LibreOffice Calc（主窗）；SumatraPDF（2 页 PDF 主窗、Ctrl+O 打开对话框）；Windows Explorer（scratch 目录窗口）。每状态保存全屏截图（2560×1440）到 `artifacts/computer_use/m5v/noncanvas_ground/m676_screens/`（gitignored），并用 UIA `capture_uia` 提取控件 `(text, control_type, screen rect, enabled)` 作为自动标注（合并弹出菜单/对话框窗口候选，去重）。
>   2. **数据集清单**：`results/computer_use/m676_grounding_dataset.json` 记录每状态截图相对路径、app、state、控件数、全部标注（text/role/rect/window）；统计总截图/控件数/每应用分布/role 分布/含重复与禁用比例；按 app 标记 holdout_apps = {SumatraPDF, Explorer}（其余为 train_apps）。
>   3. **screenshot-only 基线**：本地缓存 Qwen3-VL-8B-Instruct 4-bit（6.75GB GPU；离线，make 4bit NF4；明确是 8B 而非 10¹⁰）在确定性采样 40 条指令上做零样本点击 grounding：输入截图 + 指令 `"Click the '<text>' <role>. The screenshot is 2560x1440 pixels. Reply with only the pixel coordinates x,y."`，解析前两个整数，命中判据 = (x,y) 落在 GT 控件矩形内；报告总体命中率、每 app 命中率、解析失败数、时延；同集也报告"随机/中心"平凡下界（可选：中心点命中率按 GT 框计算）。
> - **判定**：`676-ok` = 数据集 JSON + 统计 + 40 条 Qwen 基线评估 + MD + check_status_numbers 通过；0 训练；不宣称 10¹⁰ 或通用 GUI 已解；不触碰 GIMP/QGIS；所有截图来自开源/系统应用安全静态状态。

## 1. 边界
- 0 训练；安全 UI 状态探索（0 状态变更、0 用户文件写入；scratch 仅在 artifacts）；只杀自启 pids；不宣称 10¹⁰ 打平；不触碰 GIMP/QGIS。

## 2. 判定
- **676-ok**：dataset + stats + Qwen baseline + MD + check_status_numbers；**partial**：缺项。
