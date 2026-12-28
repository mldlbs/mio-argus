# M673 结果：非画布通用 GUI 扩展到 LibreOffice/ SumatraPDF / Firefox **673-ok**——LibreOffice Writer 2/3、SumatraPDF 3/3、Firefox 3/3（合计 8/9）；0 训练/0 采集；冻结 7,745 参数 M220 策略 + 通用环境反馈

> 日期：2026-12-28（用户要求通用 GUI 不局限于画布/记事本；M672 已测 Notepad++/VS Code/VLC；本步加入办公文档、PDF 阅读器、浏览器本地表单）　预注册：`M673_PREREG.md`（673-ok = ≥2 个新非画布 app live 完成 + probe/JSON/MD + check_status_numbers）
> 成本：**0 训练、0 采集**；live 159.5s；冻结 M220 候选排序器 **7,745 参数** + 通用 UIA/窗口/像素/文件反馈；无 app 特定硬编码结果、无调参；GIMP/QGIS 未触碰；无残留 GUI 进程。

## 1. Probe 与 live（`experiments/computer_use/m673_noncanvas_office_browser.py` → `results/computer_use/m673_noncanvas_office_browser.json`）
| App / 任务 | 结果 | 细节 |
|---|---:|---|
| **LibreOffice Writer 26.8.4**：`文件(F)` → `另存为(A)...` 对话框 → `取消` → 关闭恢复 | **2/3 = 0.6667** | probe 87 cands/12 MenuItem（launch 13.6s）；3/3 菜单/对话框选择/取消正确、dialog_closed、UIA added/removed=0；trial2/3 pd_restore=0.00149/0.00153 通过，trial1 pd=0.10699>0.05 严格判失败（首启/渲染残差）；~23.5s/trial |
| **SumatraPDF 3.6.1**：2 页本地 PDF → `下一页 (N)` → `上一页 (P)`，UIA 滚动状态校验 | **3/3 = 1.00** | probe 24 cands（`m673_2page.pdf - SumatraPDF`）；Next 后 UIA 出现 `向上翻页`，Prev 后回到 `向下翻页` 且 `向上翻页` 消失；~4.6s/trial |
| **Firefox 162.0.2**：本地离线 HTML 表单（autofocus input + 提交 JS 改 `document.title`）→ 聚焦窗口 → Ctrl+V `M673_OK` → Enter → 标题校验 | **3/3 = 1.00** | 通过 profile `user.js` 禁用首次 Welcome/条款弹窗 + `set_focus` 确保前台 + autofocus 输入；窗口标题每 trial 变为 `M673 submitted M673_OK — Mozilla Firefox`；全部自启 Firefox 进程清理（remaining_new_pids=[]）；~6.7s/trial |
| **合计（3 个新非画布开源应用）** | **8/9 = 0.889** | 0 训练/0 采集/无调参；无残留 GUI 进程 |

- Probe 记录：LibreOffice 87 cands/12 menu（13.62s）；SumatraPDF 24 cands/1 menu（1.25s）；Firefox 4 cands/1 menu（3.12s；内容不暴露于 UIA，故用窗口标题/DOM 状态校验）。
- 修复的检测/启动问题（触发 3 次失败前的仪器修正）：SumatraPDF 等待 `SUMATRA_PDF_FRAME` 避免抓到隐藏窗口；Firefox 识别 `MozillaWindowClass` 的新 pid 窗口；LibreOffice 用稳定截图等待与 GUI 恢复阈值。无 GIMP/QGIS 触碰、无残留进程。

## 2. 累计非画布证据与边界
- 非画布通用 GUI 目前 **6 个开源应用 live**：Notepad++ 2/3、VS Code 3/3、VLC 3/3（M672）；LibreOffice Writer 2/3、SumatraPDF 3/3、Firefox 3/3（M673）；覆盖菜单、通用文件对话框、Qt 首选项对话框、文本编辑保存、PDF 翻页、浏览器表单提交；策略为**冻结 7,745 参数 M220 UIA 候选排序器 + 通用反馈**（非 10⁸ screenshot-only 像素策略）。
- **诚实边界**：每 app 任务数少且简单；LibreOffice trial1 像素阈值失败；Firefox 首次引导需 profile 预配置；不宣称通用 GUI 已解、10¹⁰ 打平或 H' 全解；M669/M670 的 canvas C1 结论仍仅适用于 Task A。
- 下一步 M674：LibreOffice Calc 单元格编辑保存校验、VS Code 菜单/设置对话框、Firefox 复选框/下拉表单等更丰富任务族；并规划 screenshot-only 像素策略与 10⁸ 学习的对照评测协议。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M673：非画布扩展 **673-ok**（LibreOffice Writer 2/3、SumatraPDF 3/3、Firefox 3/3 合计 8/9；冻结 7,745 参数 M220 策略+通用反馈；0 训练/0 采集 159.5s；无残留） |
