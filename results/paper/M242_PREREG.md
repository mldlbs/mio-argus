# M242 预注册：**优化观测接入 live 3 步闭环**并逐步骤测活跃延迟（5 个 M234 安全对话框任务）

> 日期：2026-12-17（今日训练预算 12.6/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.6 训练分钟；live ≤30 分钟）
> 背景：`M241` 证明缓存主窗 wrapper + 定向六类 UIA + bridge structure 把 live 观测 1950.9ms→**262.73ms（strong）**，候选集与基线完全一致（235 项，Jaccard 1.0，Project top1）；但尚未接入真实闭环。`M234` 在旧慢观测（~2s）下 3 步本地化闭环 5/5 strong。本步将 M241 优化观测接入同 5 个任务，逐步骤计时（观测/评分/活跃）并验证闭环不回退。
> `moves:` M5 成本+多步闭环集成：把真实观测优化落地到 live 3 步闭环，测每一步实际活跃延迟（både main-state 观测与对话框作用域观测），验证保留 strong 成功率。
> `expected_delta:` 同 5 个安全任务完整 3 步闭环 **≥4/5 = strong**（M234 基线 5/5）；**每步活跃延迟中位（obs+score）≤500 ms**（目标 ~100–300ms；对比 M241 静态 263.63ms、M240 旧 2021.9ms）；恢复必须 100%；报告每步观测/评分/活跃延迟与分位、菜单/对话框/取消成功与窗口标题；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（不接触 live 标签）；同一优化观测逻辑（cached qg wrapper + targeted UIA + bridge structure）；仅 5 个安全任务 + `取消` 白名单；点击后 2.5s 等窗口、1.0s 关闭验证、失败才 fallback；若完整 <4/5 或恢复失败或每步活跃中位 >500ms，记录 boundary/blocker；不重训 Florence。

## 1. 5 个任务与协议（同 M234；观测替换为 M241 优化版）

| # | Step1 菜单 | Step2 菜单项 | Step3 本地化按钮 |
|---|---|---|---|
| 1 | Project | Properties…（Project Properties — CRS） | `取消` |
| 2 | Settings | Custom Projections…（Options — User Defined CRS） | `取消` |
| 3 | Settings | Interface Customization…（Interface Customization） | `取消` |
| 4 | Settings | Options…（Options — User Defined CRS） | `取消` |
| 5 | Raster | Raster Calculator…（Raster Calculator） | `取消` |

- 策略：确定性 M220 重训 7,745 参数 ranker（旧 68+fanout 175，4 变体=972；54 维；hidden64；seed20261216；CPU ~35-45s；无 live 标签）；
- **优化观测**：预取 `qg` wrapper 一次；`fast_obs(qg,"targeted")` = bridge `structure` actions/widgets + 缓存 `qg` 按六类 `descendants(control_type=...)`（MenuItem/TreeItem/Button/TabItem/Edit/ListItem）+ dedupe；返回候选与观测耗时（含 bridge+UIA+dedupe；与 M241 相同实现，已验证与旧 `qgis_observation` 候选集 Jaccard 1.0）；
- Step1：优化观测 → menubar 区域过滤（中心屏内 y<60）→ 指令 `Click the '<menu>' menuitem` → 白名单菜单 + y≤60 → 点击，0.75s 后用优化观测验证 y>50 MenuItem 增加 ⇒ 菜单打开；
- Step2：优化观测扩展池 → 指令 `Click the '<item>' menuitem` → 白名单 5 项且 y>45 → 记录目标 enabled → 点击，等待 2.5s → 新可见顶层窗口 A（选面积最大 hwnd）⇒ 对话框打开；保留进入 Step3；
- Step3：用 per-hwnd UIA 作用域（win32gui 枚举 QGIS pid 可见顶层 hwnd + `Desktop(backend='uia').window(handle)` 读取所需的 UIA 控件）只取对话框窗口控件，指令 `Click the '取消' button` → 归一化文本==`取消` 且屏内 → 点击，等待 1.0s → 验证 dialog_hwnd 不再可见；失败才 fallback；
- 收尾 Esc/close_dialogs，验证无遗留新窗口、dropdown 回 baseline、bridge ping ok ⇒ restored；恢复失败立即中止；
- **逐步骤计时**：每任务记录 step1/2/3 的 `obs_ms`、`score_ms`、`active_ms = obs_ms + score_ms`；汇总 15 步的 active 中位/均值/p25/p75 与分步中位；
- **完整 3 步成功** = step1/2/3 选择正确+safe+验证（菜单打开/对话框打开/取消关闭）且无 fallback 且 restored。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 完整 3 步 ≥4/5 **且** 每步活跃中位 ≤500ms **且** 恢复 5/5 | **strong** |
| 完整 3 步 ≥4/5 但活跃中位 501–1000ms | partial |
| 完整 <4/5 或活跃中位 >1000ms 或恢复失败 | fail / blocker |

- 报告每步详细延迟、窗口标题、entry enabled/cancel 候选与 restore；0 采集、未重训 Florence；不外推其他应用/口径。

## 3. 边界

- 5 个任务同 M234（仅优化观测实现）；active 延迟仅观测+特征+评分，不含固定等待/点击；单 QGIS/235 候选；优化观测在菜单打开/对话框状态下的候选正确性由步骤成功验证；0 采集；未重训 Florence。
