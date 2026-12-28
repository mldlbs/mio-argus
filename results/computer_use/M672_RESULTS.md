# M672 结果：非画布通用 GUI 多开源应用 probe + 首轮 live **672-ok**——Notepad++ 2/3、VS Code 3/3、VLC 3/3（合计 8/9），LibreOffice/SumatraPDF UIA 探测可用、Firefox 窗口启动阻塞；0 训练/0 采集

> 日期：2026-12-28（用户指出“通用 GUI 不是只有地图画布场景类应用”“只有记事本吗”“装一些开源软件啊”；本步承认 M669/M670 C1 仅覆盖 canvas Task A，扩展非画布多开源应用）　预注册：`M672_PREREG.md`（672-ok = probe + ≥2 非画布 app live + JSON/MD + check_status_numbers）
> 成本：**0 训练、0 采集**；live 总 174.1 秒（含 probe）；冻结 **M220 候选排序器 7,745 参数**（243 rows/972 variants）+ 通用 UIA/窗口/像素/文件环境反馈，无 app 特定手工规则、无 GIMP/QGIS 接触、无调参。

## 1. Probe（`results/computer_use/m672_noncanvas_multiapp.json`）
| App（便携开源） | launch+UIA | 候选数 | MenuItem | 备注 |
|---|---|---:|---:|---|
| Notepad++ 8.9.9.1 | ok 1.76s | 21 | 17 | MenuItem 含 `File/Edit/...`；UIA 303ms |
| VLC 3.0.24 | ok 1.94s | 13 | 9 | 菜单文本 `工具(S) Alt+S` 等；弹出菜单在独立 Qt 顶层窗 |
| VS Code | 见 live | — | — | 隔离 profile 标题 `m672_note.txt - Visual Studio Code` |
| LibreOffice Writer 26.8.4 | ok 13.66s | 87 | 12 | `文件(F) 编辑(E) 视图(V)…` UIA 419ms（本步仅 probe） |
| SumatraPDF 3.6.1 | ok 1.79s | 20 | 1 | 有打开/打印/翻页等 Button，顶层 MenuItem 仅“系统”（本步仅 probe） |
| Firefox 162.0.2 | **window_not_found 25.84s** | — | — | `--version` OK，但 GUI 窗口/进程重派生未捕获 → blocker 记录，未 live |

## 2. Live 结果（×3 trials/app，冻结策略）
| App / 任务 | 成功 | 细节 |
|---|---:|---|
| **Notepad++**：`File` → `Open...\tCtrl+O` → Windows 通用文件对话框（#32770 “Open”）→ `取消` → 关闭且主窗恢复 | **2/3 = 0.6667** | 3/3 菜单选择正确、对话框出现/关闭、UIA added/removed=0；trial1 `pd_restore=0.11045 > 0.05` 严格判恢复失败（疑首启高亮/动画残差），trial2/3 pd=0.00362/0.00200 通过；每次 ~9.1s |
| **VS Code**：隔离 profile 打开 scratch 文件 → 编辑器点击 → Ctrl+A → 剪贴板粘贴 `M672_OK` → Ctrl+S → 外部文件校验 | **3/3 = 1.00** | 每 trial 文件由 `seed: M672_BASE\n`（16B）变为 `M672_OK`（7B）；每次清理全部自启 Code 子进程（~12 pids）；~9.6s/次 |
| **VLC**：`工具(S) Alt+S`（Qt 弹出顶层窗 `Qt5QWindowPopupDropShadowSaveBits`）→ `偏好设置(P) Ctrl+P` → Preferences 对话框 → `取消` | **3/3 = 1.00** | 对话框关闭且主窗恢复；pd_restore=0.04266/0.03309/0.03836（<0.05）；~7.4s/次 |
| **合计（3 个非画布开源应用）** | **8/9 = 0.889** | 0 训练/0 采集/无调参；无 GIMP/QGIS 触碰；无残留 GUI 进程 |

## 3. 诚实边界与下一步
- 本步证明：冻结**小型**通用环境反馈策略（7,745 参数）+ 通用 UIA/窗口/文件反馈可在 3 个非画布开源应用（编辑器/代码编辑器/媒体播放器）完成菜单、模态文件对话框取消、文本编辑保存、Qt 弹出菜单→首选项对话框取消等任务；**不是** 10⁸ 像素策略，也**不是** screenshot-only；仅 9 次 live、每 app 单一任务族；Firefox 启动阻塞、LibreOffice/SumatraPDF 尚未 live；不宣称通用 GUI 已解或 10¹⁰ 打平。
- M669/M670 的 C1 仍仅适用于 canvas Task A（GIMP 留出 60 任务 59/60=0.983）；不得表述为通用 GUI 结论。
- 下一步 M673：LibreOffice Writer/Calc（文件→属性/另存为对话框取消、单元格编辑保存校验）与 SumatraPDF（打开本地 PDF→菜单/查找）live；修复 Firefox 便携版 GUI 启动；并增加浏览器本地表单（Firefox/Chrome）任务族，继续 0 训练/0 采集。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M672：非画布多开源应用 probe+live **672-ok**（Notepad++ 2/3、VS Code 3/3、VLC 3/3 合计 8/9；冻结 7,745 参数 M220 策略 + 通用反馈；probe LibreOffice 87/12、SumatraPDF 20/1、Firefox window_not_found blocker；0 训练/0 采集 174.1s） |
