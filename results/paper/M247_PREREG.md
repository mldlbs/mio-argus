# M247 预注册：跨应用环境反馈试点——**Notepad（中文 UI）菜单打开/恢复**（3 菜单 ×2 trials）

> 日期：2026-12-17（今日训练预算 15.5/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.8 训练分钟；live ≤30 分钟）
> 背景：QGIS 上已完成 2 步 14/14、3 步本地化 14/15、4 步 5/5、6 步 11/11、可逆 checkable toggle/序列等 strong；但全部在 QGIS。本步在**从未训练过的另一应用 Notepad**（Windows 现代 Notepad，空白/默认标签页，不输入/不保存任何文件、结束时仅终止新启动进程）上试点同一 UIA-only 7,745 参数环境反馈策略：观察 Notepad 主窗 UIA 候选（含 MenuItem/Button/TabItem 等），按精确可访问名打开菜单并向用户确认菜单弹出、Esc 关闭恢复。
> 实际 Notepad UI 语言（只读启动探针）：中文菜单项 **`文件`、`编辑`、`查看`**（另有窗口系统菜单 `系统`；无英文 Help 项）；因此任务用真实本地化菜单文本 `Click the '文件' menuitem` 等（不是跨语言语义翻译；验证策略在新应用/新控件树上按精确可访问名选择与验证）。
> `moves:` M5 跨应用泛化：把环境反馈策略（7,745 参数 ranker + UIA-only 候选池）从 QGIS 迁到全新应用 Notepad 的菜单任务，检验不依赖 QGIS 特定训练/坐标的跨应用可用性。
> `expected_delta:` 6 trials（`文件`/`编辑`/`查看` ×2）的“选中精确可访问菜单 → 点击 → 验证菜单弹出（像素 diff>0.05 或 UIA MenuItem 增加）→ Esc 恢复（restore pixel diff<0.05）→ 主窗正常”完整成功 **≥5/6 = strong、4/6 = partial、≤3/6 = fail**；记录每 trial top1/rect/class/control_type/enabled、pixel diffs、UIA MenuItem 数、窗口标题、restore；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入文本/不保存任何文件；仅点击 Notepad 白名单菜单项，点击后仅 Esc 关闭；任何恢复失败立即中止；结束时仅终止本次新启动的 Notepad 进程（不触碰用户已有 Notepad）；若 Notepad 启动/UIA 失败（≤1 次启动尝试重试上限 2）或 ≤3/6 记 blocker；不重训 Florence。

## 1. 协议（3 菜单 ×2 trials =6；UIA-only）

- 策略：确定性 M220 重训 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；CPU ~30-50s；无 Notepad/ live 标签）；
- Notepad 启动：记录已有 Notepad pids；启动空白 `notepad.exe`；等待/找本次新 Notepad 进程的可见顶层窗口（class Notepad 或标题含 Notepad/记事本，pid ∉ 已有 pids）；`set_focus`；不最大化/不 resize（保持原窗口），不输入任何字符；
- 观测：缓存 Notepad 主窗 `win` UIA wrapper；候选来自 `win.descendants()` 的控件类型 Button/CheckBox/ToolButton/MenuItem/TabItem/Edit/ListItem/TreeItem/RadioButton/ComboBox/SplitButton（字段 text/rect/enabled/cls/control_type/class_name/kind='uia'；dedupe）；不使用 QGIS bridge/坐标；
- 每 trial：
  1. Esc 清菜单，focus Notepad，等待 0.4s；采集基线截图（pyautogui 全屏 RGB）、基线候选与 MenuItem 列表；读基线像素/候选 keys；
  2. 指令 `Click the '<菜单文本>' menuitem`（菜单∈{文件,编辑,查看}）；在 UIA 候选池评分 top1；安全闸：归一化文本（clean_text+lower+去&）== 目标菜单 lower 且在屏内 → 点击 top1 中心，否则不点击记 fail；
  3. 等待 0.8s；采集 after 截图与 UIA 候选（MenuItem 数）；计算 `pixel_diff_after` 与 `menuitem_count_after`；**菜单弹出** = `pixel_diff_after > 0.05` 或 `menuitem_count_after > baseline_menuitem_count`；记录 top1/click/pts；
  4. 按 Esc（最多 2 次，间隔 0.3s）；等待 0.5s；采集 restored 截图/候选；计算 `pixel_diff_restore` vs baseline；**恢复** = `pixel_diff_restore < 0.05`（允许极小光标闪烁；另记录 UIA 候选差异）；
  5. trial 成功 = 首次选择正确+safe+clicked & 菜单弹出 & 恢复；
- 6 trials 顺序：文件×2、编辑×2、查看×2；每 trial 记录全部字段与耗时；任何恢复失败立即中止后续；结束时终止本次新启动 Notepad 进程（不保存，若系统弹出提示不交互——直接 terminate 进程，不触碰已有 pids），确认窗口消失。

## 2. 判据（锁定）

| 6 trials 完整成功 | 判定 |
|---|---|
| **≥5/6（≥83.3%）** | strong（跨应用 UIA 菜单打开/恢复成立） |
| **4/6（66.7%）** | partial |
| **≤3/6** | fail（≤3/6 或 Notepad 启动/UIA 失败记 blocker） |

- 恢复必须 6/6，否则 fail/blocker 并中止；0 采集、未重训 Florence；不外推菜单项选择/自然语言翻译；不输入/保存文件。

## 3. 边界

- 现代 Notepad 中文 UI、3 个可见应用菜单；任务仅为打开菜单→Esc，不选择菜单项、不改文档（默认标签页内容丢弃、终止进程不保存）；策略未在 Notepad 上训练；精确可访问名中文文本由 M220 词面/角色特征匹配（非跨语言翻译/语义理解）；
- 单应用试点，不主张通用 GUI；0 采集、未重训 Florence；确定性重训 ~0.8 分钟。
