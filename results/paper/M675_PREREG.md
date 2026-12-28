# M675 预注册（非画布通用 GUI 扩展 4：Windows 文件资源管理器导航 + VLC 打开文件对话框取消 + VS Code 对话框残留诊断；冻结 M220 7,745 参数策略 + 通用反馈；0 训练/0 采集）

> 日期：2026-12-28（用户要求通用 GUI 不止画布/记事本；M672–M674 已 7 开源非画布应用 live；本步加文件管理器与媒体播放器打开对话框，并诊断 M674 VS Code 恢复严格失败）
> - `experiments/computer_use/m675_noncanvas_explorer_impress_vlc.py`（复用 m672/m673 通用 helpers；冻结 M220 ranker）：
>   1. **Windows File Explorer（文件管理器）**：在 `artifacts/computer_use/m5v/noncanvas_m672/m675_explorer/` 创建 `root_a.txt` 与子目录 `sub_m675/marker_675.txt` → 启动 `explorer.exe` 打开该目录（只跟踪新出现的 `CabinetWClass` 窗口，**不杀 explorer 进程**）→ 捕获 UIA 确认 `root_a.txt` → Ctrl+L 地址栏粘贴 `sub_m675` 路径 → Enter → 验证窗口标题含 `sub_m675` 且 UIA 出现 `marker_675.txt` → 仅 WM_CLOSE 关闭该新窗口；×3 trials。
>   2. **VLC 3.0.24 打开文件对话框**：启动 VLC → 聚焦前台 → Ctrl+O → 等待原生 `#32770` 打开对话框（标题含“打开/Open”）→ 捕获 UIA 候选池 → 冻结策略点击 `取消`/`Cancel` → 验证对话框关闭、主窗 UIA 差异 0、像素恢复 pd<0.05；×3 trials；仅杀自启 VLC。
>   3. **VS Code Save As 取消残留诊断（只读/1 trial）**：复现 M674 命令面板 `Save As`→原生对话框→取消，记录 UIA 新增元素文本/类型与前后截图（`m675_vsc_before/after.png`），解释 M674 0/3 严格失败（不调参）。
>   4. LibreOffice Impress 探测若窗口不可用则如实记 blocker，不强行 live。
> - **判定**：`675-ok` = Explorer 与 VLC 各 3 trials live 完成 + VS Code 诊断记录 + JSON/MD + check_status_numbers；0 训练/0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰ 或通用 GUI 全解。

## 1. 边界
- 0 训练/0 采集；冻结 7,745 参数 M220 策略 + 通用 UIA/窗口/像素/文件/标题反馈；不杀 explorer.exe 仅关闭自启新窗口；scratch 在 `artifacts/computer_use/m5v/noncanvas_m672/`；不宣称 10¹⁰ 打平。

## 2. 判定
- **675-ok**：Explorer+VLC live + VS Code 诊断 + JSON/MD + check_status_numbers；**partial**：其中 1 个 app 完成。
