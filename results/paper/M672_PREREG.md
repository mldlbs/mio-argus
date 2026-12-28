# M672 预注册（非画布通用 GUI：开源软件多应用任务族扩展——环境反馈策略 probe + 首轮 live；0 训练/0 采集）

> 日期：2026-12-28（用户指出“通用 GUI 不是只有地图画布场景类应用”“只有记事本吗”“装一些开源软件啊”；本步承认 M669/M670 C1 仅覆盖 canvas Task A，扩展非画布多应用）
> 已安装/可用开源 GUI（便携，无管理员权限，离线可运行）：
> - 新装（`C:\Users\gf191\AppData\Local\Programs\oss_gui\`）：Notepad++ 8.9.9.1（`Notepad++\notepad++.exe`）、LibreOffice 26.8.4（`LibreOffice\program\soffice.exe`，Writer/Calc/Impress）、Firefox 162.0.2（`Firefox\core\firefox.exe`）、VLC 3.0.24（`VLC\vlc-3.0.24\vlc.exe`）、SumatraPDF 3.6.1（`SumatraPDF\SumatraPDF-3.6.1-64.exe`）；
> - 既有：VS Code（`AppData\Local\Programs\Microsoft VS Code\Code.exe`）、FreeCAD、KiCad、draw.io、Tiled、Pinta、Inkscape/Scribus/Blender/GIMP 等。
> 目标：在**非画布通用 GUI** 任务族上评估冻结的通用环境反馈策略（M220 7,745 参数 UIA 候选排序器 + 通用 UIA/窗口/像素/文件反馈；无 app 特定规则；0 训练/0 采集/不调参），任务覆盖菜单、模态文件对话框、文本编辑保存、首选项/属性对话框取消等，跨 ≥3 个非画布开源应用（Notepad++、VS Code、LibreOffice、VLC、SumatraPDF 中选可行者）。
> - **M672 阻塞性仪器/可行性 probe**（0 训练/0 采集）：逐 app 启动→捕获 UIA 候选数与类型（MenuItem/Button/Edit 等）→关闭仅自己 pid；记录每个 app 能否稳定 launch/UIA/live。
> - **首轮 live（预注册任务，冻结策略）**：
>   1. Notepad++：`File` 菜单 → `Open` 菜单项 → Windows 通用文件对话框出现 → 选中 `Cancel` 按钮（或 `Esc` 兜底）→ 对话框关闭且主窗恢复（UIA diff 0 + 像素差阈值）；fresh 进程 ×3 trials。
>   2. VS Code（既有开源非画布代码编辑器）：隔离 profile 打开 scratch `m672_note.txt` → 聚焦编辑器 → Ctrl+A 输入 token `M672_OK` → Ctrl+S → 文件外部校验内容改变（并恢复原文件）→ 干净清理仅自启进程；×3 trials。
>   3. LibreOffice Writer / VLC / SumatraPDF 中经 probe 证实 UIA 可用且安全者：菜单→属性/首选项/关于→取消→恢复（×3 trials）；若某 app UIA 不可用则如实记录 blocker（不硬调参/不伪造）。
> - **判定**：`672-ok` = probe 完成 + 至少 2 个非画布 app 完成首轮 live（每 app 3 trials）+ JSON/MD + check_status_numbers 通过；记录每 app 成功/失败/阻塞、候选数、耗时、清理；GIMP/QGIS 不触碰（若触碰则恢复 canonical）；0 训练/0 采集；不宣称 10¹⁰ 打平或通用 GUI 全解。

## 1. 边界
- 0 训练/0 采集；冻结策略（M220 ranker + 通用反馈）；只杀自己启动的进程；临时文件放 `artifacts/computer_use/m5v/`；不改其他应用状态（对话框取消/文件恢复）；不宣称 canvas C1 已覆盖通用 GUI（仅覆盖 Task A）。

## 2. 判定
- **672-ok**：probe + ≥2 非画布应用 live 完成 + JSON/MD + check_status_numbers；**partial**：部分 app 阻塞但完成 1 个；**fail**：无法执行。
