# M257 预注册：修正检测后的 fresh-process Notepad **菜单→主窗内嵌页面设置对话框→Esc 恢复**（3 trials）

> 日期：2026-12-17（今日训练预算 20.2/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 1.3 训练分钟；live ≤30 分钟）
> 背景：`M255` 0/3 fail 是检测口径错 + wiring：页面设置实际打开**主窗内嵌模态对话框**（`M256` 诊断：主窗 UIA 新增 36 控件含 `页面设置`/`确定` `[510,444,75,23]`/`取消` `[591,444,75,23]`，无新顶层窗；Esc 1 次后 UIA 0 diff、pd_restore=0.0042）。本步用修正后的全量 UIA 差异检测 + 无条件 Esc 重跑 M255 策略闭环（M220 7,745 参数策略重训）。
> `moves:` M5 跨应用多步闭环与安全恢复：从 Notepad 菜单打开（M248/M250）与新建标签（M251/M253 边界）扩展到“策略选中 `文件`→打开→策略选中 `页面设置`→点击→UIA 验证主窗内嵌对话框出现→无条件 Esc→UIA/像素恢复→清理”。
> `expected_delta:` 3 trials 完整成功（Step1 `文件` top1/safe/clicked + 菜单打开；Step2 `页面设置` top1/safe/clicked + 主窗 UIA 新增含页面设置/确定/取消的对话框控件；Esc 最多 2 次后 UIA added/removed=0 且 pd_restore<0.05；清理 3/3）**3/3 = strong、2/3 = partial、≤1/3 = fail/blocker**；记录每步 top1/rect/class/type/enabled、UIA added/removed 数/样本、对话框按钮文本、pd1/pd2/pd_restore、Esc 次数、清理；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入文本/不点击对话框内部控件/不保存/不写文件；每 trial 启动新 Notepad；仅点击白名单 `文件` 与打开菜单中的 `页面设置`；无条件 Esc 最多 2 次；任何清理失败立即中止；结束仅终止本次新 pid；若 UIA/像素仍矛盾、恢复失败、或 ≤1/3 记 blocker（不重复同配置）；不重训 Florence；不重复 Notepad close-tab 配置。

## 1. 协议（3 trials；每 trial 全新 Notepad 进程；UIA-only 候选池）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；CPU ~30-80s；无 Notepad/live 标签）；
- 每 trial：
  1. 记录已有 Notepad pids；启动全新 `notepad.exe`；找新 pid 主窗、focus、等待 0.8s；缓存 UIA wrapper；记录主窗 title/class/handle/rect；
  2. 基线：UIA-only 候选池（M247 类型集合、dedupe，供策略评分）记录 `base_n_menuitem`；**全量主窗 UIA 后代**（`win.descendants()`：control_type/text/rect/class/enabled）键集合 `base_uia_keys`；基线截图；
  3. **Step1**：指令 `Click the '文件' menuitem`；M251.score_click_target 评分/安全闸/点击；等待 0.8s；M247.capture_uia 得 after1；截图算 pd1；菜单打开 = after1 MenuItem 数增加或 pd1>0.05；在 after1 MenuItem 找 `text == '页面设置'` 且 enabled；
  4. **Step2**：指令 `Click the '页面设置' menuitem`；在 after1 候选池评分/安全闸/点击；等待 1.2s；采集 after2 全量 UIA 与截图；计算 UIA vs 基线 `added/removed`（键 = (text, rect, class_name, control_type)）与 added 文本样本；pd2；**对话框出现** = UIA 新增控件数 >5 且新增文本含 `页面设置` 或（`确定` 且 `取消`），或 pd2>0.05 且 UIA 有新增；
  5. **无条件 Esc 恢复**：按 Esc，等待 0.8s；采集全量 UIA + 截图；计算 vs 基线的 UIA added/removed 与 pd_restore；若未恢复（added/removed!=0 或 pd_restore≥0.05），再按 Esc 等待 0.8s 并观测（最多 2 次）；记录 esc_attempts；**恢复** = UIA added/removed=0 且 pd_restore<0.05；不要求点击 确定/取消；
  6. 仅终止本次新启动 Notepad pids（不保存/不交互），`cleanup_check` 确认 remaining=[]；不触碰已有 Notepad；不输入/不保存；
  7. trial 完整成功 = Step1 正确+safe+clicked+菜单打开 & target 找到 & Step2 正确+safe+clicked & 对话框出现 & 恢复 & cleanup_ok；
- 3 trials 顺序；任何清理失败立即中止并记 blocker；结束确认无新 Notepad 残留；0 写入文件。

## 2. 判据（锁定）

| 3 trials 完整成功 | 判定 |
|---|---|
| **3/3（100%）** | strong |
| **2/3（66.7%）** | partial |
| **≤1/3** | fail（或清理 <3/3 记 blocker） |

- 清理必须 3/3；0 采集、未重训 Florence；不输入/不保存；不外推其他菜单项/对话框/跨语言语义翻译；不把 `页面设置` Esc 恢复外推为可逆状态改变（未确认任何状态改变，只是打开/取消）。

## 3. 边界

- 现代 Notepad 中文 UI；`页面设置` 是安全对话框（未点确定/应用，不写文件）；每 trial fresh 进程；UIA-only 精确可访问名（`文件`/`页面设置`）；仅 Notepad 单应用试点；0 采集、未重训 Florence；确定性重训 ~1.3 分钟；本步不重复 M253 close-tab。
