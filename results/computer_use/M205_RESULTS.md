# M205 结果：改写指令（无词面重叠）闭环 **语义成功 0/4**；新窗口反馈出现 4/4 假阳性 ⇒ 排序器无跨表述泛化，转蒸馏

> 日期：2026-12-16　预注册：`M205_PREREG.md`（通过：闭环 ≥2/4 且 visual top-1 ≥2 或优于 meta；不满足即停排序器调优，转 M206 蒸馏）
> 成本：**0 采集**；实时试点 + 小 metadata 拟合共 0.7 分钟（今日训练预算 ~14.7/600 分钟）

---

## 1. 设置

- 同一实时 QGIS 3.44.15 主窗（bridge 已在运行），55 个 UIA Button 候选；
- 4 条**改写指令**（与目标按钮名无词面重叠，全固定于预注册），目标仍是 4 个安全对话框按钮：
  `Data Source Manager`、`Layout Manager…`、`New Print Layout…`、`Style Manager…`；
- 三臂排序：`lexical`（`rank_lexical2`）、`meta-only`（54 维 MLP 全 68 行拟合）、`visual trio`（M203 118 维，`m204_live_ranker.pt`）；
- 只点击 visual 臂安全候选（黑名单排除 `关闭/最小化/还原/悬浮/Save/Delete/New/Open…` 等窗口/破坏性按钮），最多 top-3 尝试；
- 环境反馈定义沿用 M204：点击 1.0 s 后出现**任意新顶层窗口**即记为 SUCCESS，`WM_CLOSE` 关闭。

## 2. 结果：目标命中全为 0，反馈全为假阳性

| 任务指令（改写） | 目标 UIA 名 | lexical top-3 命中 | meta top-1 对 | **visual top-1 对** | visual safe top-3 含目标 | 反馈 flagged “成功” | 实际打开 |
|---|---|---|---|---|---|---|---|
| open the dialog for connecting to databases and web services | Data Source Manager | ❌ | ❌ | ❌ | ❌ | ✅ (4/4 之一) | **MetaSearch** |
| choose the window that arranges pages for printing | Layout Manager… | ❌ | ❌ | ❌ | ❌ | ✅ | **MetaSearch** |
| start a fresh page design for output | New Print Layout… | ❌ | ❌ | ❌ | ❌ | ✅ | **MetaSearch** |
| change colors and symbols used by layers | Style Manager… | ❌ | ❌ | ❌ | ❌ | ✅ | **MetaSearch** |

- **目标命中**：lexical `target_in_lex_top3` = **0/4**；meta-only top-1 = **0/4**、top-3 = **0/4**；visual trio raw top-1 = **0/4**、safe top-1 = **0/4**、safe top-3 = **0/4**。
- **反馈假阳性**：脚本按预注册口径（任意新顶层窗口）报告 “4/4 成功”，但 4 次检测到的新窗口**全是 `MetaSearch`**（错误点击打开），目标对话框一个都没打开（`Data Source Manager`/`Layout Manager`/`New Print Layout`/`Style Manager` 均未出现）。
- 预注册的**通过判据不满足**（需 visual top-1 ≥2 或优于 meta，实际均 0）；按停止规则**停止排序器/离线特征调优**，转 M206 蒸馏。
- 结论：`M201`–`M203` 的 54–118 维手工特征（词面重叠 + 几何 + 冻结 ImageNet ViT）在**同义/改写/无重叠指令**上没有语义泛化；M204 的 4/4 只证明了**精确同名任务**上的闭环管线。**M205 同时暴露：仅“任意新窗口”作为环境反馈会假阳性，必须校验任务语义（目标窗口/内容/状态）**。

## 3. 清理与边界

- 已用 bridge `close_dialogs` 清理；QGIS 主窗仍在，无项目修改（黑名单避免了关闭/删除/保存点击）；
- n=4、单软件单机、改写指令是分布外（OOD）；黑名单过滤安全点击；反馈失效是定义缺陷，不是环境反馈无用；
- 这**不能**证明 10⁸ 视觉方法整体不行，只说明当前**冻结 ImageNet ViT + 手工特征**没有语义对齐；需要语言语义/教师蒸馏。

## 4. 下一步（`M206`）

- 按 `M205` 停止规则，转 **2B GUI-Actor active-zoom 教师蒸馏**：用现有真实 QGIS 冻结数据/教师预测（`layered_eval`/A3u 62.5%，`audit_predictions`）或可用的 2B active-zoom 教师，
  在**修正 rect schema 后**的 QGIS 数据上训练 10⁸ 学生，先做离线 top-1/@26px 评估，与 A3u 62.5% / 8B 29.2% 对照；
- 若教师预测资产不可用或不可复现，则先写 blocker 并改用 **Qwen3-VL-8B 教师**对 QGIS 裁剪生成伪标签做蒸馏（同 10⁸ 学生）；
- 环境反馈升级：不再用任意新窗口，改为**任务语义验证**（预期窗口标题/对话框内容/状态变化）；先离线验证再上 live。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | M205 改写指令真实 QGIS 试点：目标命中 0/4（lex/meta/visual 全 0）；任意新窗口反馈 4/4 假阳性（均 MetaSearch）；按预注册停排序器调优，转 M206 教师蒸馏 + 语义反馈 |
