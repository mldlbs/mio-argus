# M765 结果：Notepad++ recipe v2 训练+离线评估（M766 执行步）**765-ok（新最佳 NPP 离线结果：key menu 221/240=92.08% ≥80%；Replace All 4/4=100% ≥3/4；train 116.9s≤5400；params 188,588≤10⁸；0 采集/0 live/桌面未触碰；fresh M764 40 屏/264 pairs；Tools 21/40=52.5% 弱项如实记录）**

> 日期：2026-12-31（新训练日；运行开始 00:08:57 距 last_run 2026-12-30T23:40:21 = 28m36s ≥20min；昨日 2026-12-30 预算已关闭：train 3/10.46min、collect 4；今日 2026-12-31 预算重置后执行；按 `M765_PREREG.md` recipe v2；`M766` 执行步）
> 成本：**1 GPU train run**；train 116.9s≈1.95min + eval 109.1s + 其他 ≈ total 228.6s≈3.81min（≤90min）；0 采集/0 live/桌面未触碰；今日 2026-12-31 train_runs_today=1、train_minutes_today=1.95（cap600）、collect_sessions_today=0；仅写新 checkpoint/结果 JSON/文档；旧 7 checkpoint/旧 vocab80/M758 路线/旧结果未改。
> 证据：`experiments/computer_use/m765_npp_expert_v2.py`（未改）→ `results/computer_use/m765_npp_crop_v2.json`；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`（759,781 bytes）；预注册 `results/paper/M765_PREREG.md`；开跑闸门 `nightly_audit.py --fast`（2026-12-31 00:09 exit 0，FAIL 0，crop_fit PASS 19 对、label_health PASS 19 数据集；audit-note 记录在 meta）。

## 1. 执行前闸门/配置
- **防抖动/预算**：00:08:57 vs last_run 23:40:21 = 28m36s≥20min；日期进入 2026-12-31，昨日 budget date=2026-12-30（train 3/10.46min）不再适用今日；脚本正常模式预算闸门通过（budget_before 记录 state v1029 / budget date 2026-12-30 / today 2026-12-31）；无其他相关 python 训练/采集进程。
- **审计**：`python experiments/paper/nightly_audit.py --fast` → exit 0，6 项 FAIL 0，`crop_fit PASS`（19 对数据集/裁剪框）、`label_health PASS`（19 数据集标签误差 p90≤24px）；audit-note `crop_fit PASS, label_health PASS (2026-12-31 00:09)`。
- **数据/模型/配方**（按 `M765_PREREG.md`）：fresh split；train = M761 40 屏 + M696 NPP 4 屏 = 44 屏 / 288 cleaned rows（每 key 43、每 replace 5；12 unique labels）；eval-only = M764 40 fresh 屏 / 264 pairs（key_menu 240=每 key 40；replace_dialog 24=每 replace 4；Replace All 4；no path/sha leak）；V_task=12 精简词表；`GuiGroundV5(12)` = **188,588 params ≤10⁸**；EPOCHS=70、BATCH=32、Adam LR=1e-3、SEED=0、POS_W=20、MAX_TRAIN_ANN_PER_EP=1400、rare-label oversample ≥15/epoch（每 epoch 348 crops，额外 60，0 skipped）、mild aug、BCEWithLogits；edge padding MAX_PAD=64（replicate）；NPP eval mask `[2,0,2558,1390]`；M749/M736/M754 精确 sliding raw_max stride128×96 cell4px 512×288；cleaned GT（菜单栏单 rect；replace_dialog 主 rect/union；`Find what:` [1086,602,226,21]、`Replace with:` [1086,631,255,21]）。
- **训练过程**：loss BCE 0.39338（epoch1）→0.01295（epoch70）；每 epoch crops=348；`edge_pad_count=15,549 / 24,360 crops = 0.6383`（edge replicate padding 生效，File x=0 等边界不再永远 flush-left）；`train_seconds=116.9`（≈1.95min）≤5400；checkpoint 759,781 bytes；0 采集/0 live/desktop untouched。

## 2. 离线评估结果（`m765_npp_crop_v2.json`）
| 指标 | 结果 | 判据/说明 |
|---|---:|---|
| key menu overall top1 | **221/240 = 92.08%** | ≥80% PASS（M762 旧 split 52/78=66.67%；不同 eval，仅趋势参考） |
| `File` | 40/40 = 100% | 每 label 报告；fresh eval 40 实例 |
| `Edit` | 40/40 = 100% | 同上 |
| `Search` | 40/40 = 100% | 同上 |
| `View` | 40/40 = 100% | 同上 |
| `Settings` | 40/40 = 100% | 同上 |
| `Tools` | **21/40 = 52.50%** | 弱项如实记录（诊断目标 ≥70% 未达；19/19 failures pred [110,34] 落在同屏 `Search` GT [69,23,53,19] 内 → Tools→Search 混淆；overall 仍 ≥80%） |
| `Replace All` | **4/4 = 100%** | ≥2/3 PASS；fresh 4 屏需 ≥3/4 PASS；pred 全部在 GT [1419,660,137,23] |
| replace_dialog overall | 16/24 = 66.67% | 诊断项（非主判据） |
| `Replace` | 4/4 = 100% | pred 在 GT [1419,631,137,23] |
| `Find what:` | 4/4 = 100% | pred 在 GT [1086,602,226,21] |
| `Replace with:` | 4/4 = 100% | pred 在 GT [1086,631,255,21] |
| `Find Next` | 0/4 = 0% | 4 failures pred [154,98]×2 / [2046,1378]×2 → background_or_non_task_gt；rank median 3.5 margin -0.4278 |
| `Close` | 0/4 = 0% | 4 failures pred [22,30] 落在 `File` GT [0,23,33,19] → File 混淆；rank 8 margin -1.2995 |

- **混淆明细**：key_menu 失败 19 条全部为 `Tools`→`Search`（pred [110,34]，rank2，margin -0.0789..-0.5422，doc05/06/07/08 各状态复现）；replace_dialog 失败 8 条 = Find Next 4（background/non-task，pred [154,98]/[2046,1378]）+ Close 4（pred [22,30] 落 File GT）。
- **判定 `765-ok`（全部主判据通过）**：`training_ok=true`（train 116.9s≤5400；params 188,588≤10⁸）；`key_ok=true`（0.9208≥0.80）；`ra_ok=true`（4/4=1.0≥2/3 且 fresh hits 4≥3/4）；0 采集/0 live/desktop untouched；audit PASS；JSON/MD/check_status_numbers/commit/push 待收口。**诚实边界**：Tools 52.5% 未达每 label 诊断目标 70%，Find Next/Close 0/4 为已知弱项；M767 live 目标为 File/Edit/Search/View/Settings（fresh 离线均 40/40），不含 Tools/Replace/Close/Find Next；不得把 765-ok 解读为 NPP 全部控件可用；NPP 仍为第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明）；M758 6 应用 23 目标主结果/路线不变；10¹⁰ 本地不可用/离线未测 boundary 不变；广义 H' 未证明；不宣称通用 GUI 已解或 1/100 延迟。

## 3. 下一步（M767：Notepad++ screenshot-only guarded live 套件，按 `M767_PREREG.md`；0 训练/0 采集）
- 硬门已满足：M766 verdict=`765-ok`；单模型 `policy_gui_ground_m765_npp_v2.pt`（V_task=12，188,588 params，0 训练/不微调）；目标 5 个可逆菜单 `File/Edit/Search/View/Settings` ×3=15 trials；仅 own Notepad++ `-multiInst -nosession` + 1 个新自建 ASCII 临时文档 `m767_live_doc.txt`；启动前已有用户 NPP 进程则 abort；桌面探测 2560×1440 必需（`needs_desktop=true`）；screenshot-only M749/M736/M754 sliding mask `[2,0,2558,1390]`；GT 菜单栏 rect；M752 稳健性/基线双截图稳定门/Esc 关闭菜单/restore≤3 attempts 无 own 新窗 M724.new_windows=0 + 无可见菜单/对话框 + own NPP 前台 + `pd_restore<0.05`；不点菜单内命令/不保存设置/不改文件；own kill_tree/temp 清理/非 own 新窗严格 guard0/nonown_other0/errors[]。
- 先写并 py_compile `experiments/computer_use/m767_npp_live_suite_guarded.py`（可复用 M764 capture 安全 helper + M758/M767 guarded 协议）；桌面探测失败则只记录 prep/queue live，不启动 live；判据 `767-ok` = targets≥4/5、strict≥13/15、restored≥14/15、pred_in_client 15/15、cleanup/guard0/nonown_other0/errors[]、0 训练/0 采集；报告每 trial pred_xy/in_gt/rank/margin/menu_opened/restored/pd_restore/infer_seconds/混淆；未达 partial 不宣称 NPP live 可用、不进入 7 应用合并、按 §5 换路/降级；若 `767-ok` → M768 7 应用 28 目标合并（`M768_PREREG.md` 已备；先写/编脚本再执行；0 训练/0 采集）。
- 预算：今日 2026-12-31 新训练日已用 1 GPU run / 1.95min（cap600）、collect=0、live=0；M767 为 1 次 guarded live（预计 ~5–10min），0 训练/0 采集；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-31 | v1.0 | M765 recipe v2（M766 执行步）**765-ok**：fresh train 44 屏/288 行；eval M764 40 fresh/264 pairs；V_task=12 188,588 params；70ep 348 crops/epoch（min15 oversample）edge_pad 15,549/24,360=0.6383；loss 0.39338→0.01295；train 116.9s eval 109.1s total 228.6s；key menu 221/240=92.08%（File/Edit/Search/View/Settings 40/40；Tools 21/40=52.5% Tools→Search 19 failures）；Replace All 4/4=100%；replace_dialog 16/24（Replace/Find what/Replace with 4/4；Find Next 0/4 background；Close 0/4→File）；0 采集/0 live/桌面未触碰；audit PASS；旧 checkpoint/vocab80/M758 路线未改；预算今日 2026-12-31 train 1/1.95min collect 0；下一步 M767 NPP live（先写/编脚本+桌面探测） |
