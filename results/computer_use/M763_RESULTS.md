# M763 结果：Notepad++ 专家 M762 partial 离线失败诊断 + recipe v2/新数据预注册（docs/offline only，0 训练/0 采集/0 live）**763-diagnosis-ok**——定位 M762 key menu 52/78=66.67% <80% 的失败模式（File→Tools 混淆 6/10 失败、View→File 3、Search→弹出菜单命令/空白 7；菜单打开/Replace 对话框状态显著差于 main/menu_Tools；File x=0 边缘裁剪 + 79 标签多任务/35ep plateau + Replace/Close/Find 多 GT rect 歧义）；**M764_PREREG.md 定 recipe v2：V_task=12（188,588 params）、清理 replace GT 主 rect、边缘 padding、70 epochs + rare-label oversampling，并先做 M764 NPP 第二轮采集 40 新屏作为 fresh eval/扩展训练（M761 40+M696 4=44 屏训练）；0 训练今日（train_runs=3 §7.1 上限已达）；M758 主结果不变**

> 日期：2026-12-30（M762 partial 后，状态 next_action = M763；运行开始 20:38:54 距 last_run 20:21:09 = 17m45s <20min → 防抖动窗口内只做只读离线分析/文档；本轮 0 训练/0 采集/0 live/不动桌面）
> 成本：**0 训练 / 0 采集 / 0 live**；纯离线读取 M762 JSON/M761 dataset/M696 dataset + 现有 PNG 像素统计；今日 2026-12-30 train_runs_today=3（10.46min，§7.1 当日 ≥3 次上限已达，不再训练）、collect=3 不变。
> 证据：`results/computer_use/m762_npp_crop_v1.json`、`results/computer_use/m761_npp_dataset.json`、`results/computer_use/m696_real_dataset.json`、现有截图；输出 `results/computer_use/M763_RESULTS.md` + `results/paper/M764_PREREG.md`。

## 1. M762 失败逐项分解（只读分析）
### 1.1 按来源/状态
| 维度 | key menu hits/n（rate） | replace_dialog hits/n | 说明 |
|---|---:|---:|---|
| source m761 doc04 | 39/60（65.0%） | 1/6（16.7%） | 与训练 docs1–3 图像差 mean abs diff 0.0685（几乎相同） |
| source m696 npp | 13/18（72.2%） | 1/6（16.7%） | 与训练图差 mean abs diff 0.9724（外观略不同） |
| state main | 10/12（83.3%） | — | 最好状态之一 |
| state menu_Tools | 6/6（100%） | — | 最强菜单 |
| state menu_Edit | 5/6（83.3%） | — | 强 |
| state menu_Settings | 9/12（75.0%） | — | 含 M696 main/menu_Settings 等 |
| state preferences_dialog | 5/6（83.3%） | — | 尚可 |
| state menu_File / menu_Search / menu_View | 各 3/6（50.0%） | — | 菜单打开状态明显弱 |
| state find_dialog | 3/6（50.0%） | — | 弱 |
| state replace_dialog | 5/12（41.7%） | 1/6（16.7%） | key menu 与 dialog 标签都弱（该状态标签含多 rect/对话框叠层） |

### 1.2 关键混淆（失败时 pred 点落在哪个 GT 标签内）
- **File 3/13 命中**：10 次失败中 **6 次 pred 落在 Tools GT 内**（如 doc04 main pred [394,26] / replace/find pred [394,30]，GT File [0,23,33,19]，Tools [362,23,46,19]，rank2 margin -0.0868）；其余落在 File 弹出菜单命令 `Open in Default Viewer`/`Clipboard History`/`View Current File in` 等。
- **View 7/13 命中**：3 次 pred 落在 **File GT**（[18,34] 等，GT View [122,23,41,19]；rank5 margin -0.99），其余落在 `Open in Default Viewer`/`Find`/`Focus on Another View`/`Toggle Full Screen Mode` 等弹出菜单项。
- **Search 6/13 命中**：3 次 pred 落空白/编辑区，2 次落在 `Edit Popup ContextMenu`，其余落在 `Load Session`/`Toggle Full Screen Mode` 等弹出命令；menu_File 时 pred [90,394] rank2 margin -0.8143。
- **Edit 13/13（100%）**、**Settings 12/13（92.3%）**、**Tools 11/13（84.6%）** 强；失败混淆显示**菜单打开时弹出菜单命令含 View/Find/File 等词或视觉邻近**，模型把目标菜单栏标签与弹出项/邻近菜单标签混淆（rank 常 2–6、margin 小，说明有定位但判别不足）。
- **关键几何未漂移**：M761 doc04 与 M696 的 key menu 标签及 Replace All GT rect 完全一致（File [0,23,33,19]、Edit [33,23,36,19]、Search [69,23,53,19]、View [122,23,41,19]、Settings [302,23,60,19]、Tools [362,23,46,19]、Replace All [1419,660,137,23]）；doc04 vs doc01 main mean abs diff 0.0685（几乎同图），M696 vs doc01 0.9724（略不同外观）；**失败不是布局漂移或 mask 漏菜单栏，而是模型/标注/配方问题**。

### 1.3 训练/标注/配方诊断
- **x=0 边缘**：File GT 在 [0,23,33,19]；`M687.sample_crop_fixed` 对 x=0 的 box 强制 x0=0（lo_x=hi_x=0），File 永远贴着 crop 左边缘、没有左侧上下文；File 训练 30 行但 eval 仅 3/13 且 6/10 误判 Tools。训练每 epoch `crops=1121`（train_s=1131，约 10 行因随机缩放/edge 被 sample 跳过）。
- **多任务稀释/欠拟合**：V_NPP=80、训练唯一标签 79 个；真正的任务标签只有 12 个（File/Edit/Search/View/Settings/Tools + Replace All/Find Next/Replace/Close/Find what:/Replace with:），但训练中大量非任务窗口控件标签（如 `关闭`39、`Language`33、`最小化/还原/系统/上一行/下一行` 等各 30）参与竞争；35 epochs BCE 0.26964→0.02540 后平台（~0.024–0.026），未见充分收敛；1131 行/epoch ×35≈39.6k crops。
- **Replace/Close/Find 多 GT rect 歧义**：训练标注中 `Replace` 18 行分布于 4 个不同 rect（菜单命令 [72,221]、工具栏 [325,43]、tab [1016,571]、按钮 [1419,631]）；`Close` 18 行 5 个 rect（菜单 [3,287]、工具栏 [94,43]、Preferences [1325,887]、Replace Close [1419,729]、Find Close [1419,741]）；`Find what:` 12 行 4 rect（ComboBox+Edit 两套：[1086,602,226,21]/[1086,602,255,21]/[1089,605,203,15]/[1089,605,232,15]）；`Replace with:` 6 行 2 rect；eval 将同屏多 rect 取并集，模型容易命中工具栏/菜单/tab 等同名控件或字段边缘（Replace pred [1574,702] rank9 margin -3.67；Close pred [726,50] / [2202,1274] rank16/42 margin -2.79/-4.80；Find what pred [1114,598] rank40 margin -0.53；Replace with pred [1266,662] rank4.5 margin -0.46；Find Next pred [1486,814] rank3–4 margin -0.33..-0.62）。
- **Replace All 为何成功**：仅 3 个训练行但 rect 唯一 [1419,660,137,23]、文本/位置独特 → eval **2/2=100%**；说明 distinct button 可学，菜单组/多 rect 组是主要瓶颈。
- **结论**：M762 不是“NPP 不可学”，而是 **① 80 标签多任务 + 35ep 不足/欠拟合；② File x=0 边缘无左上下文；③ Replace/Close/Find 训练 GT 多 rect 歧义；④ M696/doc04 仅 14 held-out 屏且外观略差** → 需 recipe v2 + 更干净 eval/train 数据。

## 2. M764_PREREG 方案摘要（详见 `results/paper/M764_PREREG.md`）
- **先 M764 采集（下一轮，collection-only，0 训练/0 live，需桌面；M764_PREREG 已写）**：Notepad++ 第二轮 fresh 采集（M764 docs 5–8，4 新文档 ×10 states = 目标 40 新唯一 2560×1440 屏/UIA GT；同 M761 安全协议：own NPP + own temp text、不点 Replace All/不保存设置/不执行危险菜单、own 清理/guard0）作为 fresh eval；若桌面不可用/采集失败 → 记录 partial，M765 使用原 held-out 方案（fallback）。
- **M765 recipe v2（新训练日/预算重置后执行；1 GPU train ≤90min；0 采集/0 live）**：
  1. **V_task=12 精简词表**（只含 6 key menus + 6 replace labels；GuiGroundV5(V=12)=**188,588 params ≤10⁸**），消除 68 个非任务窗口控件稀释；
  2. **清理训练 GT**：replace 标签只取 replace_dialog 对话框任务 rect（Replace All [1419,660]、Find Next [1419,602]、Replace 按钮 [1419,631]、Close [1419,729]；Find what:/Replace with: 合并字段 union 单 box；排除菜单/工具栏/tab 同名 rect）；key menu 仅菜单栏 rect；
  3. **边缘 padding 采样**：对 x=0 等贴边 GT box 使用边缘 replicate padding（允许 crop x0<0 提供左上下文），不再永远 flush-left；
  4. **训练集**：若 M764 新采成功 → 训练 M761 40 屏 + M696 NPP 4 屏 = **44 屏、352 条 task 标注**（M761 324 + M696 28；全部 12 task labels），fresh eval=M764 40 新屏（约 240 key-menu 实例 + 4 Replace All 屏）；若 M764 失败 fallback → 原 split M761 docs1–3 30 屏训练、doc04 10+M696 4 屏 eval（243 task 行）；
  5. **配方 v2**：70 epochs（2× M762）、batch32、Adam lr1e-3、seed0、POS_W20、MAX_TRAIN_ANN_PER_EP=1400、rare-label 每 epoch 过采样至 ≥15 行（Replace All 等）；仍 mild aug/BCE；预计 ~3–6min；
  6. **判据 `765-ok`**（与 M762 同主口径）：train_seconds≤5400；params 188,588≤10⁸；0 采集/0 live/桌面未触碰；audit gate PASS；**key menu overall held-out top1 ≥80.0%**（M764 新屏 240 实例；fallback 78 实例）且 **Replace All ≥2/3**（M764 新屏 4 屏需 ≥3/4；fallback 2 屏需 2/2）；报告每 label 及所有 replace 标签；不达 → partial/negative 不 live、按 §5 换路/降级；旧 M758 路线/主结果不变；10¹⁰ 离线 boundary 不变。
- M764 本轮采集只做数据，不做训练/live；M765 需新训练日（今日 train_runs=3 已达 §7.1 上限）并先写/确认 M765_PREREG。

## 3. 边界
- M763 0 训练/0 采集/0 live/未动桌面；未修改旧结果 JSON/checkpoint/vocab80；M758 主结果/路线不变；NPP 仍为 in-domain 新 app 路线（非 held-out 泛化证明）；不宣称 NPP 已可用或 screenshot-only 通用 GUI 已解；10¹⁰ 本地不可用/离线未测 boundary 不变；广义 H' 未证明。
- 预算：今日 2026-12-30 train_runs=3 / 10.46min（cap600；§7.1 当日 ≥3 次已满，不再训练）、collect=3 不变；M763 0/0/0。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M763 M762 NPP 失败离线诊断 + M764_PREREG（docs/offline only 0 train/0 collect/0 live）：定位 key menu 52/78=66.67% 失败模式（File 3/13 中 6 次误判 Tools；View 7/13 中 3 次误判 File；Search 6/13 落在弹出命令/空白；menu_File/Search/View 50%、replace_dialog 41.7% vs main 83%/menu_Tools 100%；doc04 vs train 图像 diff0.0685 排除布局漂移；File x=0 强制 flush-left；79 标签多任务/35ep BCE 0.0254 平台；Replace/Close/Find 多 GT rect 歧义；Replace All 2/2 单 rect 成功）；M764_PREREG v2：M764 fresh NPP 第二轮采集 40 新屏 → M765 V_task=12（188,588 params）清理 GT/edge padding/70ep/rare oversampling/训练 44 屏/eval 40 新屏（fallback 原 split）；主判据 key menu≥80%、Replace All≥2/3；今日训练上限已达，M764 仅采集，M765 新训练日 |
