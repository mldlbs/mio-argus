# M204 预注册：真实 QGIS **点击-环境反馈闭环试点**（安全对话框按钮任务）

> 日期：2026-12-16（今日训练预算 13.0/600 分钟；0 采集）
> 目标：验证 M5 的**闭环**——环境枚举候选 → M202/M203 排序器 top-1 → 真实点击 → UIA/窗口反馈验证 → 无变化 fallback top-k。
> 不是新训练大模型：把冻结 ViT 视觉 + metadata 排序器（M203 trio，5-fold 69.1% top-1）在全 68 可召回行上拟合导出推理权重；
> 在**在线的真实 QGIS 主窗口**上做安全任务（只点会开对话框/窗口的按钮，点完即关闭对话框，不保存/不改项目）。
> `expected_delta:` 4 个安全任务中，top-1 候选命中目标按钮，且点击后环境反馈能检测到新窗口/对话框；闭环任务成功 **≥3/4（75%）**；
> 记录每任务尝试次数、反馈类型、点击/验证延迟，并对照 8B QGIS 29.2% 与 2B active-zoom 62.5% 的参照（任务不同，不可直接比）。
> `stop_rule:` 一次试点；QGIS bridge 启动连试 2 次失败，或可用安全任务 <3 个 ⇒ 记录 blocker，下一步转 2B active-zoom 蒸馏；若至少 3 个任务完成但闭环成功率 <50% ⇒ 记录并改反馈/候选；**不再加离线视觉特征**。
> 成本：0 新采集（实时交互不落训练集）；训练导出 <1 分钟 + 试点 <15 分钟；预算 600 分钟/天。

## 1. 实时设置

- 启动 QGIS（`D:\QGIS\bin\qgis-ltr.bat` + `experiments/qgis/qgis_bridge/_startup.py`，`eval_transfer.ensure_qgis` 同款）；QGIS bridge ping 最多 2 次尝试。
- 环境候选：用 pywinauto UIA 枚举 QGIS 主窗口内 `Button`（非空文本、尺寸≥8×8，按名字去重）的 rect（屏幕坐标）；
- 目标安全任务（固定 4 个，按 QGIS UIA 名称）：`Data Source Manager`、`Layout Manager…`、`New Print Layout…`、`Style Manager…`；
  指令模板 `click the '<name>' button`（与评测集同风格）。
- 模型/特征（与 M203 相同）：
  - 先取 M202/M203 缓存的全 68 可召回行（tight/wide ViT CLS）拟合全量 PCA32×2、54 维 metadata 标准化；
  - MLP 118→64→64→1 全量训练 80 epoch（seed 20261216）并导出权重到 `artifacts/computer_use_inloop/m204_live_ranker.pt`；
  - 在线候选：从当前 QGIS 截图取每个按钮 rect 的 tight（pad0.5×）和 wide（pad2.0×）ViT CLS；metadata 用 UIA 字段（text/cls=Button/kind=uia/control_type=Button/enabled/path/shortcut/objectName 空）构造；
  - 同一模型给候选打分、降序（top-1/2/3）。
- 闭环：对每个任务：
  1. 记录所有可见 top-level 窗口标题/句柄 + 点击前截图；
  2. 取 top-1 候选，pyautogui 点击其中心；
  3. 等 1.0s，读取可见顶层窗口集合（UIA / EnumWindows），若出现**新窗口/对话框标题**（或窗口集合变化）⇒ 反馈=SUCCESS；否则反馈=NO_CHANGE（不计成功）；
  4. SUCCESS：用 Esc/关闭新窗口 恢复主界面（最多等 1.5s），继续下一任务；
     NO_CHANGE：尝试 top-2，再 top-3（最多 3 次点击，记录 attempts）；
  5. 任务成功 = 3 次内环境反馈 SUCCESS；同时离线记录 top-1 候选名字是否 == 目标 UIA 名（top-1 accuracy，仅诊断）。
- 若某个目标按钮在实时 UIA 中不存在 → 标记 unavailable 并从分母排除（若可用 <3 则按 stop rule 转 blocker）。

## 2. 指标与判据（锁定）

| 指标 | 判据 |
|---|---|
| 可用安全任务数 | ≥3（否则 stop rule 转 blocker） |
| **闭环任务成功** | **≥3/4（≥75%）** 为通过；2/4 为 partial；≤1/4 失败 |
| top-1 候选命中目标 | 诊断，应 ≥3/4；否则反馈/候选有问题 |
| 反馈检测 | 至少 3 个任务检测到新窗口/对话框变化；记录窗口标题 |
| 延迟 | 记录每次点击+反馈等待（1.0s 固定）+模型推理；不用于与历史 8B 口径直接比 |

**边界**：实时 QGIS 主窗口的 UIA 按钮命名清楚，是比旧 `eval_qgis`/QGIS 对话框任务更**容易**的子集；本试点验证闭环管线与反馈检测，
不是端到端视觉定位的泛化证据、不覆盖纯像素/无 UIA 场景、任务数仅 4、单软件单机；不直接与 8B 29.2% 或 2B A3u 62.5% 作比值主张。

## 3. 失败分支

- bridge 启动 2 次失败 ⇒ 记 blocker；下一步 `M205` 改做 2B GUI-Actor active-zoom 蒸馏试点（或纯离线 QGIS 任务）。
- 可用任务 <3 或反馈检测不稳 ⇒ 记录，修复反馈（EnumWindows/UIA 标题）后仅再试一次，仍失败转蒸馏。
- 全程不保存/关闭项目，不修改 QGIS 配置/数据。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 预注册实时 QGIS 闭环：4 个安全对话框按钮任务；top-1→点击→新窗口反馈→top-k fallback；≥3/4 成功通过；bridge 2 次失败转蒸馏 |
