# M250 预注册：fresh-process Notepad **3 菜单顺序打开/Esc/UIA 恢复**（2 sequences ×3 menus=6 menu steps）

> 日期：2026-12-17（今日训练预算 17.0/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.7-0.8 训练分钟；live ≤30 分钟）
> 背景：`M248` 在 fresh-process Notepad 上单菜单打开/清理 6/6 strong；`M247` 显示跨 trial 像素恢复漂移（UIA 菜单恢复 6/6、像素 5/6）。本步在同一 fresh Notepad 进程内顺序测试 3 个中文菜单（`文件`→`编辑`→`查看`），每个菜单打开后按 Esc 并以 **UIA MenuItem 数恢复基线 4** 作为恢复标准（不要求像素基线；每 sequence 独立新进程消除跨 trial 漂移）。
> `moves:` M5 跨应用顺序状态稳健性：从 M248 单菜单打开扩展到同进程 3 菜单顺序打开/Esc 恢复，验证每次菜单状态回到基线再进入下一个任务；结束时仅终止新进程。
> `expected_delta:` 2 个 fresh-process 序列 ×3 菜单 = **6 menu steps** 的“UIA-only 选中精确中文菜单 → 点击 → 验证菜单弹出（UIA MenuItem 数增加或像素差>0.05）→ Esc（最多 2 次）后 UIA MenuItem 数回基线 4”完整成功 **≥5/6 = strong、4/6 = partial、≤3/6 = fail**；**进程清理必须 2/2**（新 pid 消失）；记录每步 top1/rect/class/control_type/enabled、MenuItem before/after/restore、pixel diff、Esc 次数、清理；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入文本/不保存任何文件；每 sequence 启动新 Notepad；仅点击白名单中文菜单；若某菜单打开/恢复失败，记录并继续下一菜单（但该步骤 fail）；任何进程清理失败立即中止；结束只终止本次新 pid（不触碰已有 Notepad）；若 ≤3/6 或清理 <2/2 记 blocker；不重训 Florence。

## 1. 协议（2 sequences ×3 menus =6 steps）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；CPU ~45s；无 Notepad/live 标签）；
- 每 sequence（共 2 次）：
  1. 记录已有 Notepad pids；启动全新 `notepad.exe`；等待找新 pid 的主窗（class/title 含 Notepad/记事本，>200×100），`set_focus`，等待 0.8s；
  2. 缓存该窗口 UIA wrapper；顺序 3 步 `文件`、`编辑`、`查看`：
     - 基线采集 UIA-only 候选（类型 Button/CheckBox/ToolButton/MenuItem/TabItem/Edit/ListItem/TreeItem/RadioButton/ComboBox/SplitButton；dedupe）并记录 `base_n_menu`（预期 4）；基线截图；
     - 指令 `Click the '<menu>' menuitem`；UIA-only 池评分 top1；whitelist 归一化文本 == menu lower、enabled、屏内；点击 top1 中心；等待 0.8s；采集 after UIA 候选与截图；**菜单打开** = `n_menu_after > base_n_menu` 或 `pixel_diff_after > 0.05`；记录 top1/rect/class/control_type、n_menu after、pd_after；
     - 按 Esc 等待 0.4s；采集 UIA 候选 `n_menu_restore`；若仍 > base_n_menu，再按 Esc 等待 0.4s 再采集（最多 2 次），记录 esc_attempts；**UIA 恢复** = `n_menu_restore == base_n_menu`；不要求像素恢复；
     - menu step 成功 = 选择正确+safe+clicked & 菜单打开 & UIA 恢复；
  3. 3 菜单结束后终止本次新启动 Notepad 进程（仅新 pid、不保存/不交互），等待确认无新 pid 残留（`cleanup_ok`）；不要求新进程以外的像素恢复；
- 记录每 sequence 的 3 个 menu step 结果、最终状态（预期检查文件/编辑/查看菜单计数）、进程清理；全部结束后确认无新 Notepad 进程残留，已有 Notepad 未动；0 写入文件。

## 2. 判据（锁定）

| 6 menu steps 完整成功 | 判定 |
|---|---|
| **≥5/6（≥83.3%）** | strong（且清理 2/2） |
| **4/6（66.7%）** | partial（清理 2/2） |
| **≤3/6 或清理 <2/2** | fail / blocker |

- 清理必须 2/2（每 sequence 新 pid 消失），否则立即中止并记 blocker；0 采集、未重训 Florence；不输入/保存；不外推菜单项选择/跨语言语义翻译。

## 3. 边界

- 现代 Notepad 中文 UI/3 菜单/2 fresh-process sequences/6 menu steps；UIA-only 精确可访问名（文件/编辑/查看）；仅打开菜单→Esc→UIA 计数恢复，不点击菜单项、不输入/保存；0 采集；未重训 Florence；确定性重训 ~0.7-0.8 分钟。
