# M219 预注册：live QGIS 完整 UIA 候选池上的**闭环环境反馈策略**（13 菜单 × 精确/改写两臂）

> 日期：2026-12-16（今日训练预算 104.2/600 分钟；采集 1/2；本步 0 采集；live 交互 ≤30 分钟）
> 背景：`M218` 在全新离线 fanout 175 行（14 图）上环境反馈候选排序 top-1 **97.71%**（唯一标签 167/167=100%），但候选池是预先枚举的行、且指令为精确可访问名模板；尚未验证 live UIA 全树候选池上的闭环选择+状态反馈。
> 本步在 live QGIS 3.44.15（PID 18700，bridge ok，桌面 2560×1440）上做**真实闭环**：每一步从实时 `qgis_observation()` 全候选池（上一轮探测约 193 个 actions+widgets+UIA，随状态变化）取候选，M218 同配方小 ranker（仅旧 `cand_manifest.json` 74 行训练、7,745 参数 MLP、seed20261216，不在 live 数据上训练）对指令排序选 top-1；点击其中心坐标，然后用独立环境反馈验证状态变化（新出现下拉菜单项 / 屏幕像素变化），再 Esc 恢复并验证恢复。
> `moves:` 推进 M5 真实 GUI 的 **10⁸ 小策略 + 环境反馈闭环**：从离线候选池排序迈到 live 全树候选池 → 真实鼠标点击 → 独立环境状态验证。
> `expected_delta:` 主臂（精确具名菜单，13 个）闭环成功率 ≥90%（≥12/13，strong）/ 77–85%（10–11，partial）/ ≤9（<70%，fail）；副臂（自然语言改写 `Open the <name> menu`，13 个）报告是否泛化（≥10/13 为改写泛化 bonus）。较此前 M204 手工易例 4/4 / M205 改写闭环 0/4，给出学习排序器在 live 全候选池上的真实闭环数字与失败类型。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；**不**在 live 数据上训练或调参、不采集新训练集、不重训 Florence；仅安全点击**菜单栏区域**（top-1 必须落在 y≤60 的菜单栏内，否则不点击并记 fail），每步 Esc 恢复、验证无遗留菜单/对话框、QGIS 项目状态不变；若主臂 <50% 或桌面/验证器异常则记录 blocker，不重复同一配置。

## 1. 候选池与策略（锁定）

- live 候选池：每步前调用 `record_chain.qgis_observation()`（bridge actions/widgets + UIA descendants，dedupe/area 过滤后约 150–220 候选）；候选带 text/rect(xywh screen)/cls/kind/control_type/path/enabled；
- 指令臂：
  - **A 精确臂（13）**：`Click the '<name>' menuitem`，name ∈ {Project, Edit, View, Layer, Settings, Plugins, Vector, Raster, Database, Web, Mesh, Processing, Help}；
  - **B 改写臂（13）**：`Open the <name> menu`（同 13 个名称，无引号自然语言改写）；
- 策略：M218 同配方环境反馈 ranker（旧 74 行训练；54 维特征 + 7,745 参数 MLP；特征标准化/IDF 只用旧数据），在新采 live 候选池（约 193 个）上打分取 top-1；
- 安全闸：top-1 中心必须落在屏幕顶部菜单栏区（y≤60）且在屏幕内，否则不点击、记 `blocked_safety` fail；只点菜单栏不点下拉条目；
- 选择基线：同一候选池上的 `lexical2`（角色过滤 + IDF 词面，IDF 由当前帧候选文本估计）top-1 名称，仅报告不点击。

## 2. 独立验证器（不依赖策略分数）

- 点击前：Esc 清空，基准观察 `before`（记录 UIA 中 y>50 的 MenuItem 数、窗口列表、整屏截图 hash/局部像素）；应无下拉菜单打开；
- 点击 top-1 中心后 0.7s：观察 `after`；**菜单打开**判定 = (y>50 的 MenuItem 候选数相对 before 增加 ≥1) 或 (菜单栏下方区域截图平均像素变化 > 阈值)；
- 选中目标正确 = top-1 候选 text（strip）等于该步目标 menu name；
- 闭环成功 = 选中目标正确 **且** 菜单打开 true **且** 点击后恢复 Esc 成功（`restored`：after_esc 后 y>50 MenuItem 数回到 before 水平，无新顶层对话框，bridge ping ok）；
- 每步记录：target、arm、n_cands、model_top1_text、model_top1_rect、lexical2_top1_text、selected_correct、menu_open、dropdown_items_before/after、pixel_diff、restored、click_ms；失败时记录错误类别。

## 3. 判据（锁定）

| 主臂 A（13 精确菜单）闭环成功 | 判定 |
|---|---|
| **≥12/13（≥90%）** | **strong**（若 B 改写臂也 ≥10/13，记“改写泛化”bonus；若 B <7/13，明确边界：只对精确标签） |
| 10–11/13（77–85%） | partial |
| ≤9/13（<70%）或主臂 <50% | fail：记录失败分类与 blocker，不重复同一配置 |

## 4. 边界

- 测试对象是 13 个 QGIS 顶层菜单（只打开下拉后 Esc，无文件/状态改动）；不是跨软件/复杂多步任务；同一布局；
- 指令名称与 UIA 可访问名一致；改写臂仅为固定模板改写，不是全面自然语言；
- live 候选池包含桥/QAction 与 UIA 重复候选，dedupe 后约 150–220；M218 训练集只有旧 74 行，属跨状态迁移；
- 0 采集、0 新训练预算（仅复用旧 74 行确定性重训 ≤0.1 分钟）；不把结果外推为通用 GUI 能力。
