# M245 预注册：3 个其他 **checkable 动作**可逆 toggle 泛化（6 trials；UIA-only 候选池 + bridge `checked` 验证）

> 日期：2026-12-17（今日训练预算 14.2/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5 训练分钟；live ≤30 分钟）
> 背景：`M244` 在 `Temporal Controller`（checkable=True, checked=False）上达 **5/5 strong**：UIA-only 候选池正确选中真实 CheckBox/QToolButton（rect `[689,49,32,31]`），bridge `checked` False→True→False 5/5，像素差 after≈7.496/restore≈0.001、候选 diff 4→0。M244 修复了 M243 的坐标/非 checkable 假设问题。本步测试**3 个其他 enabled checkable 动作**（覆盖基线 True/False）泛化：
> `moves:` M5 真实 GUI 状态反馈泛化：验证可逆 checked 状态控制不局限于 Temporal Controller，可在其他 checkable 工具栏动作及不同基线状态（True/False）上成立。
> `expected_delta:` 6 trials（3 动作 ×2）完整 toggle+restore（选中并点击 → bridge checked 翻为相反值 → 再点同按钮 → checked 回基线，且像素/候选变化可恢复）**≥5/6 = strong、4/6 = partial、≤3/6 = fail**；恢复必须 6/6；记录每个动作基线/翻转/恢复 checked、top1/enabled/rect/class/control_type、pixel diffs、候选 diff；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（不接触 live 标签）；UIA-only 候选池（缓存 qg wrapper，含 CheckBox/ToolButton）；仅点归一化文本等于目标动作名的白名单候选；每 trial 必须恢复 checked 基线，否则立即中止并记 blocker；若 ≤3/6 或恢复失败记 blocker；不重训 Florence。

## 1. 动作与 6 trials（每动作 2 trials；bridge 实测 checkable=True, enabled=True）

| # | 动作文本 | 基线 checked | 预期翻转 |
|---|---|---|---|
| 1 | `Show Map Tips` | True（M244 probe） | True→False→True |
| 2 | `Show Unplaced Labels` | False | False→True→False |
| 3 | `Filter Browser` | False | False→True→False |

- 每动作 2 trials（第 1/2 动作交替或顺序固定：动作1 trial1/2、动作2 trial1/2、动作3 trial1/2）；若基线状态与表不同，仍以实际 bridge 基线为准做翻转/恢复验证，并记录；
- 观测：缓存 `qg` wrapper 的 UIA descendants（Button/CheckBox/ToolButton/MenuItem/TabItem/Edit/ListItem/TreeItem/RadioButton/ComboBox），dedupe；**不含 bridge action 候选**（避免坐标不一致）；bridge `structure` 仅验证目标 action 的 `checkable/checked/enabled`；
- 联盟/策略：M220 7,745 参数 ranker；指令 `Click the '<action>' button`；安全闸：归一化文本 == 目标动作 lower、enabled=True、点击点在屏内；top1 不在白名单/缺候选 → 不点击记 fail；
- 每 trial：读基线 checked → 基线截图/候选 → 点击 → 1.0s 读 checked 应翻为 `not baseline` → after 截图/候选 diff → 再观察同池评分/点击同一按钮 → 1.0s 读 checked 应回 baseline → restored 截图/候选 diff；**restored** = checked==baseline 且 ping ok；若未恢复立即中止；
- trial 完整成功 = 首次选择正确+safe+clicked & checked_after == not baseline & 二次选择正确+safe+clicked & checked_restored == baseline & restored（无 fallback）；
- 记录像素差（after/restore）与候选 key symdiff；不点击其他控件；不改文件/项目。

## 2. 判据（锁定）

| 6 trials 完整成功 | 判定 |
|---|---|
| **≥5/6（≥83.3%）** | strong |
| **4/6（66.7%）** | partial |
| **≤3/6** | fail（≤3/6 或恢复失败记 blocker） |

- 恢复必须 6/6（checked 回基线），否则 fail/blocker 并中止；0 采集、未重训 Florence；不外推其他动作。

## 3. 边界

- 3 动作可能 UIA control type 不同（CheckBox/QToolButton 等）或长短文本不同；若某动作无 UIA 候选/选中错误/checked 不翻转，按实记录 fail 不换任务；单 QGIS/6 trials；0 采集、未重训 Florence；确定性重训 ~0.5 分钟。
