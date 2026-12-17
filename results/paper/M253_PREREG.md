# M253 预注册：fresh-process Notepad **新建标签页 → 关闭新建标签页** 可逆动作（3 trials）

> 日期：2026-12-17（今日训练预算 18.3/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.8 训练分钟；live ≤30 分钟）
> 背景：`M251` fresh-process Notepad 2 步菜单项动作 3/3 strong（打开 `文件`→`新建标签页`→TabItem 增加），但发现现代 Notepad **跨进程恢复会话标签**（trial baseline TabItem=1/2/3，各增加一个后留下未关闭标签）；本步在同一 episode 内先通过菜单 `新建标签页` 创建新标签（TabItem +1），再重新打开 `文件` 菜单点击实测项 **`关闭选项卡`**（UIA 探针确认文本为 `关闭选项卡`，enabled=True），验证 TabItem 回到基线（新建标签关闭、既有标签保留），随后仅终止新进程清理（不输入/不保存）。
> `moves:` M5 跨应用可逆动作/会话恢复：M251 创建标签但遗留会话增长；M253 用真实菜单项关闭新建标签并验证 TabItem 回到基线，完成可逆跨应用状态改变。
> `expected_delta:` 3 trials 完整 4 步（打开 `文件`→`新建标签页` Tab+1→重开 `文件`→`关闭选项卡` Tab 回基线）+ 清理：**3/3 = strong、2/3 = partial、≤1/3 = fail/blocker**；清理必须 3/3（新 pid 消失）；记录每步 top1/rect/class/control_type/enabled、MenuItem/TabItem 计数、pixel diff、实际标签文本、清理；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；每 trial 启动新 Notepad；仅白名单菜单/菜单项：`文件`、`新建标签*`、`关闭选项卡`；任何清理失败立即中止；结束只终止本次新 pid（不触碰已有 Notepad）；若关闭项不可用、TabItem 未恢复、或 ≤1/3 记 blocker；不重训 Florence。

## 1. 协议（3 trials；每 trial 全新 Notepad 进程；UIA-only）
- 策略：M220 7,745 参数 ranker 确定性重训（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；CPU ~30-50s；无 Notepad/live 标签）；
- 每 trial：
  1. 记录已有 Notepad pids；启动全新 `notepad.exe`；找新 pid 主窗、focus、等待 0.8s；缓存 UIA wrapper；
  2. 基线 UIA-only 候选：记录 `base_n_menu`（MenuItem 数，预期 4）与 `base_n_tab`（TabItem 数，实际以当前会话为准）；基线截图；
  3. **Step1**：指令 `Click the '文件' menuitem` → 评分/白名单点击；等待 0.8s；采集 after1；验证菜单打开（MenuItem 增加或 pd>0.05）；在 after1 MenuItem 查找文本以 `新建标签` 开头且 enabled 的目标（预期 `新建标签页`）；
  4. **Step2**：指令 `Click the '<target_new>' menuitem` → 评分/点击；等待 1.0s；采集 after2；验证 `n_tab_after2 > base_n_tab`（预期 +1）；
  5. **Step3**：重新打开 `文件` 菜单：基于 after2 池评分/点击 `Click the '文件' menuitem`；等待 0.8s；采集 after3；验证菜单打开；在 after3 MenuItem 找文本 == `关闭选项卡` 且 enabled 的项（UIA 探针实测存在，rect `[145,544,222,29]`）；
  6. **Step4**：指令 `Click the '关闭选项卡' menuitem` → 评分/点击；等待 1.0s；采集 after4；验证 `n_tab_after4 == base_n_tab`（新标签关闭、既有标签保留；记录 actual tab counts/titles & pixel diff）；
  7. 仅终止本次新启动 Notepad pid（不保存/不交互），等待确认 cleanup（新 pid 消失，remaining=[]）；不触碰已有 Notepad；
  8. trial 成功 = Step1/2/3/4 全部选择正确+safe+clicked+验证（菜单开/Tab+1/菜单开/Tab 回基线）且 cleanup_ok；
- 3 trials 顺序；任何清理失败立即中止并记录；不要求跨 trial 像素基线恢复；结束确认无新 Notepad 进程残留，已有进程未动。

## 2. 判据（锁定）

| 3 trials 完整成功 | 判定 |
|---|---|
| **3/3（100%）** | strong |
| **2/3（66.7%）** | partial |
| **≤1/3** | fail（或清理 <3/3 记 blocker） |

- 清理必须 3/3；0 采集、未重训 Florence；不输入/保存；不外推其他菜单项/跨语言语义翻译。

## 3. 边界

- 现代 Notepad 中文 UI/3 trials/每 trial fresh 进程；UIA-only；仅打开/关闭新建标签页（不关闭既有标签、不输入/保存/写文件）；若系统弹保存提示（新建空白标签通常不会）将按实记录并中止/清理；0 采集、未重训 Florence；确定性重训 ~0.8 分钟。
