# M783 结果：Firefox recipe v1 训练+离线评估（第 8 个开源 app 分阶段试点 stage 2）**partial（训练门通过；菜单 7 标签 fresh eval 49/84=58.33% <80% 判据；chrome 诊断 38/65=58.46%；0 采集/0 live；1 GPU train run 146.2s；不进入 M784 live）**

> 日期：2026-12-31（M782 `782-capture-ok` canonical attempt3 degraded scope 后，状态 next_action=M783；运行开始 09:38:54 距 last_run 2026-12-31T09:10:53 = 27m59s ≥20min；训练前 `nightly_audit.py --fast` exit 0，crop_fit PASS、label_health PASS（2026-12-31 09:39）；0 采集/0 live/桌面未触碰）
> 成本：**1 GPU train run**；train 146.2s（2.44min）+ eval 90.1s + 其他 = 总 241.4s≈4.02min（≤90min）；0 采集/0 live；今日 2026-12-31 预算：train_runs_today 1→2、train_minutes_today 1.95→4.39（+2.44min，cap600）、collect_sessions_today=3（cap unlimited）、live_sessions_today=8。
> 证据：`experiments/computer_use/m783_firefox_expert_v1.py`（未改；py_compile + `--dry-check` 通过后本运行执行训练）→ `results/computer_use/m783_firefox_crop_v1.json`；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m783_firefox_v1.pt`（759,845 bytes）；预注册 `results/paper/M781_PREREG.md` §3 + `results/paper/M783_PREREG_AMENDMENT.md`；日志 `m783_train.log`。

## 1. 模型/数据/配方（按预注册与修正）
- 仅用 M782 canonical 40 屏（`m782_firefox_capture.json` verdict `782-capture-ok`；degraded scope 无 about:addons）与独立词表 `m782_firefox_vocab.json` V_ff=12（7 菜单标签 File/Edit/View/History/Bookmarks/Tools/Help + 5 可见 chrome 控件 Open a new tab/Search and manage tabs/Reload/Sidebars/Extensions）；旧 vocab80/旧 checkpoint/M758 路线未改。
- 分层 split（`M783_PREREG_AMENDMENT.md`）：Alt 屏 seq 偶数索引 12→eval / 奇数 11→train；非 Alt 首屏→eval 1 / 其余 16→train；**train 27 屏/212 rows（菜单每标签 11、chrome 每标签 27），eval 13 屏/149 pairs（菜单 12×7=84 实例、chrome 13×5=65 实例）**；路径/sha 无交集（脚本断言通过）。
- 模型 `GuiGroundV5(12)`=**188,588 params ≤10⁸**；recipe v1 沿用 NPP recipe v2：EPOCHS=70、BATCH=32、Adam LR=1e-3、SEED=0、POS_W=20、MAX_TRAIN_ANN_PER_EP=1400、rare-label oversample 每标签每 epoch ≥15（epoch crops 240、extra 28；all labels≥15、skipped 0、boxes_ok）、mild aug、BCEWithLogits、edge padding MAX_PAD=64、Firefox mask [0,0,2560,1400]；audit gate PASS；预算闸门通过。
- 训练：loss BCE 0.53168（epoch1）→0.01330（epoch70）；train 146.2s；总 crops 16,800；edge_pad_count 15,461（fraction 0.9203）；checkpoint 759,845 bytes。

## 2. 离线评估结果（`m783_firefox_crop_v1.json`）
| 指标 | 结果 | 判据/说明 |
|---|---:|---|
| training_ok（train ≤5400s、params 188,588、0采集/0live/desktop untouched、audit PASS） | **true** | PASS |
| **菜单 7 标签 fresh eval 整体 top1** | **49/84 = 58.33%** | **<80.0% / ≥68/84 FAIL** |
| 菜单各标签 hits/n | File 10/12 (83.3%)、Help 10/12 (83.3%)、View 10/12 (83.3%)、History 9/12 (75.0%)、Tools 9/12 (75.0%)、**Bookmarks 1/12 (8.3%)**、**Edit 0/12 (0.0%)** | Bookmarks 预测 [90,14] 落 View GT [66,0,39,20]；Edit 预测 [2238,1314] 落背景；File/Help/View/History/Tools 较强 |
| 菜单混淆 | background_or_non_task_gt 27；View 8（Bookmarks→View） | 失败 35 条 |
| chrome 5 标签诊断（不强制） | **38/65 = 58.46%**；Extensions 13/13、Open a new tab 12/13、Reload 12/13、**Search and manage tabs 1/13**、**Sidebars 0/13** | 诊断；Preview [2506,110] 等 |
| eval 实例/路径 | 149 pairs（84 menu + 65 chrome），13 eval 屏（12 Alt+1 非 Alt）；train/eval 路径无交集 | PASS |
| **判定** | **`partial`**（decision criteria 仅 menu_overall_top1_ge_0.80_68_of_84=False） | **不进入 M784 live** |

- **失败归因（只读观察，未再训练/未调参）**：菜单 Edit 0/12 且 Bookmarks 1/12；Edit 在所有 eval 屏都预测为同一背景点 [2238,1314]（rank 3，margin -1.2471），Bookmarks 都预测 [90,14]（落 View GT [66,0,39,20]，rank 2，margin -0.2277），显示模型在稀疏数据（每菜单标签仅 11 train rows）下依赖位置/布局捷径、对 Edit（x=32 紧邻 File 右侧）与 Bookmarks/View 边界区分不足；edge padding 占比 0.9203 很高（菜单栏 y=0 顶边 + 窗口 bottom mask），可能削弱局部视觉判别；chrome 中 Search and manage tabs（右上 x~2386）与 Sidebars（x~0）同样为边缘/小目标失败。训练损失很低但泛化不足（过拟合/捷径），属数据量/外观多样性/边界采样不足问题，不只是配方 bug。
- **§5 处理**：本次为 M783 第 1 次训练失败（partial）；按预注册 stop_rule，**不进入 M784 live、不宣称第 8 应用可用**；不盲目重复同配方；下一 lever 需 docs/offline 评估：候选 (b) 回退 NPP 5-step 纯 screenshot-only 菜单序列（冻结 M765 v2，0 训练/0 采集，低风险但 in-domain 重复）或 Firefox recipe v2 修正预注册（需处理 Edit/Bookmarks 稀疏/边界与数据多样性，若增采需重新预注册并按 §5 记录）或其他；旧结果/边界不变。

## 3. 诚实边界
- Firefox 仍为 **in-domain 定向专家路线（非 held-out 泛化证明）**；degraded scope 无 about:addons 屏；M783 仅离线 partial，0 采集/0 live，不宣称任何 live/通用 GUI 能力；M782 仍为 782-capture-ok degraded scope（attempt1/2 partial 保留）。
- M758/M768/M765/M767/M771 partial/M773/M776/M779/M780/M782/v3.4 结果与边界原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；无 1/100 live 延迟主张；未对 Qwen 重跑对照（8B≠10¹⁰）；未触碰 GIMP/QGIS/explorer/用户文件/凭据/系统设置；未修改旧 checkpoint/vocab80/M758 路线。
- 预算：今日 2026-12-31 train_runs_today=2、train_minutes_today=4.39（cap600）、collect_sessions_today=3（cap unlimited）、live_sessions_today=8；checkpoint 保留（policy_gui_ground_m783_firefox_v1.pt）。

## 4. 下一步（M784：next goal-level lever 评估/预注册；docs/offline only；0 训练/0 采集/0 live）
- 写 `results/paper/M784_PREREG.md`：基于 M783 partial 的只读失败分析（Edit 0/12、Bookmarks 1/12、边缘/稀疏/bar 位置捷径）评估并选择下一 lever：候选 (b) NPP 5-step 可逆菜单序列（冻结 M765 v2，纯 screenshot-only，0 训练/0 采集，低风险 fallback）vs 候选 (a) Firefox recipe v2 修正预注册（数据/增强/边缘采样/更多外观变化，若需增采先预注册并按 §5 记录；不盲重复）vs 其他；选择可行安全者并写判据/预算/stop_rule/fallback。更新 GOAL v3.206/report v3.233/M486/state v1050；check_status_numbers + 命名 commit/push + observer ingest。

## 5. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-31 | v1.0 | M783 Firefox recipe v1 训练+离线评估 **partial（训练门通过；菜单 7 标签 fresh eval 49/84=58.33% <80%；chrome 诊断 38/65=58.46%；0 采集/0 live；train 146.2s 2.44min / eval 90.1s / total 241.4s；1 GPU run；checkpoint 759,845 bytes）**：V_ff=12 GuiGroundV5(12)=188,588 params；M782 40 屏分层 split train27/eval13（212/149 rows，menu84/chrome65）；loss 0.53168→0.01330；edge_pad 15,461/16,800=0.9203；菜单 File 10/12、Help 10/12、View 10/12、History 9/12、Tools 9/12、Bookmarks 1/12、Edit 0/12；chrome Extensions 13/13、Open a new tab 12/13、Reload 12/13、Search and manage tabs 1/13、Sidebars 0/13；失败归因稀疏/边缘/布局捷径（Edit 预测固定背景点、Bookmarks→View）；§5 partial 不进入 M784 live、不暗重复；audit PASS；边界 Firefox in-domain 非 held-out、degraded 无 addons、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/v3.4/10¹⁰ 离线不变、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 2/4.39min collect 3 live 8；下一步 M784 docs/offline 下一 lever 评估/预注册 |
