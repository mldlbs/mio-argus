# M703 结果：非画布 live 闭环新应用任务 **partial（0/3 任务成功，230.9s，0 训练/0 采集）**——三项均因实现/定位细节失败但反馈清晰：Impress 保存成功但文字输入未落地（.odp 6436B 无 marker）；Firefox 误点 `Search` TabItem（页面导航）而非 Edit 搜索框；VS Code `Ctrl+Shift+S` 未弹对话框且基线 UIA 在 8 轮内不稳定

> 日期：2026-12-29（M702 后按 stop_rule 转向 live UIA/闭环新应用；预注册 `M703_PREREG.md`；冻结 M220 7,745 参数 ranker（build_training_rows rows=243 variants=972 加载 41.5s）+ 通用反馈）
> 成本：0 训练/0 采集；live 230.9s；桌面探测 OK（2560×1440）；临时进程/profile 清理（脚本 finally 自清理）；未触碰 explorer/GIMP/QGIS。

## 1. 结果（`experiments/computer_use/m703_noncanvas_live_newapps.py` → `results/computer_use/m703_noncanvas_live_newapps.json`）
| 任务 | 成功 | 关键证据 | 失败诊断 |
|---|---:|---|---|
| LibreOffice Impress 输入 M703_OK + Ctrl+S .odp | 0/3 | 3/3 保存对话框（另存为 #32770）与 .odp 生成成功（6436B，含 content.xml）；`foreground_ok=False` | content.xml 无 M703_OK（text spans 空）→ F2+固定屏幕坐标(0.42W,0.45H) 点击未进入文本编辑/焦点未到；固定坐标未用窗口实际 rect |
| Firefox about:preferences 搜索 `tracking` | 0/3 | foreground_ok 3/3；clicked/selected_correct 3/3；输入后 UIA 60→91（+36/-5）、pd 6.21 | `M.find_cand(["Search",...])` 选中了 **TabItem "Search"（侧栏分类标签）**而非搜索输入框 → 点击导航到 Search 设置面板；清空/Esc 无法恢复原面板（restore pd 6.13、uia_added 36），tracking_text_hits=[] |
| VS Code Save As 取消严格恢复（UIA 稳定化） | 0/3 | foreground_ok 3/3；base 候选 75 | `Ctrl+Shift+S` 在 8s 内未弹 Save As 对话框（0/3）；基线 UIA 8 轮内不稳定（Electron 异步树变化）→ 需要改用 M674 验证过的命令面板 "Save As" 路径 + 窗口 rect 内点击 + 更合理的稳定/容差口径 |
- 结论：三项任务失败均为**可定位的实现问题**而非策略/反馈能力边界：Impress 需用窗口实际 rect 相对坐标 + 逐字符输入（或占位符 UIA 定位）；Firefox 需限定 control_type=Edit 的搜索框候选（排除 TabItem）；VS Code 需命令面板 "Save As"（M674 已验证可弹 #32770）并放宽基线 UIA 稳定口径（Electron 持续异步更新）。冻结 M220 ranker 加载与候选点击正常工作（Firefox clicked/selected_correct 3/3）。
- 诚实边界：partial；未改预注册判据；不宣称新任务成功或 screenshot-only 通用 GUI 已解/10¹⁰。

## 2. 下一步（M704，0 训练；live 桌面评估，3 trials/任务，预注册修正）
- 修复后重跑 M703 三个任务（判据：≥2/3 任务 ≥2/3 成功且恢复核对通过）：
  1. **Impress**：启动后 `win32gui.GetClientRect` + `ClientToScreen` 计算窗口内坐标：点击窗口中心聚焦→`F2`→在客户区 (0.45,0.40) 点击→`pyautogui.write("M703_OK", interval=0.06)`（不用剪贴板）→Esc→Ctrl+S 另存为 `.odp`→验证 content.xml 含 M703_OK；若失败则尝试直接双击标题占位符中心再输入。
  2. **Firefox Preferences**：候选筛选 **control_type == "Edit"** 且宽>180、位于顶部（y<350）的搜索框（排除 TabItem/Button）；用 M.click_text（单候选/Edit 列表）点击→粘贴 tracking→验证 UIA 新增/含 track 文本/pd 变化→Ctrl+A 清除→Esc→验证恢复（pd<0.05 且 uia 差 0）。
  3. **VS Code Save As**：点击编辑区（窗口 rect 相对）→Ctrl+Shift+P→粘贴 "Save As"→Enter→等待 #32770 另存为对话框（M674 路径）→M.click_text 冻结 ranker 点 Cancel→通用 UIA 稳定化（连续 2 次轮询变化集合稳定或最多 10s）→严格恢复：对话框关闭、file unchanged、uia_added/removed==0、pd<0.05；记录稳定轮询与残差。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M703 live 新应用任务 **partial 0/3**（230.9s 0 训练/0 采集；Impress 保存成功但输入未落地；Firefox 误选 Search TabItem；VS Code Ctrl+Shift+S 未弹框且基线 UIA 不稳；已定位实现问题 → M704 修复重跑） |
