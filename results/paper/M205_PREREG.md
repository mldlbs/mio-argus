# M205 预注册：真实 QGIS 闭环·**难指令（无同名/改写）**——排序器语义泛化检验

> 日期：2026-12-16（今日训练预算 14.0/600 分钟，0 采集；QGIS bridge 已运行）
> 背景：`M204` 的 4 个安全任务在 UIA 中与指令**精确同名**，metadata 就够；这次保持同一真实 QGIS 主窗、同一 55 个 UIA 候选，
> 但把 4 条指令改写成**与候选文本无词汇重叠**的任务描述，测试 M202/M203 排序器 + 环境反馈是否仍能工作。
> `expected_delta:` 若视觉/排序器能靠图标或语义在 55 候选里选对，闭环成功应 ≥2/4，且 **视觉臂 top-1 应优于 metadata-only/词面基线**；
> 若 0–1/4 且 top-1 不优于基线 ⇒ 如实记录：当前 10⁸ 排序器在真实 GUI 上缺乏**语义/跨表述泛化**，下一步转 2B/8B 教师蒸馏，不再调离线特征。
> `stop_rule:` 一次 4 任务试点（只点会开对话框的安全目标；失败 top-3 fallback；每次反馈后关闭对话框）；不满足通过判据即停止离线/排序器微调，转 `M206` 蒸馏；实时环境异常/窗口不安全立即中止。
> 成本：0 新采集；实时交互 <5 分钟 + 一个小 metadata 模型拟合（秒级），今日预算仍约 14/600 分钟。

## 1. 固定任务（4 条改写指令，目标仍是同 4 个安全对话框按钮）

| # | 指令（lower） | 目标 UIA 名 | 说明 |
|---|---|---|---|
| 1 | `open the dialog for connecting to databases and web services` | `Data Source Manager` | 无词面重叠 |
| 2 | `choose the window that arranges pages for printing` | `Layout Manager…` | 无词面重叠 |
| 3 | `start a fresh page design for output` | `New Print Layout…` | 无词面重叠 |
| 4 | `change colors and symbols used by layers` | `Style Manager…` | 无词面重叠 |

- 候选：实时 QGIS 主窗全部 UIA `Button`（55 个，M204 同法）；每任务重新截图 + tight/wide ViT + metadata 特征；
- 三臂排序（每任务）：
  - **lexical**：`candidate_bench.rank_lexical2`（词面 IDF + 角色过滤）；
  - **meta-only**：54 维 metadata MLP（全 68 可召回行拟合，同 M201 结构/超参）；
  - **visual combo**：M203 trio 118 维（artifact `m204_live_ranker.pt`，已导出）。
- 闭环执行：只按 **visual combo** 排序点击；top-1 点击 → 1.0 s 后检测新顶层窗口（同 M204 反馈：新窗口即 SUCCESS）→ 关闭对话框；
  若 NO_CHANGE 则依次点 top-2、top-3（最多 3 次点击，记录 attempts）；与 M204 相同的安全对话框清理。
- 记录：每任务 top-1/top-3 名字、目标是否在其中、闭环 success/attempts、反馈标题、排序耗时；输出 `results/computer_use/m205_hard_closed_loop.json`。

## 2. 判据（锁定）

| 指标 | 判定 |
|---|---|
| **通过** | 闭环成功 **≥2/4**，且 visual combo top-1 命中 ≥2（或比 meta-only 高 ≥1 任务） |
| **partial** | 闭环 1/4 或 visual 比 meta-only 高但命中仍少；记录，下一步蒸馏 |
| **失败** | **0/4**，或 visual 不优于 meta-only/词面且闭环 <2/4 ⇒ 停止排序器/特征调优，**M206 转 2B GUI-Actor active-zoom 教师蒸馏** |
| 安全中止 | 实时 UIA 目标缺失 >1、或对话无法关闭/窗口异常 ⇒ 记 blocker，不重复失败动作 |

## 3. 边界

- 目标对话框任务仍是**单个安全按钮**；改写指令对当前小模型是分布外（OOD）语义任务；
- 环境反馈仍只验证“开了新窗口”，不验证语义内容；n=4，单软件单机；
- 若失败，不代表视觉特征无用（M202 离线 66.2%），而是说明**需要语言语义/教师蒸馏**把指令映射到 UI 概念，不能靠 54 维手工词面特征。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 预注册：4 条无词面重叠改写指令、同 55 UIA 候选与安全对话框；比较 lexical/meta-only/visual trio；≥2/4 且 visual 优于基线为通过，否则转 2B active-zoom 蒸馏 |
