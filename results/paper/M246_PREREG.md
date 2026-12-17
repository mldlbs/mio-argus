# M246 预注册：**4 步双 toggle 状态序列**（同一 episode 交错两个 checkable 动作，逐步 checked 验证并恢复基线）

> 日期：2026-12-17（今日训练预算 14.7/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5 训练分钟；live ≤30 分钟）
> 背景：`M244` 可逆 checkable toggle `Temporal Controller` 5/5 strong；`M245` 3 个其他动作×2 trials = 6/6 strong（Show Map Tips/Show Unplaced Labels/Filter Browser checked 翻转/恢复全部成功）。本步检验**顺序状态追踪**：同一 episode 连续 4 次策略点击，交错操作两个 checkable 动作，每步后读 bridge `checked` 验证预期状态，最后两个动作均回基线。3 个序列 ×2 trials = 6 trials：
> 1. `Show Map Tips`（True→False）→ `Filter Browser`（False→True）→ `Filter Browser`（True→False）→ `Show Map Tips`（False→True）
> 2. `Show Unplaced Labels`（False→True）→ `Temporal Controller`（False→True）→ `Temporal Controller`（True→False）→ `Show Unplaced Labels`（True→False）
> 3. `Filter Browser`（False→True）→ `Show Unplaced Labels`（False→True）→ `Filter Browser`（True→False）→ `Show Unplaced Labels`（True→False）
> `moves:` M5 真实 GUI 状态追踪组合：从单动作 toggle 扩展到同一 episode 两个动作交错 4 步的状态序列，验证每步环境状态读取正确并能最终完全恢复。
> `expected_delta:` 6 trials 完整 4 步状态序列（每步选择/点击/checked 翻转验证正确且最终涉及动作全部回基线）**≥5/6 = strong、4/6 = partial、≤3/6 = fail**；恢复必须 6/6；记录每步 top1/enabled/rect/class/control_type/checked 前后/pixel diff、最终 pixel/key 恢复与 latency；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（不接触 live 标签）；UIA-only 候选池；仅点归一化文本等于该步目标动作名的白名单候选；每步读 bridge checked 验证；任何状态不可恢复时尝试一次反向恢复点击，仍失败立即中止并记 blocker；若 ≤3/6 或恢复失败记 blocker；不重训 Florence。

## 1. 协议（6 trials = 3 序列 ×2）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；CPU ~33s；无 live 标签）；
- 观测：UIA-only（缓存 qg wrapper，类型含 Button/CheckBox/ToolButton/MenuItem/TabItem/Edit/ListItem/TreeItem/RadioButton/ComboBox），dedupe；bridge `structure` 仅验证 `checked`；
- 每 trial：
  1. 清对话框/Esc，focus；读涉及动作的基线 checked（记录），基线截图与候选池；
  2. 按序列 4 步依次：当前 observation → 指令 `Click the '<action>' button` → top1 白名单（clean_text+lower+去& == 目标动作 lower）、enabled、屏内 → 点击 → 等待 1.0s → 读 bridge checked 应与该步预期相反于前值（每一步预期翻转）→ after 截图/候选 diff；记录该步 top1/rect/class/control_type/enabled、checked 前后、pixel diff、obs/score ms；
  3. 4 步后读所有涉及动作的 checked，应全部等于基线；采集最终截图/候选，计算 restore pixel diff 与 key 对称差；ping ok；
  4. **恢复** = 所有涉及动作 checked == 基线 且 ping ok；若某动作未恢复，进行最多 1 次该动作同指令/白名单恢复点击（记录 recovery），仍失败立即中止并记 blocker；
  5. **trial 完整成功** = 4 步每步选择正确+safe+clicked+checked 翻转正确（且未用 recovery）且最终恢复基线；
- 每 trial 记录所有步骤与最终恢复数据；0 点击非白名单控件；不改文件/项目；结束确认 QGIS 4 动作状态回基线（Temporal False、Show Map Tips True、Show Unplaced Labels False、Filter Browser False）。

## 2. 判据（锁定）

| 6 trials 完整 4 步序列成功 | 判定 |
|---|---|
| **≥5/6（≥83.3%）** | strong |
| **4/6（66.7%）** | partial |
| **≤3/6** | fail（≤3/6 或恢复失败记 blocker） |

- 恢复必须 6/6，否则 fail/blocker 并中止；0 采集、未重训 Florence；不外推其他动作/软件。

## 3. 边界

- 4 个 checkable 动作/3 序列/6 trials/单 QGIS；UIA-only 观测（M244 验证）；动作 checked 状态验证用 bridge；0 采集、未重训 Florence；确定性重训 ~0.5 分钟。
