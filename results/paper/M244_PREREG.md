# M244 预注册：真正的可逆 **checkable toggle**（`Temporal Controller`；bridge `checked` 状态 + UIA 实际按钮）

> 日期：2026-12-17（今日训练预算 13.7/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.6 训练分钟；live ≤30 分钟）
> 背景：`M243` 证明 `Show Spatial Bookmarks` 是 QAction(checkable=False)，点击后只展开/打开 Spatial Bookmarks 树（状态改变成功但同按钮无法关闭，0/1 中止并已手动折叠恢复）。本步改用 bridge 实测 **checkable=True, checked=False** 的 `Temporal Controller`，并读取其 bridge `checked` 状态作为环境反馈验证：点一次翻 True、再点一次回 False。
> 关键观测修正：UIA 中 `Temporal Controller` 实际是 **CheckBox QToolButton [689,49,32,31]**（class QToolButton），而 bridge action 坐标 [1164,53] 是另一套坐标，不能直接用于点击；M244 候选池改用**缓存主窗 wrapper 的 UIA 控件**（类型含 Button/CheckBox/ToolButton/MenuItem/TabItem/Edit/ListItem/TreeItem/RadioButton/ComboBox），不混入 bridge action 重复坐标；bridge structure 仅用于读 `checkable/checked` 状态验证。
> `moves:` M5 真实 GUI 状态反馈闭环：用真正 checkable 动作验证“点击翻状态 → 读环境状态确认 → 再点恢复 → 读状态确认恢复”，完成 M243 未验证成功的可逆状态改变。
> `expected_delta:` 5 trials 的“选中并点击 `Temporal Controller` → bridge checked 由 False 翻 True（状态改变）→ 再点同按钮 → checked 回 False 且无遗留/恢复基线”完整成功 **≥4/5 = strong、3/5 = partial、≤2/5 = fail**；恢复必须 5/5；记录每次 top1/enabled/rect/class/control_type、bridge checked before/after/restore、像素差、候选差；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（不接触 live 标签）；仅允许点击归一化文本 == `temporal controller` 的白名单 UIA 候选；每 trial 必须恢复 checked 基线，否则立即中止并记 blocker；若完整 ≤2/5 或恢复失败记 blocker；不重训 Florence。

## 1. 5 trials 协议（锁定）

- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；CPU ~33s；无 live 标签）；
- 观测：每步用缓存 `qg` wrapper + UIA 定向类型 `("Button","CheckBox","ToolButton","MenuItem","TabItem","Edit","ListItem","TreeItem","RadioButton","ComboBox")` 的 descendants（含实际屏幕 rect/class/control_type/enabled/text），dedupe；**不混入 bridge action 候选**（避免 M243 发现的 bridge/QAction 坐标重复/不一致）；记录观测耗时（含与 M241 同级的 UIA 查询）；
- 每 trial：
  1. focus 主窗，清对话框/Esc，等待 0.4s；读 bridge `structure` 中 actions 文本 == `Temporal Controller` 的 `checkable/checked/enabled/rect` 基线（预期 checkable=True, checked=False）；采集基线截图与候选池；
  2. 指令 `Click the 'Temporal Controller' button`，在 UIA 候选池评分 top1；安全闸：归一化文本（clean_text+lower+去&）== `temporal controller`、enabled=True、点击点在屏内；否则不点击记 fail；
  3. 点击 top1，等待 1.0s；读 bridge `checked`（验证翻转为 True）；采集 after 截图/候选池，计算 pixel_diff_after 与候选 key 对称差，记录 UIA top1 的 class/control_type/rect（应 QToolButton/CheckBox [689,49,32,31]）；
  4. 重新观测 UIA 候选池并同指令评分 top1（仍 whitelist），点击同一按钮，等待 1.0s；读 bridge `checked` 应恢复基线 False；采集 restored 截图/候选池，计算 pixel_diff_restore 与 key 对称差；
  5. 若 checked 未恢复基线，立即中止剩余 trials 并记 blocker；`restored` = checked==baseline 且无遗留弹窗/ping ok；若 pixel/候选未完全恢复也如实记录；
- trial 完整成功 = 首次选择正确+safe+clicked & checked_after True & 二次选择正确+safe+clicked & checked_restored False（=baseline）& restored & 无 fallback；
- 记录每 trial 的 checked 状态、pixel diffs、候选 diff、top1/enabled/class/control_type、观测/评分耗时；不点击其他控件；不改文件/项目。

## 2. 判据（锁定）

| 5 trials 完整成功 | 判定 |
|---|---|
| **≥4/5（80%）** | strong |
| **3/5（60%）** | partial |
| **≤2/5** | fail（≤2/5 或恢复失败记 blocker） |

- 恢复必须 5/5（checked 回基线），否则 fail/blocker 并中止；0 采集、未重训 Florence；不外推其他动作。

## 3. 边界

- 单一 checkable 动作/单 QGIS 主窗/5 trials；`Temporal Controller` 面板显示可能有异步动画，checked 状态是权威验证，像素差作为辅助；UIA-only 候选池不含 bridge 重复 action；若 UIA top1 不是 Temporal Controller/checked 不翻转，按实记录 fail/blocker；0 采集、未重训 Florence。
