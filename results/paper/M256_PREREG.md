# M256 预注册（blocking-instrument 诊断探针，1 trial）：Notepad `文件→页面设置` 对话框检测与 Esc 恢复

> 日期：2026-12-17（今日训练预算 20.2/600 分钟；采集 1/2；本步 **0 采集、0 训练**；live ≤10 分钟）
> 背景：`M255` 0/3 fail 但为检测/wiring 问题：`文件` 菜单打开 3/3、`页面设置` top1 选中/点击 3/3，但“同新 pid 额外顶层窗”检测 0/3；pd2 在 trial1=0.0045、trial2/3≈1.647；因 `dialog_appeared=False` 未发 Esc，pd_restore≈1.648。需要 blocking-instrument 诊断：点 `页面设置` 后到底出现什么（主窗内新增 UIA 控件/按钮、所有进程的新顶层窗、还是仅像素变化），Esc 能否关闭并恢复。
> `moves:` 解除 M255 的仪器歧义（blocking-instrument）：不评策略，直接通过 UIA 精确点击已由 M255 验证的 `文件`→`页面设置`，用更广观测判定模态/对话框是否存在及 Esc 恢复行为，决定跨应用 menu→dialog 路线是否可行。
> `expected_delta:` 1 次诊断 trial 产出足够判定证据：点击 `页面设置` 前后主窗 UIA 全量后代（control_type/text/rect/enabled）新增/消失差异、点击前后**所有进程**可见顶层窗口列表差异（pid/name/title/class/rect/handle）、像素差、随后**无条件** Esc（最多 2 次）后同样三类的恢复/残留；清理 1/1（仅终止本次新 pid，remaining=[]）；**诊断成功 = 能明确判定对话框/模态是否出现以及 Esc 是否使其消失/恢复**；若仍无法判定则记 blocker 并停止该路线；0 采集、0 训练。
> `stop_rule:` 一次预注册 live 探针 ≤10 分钟；0 采集、0 训练（不重训 M220，不评策略指标）；不输入文本/不点击对话框内部控件/不保存/不写文件；仅通过 UIA 精确点击 `文件` 菜单与打开菜单中的 `页面设置`；随后无条件 Esc 最多 2 次；结束仅终止本次新 Notepad pid；若仍无法判定或清理失败，记 blocker 并停止 Notepad dialog 配置；不重训 Florence。

## 1. 协议（1 trial；fresh Notepad；无模型）
1. 记录已有 Notepad pids；启动全新 `notepad.exe`；找新 pid 主窗（>200×100）、focus、等待 0.8s；记录主窗 title/class/handle/rect；
2. **基线观测**：
   - 所有桌面可见顶层窗（不限制 pid）：pid、进程名、title、class、rect、handle；
   - 主窗 UIA 全量后代：control_type、window_text、rect、enabled、class_name、automation_id（遍历 `win.descendants()`；对异常跳过）；另记录含文字的控件键集合；
   - 全屏截图（保存到 temp 路径仅作诊断，不入库）；记录时间戳；
3. 通过 UIA 找到主窗 MenuBarItem/MenuItem 文本 == `文件`，pyautogui 点击其矩形中心；等待 0.8s；观测菜单打开（MenuItem 数增加/`页面设置` 出现）；记录打开菜单项文本列表；截图；
4. 通过 UIA 在打开菜单（主窗后代）找 MenuItem 文本 == `页面设置` 且 enabled，点击其矩形中心；等待 1.2s；
5. **点击后观测**：重复基线三类观测（全进程可见顶层窗、主窗 UIA 全量后代、截图）；计算 vs 基线：
   - window_diff（新顶层窗列表，含 pid/name/title/class/rect）；
   - uia_added / uia_removed（按 (control_type, text, rect) 键，记录文本样本）；
   - 是否出现常见对话框按钮文本（`确定`/`取消`/`应用`/`帮助`/`关闭` 等，仅记录不点击）；
   - pixel_diff vs 基线 / vs 菜单打开图；
6. **无条件 Esc 恢复**：按 Esc 等待 0.8s，重复三类观测；若仍检测到对话框迹象（新顶层窗或 UIA 新增仍存在或 pixel 未回），再按 Esc 等待 0.8s 并观测（最多 2 次）；记录每次 window_diff、uia_added/removed、pixel_diff_restore；
7. 仅终止本次新启动 Notepad pids（不保存/不交互），`cleanup_check` 确认 remaining=[]、已有 Notepad 未被触碰；不输入文本/不保存/不写文件；
8. JSON 记录所有观测，结果判定按下方判据。

## 2. 判据（锁定）

| 诊断输出 | 判定 |
|---|---|
| 明确判定对话框/模态出现与否（窗口/UIA/像素证据一致），且 Esc 后明确判定消失/恢复与否，清理 1/1 | **diagnostic success** |
| 证据仍矛盾/无法判定对话框是否出现或 Esc 是否恢复，或清理失败 | **blocker（停止 Notepad dialog 配置）** |

- 本步不评策略成功率（M255 已验证策略选择 3/3）；不外推为 M5 多步成功；0 采集、0 训练。

## 3. 边界

- 现代 Notepad 中文 UI；仅 `文件`→`页面设置` 与 Esc；不点对话框内部控件；`页面设置` 未点确定/应用，不写文件；仅 1 次诊断；若确认为其他 pid 窗口或主窗内模态，记录实际形态供后续决定是否另立新配置；不重训 Florence。
