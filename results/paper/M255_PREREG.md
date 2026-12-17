# M255 预注册：fresh-process Notepad **菜单→对话框→Esc 恢复** 跨应用多步闭环（3 trials）

> 日期：2026-12-17（今日训练预算 18.9/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.7-0.8 训练分钟；live ≤30 分钟）
> 背景：`M248`/`M250` Notepad 菜单打开/顺序恢复 6/6 strong；`M251` `文件→新建标签页` 3/3 strong（但跨进程会话保留标签）；`M253` `关闭选项卡` 0/3 fail 且会话标签累积 4→7（已停该配置）。本步改测跨应用 **菜单→模态对话框→Esc 关闭恢复**：`文件` 菜单中 UIA 探针已确认 `页面设置`（enabled=True，`MenuFlyoutItem`，rect `[145,475,222,29]`）。打开该对话框不输入/不保存/不写文件，Esc 关闭；预期无持久会话副作用。
> `moves:` M5 跨应用多步闭环与安全恢复：从 Notepad 菜单打开/顺序恢复（M248/M250）与新建标签副作用（M251/M253）扩展到“打开菜单→点击安全对话框项→验证新窗口出现→Esc 关闭→验证窗口消失/主窗恢复”。
> `expected_delta:` 3 trials 的“打开 `文件` 菜单（UIA 验证菜单打开）→在打开的菜单中唯一找到 enabled `页面设置`→评分/点击→检测到同新 pid 新顶层对话框窗口（非主窗）→Esc（最多 2 次）后新窗口消失且主窗仍在/UIA 状态回基线→仅终止新 pid 清理”完整成功 **3/3 = strong、2/3 = partial、≤1/3 = fail/blocker**；清理必须 3/3；记录每步 top1/rect/class/type/enabled、对话框窗口标题/类/矩形/按钮文本、像素差、窗口计数、Esc 次数、清理；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入文本/不点击对话框内部字段/不保存/不写文件；每 trial 启动新 Notepad；仅点击白名单 `文件` 与打开菜单中的 `页面设置`；任何清理失败立即中止；结束只终止本次新 pid（不触碰已有 Notepad）；若 `页面设置` 不可用、未检测到对话框、Esc 后新窗口不消失、或 ≤1/3 记 blocker；不重训 Florence；不重复 Notepad close-tab 配置。

## 1. 协议（3 trials；每 trial 全新 Notepad 进程；UIA-only 候选池）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；CPU ~30-50s；无 Notepad/live 标签）；
- 每 trial：
  1. 记录已有 Notepad pids；启动全新 `notepad.exe`；找新 pid 主窗（>200×100，class/title 含 Notepad/记事本）、focus、等待 0.8s；缓存 UIA wrapper；
  2. 基线 UIA-only 候选（M247 类型集合、dedupe），记录 baseline `n_menuitem`（预期菜单栏 4）、顶层窗口数（新 pid 可见顶层窗，预期 1 主窗）、基线截图；
  3. **Step1**：指令 `Click the '文件' menuitem`；评分/安全闸（归一化文本==`文件`、enabled、屏内）点击；等待 0.8s；采集 after1 UIA + 截图；菜单打开验证 = `n_menuitem` 增加或 `pixel_diff > 0.05`；在 after1 MenuItem 中查找 `text == '页面设置'` 且 enabled 的目标；
  4. **Step2**：指令 `Click the '页面设置' menuitem`；在同一 after1 UIA 池评分/安全闸（归一化文本==`页面设置`、enabled、屏内）点击；等待 1.0s；采集 after2 截图；通过 `Desktop(backend="uia").windows(visible_only=True)` 枚举 `process_id in new_pids` 的可见顶层窗，排除本次主窗后若有面积 >100×80 的额外窗口 → `dialog_windows`（记录 title/class/rect/handle），并抓取其 Button 文本（仅记录不点击）；同时计算 `pixel_diff_after_click`；**对话框出现** = 至少一个额外顶层窗口出现；
  5. **关闭/恢复**：按 Esc，等待 0.8s；重新枚举新 pid 顶层窗与 UIA；若额外窗口仍存在，再按 Esc 等待 0.8s（最多 2 次），记录 `esc_attempts`；**恢复** = 不再有额外顶层窗口（仅主窗）且主窗仍可见；采 restored 截图计算 `pixel_diff_restore`（vs 基线），记录主窗 UIA `n_menuitem_restore`/tab 数；不要求像素严格为 0，但必须记录（UIA/窗口恢复为主判据）；
  6. 仅终止本次新启动 Notepad pids（不保存/不交互），`cleanup_check` 确认新 pid 消失（`remaining=[]`）；不触碰已有 Notepad；不输入/不保存；
  7. trial 完整成功 = Step1 正确+safe+clicked+菜单打开 & target 找到 & Step2 正确+safe+clicked & 对话框出现 & 恢复（额外窗口消失且主窗仍在）& cleanup_ok；
- 3 trials 顺序；任何清理失败立即中止并记 blocker；结束后确认无新 Notepad 进程残留；0 写入文件。

## 2. 判据（锁定）

| 3 trials 完整成功 | 判定 |
|---|---|
| **3/3（100%）** | strong |
| **2/3（66.7%）** | partial |
| **≤1/3** | fail（或清理 <3/3 记 blocker） |

- 清理必须 3/3；0 采集、未重训 Florence；不输入/不保存；不外推其他菜单项/对话框/跨语言语义翻译。

## 3. 边界

- 现代 Notepad 中文 UI；`页面设置` 是安全只读打开/取消对话框（不点确定/不应用/不写文件）；每 trial fresh 进程；UIA-only 精确可访问名（`文件`/`页面设置`）；仅 Notepad 单应用试点；0 采集、未重训 Florence；确定性重训 ~0.7-0.8 分钟。
