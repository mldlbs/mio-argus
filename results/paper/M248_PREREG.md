# M248 预注册：**fresh-process 隔离**的跨应用 Notepad 菜单试点（每 trial 新进程；6 trials）

> 日期：2026-12-17（今日训练预算 16.2/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.7 训练分钟；live ≤30 分钟）
> 背景：`M247` 跨应用 Notepad 试点（未训练过 Notepad，UIA-only 候选池）中，菜单选择/打开 **6/6**（文件/编辑/查看精确中文可访问名；MenuItem 4→17/19/8），但 trial6 Esc 后像素恢复失败（pd 0.7621；UIA MenuItem 已回 4），按严格恢复 6/6 判 fail；其余 5/6 成功。本步用 **每个 trial 启动全新 Notepad 进程**隔离，消除跨 trial 屏幕/焦点漂移；每 trial 只做一次菜单打开验证，然后**仅终止本次新启动的 Notepad 进程**（不输入/不保存），恢复标准改为新进程/窗口消失 6/6。
> `moves:` M5 跨应用环境反馈稳健性：用 fresh-process 隔离重验 Notepad 菜单打开（选择/打开 6/6 已见），把跨 trial 状态漂移从任务中移除，并确认进程清理安全可靠。
> `expected_delta:` 6 trials（`文件`/`编辑`/`查看` ×2）的“新 Notepad 启动 → UIA-only 选择精确可访问菜单 → 点击 → 验证菜单弹出（UIA MenuItem 数增加或 pixel diff>0.05）→ 终止本次新进程并确认窗口/进程消失”完整成功 **≥5/6 = strong、4/6 = partial、≤3/6 = fail**；清理必须 6/6；记录每 trial top1/rect/class/control_type/enabled、MenuItem 数 before/after、pixel diff、进程清理、耗时；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入文本/不保存任何文件；每 trial 启动后仅点击白名单菜单项；无论成功失败 finally 只终止**本次新启动 pid**（不触碰已有 Notepad）；清理失败或启动/UIA 失败记录并尝试停止；若 ≤3/6 或清理 <6/6 记 blocker；不重训 Florence。

## 1. 协议（3 菜单 ×2 trials =6；每次全新 Notepad 进程）

- 策略：确定性 M220 重训 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；CPU ~30-50s；无 Notepad/live 标签）；
- 每 trial：
  1. 记录已有 Notepad pids（`before`），启动 `notepad.exe`；最多等待 20s 找本次新 pid 的可见主窗（class/title 含 Notepad/记事本，宽>200 高>100）；`set_focus`；等待 0.8s（窗口就绪）；
  2. 采集 UIA-only 候选（缓存主窗 wrapper；类型 Button/CheckBox/ToolButton/MenuItem/TabItem/Edit/ListItem/TreeItem/RadioButton/ComboBox/SplitButton；字段 text/rect/enabled/cls/control_type/class_name/kind='uia'；dedupe）；基线截图/候选 keys；记录基线 MenuItem 数（预期 4）；
  3. 指令 `Click the '<菜单>' menuitem`（菜单 ∈ {文件,编辑,查看}）；在 UIA 候选池评分 top1；安全闸：归一化文本（clean_text+lower+去&）== 目标菜单 lower、enabled、屏内；点击 top1 中心；否则不点击记 fail；
  4. 等待 0.8s；采集 after UIA 候选（MenuItem 数）与截图；**菜单弹出** = `pixel_diff_after > 0.05` 或 `n_menu_after > base_n_menu`；记录 top1/rect/class/control_type、pixel diff、MenuItem before→after、uia_added；
  5. 终止本次新启动 Notepad 进程（只新 pid；不保存/不交互），等待 0.6s；**清理** = 新 pids 全部消失且对应窗口不再可见（UIA/window 检查）；不要求跨 trial 像素基线恢复；
  6. trial 完整成功 = 选择正确+safe+clicked & 菜单弹出 & 清理成功；
- 6 trials：文件×2、编辑×2、查看×2；任何清理失败/启动失败立即中止并记录；结束后确认无新 Notepad 进程残留，已有 Notepad 进程未动。

## 2. 判据（锁定）

| 6 trials 完整成功 | 判定 |
|---|---|
| **≥5/6（≥83.3%）** | strong（跨应用 fresh-process 菜单选择/打开/清理成立） |
| **4/6（66.7%）** | partial |
| **≤3/6** | fail（≤3/6 或清理 <6/6 记 blocker） |

- 清理必须 6/6（新进程/窗口消失），否则 fail/blocker 并中止；0 采集、未重训 Florence；不输入/保存；不外推菜单项选择/自然语言语义。

## 3. 边界

- 现代 Notepad 中文 UI 3 菜单；每 trial 一次菜单打开后直接终止进程（不测试 Esc 像素恢复，上一轮 Esc UIA 恢复 6/6、像素 5/6）；UIA-only 精确可访问名；模型未在 Notepad 训练；0 采集/未重训 Florence；确定性重训 ~0.7 分钟。
