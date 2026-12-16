# M220 预注册：改写鲁棒环境反馈策略 + **新独立 live 安全对话框控件任务**（10 任务 × 精确/改写）

> 日期：2026-12-16（今日训练预算 104.3/600 分钟；采集 1/2；本步 0 采集；live ≤30 分钟）
> 背景：`M219` 在 live 191 候选池上精确模板 `Click the '<name>' menuitem` 闭环 **12/13 = 92.3% strong**（选择 13/13，Web 验证失败，恢复 13/13；lexical2 仅 8/13）；但改写 `Open the <name> menu` learned **0/13**（top-1 全是 `Browser`，被安全闸挡）——模型依赖带引号精确模板特征。
> `moves:` 推进 M5 真实 GUI 自然语言闭环：训练**改写鲁棒的小环境反馈策略**（旧 `cand_manifest` 68 可召回行 + 新 fanout 175 行，加无引号/同义/动词模板增广；改进 phrase 提取与候选文本标准化；M219 live 菜单测试**不**参与训练/选参），并在**未在 M219 用过的 10 个安全具名对话框/工具控件**上测 live 闭环。
> `expected_delta:` 新 10 任务集（精确臂与改写臂各 10）：精确闭环 ≥75%（≥8/10，pass；≥9/10 strong）；改写闭环从 M219 的 0% 提到 ≥50%（≥5/10 partial）/ **≥75%（≥8/10 strong）**；安全/恢复 100%；报告 lexical2 对照、失败类型。
> `stop_rule:` 一次预注册 live 会话（20 trials ≤30 分钟）；小 ranker 训练只在旧 68 + fanout 175 上（CPU ≤2 分钟；不把本轮 live 标签用于训练）；仅点击白名单 10 个安全控件，点击后验证新顶层窗口并安全关闭；若改写闭环 <25%（<3/10）、精确 <75% 或恢复失败，记录 blocker 且不重复同一配置；不重训 Florence。

## 1. 新独立 live 任务集（10 个安全具名控件，均只打开对话框随后取消/关闭）

| # | 目标标签（live 候选文本） | 改写臂自然语言指令 |
|---|---|---|
| 1 | `Data Source Manager` | `Open Data Source Manager` |
| 2 | `Layout Manager…` | `Open Layout Manager` |
| 3 | `Style Manager…` | `Open Style Manager` |
| 4 | `New Print Layout…` | `Create a new print layout` |
| 5 | `New Spatial Bookmark…` | `Add a new spatial bookmark` |
| 6 | `New GeoPackage Layer…` | `Create a new GeoPackage layer` |
| 7 | `New Shapefile Layer…` | `Create a new shapefile layer` |
| 8 | `New SpatiaLite Layer…` | `Create a new SpatiaLite layer` |
| 9 | `New Temporary Scratch Layer…` | `Create a temporary scratch layer` |
| 10 | `New Mesh Layer…` | `Create a new mesh layer` |

- 精确臂指令：`Click the '<label>' button`（沿用训练模板）；
- 候选池：每步 live `qgis_observation()` 全候选池（~191，dedupe），不是离线行/不是 M219 菜单测试；
- 验证器：点击前记录可见顶层窗口集合；点击后 0.9s 出现**新的可见顶层窗口**（面积≥40×30、非 tooltip）即 `dialog_opened=true`；记录新窗口标题/class；随后对每个新窗口使用 M204 同款 `WM_CLOSE`（必要时 Esc / bridge `close_dialogs`）安全关闭；验证无遗留新窗口且 bridge ping ok 即 `restored=true`；
- 闭环成功 = top-1 候选文本正确（strip 后等于目标标签/清理后名称）**且** `dialog_opened` **且** `restored`；
- 安全闸：top-1 必须命中 10 个白名单控件文本且在屏幕内，否则不点击记 `blocked_safety` fail；不点击任何菜单项/文件动作/未知控件。

## 2. 改写鲁棒策略（M220 方法）

- 训练数据：旧 `cand_manifest.json` 68 可召回行 + 新 fanout 175 行（所有候选池来自对应帧，fanout 行来自 14 帧同组候选）；
- 每条训练行生成 4 个指令变体：原指令 + `Open the <clean_name>` + `Select <clean_name>` + `Use the <clean_name> tool`（`clean_name` 去掉末尾 `…`/`...`）；976 条变体样本；
- phrase 提取改进：优先取引号内文本；无引号时剥离前导动词（open/click/select/use/create/add/...）与末尾角色词（button/menu/control/...），候选文本同步去尾部省略号（特征用副本，输出目标仍用原候选）；
- 特征/模型仍为 M201 54 维 + `Ranker(hidden=64)`（7,745 参数）；IDF 仅在旧+fanout 候选文本上估计；特征标准化仅在训练候选上；Adam lr1e-3/wd1e-4、80 epochs、full-batch、seed=20261216；
- 不接触本轮 live 标签；不修改/不重训已关闭 Florence。

## 3. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 精确闭环 ≥9/10 **且** 改写闭环 ≥8/10 | **strong**：改写鲁棒策略在独立 live 对话框任务成立 |
| 精确闭环 ≥8/10 **且** 改写闭环 ≥5/10（但未达 strong 或精确 8/10） | partial：改写有改进但需继续 |
| 精确闭环 <8/10 **或** 改写闭环 <3/10 **或** 恢复失败 | fail：记录 blocker/失败分类，不重复同配置 |

## 4. 边界

- 10 个任务都是 QGIS 主工具栏安全对话框入口；只打开后取消/关闭，不写文件、不改项目数据；单应用/单布局；
- 改写指令是本轮固定 10 条自然语言短语（人工写定，不是大规模自然语言基准）；
- 训练含 fanout 175 行（M218 曾作为 held-out，本轮起转为训练）；独立评测是这 20 个 live trials；
- 0 采集；小 CPU 训练预计 <2 分钟（计入训练预算）；live ≤30 分钟；结果不外推跨软件。
