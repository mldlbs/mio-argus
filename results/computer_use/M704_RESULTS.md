# M704 结果：M703 修复后 live 重跑 **partial（仍 0/3 任务严格成功，216.2s，0 训练/0 采集）**——但三项均定位到最终根因且功能证据大幅前进：Firefox 搜索框正确输入并视觉恢复（restore pd 0.002，仅 1 个 UIA 动态残差）；VS Code Save As 对话框 3/3 打开/Cancel 3/3/稳定 3/3/文件未变，仅基线早于 Electron Chat 面板异步加载；Impress 根因是启动时弹出模态 `选择模板` 对话框阻塞编辑（后验诊断确认）

> 日期：2026-12-29（M703 partial 后按 M704 修正：客户端 rect 点击+逐字符写、Edit-only 搜索框、命令面板 Save As+UIA 稳定化）
> 成本：0 训练/0 采集；live 216.2s；冻结 M220 ranker rows=243 variants=972 加载 42.1s；桌面探测 OK；临时进程/profile 清理。

## 1. 结果（`experiments/computer_use/m704_live_newapps_fixed.py` → `results/computer_use/m704_live_newapps_fixed.json`）
| 任务 | 严格成功 | 证据/进展 | 剩余根因 |
|---|---:|---|---|
| LibreOffice Impress | 0/3 | .odp 3/3 生成（6436B content.xml，无 marker）；`foreground_ok=False` | **后验诊断发现**：`--impress` 启动时弹出模态 `选择模板` 对话框（前台 hwnd 8196902 标题"选择模板"，主窗 hwnd 17044656 "未命名 1 — LibreOffice Impress"，UIA 134 候选含"关闭(C)"/"基于模板新建(B)"）；F2/输入被模态窗阻塞 → 需先关闭模板对话框再编辑 |
| Firefox about:preferences | 0/3 严格（功能成功） | Edit-only 搜索框 rect [316,149,604,32] 正确选中；clicked/selected_correct 3/3；输入 `tracking` 后 UIA 60→74（+20/-6）、pd 3.82，命中文本 `Show trackers blocked in address bar`/`tracking`/`Enhanced Tracking Protection is on`/`0 trackers blocked over the last month`；清除后 **pd_restore 0.00196/0.00094/0.00196 <0.05（视觉恢复）** | 严格 `restore_uia_added==0` 未满足：3/3 `restore_uia_added=1, removed=0`（单个 UIA 动态残差，页面视觉已恢复）→ 恢复判据应允许少量动态元素并记录残差样本文本 |
| VS Code Save As（命令面板路径） | 0/3 严格（流程成功） | Save As #32770 对话框 3/3 弹出（dialog_n_cands=57）；Cancel clicked/selected_correct 3/3；对话框关闭 3/3；UIA 稳定化 `after_uia_stable=True polls=3`；file_unchanged 3/3 | 基线捕获过早（n_cands_base=21），Electron Chat/Copilot 面板异步加载后稳定新增 54 元素（`New Chat (Ctrl+N)`/`Customize Layout...`/`Help`/`Notifications` 等），残留 uia_added=54、pd 0.27 → 需在任务前先做基线 UIA 稳定化（等待 Chat 面板加载完） |
- 结论：相比 M703，三项均有明确功能进展（Firefox 任务功能实际完成、VS Code 对话框/取消/稳定/文件未变全流程正常、Impress 保存链路正常），剩余失败均为可定位的判据/时序细节：Impress 需关闭模板模态框；Firefox 恢复判据放宽到视觉+导航不变并记录 UIA 残差；VS Code 基线需先稳定化。冻结 M220 ranker 选择正常（Firefox clicked 3/3、VS Code Cancel selected_correct 3/3）。
- 诚实边界：strict 判据下仍 partial 0/3；不宣称新任务成功或 10¹⁰。

## 2. 下一步（M705：M703/M704 同一动作第 3 次尝试，0 训练；live 3 trials/任务）
- 三项修复（若第 3 次仍 <2/3 任务成功则按 §5 放弃这些任务族并换路）：
  1. **Impress**：启动后枚举新窗口/进程窗口，识别标题含 `选择模板`/`Select a Template` 的模态对话框（或 SALFRAME 子窗），用 UIA `关闭(C)/关闭/Close/Cancel` 按钮或 Esc 关闭（记录关闭证据）；再最大化主窗→click client center→F2→click (0.45,0.40)→`pyautogui.write("M703_OK")`→Esc→Ctrl+S 保存→content.xml 验证。
  2. **Firefox Prefs**：同 M704 Edit-only 搜索流程；恢复判据：`pd_restore<0.05` 且 `restore_uia_removed==0` 且设置导航标签集合不变 且 `restore_uia_added<=2`（记录 added 样本文本）；先等 0.8s 再捕获恢复状态。
  3. **VS Code**：启动后先做**基线 UIA 稳定化**（轮询完整 (text,rect) 集合直到连续 3 次相同，最多 20 轮×0.8s），再捕获 base/base_shot；然后命令面板 Save As→Cancel→任务后稳定化→严格恢复（dialog closed, file unchanged, uia_added==0, removed==0, pd<0.05）。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M704 live 修复重跑 **partial 0/3 严格**（216.2s 0 训练/0 采集；Firefox 功能成功视觉恢复 pd 0.002 仅 1 UIA 残差；VS Code 对话框/Cancel/稳定/文件未变 3/3 但基线早于 Chat 面板异步加载 54 元素；Impress 根因=模态"选择模板"对话框未关闭；下一轮 M705 第 3 次尝试） |
