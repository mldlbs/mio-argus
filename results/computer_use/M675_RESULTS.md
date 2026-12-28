# M675 结果：非画布通用 GUI 扩展 4（Windows Explorer 导航 / VLC 打开对话框 / VS Code 残留诊断） **675-ok**——Explorer 3/3、VLC Ctrl+O 对话框取消 3/3；VS Code 残留原因查明（异步加载 UI 元素）；0 训练/0 采集

> 日期：2026-12-28（用户要求通用 GUI 覆盖非画布应用；M672–M674 已 7 开源非画布应用 live）　预注册：`M675_PREREG.md`（675-ok = Explorer+VLC live + VS Code 诊断 + JSON/MD + check_status_numbers）
> 成本：**0 训练、0 采集**；elapsed 95.9s；冻结 M220 候选排序器 7,745 参数 + 通用 UIA/窗口/像素/文件/标题反馈；无调参；Explorer 仅关闭自启新窗口、绝不杀 explorer 进程；无残留。

## 1. 结果（`experiments/computer_use/m675_noncanvas_explorer_impress_vlc.py` → `results/computer_use/m675_noncanvas_explorer_vlc.json`）
| App / 任务 | 结果 | 细节 |
|---|---:|---|
| **Windows File Explorer（文件管理器）**：打开 scratch 目录 → UIA 确认 `root_a.txt` → Ctrl+L 地址栏粘贴 `sub_m675` 路径 → Enter → 验证标题与 `marker_675.txt` | **3/3 = 1.00** | 3/3 `root_seen`/`foreground_ok`/`title_changed`/`marker_seen` 通过；仅对新建的 `CabinetWClass` 窗口 `PostMessage WM_CLOSE` 关闭，不触碰 explorer.exe；~?s/trial |
| **VLC 3.0.24**：Ctrl+O 打开原生 `#32770` 文件对话框 → 冻结策略点击 `取消` → 关闭并恢复 | **3/3 = 1.00** | pd_restore=0.00028/0.00038/0.00002（<0.05）；UIA added/removed=0/0；仅杀自启 VLC |
| **VS Code Save As 取消残留诊断（1 trial，不调参）** | 诊断完成 | 取消后 UIA 新增 **52** 项、pd=0.34342；新增样本为 `Accounts`、`Add Context... (Ctrl+/)`、`Agent`、`Allow Remote Connections`、`CRLF`、`Choose how you want to use Copilot...`、`Clear Notification` 等——即 VS Code 首启异步加载的 Chat/Copilot 面板/通知类 UI，而非取消动作残留；解释 M674 0/3 严格失败（功能步骤/文件不变 3/3 均通过）；截图 `m675_vsc_before/after.png` |
| **合计** | **6/6；2 app 达标** | **675-ok** |

## 2. 累计非画布证据与边界
- 非画布通用 GUI live 覆盖 **8 个开源/系统应用**（7 开源 + Explorer）：Notepad++（M672 2/3）、VS Code（M672 编辑保存 3/3；M674 Save As 功能通过严格恢复失败；M675 残留诊断）、VLC（M672 偏好设置 3/3 + M675 Ctrl+O 对话框 3/3）、LibreOffice Writer（2/3）、SumatraPDF（3/3）、Firefox（文本表单 3/3 + 复选/下拉 3/3）、LibreOffice Calc（3/3）、Windows Explorer（3/3）；任务族含菜单、文件对话框、首选项、文本/表格编辑保存、PDF 翻页、浏览器表单、文件管理器导航。
- **诚实边界**：策略仍为小型 7,745 参数 M220 UIA 候选排序器 + 通用反馈（**非 10⁸ screenshot-only 像素策略**）；每 app 任务数少且简单；VS Code 恢复失败源于异步 UI；不宣称通用 GUI 已解或 10¹⁰ 打平；M669/M670 canvas C1 仍仅 Task A。
- 下一步 M676：向 10⁸ **screenshot-only** 通用 GUI 控制靠近——利用 UIA 框自动标注多应用截图（菜单/按钮/输入框/复选/标签），构建非画布 screenshot→控件定位数据集与基线，再训练小型视觉定位策略（≤10⁸）并用环境反馈闭环验证。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M675：非画布扩展 4 **675-ok**（Explorer 3/3、VLC Ctrl+O 对话框取消 3/3；VS Code 残留诊断 52 新增 UI 元素/异步 Copilot 面板；0 训练/0 采集 95.9s） |
