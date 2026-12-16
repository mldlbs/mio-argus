# M225 预注册：**低词面重叠 hard paraphrase** live 压力测试（同一 10 个安全对话框控件）

> 日期：2026-12-17（今日训练预算 0.5/600 分钟；采集 1/2；本步 0 采集；live ≤30 分钟；确定性 M220 配方 CPU 重训 ≤0.5 分钟）
> 背景：`M220` 在 10 个安全对话框控件上精确 10/10、改写 10/10；但 M220 的改写都保留了目标名称的 distinctive 名词（layout manager/print layout/spatial bookmark/GeoPackage 等），`lexical2` 也 10/10——因此 M220 证明的是**词面检索/模板归一化**，尚未证明低词面重叠的自然语言语义映射。`M224` 两步闭环选择 14/14 全对但完整 5/7 partial。
> 本步刻意做**证伪压力测试**：同一 10 个安全控件，10 条人工 hard paraphrase 尽量避开目标标签的 distinctive 词（如 `Create a blank page for making a map poster` → `New Print Layout…`、`Add a throwaway drawing surface` → `New Temporary Scratch Layer…`、`Edit how layers are drawn` → `Style Manager…`），用同一 M220 小策略（7,745 参数 env-feedback ranker）+ 同 live 191 候选池做闭环；同时报告 lexical2。
> `moves:` M5 自然语言鲁棒性证伪/定界：判断环境反馈策略是否能处理无名称重叠的语义改写；决定下一阶段是继续模板方法还是转向语义蒸馏/更强文本编码。
> `expected_delta:` 10 条 hard paraphrase live 闭环成功：**≥7/10（≥70%）= strong**、**5–6/10（50–60%）= partial**、**≤4/10 = fail**；若 **≤2/10（<25%）** 记语义瓶颈 blocker 并按 §5 转向语义教师蒸馏（不重复同配置、不重训 Florence）。同时对照 M220 同任务 10/10（词面改写基线）与 lexical2。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；仅确定性复用 M220 旧+fanout 配方（不接触本轮 live 标签）；仅点击 10 个白名单安全控件，验证新对话框窗口后关闭恢复；若 ≤2/10 或任何恢复失败记录 blocker 并停止，不调参重试；不重训 Florence。

## 1. 10 条 hard paraphrase 映射（目标标签 = live 候选文本，安全白名单同 M220）

| # | 目标标签 | hard paraphrase（低词面重叠） |
|---|---|---|
| 1 | `Data Source Manager` | `Open the window for adding data connections` |
| 2 | `Layout Manager…` | `Manage saved map compositions` |
| 3 | `Style Manager…` | `Edit how layers are drawn` |
| 4 | `New Print Layout…` | `Create a blank page for making a map poster` |
| 5 | `New Spatial Bookmark…` | `Save this place on the map for later` |
| 6 | `New GeoPackage Layer…` | `Add a layer from a single-file SQLite database` |
| 7 | `New Shapefile Layer…` | `Add a layer from an ESRI vector file` |
| 8 | `New SpatiaLite Layer…` | `Add a layer from a compact embedded spatial database` |
| 9 | `New Temporary Scratch Layer…` | `Add a throwaway drawing surface` |
| 10 | `New Mesh Layer…` | `Add a 3D grid dataset` |

- 边界：6 vs 8 都描述单文件嵌入式空间数据库（GeoPackage vs SpatiaLite），语义上接近，可能歧义；按预注册不临时换句；
- 候选池/策略：live `qgis_observation` + dedupe（~191 候选）；M220 确定性重训 ranker（旧 68 + fanout 175，4 变体=972，seed20261216，54 维特征，hidden64，7,745 参数）；短语提取/文本清理同 M220；无 live 标签；
- 独立验证：点击前可见窗口集合；点击后 1.1s 出现新可见顶层窗口（≥40×30、非 tooltip）⇒ `dialog_opened`；记录标题，WM_CLOSE 关闭（必要时 Esc/bridge close_dialogs），验证无残留新窗口且 bridge ping ok ⇒ `restored`；
- 闭环成功 = 模型 top-1 文本对应目标标签 **且** `safe_whitelist` **且** `dialog_opened` **且** `restored`；若 top-1 非白名单则不点击记 `blocked_safety` fail；若选到其他白名单控件（错误目标）也会打开错误对话框但会被关闭，按 fail 记录（安全）。

## 2. 判据（锁定）

| 10 条 hard paraphrase 闭环成功 | 判定 |
|---|---|
| **≥7/10（≥70%）** | **strong**：低词面重叠语义改写也可解（超出词面模板） |
| **5–6/10（50–60%）** | partial：部分语义泛化，记录哪些描述有重叠/可解 |
| **≤4/10** | fail：当前词面特征策略不能处理无名称重叠自然语言；若 **≤2/10（<25%）** 记语义瓶颈 blocker，转语义教师蒸馏/更强文本编码（不重复同配置） |

## 3. 边界

- 10 个任务仍是 QGIS 安全工具栏对话框入口；只打开对话框后取消/关闭，不写文件/不改项目；
- hard paraphrase 是人工写定的 10 条（不是大规模 NL 基准）；6 与 8 语义相近；单应用/单布局；
- 0 采集；小 CPU 重训计入训练预算（约 0.5 分钟）；0 新数据；不重训 Florence；结果不外推跨软件。
