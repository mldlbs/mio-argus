# M674 结果：非画布通用 GUI 任务族扩展（Calc 编辑保存 / VS Code 另存为对话框 / Firefox 复选框+下拉） **674-ok**——LibreOffice Calc 3/3、Firefox 3/3、VS Code 0/3（功能通过但 UIA/像素恢复严格判失败）；0 训练/0 采集

> 日期：2026-12-28（用户要求通用 GUI 不止画布/记事本；M672/M673 已 6 应用 live；本步扩展任务类型：表格单元格编辑并保存 ODS 校验、代码编辑器命令面板→原生另存为对话框取消、浏览器复选框+下拉+提交）　预注册：`M674_PREREG.md`（674-ok = ≥2 app live 成功 + JSON/MD + check_status_numbers）
> 成本：**0 训练、0 采集**；elapsed 162.2s；冻结 M220 候选排序器 7,745 参数 + 通用 UIA/窗口/像素/文件/标题反馈；无 app 特定硬编码结果、无调参；无残留 GUI 进程。

## 1. 结果（`experiments/computer_use/m674_noncanvas_calc_vscode_controls.py` → `results/computer_use/m674_noncanvas_calc_vscode_controls.json`）
| App / 任务 | 结果 | 细节 |
|---|---:|---|
| **LibreOffice Calc 26.8.4**：Ctrl+V `M674_OK` 到 A1 → Enter → Ctrl+S → 另存为对话框输入 scratch `.ods` 路径 → 外部校验 `content.xml` | **3/3 = 1.00** | 每 trial ODS 8041–8042 B，zip 内 `content.xml` 含 `M674_OK`；~18.9s/trial；杀自启进程 |
| **Firefox 162.0.2**：本地 HTML 复选框（autofocus Space 勾选）+ select（Tab → End 选 blue）+ Submit → 标题校验 | **3/3 = 1.00** | 标题均 `M674 true blue — Mozilla Firefox`；自启 Firefox 全清理（remaining_new_pids=[]）；~7s/trial |
| **VS Code**：隔离 profile 打开 scratch → 点击编辑器 → Ctrl+Shift+P → 粘贴 `Save As` → Enter → 原生 `#32770` “Save As” 对话框 → 冻结策略点击 `取消` | **0/3（严格）** | 3/3 对话框出现（82 cands）、`取消` 选中/点击正确（`selected_correct`/`clicked` true）、对话框关闭、文件未变（`file_unchanged` true）；但 `pd_restore=0.326–0.364>0.05` 且 `uia_added=46–71/removed=0`（对话框后命令面板/通知等残留 UI 元素）→ `restored=false` 严格判失败；未后验调参 |
| **合计** | **6/9；2 个 app 达标（Calc+Firefox）** | **674-ok** |

## 2. 累计非画布证据与边界
- 非画布通用 GUI 累计 live **7 个开源应用**：Notepad++（M672 2/3）、VS Code（M672 编辑保存 3/3；M674 另存为对话框 0/3 严格）、VLC（3/3）、LibreOffice Writer（2/3）、SumatraPDF（3/3）、Firefox（3/3 文本表单 + 3/3 复选框/下拉）、LibreOffice Calc（3/3 编辑保存 ODS）；任务族涵盖菜单、模态文件对话框、首选项对话框、文本编辑、表格编辑保存、PDF 翻页、浏览器文本/复选/下拉表单。
- **诚实边界**：策略仍为小型 7,745 参数 M220 UIA 候选排序器 + 通用反馈（**非 10⁸ screenshot-only 像素策略**）；样本少、任务简单；VS Code 另存为严格恢复失败；不宣称通用 GUI 已解或 10¹⁰ 打平；M669/M670 canvas C1 仍仅 Task A。
- 下一步 M675：继续扩展非画布应用/任务族（文件资源管理器/Impress/VLC 打开对话框等）并诊断 VS Code 对话框取消后 UIA 残留；同时规划 screenshot-only 像素策略对照评测。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M674：非画布任务族扩展 **674-ok**（Calc 3/3 ODS token 校验、Firefox 3/3 复选框+下拉表单；VS Code 另存为对话框功能 3/3 但恢复严格 0/3；0 训练/0 采集 162.2s；无残留） |
