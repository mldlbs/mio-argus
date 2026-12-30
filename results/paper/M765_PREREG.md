# M765 预注册（Notepad++ recipe v2 离线训练+评估方案；M765 本轮仅 docs/offline prep 0 训练/0 采集/0 live；执行步 M766 在新训练日/预算重置后 1 GPU train≤90min 0 采集/0 live）

> 日期：2026-12-30（M764 fresh 采集 `764-capture-ok` 后，状态 next_action = M765 docs/offline prep）
> 背景：M762 NPP 专家 partial（key menu 52/78=66.67% <80%；Replace All 2/2=100%；File 3/13、Search 6/13、View 7/13 弱；Edit 13/13、Settings 12/13、Tools 11/13 强）；M763 诊断：File→Tools 混淆 6/10 失败、View→File 3、Search 落弹窗命令/空白 7；File x=0 强制 flush-left；V_NPP=80/79 标签多任务稀释（真正 task labels 12 个仅 243/1131 行）；35ep BCE 0.0254 平台；Replace/Close/Find 多 GT rect 歧义；Replace All 单 rect 2/2 成功。M764 已采 fresh 第二轮 NPP 40 屏（40/40 唯一 2560×1440、1907 UIA GT 标注、186 标签、19/19 关键标签、12/12 必需标签、Replace All rect [1419,660,137,23] 4/4）。本预注册定义 recipe v2 训练/评估方案；**今日 2026-12-30 train_runs_today=3（10.46min）已达 §7.1「当日训练 ≥3 次 或 累计 ≥90 分钟 → 再训练」上限，本轮只写预注册 + 脚本 + dry-check，不训练/不采集/不 live；M766 必须在新训练日/预算重置且确认预算允许后执行训练。**

## 1. 要产出的命名文件
- M765（本轮 prep，docs/offline；0 训练/0 采集/0 live/桌面无关）：`results/paper/M765_PREREG.md`（本文件）、`experiments/computer_use/m765_npp_expert_v2.py`（recipe v2，含 `--dry-check` 离线校验模式，不训练）、`results/computer_use/M765_PREP_RESULTS.md`（prep/dry-check 证据）；更新 GOAL v3.182、report v3.209、M486、AUTONOMY_STATE v1025（预算不变：2026-12-30 train 3/10.46min、collect 4；0 训练/0 采集/0 live）。
- M766（下一新训练日/预算重置后执行本预注册；1 GPU train ≤90min；0 采集/0 live/桌面无关）：checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`、`results/computer_use/m765_npp_crop_v2.json`、`results/computer_use/M765_RESULTS.md`（执行步 M766 的 recipe v2 结果，判据 `765-ok`）；更新 GOAL v3.183、report v3.210、M486、state v1026（预算新训练日重置后记录 1 GPU run 预计 3–6min；0 采集/0 live）。

## 2. 数据 split（已用 M761/M696/M764 数据离线核对，精确计数）
- **Fresh 主 split（M764 已达 `764-capture-ok`，脚本 `auto` 默认选择）**：
  - **训练集 = M761 全部 40 屏 + M696 NPP 4 屏 = 44 屏**（M696 NPP 4 屏现在入训练，仅用于增加外观变化；不再作 eval）。
  - 清理后 task 标注 **288 行** = M761 264 行（40 屏×6 key menu=240 + 4 replace_dialog 屏×6 replace=24）+ M696 NPP 24 行（3 屏×6 key menu=18 + 1 replace_dialog 屏×6 replace=6；M696 preferences_dialog 无菜单栏 GT，故 key 屏为 3）。每个 key menu 标签 **43** 行；每个 replace 标签 **5** 行（断言）。
  - **eval-only = M764 40 新屏**（fresh 新文档/新内容，未入训练；assert eval 截图路径与 train 路径无交集）。
  - 清理后 eval 实例 **264 个** = key menu **240**（6 标签×40 屏；每标签 40）+ replace_dialog **24**（4 replace_dialog 屏×6 标签；每标签 4，含 `Replace All` **4** 屏/4 实例）。
  - 注：早期草案估计 352/243 行是按 M762 原始 V_NPP=80 匹配标注估算；清理后 12 个 task 标签的精确行数为 **288**（fresh）/ **198**（fallback），以本节断言为准。
- **Fallback split（仅当 M764 capture partial/缺失时脚本 `--split fallback` 或 `auto` 自动回退）**：
  - 训练集 = M761 docs 1–3 30 屏；清理后 task 标注 **198 行** = 180 key menu（每标签 30）+ 18 replace（每标签 3；3 个 replace_dialog 屏×6）。
  - eval-only = M761 doc04 10 屏 + M696 NPP 4 屏 =14 屏；清理后 eval 实例 **90 个** = key menu **78**（doc04 60 + M696 18）+ replace_dialog **12**（每标签 2，含 `Replace All` **2** 屏/2 实例）；assert 无路径交集。

## 3. 精简任务词表 V_task=12
- 独立于旧 vocab80 与 `m761_npp_vocab.json` V_NPP=80（旧 vocab80/旧 7 checkpoint/M758 路线不改）。
- 仅 12 个任务标签：`File`、`Edit`、`Search`、`View`、`Settings`、`Tools`、`Replace All`、`Find Next`、`Replace`、`Close`、`Find what:`、`Replace with:`。
- 模型 `M687.GuiGroundV5(V=12)` = **188,588 params ≤10⁸**（按 M687 同 arch；脚本断言 `n_params == 188588`）。

## 4. 清理 GT 规则（train/eval 一致；脚本断言精确 rect/union）
- **key menu 6 标签**：仅菜单栏 rect，且仅当该屏 annotations 中存在精确菜单栏 rect 时生成 1 行：
  - `File` [0,23,33,19]、`Edit` [33,23,36,19]、`Search` [69,23,53,19]、`View` [122,23,41,19]、`Settings` [302,23,60,19]、`Tools` [362,23,46,19]。
- **replace 6 标签**：仅在 `state == "replace_dialog"` 屏，且仅对话框任务主 rect（排除菜单/工具栏/tab/Preferences/Find Close 同名 rect）：
  - `Replace All` [1419,660,137,23]、`Find Next` [1419,602,137,23]、`Replace` 按钮 [1419,631,137,23]、`Close` 按钮 [1419,729,137,23]；
  - `Find what:` ComboBox+Edit 并集 bbox **[1086,602,226,21]**（精确实测，修正早期约 229 的估计）；`Replace with:` ComboBox+Edit 并集 bbox **[1086,631,255,21]**。
  - 已核对 M761/M696/M764 三套数据的上述 rect/union 完全一致；train 与 eval 使用同一清理函数与同一主 rect/union GT。

## 5. 边缘 padding 采样（修复 File x=0 强制 flush-left）
- `MAX_PAD = 64` px replicate padding；`sample_crop_aug_pad` 在 M687 的 scale jitter 0.9–1.1 与 crop 512×288 基础上，允许 crop 窗口 x0/y0 小于 0 或 x0+rw>2560 / y0+rh>1440，最多越界 64px；crop 必须完整包含 GT box 且至少保留 2px 边距（File x=0,w=33 时可采样 x0∈[-64,-2]，box 距 crop 左缘 2..64px，并用图像左缘 replicate padding 提供左上下文）。
- `crop_padded` 对越界 crop 做边缘 replicate padding 后裁成 rw×rh，再按 M687 流程 resize 至 512×288；其余 mild aug（bright/contrast/noise/light blur）与 M687 `aug_batch` 相同。
- 记录总 `edge_pad_count` / `edge_pad_fraction` 与每 epoch edge pad 计数；dry-check 用实际 M761 屏验证 padding crop 形状与越界处理。

## 6. 配方 v2
- EPOCHS=**70**（2× M762 35；预计训练 3–6min ≤90min）、BATCH=32、Adam LR=1e-3、SEED=0、POS_W=20、MAX_TRAIN_ANN_PER_EP=1400、M687 mild aug、BCEWithLogits。
- **每 epoch 使用全部 train task 标注**，并对稀有标签过采样至**每标签每 epoch ≥15 行**（`MIN_PER_LABEL_PER_EP=15`）：以有放回随机抽样补齐（fresh: replace 每标签 5→15，额外 60 行，总 crops **348**/epoch；fallback: replace 每标签 3→15，额外 72 行，总 crops **270**/epoch；key 标签 fresh 43 / fallback 30 均 ≥15 不重复；总 crops ≤1400 断言）。
- 开跑前（M766）必须运行 `python experiments/paper/nightly_audit.py --fast` 且 `crop_fit` 与 `label_health` PASS；必须确认预算允许（新训练日/预算重置：`train_runs_today=0`、`train_minutes_today=0`；若状态仍是 2026-12-30 且 `train_runs_today>=3` 或 `train_minutes_today>=90`，脚本正常训练模式直接拒绝并退出，只允许 `--dry-check`）；1 GPU train run；0 采集/0 live/desktop untouched；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置。

## 7. 离线评估协议
- 同 M749/M736/M754：精确 full-screen sliding raw_max stride 128×96、cell 4px、crop 512×288；NPP mask `[2,0,2558,1390]`（含原生菜单栏 GT y23–42）；对清理后的 eval 实例（6 key menu × 有菜单栏 GT 的 eval 屏；replace 6 标签仅在 replace_dialog 屏）计算 masked top1、gt_rank_masked、gt_margin_to_masked_top1、top-k（1/3/5/10/20/50）、gt_best、top5。
- 报告每 label hits/n/rate/rank/margin、失败列表（pred_xy/rect/rank/margin，以及 pred 落入同屏其他 GT label 的混淆标签或 background）；key menu overall 与 Replace All 单独聚合。

## 8. 主判据 `765-ok`（M766 执行训练+评估后判定）
1. `train_seconds ≤ 5400`；`params == 188,588 ≤ 10⁸`；0 采集/0 live/desktop untouched；audit gate PASS；JSON/MD/`check_status_numbers`/命名 commit+push 完整；
2. **key menu overall top1 ≥ 80.0%**（fresh 240 实例；fallback 78 实例）；
3. **Replace All top1 ≥ 2/3**（fresh 4 屏需 ≥3/4；fallback 2 屏需 2/2）；
4. 每个 key menu 标签报告 hits/n（诊断目标 ≥70%）；其余 replace 标签仅报告诊断（不强制）。
- **`765-ok`** → 下一 M767 预注册 Notepad++ screenshot-only guarded live 套件（5 可逆菜单 File/Edit/Search/View/Settings ×3=15 trials；NPP mask 含菜单栏、仅 own NPP、client-area 点击安全 guard、Esc 恢复；判据草案 ≥4/5 目标≥2/3、strict≥13/15、restored≥14/15、guard0、nonown_other0；0 训练/0 采集），之后 M768 7 应用 28 目标合并。
- **partial/negative**（训练失败/>90min/key menu<80%/Replace All<2/3）→ 记 partial，**不进入 live**；按 §5 换路/降级（若再次失败：扩大 NPP 屏/增强 UI 外观变化/更宽模型/更多 epoch 等新预注册，不盲目重复同配方）；旧 M758 路线/主结果不变；10¹⁰ 离线 boundary 不变；不宣称 NPP 可用或通用 GUI 已解。

## 9. M765 本轮 dry-check 判据（prep only，0 训练/0 采集/0 live）
- `python -m py_compile experiments/computer_use/m765_npp_expert_v2.py` 通过；
- `python -u experiments/computer_use/m765_npp_expert_v2.py --dry-check` 输出并验证：fresh 与 fallback 两个 split 的 screens/rows/label counts/eval pairs/Replace All 实例数精确匹配 §2；V_task=12 与 `GuiGroundV5(12)` params=188588；train/eval 截图路径无交集；每 epoch oversample 后标签计数（fresh 348 / fallback 270）与每标签 ≥15；edge padding 采样/裁剪形状校验通过；**不写 checkpoint/不写训练 JSON/不跑优化器/不触碰桌面**；
- 脚本正常训练模式内置预算闸门（当前状态会被拒绝）；M766 新训练日确认预算重置后执行。

## 10. 边界
- 本轮 M765 仅 docs/offline prep（0 训练/0 采集/0 live/桌面无关）；不修改旧结果 JSON/旧 checkpoint/vocab80/旧 7 checkpoint；不删除用户数据；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置。
- NPP 仍为第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明）；M758（6 应用 23 目标）主结果/路线不变；10¹⁰ 本地不可用/离线未测 boundary 不变；广义 H' 未证明。
- 预算：2026-12-30 train_runs_today=3/10.46min（§7.1 当日 ≥3 次/≥90min 上限已达，今日不再训练）、collect_sessions_today=4（cap unlimited）；M766 新训练日 1 GPU run 预计 3–6min（0 采集/0 live）。
