# M251 预注册：fresh-process Notepad **2 步菜单项动作**——打开 `文件` 菜单 → 点击 `新建标签页` → 验证 TabItem 1→2 → 清理

> 日期：2026-12-17（今日训练预算 17.5/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5 训练分钟；live ≤30 分钟）
> 背景：`M248` fresh-process Notepad 单菜单打开 6/6 strong；`M250` 2 个 fresh-process 顺序打开 `文件/编辑/查看` 并 Esc/UIA 恢复 6/6 menu steps strong、清理 2/2。本步扩展为**菜单项动作改变应用状态**：每 trial 新 Notepad → 打开 `文件` 菜单 → 在打开后的 UIA 菜单项候选池中点击安全的新建标签页项 → 验证 TabItem 数量增加（1→2）→ 终止新进程清理（不输入/不保存）。
> `moves:` M5 跨应用状态改变闭环：从 Notepad 菜单打开扩展到菜单项选择导致真实 UI 状态变化（新标签页），用 UIA TabItem 计数独立验证并安全清理。
> `expected_delta:` 3 trials 的“打开文件菜单 → 找到并点击 `新建标签*` 菜单项 → TabItem 数 1→2 → 新进程清理”完整成功 **3/3 = strong、2/3 = partial、≤1/3 = fail/blocker**；清理必须 3/3；记录每 trial top1/rect/class/control_type、菜单项实际文本、MenuItem 数、TabItem 数前后、pixel diff、清理；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入文本/不保存/不写文件；每 trial 启动新 Notepad；仅点击 `文件` 菜单与打开菜单中文本以 `新建标签` 开头的启用菜单项；任何进程清理失败立即中止；结束只终止本次新 pid（不触碰已有 Notepad）；若菜单项不存在、状态未增加或 ≤1/3 记 blocker；不重训 Florence。

## 1. 协议（3 trials；每 trial 全新 Notepad 进程）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；CPU ~30-50s；无 Notepad/live 标签）；
- 每 trial：
  1. 记录已有 Notepad pids；启动全新 `notepad.exe`，找新 pid 主窗、focus、等待 0.8s；缓存 UIA wrapper；
  2. 基线 UIA-only 候选（类型 Button/CheckBox/ToolButton/MenuItem/TabItem/Edit/ListItem/TreeItem/RadioButton/ComboBox/SplitButton；dedupe）；记录 baseline `n_menuitem`（预期 4）与 `n_tabitem`（预期 1）；记录基线截图；
  3. **Step1**：指令 `Click the '文件' menuitem`；在基线 UIA 池评分 top1；安全闸归一化文本==`文件`、enabled、屏内 → 点击；等待 0.8s；采集 after1 UIA 候选与截图；验证菜单打开（`n_menuitem` 增加或 `pixel_diff>0.05`）；在 after1 MenuItem 候选中查找文本以 `新建标签` 开头且 enabled 的目标（记录实际完整文本/rect/class→预期唯一）；
  4. **Step2**：指令 `Click the '<target_text>' menuitem`（使用上一步 UIA 观察到的完整文本）；在 after1 UIA 池评分 top1；安全闸归一化文本==target lower、enabled、屏内 → 点击；等待 1.0s；采集 after2 UIA 候选与截图；验证 `n_tabitem_after > n_tabitem_base`（预期 1→2）；记录 top1/rect/class/control_type、tab 前后、pixel diff；
  5. 终止本次新启动 Notepad 进程（仅新 pid，不保存/不交互），确认 `cleanup_ok`（新 pid 消失、remaining=[]）；不触碰已有 Notepad；不输入/保存；
  6. trial 完整成功 = Step1 正确+safe+clicked+菜单打开 & target 找到 & Step2 正确+safe+clicked+TabItem 增加 & cleanup_ok；
- 3 trials 顺序；任何清理失败立即中止并记 blocker；不要求跨 trial 像素恢复；结束确认无新 Notepad 进程残留。

## 2. 判据（锁定）

| 3 trials 完整成功 | 判定 |
|---|---|
| **3/3（100%）** | strong |
| **2/3（66.7%）** | partial |
| **≤1/3** | fail（或清理 <3/3 记 blocker） |

- 清理必须 3/3；0 采集、未重训 Florence；不输入/保存；不外推其他菜单项/跨语言语义翻译。

## 3. 边界

- 现代 Notepad 中文 UI；新建标签页是无文本输入的状态改变；每 trial fresh 进程避免跨 trial 漂移；UIA-only 精确可访问名（Step1 `文件`，Step2 打开菜单中实际 `新建标签*` 文本）；仅 Notepad 单应用试点；0 采集、未重训 Florence；确定性重训 ~0.5 分钟。
