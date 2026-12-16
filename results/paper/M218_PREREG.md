# M218 预注册：新 QGIS fanout 集上的**环境反馈候选排序**（175 行 / 14 图，旧数据训练、全新集留出）

> 日期：2026-12-16（今日训练预算 104.1/600 分钟；采集 1/2；本步 0 采集；离线评测 ≤30 分钟）
> 背景：`M217` 新采集 175 行 / 14 张 2560×1440 新截图 / 171 个具名指令（menuitem 78、button 57、checkbox 23、menu 13、edit 4；0 通用模板；与旧 2806 图路径/像素重叠 0），已冻结为独立集。旧 frozen Florence 空间 token+pointer 与端到端微调均已按 stop rule 关闭，不再重训。
> 本步测试 **10⁸ 专用策略 + 环境反馈** 的另一条腿：不靠视觉全局定位，在环境（UIA/菜单可访问树）给出的**候选集合**里按指令选目标。每条 fanout 行都带 UIA/菜单可访问名、类型与屏幕矩形；同一截图的同组行构成该帧的候选池（14 帧，13–84 候选/帧）。
> `moves:` 推进 M5 真实 GUI 环境反馈策略：把 10⁸ 小排序器（~8k 参数 MLP，54 维词面/角色/几何/控件元特征）从旧 QGIS 候选数据迁移到全新具名集，同集对照词面基线与旧 audit 参考 69.1%。
> `expected_delta:` 新的 175 行留出集上 learned candidate top-1 从旧 audit 参考 **69.1% → ≥90%（strong）**；同时报告 lexical / lexical2 / exact-label 基线，明确“环境反馈精确标签检索”与“学习排序”的差距。
> `stop_rule:` 一次预注册离线评测（CPU/GPU 秒级，≤30 分钟）；**不**用 fanout 标签训练或选参、不重训任何已关闭 Florence 线；若 learned top-1 <75%（fail）或 exact-label 基线 ~100% 而 learned 明显低于它（说明只有精确标签词面能解、学习排序不成立），记录边界并按 §5 换路/重定义任务；0 采集。

## 1. 候选构建与防泄漏（锁定）

- 数据：`artifacts/computer_use_inloop/fanout/20261216_214101/demo.json`（175 行 / 14 图），**完全留出**，不参与参数拟合/早停/选择；
- 每帧候选池 = 同一 `screenshot` 的行集合；候选字段：
  - `text`：从指令 `Click the '<name>' <type>` 解析的 `<name>`（UIA/菜单可访问名）；
  - `rect`：`meta.rect` xyxy → 屏幕 `[x,y,w,h]`（screen 2560×1440）；
  - `cls/control_type`：menu/menuitem→`MenuItem`，button→`Button`，checkbox→`CheckBox`，edit→`Edit`；`kind="uia"`；
  - 每行目标 = 自身候选（目标中心落自身 rect；检查无重叠歧义，歧义行记录）；
- 旧训练数据：仅 `artifacts/computer_use_inloop/cand_manifest.json` 的 recallable 行（旧 QGIS 录制的 74 行中的可召回者，标签与候选来自旧数据；fanout 标签不参与训练）；
- 特征/模型：完全沿用 M201 `feats`（54 维：词面/char3/SequenceMatcher、role、kind/class、几何）与 `Ranker(dim, hidden=64)` 2 层 MLP；Adam lr=1e-3, wd=1e-4, 80 epochs, full-batch, seed=20261216；特征标准化统计只用旧训练行；
- IDF：旧/新各自在候选文本语料上估计（无标签环境信息），不在测试集上选参。

## 2. 基线（同一 175 行 / 同一候选池）

1. `lexical`: IDF 词面加权（`cb.lexical_scores`，无角色过滤）；
2. `lexical2`: 先按指令角色词过滤候选（`cb.rank_lexical2`），再词面排序；
3. `exact_label`: 候选 `text.lower()` 与解析 phrase 精确相等的词面天花板（反映“指令就是可访问名模板”的检索上界）；
4. `lexical2`/`exact` 按指令类别（menu/menuitem/button/checkbox/edit）拆分。

## 3. 判据（锁定）

| 新 175 行 learned top-1 | 判定 |
|---|---|
| **≥90%** | **strong**：小排序器 + 环境反馈候选在新具名集上成立（并报告与 exact/lexical 上界的差距） |
| **75–90%** | partial：报告差距与错误结构，下一歩决定加旧环境数据/换排序特征还是改任务 |
| **<75%** | fail：记录边界并按 §5 换路；若 exact-label ~100% 而 learned 远低，明确“精确标签词面可解、学习排序不可迁移” |

## 4. 边界

- 指令来自 UIA/菜单可访问名模板（非用户自然语言改写）；`main.png` 84/175 行，菜单组部分被 max-items=12 截断；单应用/单布局/14 图；
- 候选池来自已枚举行而非全量 UIA 树（真实环境可用全 UIA 树；本集仅含被采到的候选），top-1 只在该池内可比；
- 0 采集、不重训 Florence、不是闭环；不对外主张跨软件泛化。
