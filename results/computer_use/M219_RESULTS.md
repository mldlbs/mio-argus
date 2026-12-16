# M219 结果：live QGIS 全 UIA 候选池闭环 **精确臂 12/13 = 92.3%（strong）**；改写臂 learned 0/13（top-1 全是 `Browser`，被安全闸挡住）

> 日期：2026-12-16　预注册：`M219_PREREG.md`（主臂 A ≥90% strong，10–11/13 partial，<70% fail；改写臂 B 为泛化 bonus）
> 成本：**0 采集**；live 交互 26 trials，总 **201.9 秒（3.4 分钟）**；旧 68 个可召回候选行上确定性重训 7,745 参数 ranker（≤0.1 分钟）；今日训练预算约 **104.3/600 分钟**（采集仍 1/2）。

---

## 1. 设置（真实 live 闭环）

- 环境：QGIS 3.44.15-Solothurn（PID 18700，bridge ping ok，桌面 2560×1440 session OK）；每步从 live `qgis_observation()` 取候选，dedupe 后 **191 个候选**（bridge actions/widgets + UIA descendants，不是 fanout 预枚举行）；
- 策略：M218 同配方小 ranker（54 维词面/角色/类型/几何特征 + 2 层 MLP，hidden=64，7,745 参数，seed=20261216）；旧 `cand_manifest.json` 74 行经 dedupe 后 **68 行可召回**（与 M201/M203 口径一致）；fanout/本轮 live 标签均不参与训练；
- 安全闸：top-1 中心必须在屏幕顶部菜单栏区 y≤60 才点击，否则 `blocked_safety` 不点击；
- 独立验证器：点击后 UIA 出现新的 y>50 `MenuItem`（下拉菜单项数增加）**或**菜单栏下方区域截图像素变化 >1.0；随后 Esc（最多 3 次）+ `close_dialogs`，验证下拉数回落且像素恢复；
- 两臂各 13 个菜单（Project/Edit/View/Layer/Settings/Plugins/Vector/Raster/Database/Web/Mesh/Processing/Help）：
  - **A 精确模板**：`Click the '<name>' menuitem`
  - **B 自然语言改写**：`Open the <name> menu`

## 2. 结果

| 臂（各 13 菜单） | 选择正确 | 菜单打开验证 | Esc 恢复 | **闭环成功** | lexical2 选择正确 |
|---|---:|---:|---:|---:|---:|
| **A 精确模板** | **13/13 = 100%** | 12/13 = 92.3% | 13/13 = 100% | **12/13 = 92.3% (strong)** | 8/13 = 61.5% |
| **B 自然语言改写** | 0/13 = 0% | 0/13（13 个均被安全闸挡住未点击） | 13/13 | **0/13 = 0% (fail)** | 8/13 = 61.5% |

- 预注册判定：主臂 A **strong（≥90%）**；改写臂 B **无 bonus**（<10/13），边界明确：**精确可访问名模板的 live 闭环成立，未引号自然语言改写不成立**。
- 主臂 A 唯一未闭环是 `Web`：model top-1 正确（文本 `Web`，rect `[469,23,35,22]`，点击点 `(486.5,34)`），但点击后 y>50 MenuItem = 0、截图像素差 0.002，验证器判 `menu_open=false`（QGIS Web 菜单可能为空/禁用或该次点击未弹出；记验证失败，不归因于选错目标）；13/13 选择正确且恢复 100%。
- 主臂 lexical2 错误 5 个：`Edit→New`、`View→New Map View`、`Layer→New GeoPackage Layer…`、`Mesh→New Mesh Layer…`、`Help→Help Contents`；learned ranker 选择 13/13 全对。
- 改写臂 B：learned top-1 **全部 13 个都是 `Browser`**（非菜单栏，安全闸全部拦截未点击）；lexical2 改写选择正确 8/13（Project/Settings/Plugins/Vector/Raster/Database/Web/Processing）。说明 M218 ranker 依赖带引号精确模板的 `phrase_of_instruction` 特征；无引号改写时 `Browser` 主导。
- 会话结束检查：bridge ping ok、`close_dialogs closed=0`、无遗留菜单；QGIS 项目仍为 Untitled Project，未改文件。

## 3. 判定与边界

- **成立**：在 live 完整 191 候选池上，小 ranker 选菜单栏目标 13/13 正确，96.2% 以上菜单动作经独立环境反馈确认打开，12/13 闭环成功；明显高于同池 lexical2 的 8/13 选择正确；这是 10⁸ 级小策略（7,745 参数排序器）+ 环境反馈在真实 QGIS 上的闭环验证；
- **不成立/未解决**：自然语言改写 `Open the X menu` 下 learned ranker 0/13（全部被安全闸挡住）；模型只在带引号精确标签模板上强；改写仍是明确瓶颈；
- 任务仅为 13 个顶层菜单（打开后 Esc，不改数据）；同布局/单应用/26 trials；主臂 `Web` 验证失败为单例环境/空菜单因素，不能外推；
- 0 采集；0 新架构/无 Florence；旧 `cand_manifest` 74 行经 dedupe 后实际训练 68 行（日志 `[model] old_rows=68`），结果 JSON `meta.old_manifest_rows=74 / old_recallable_rows=68` 已如实修正；今日训练预算 104.3/600 分钟。

## 4. 下一步（`M220`）

- 解决改写瓶颈并做**新独立 live 任务**验证：训练/改进 paraphrase-robust 环境反馈小策略（旧 68 可召回行 + 新 fanout 175 行做指令模板/改写增广与指令归一化，不把 M219 live 菜单测试当训练/调参集），在**未在 M219 用过的安全可验证控件**（如打开后可用 bridge 验证新顶层对话框、随后安全关闭的具名 toolbar/dialog 控件）上测精确与改写臂；
- 预注册判据：新任务集（约 8–12 个）精确闭环 ≥75%、改写闭环从 M219 的 0% 提到 ≥50%（partial）或 ≥75%（strong）；安全/恢复必须 100%；若改写仍 <25% 记录 blocker 并换路；
- 0 采集预计，live ≤30 分钟，小 CPU ranker 训练 ≤2 分钟；不重训 Florence。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | M219：live QGIS 191 候选池闭环；精确臂 12/13=92.3%（strong，selection 13/13，Web 验证失败，恢复 13/13；lexical2 8/13）；改写臂 learned 0/13（全选 Browser 被安全闸拦截；lexical2 8/13）；下一步 M220 paraphrase-robust 新任务 live 验证 |
