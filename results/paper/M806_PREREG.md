# M806 预注册（M805 805-ok 后下一 lever：能力靶向 NPP v3 小模型离线训练（现有 M761/M696 训练 + M764 fresh eval；0 采集/0 live/桌面未触碰）修复离线弱项 Tools/Find Next/Close；达标后 M808 新 live 链：6-step 菜单（含 Tools）+ SendInput Unicode ReplaceAll + 预测 Close 按钮闭环；M806 本步 docs/offline）

> 日期：2026-12-31（M805 `805-ok` 后，状态 next_action=M806；运行开始 20:38:50 距 last_run 2026-12-31T20:15:45 = 23m05s ≥20min；本步 **docs/offline only**：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果/checkpoint/vocab80/M758/M767/M768/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/v3.4/v3.5/v3.6/v3.7）

> 背景：M805 `805-ok` 已证同一 own NPP/文档组合链：5-step screenshot-only 菜单（File→Edit→Search→View→Settings）+ SendInput Unicode 纯键盘 ReplaceAll 零剪贴板/无 UIA/无 readback gate 可逆磁盘闭环（3/3 trials 全成功、菜单 15/15 strict/restored/pred_in_client/menu_opened、ReplaceAll 6/6 in_gt、12/12 字段 sendinput_unicode、145.6s、0 训练/0 采集）。但仍是 in-domain NPP 单一任务/强项菜单（M775 只读评估无安全第 8 app 候选；Firefox 路线已关闭），且 M765 offline 评测存在明显弱项：Tools 21/40=52.5%、Find Next 0/4、Close 0/4（replace_dialog 合计 16/24=66.67%）。M765 训练脚本与现有数据集（M761 40 screens + M696 4 screens = 44 screens/288 rows 训练；M764 40 fresh screens/264 pairs 评测；0 新采集）可复用。M806 按 §9.1 选择下一 lever：**能力靶向小模型训练（能力目标：Tools/Find Next/Close）→ 达标后 M808 新 live 组合链（6-step 菜单含 Tools + ReplaceAll + 预测 Close 按钮闭环）**，推进多控件/新任务/离线能力指标，同时保持 ≤10⁸ params、0 采集、离线可复现。

## 1. 候选只读评估（docs/offline；0 桌面/0 采集/0 训练/0 live）
- **候选 (a)（选定）：能力靶向 NPP v3 训练（冻结规格；现有 M761/M696 训练 + M764 fresh eval；0 采集；0 live；新 checkpoint 路径不复用旧 M765）→ 离线达标后 M808 新 live 任务**
  - 依据：M765 baseline 离线弱项明确（Tools 52.5%、Find Next 0/4、Close 0/4）；训练数据/评测集已存在且 fresh split 固定（train M761+M696 44 screens/288 rows；eval M764 40 screens/264 pairs：240 key menu + 24 replace dialog，含 Replace All 4、Find Next 4、Close 4、Tools 40）；小模型 GuiGroundV5(12)=188,588 params ≤10⁸；M765 训练仅约 117s、评测约 109s（预算/时间可行）；0 采集（只读现有 JSON/图像数据）；新 checkpoint 独立路径不覆盖旧 M765 v2。
  - 价值/边界：训练直接以能力指标为目标（Tools/Find Next/Close 离线 hit rate），若达标可新增更强小模型与 M808 新 live 链（6-step 菜单含 Tools + ReplaceAll + 预测 Close 按钮实际关闭对话框闭环）；**诚实边界：NPP 仍 in-domain 第 7 应用（非 held-out 泛化证明）；仅指定控件/菜单/ReplaceAll 任务；训练只用已有 M761/M696/M764 数据（0 新采集）；若 807-partial 记录负结果资产、不覆盖旧 M765，不盲重复同配置；若成功，新 checkpoint 与旧 M765 并列保留，旧结果不变**。
- **候选 (b) 第 8 开源 app**：不选——M775 只读评估无无需新采集/新训练且恢复安全候选；Firefox 已关闭负结果资产（49/84、56/84、62/84 <80%，不盲重启）；GIMP/QGIS 不触碰；新 app 需新采集/训练预算与风险。
- **候选 (c) capstone v3.8 addendum 收口**：暂不作为本步首选——可后续 docs/offline 或并入里程碑；当前优先能力靶向训练 + 新任务。
- **候选 (d) 重复 M805 组合链 / M803 单任务**：不选（已 805-ok/803-ok，无新增能力）。
- **候选 (e) 不训练直接做弱控件任务（Find Next/Close/Tools）**：不选——旧 M765 v2 离线 Find Next 0/4、Close 0/4、Tools 52.5%，live 大概率失败；先离线训练达标再 live。

## 2. M807 训练预注册（能力靶向 NPP v3 离线训练 + fresh M764 离线评测；`807-ok` 或 partial；0 采集/0 live/桌面未触碰；1 训练运行）
### 2.1 命名产物
- `experiments/computer_use/m807_npp_expert_v3_targeted.py`（基于 M765 recipe 逻辑派生；先 `--dry-check` 验证 split/params/配置，不训练不写产物；仅训练时 `--split auto --audit-note ...` 或参数）
- `results/computer_use/m807_npp_crop_v3.json`（离线评测结果、配置、耗时、checkpoint hash、预算 before/after）
- 新 checkpoint：`artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m807_npp_v3.pt`（独立路径；**绝不覆盖 policy_gui_ground_m765_npp_v2.pt** 或任何旧 checkpoint）
- 更新 GOAL v3.230、report v3.257、M486、state v1074（train_runs_today 4→5、train_minutes_today +实际训练分钟、collect_sessions_today 4、live_sessions_today 16 不变）

### 2.2 数据/模型/训练配置（固定，无评测选择）
- **数据（只读现有）**：train = M761 40 screens + M696 NPP 4 screens = 44 screens / 288 task rows（V_task=12：key menus File/Edit/Search/View/Settings/Tools；replace dialog Replace All/Find Next/Replace/Close/Find what:/Replace with:）；eval-only fresh = M764 40 screens / 264 pairs（240 key menu 40/label + 24 replace dialog 4/label）。GT/rects/edge padding（≤64px）/mask [2,0,2558,1390] 与 M765 完全一致；无新采集/无泄漏（eval-only 不参与训练/early stop/选择）。
- **模型**：`GuiGroundV5(12)` = **188,588 params ≤10⁸**；split=fresh；seed=0；0 预训练大模型；离线 CPU/GPU（RTX 3060）本地。
- **能力靶向训练配置（相对 M765 recipe v2 的唯一改动，固定预注册）**：epochs **100**（旧 70）；batch 32；Adam lr 1e-3；seed 0；mild aug/edge padding/BCEWithLogits 与 M765 相同；**rare-label oversampling >=40 rows/label/epoch**（旧 >=15）对 `Tools`、`Find Next`、`Close`（并保持其他标签原采样）；**per-label pos_weight=25 对 `Find Next`、`Close`，其余 labels pos_weight=20**；`max_train_ann_per_ep=2000`（旧 1400）；不修改 eval/GT/task labels；不做 checkpoint 选择/early stop on eval（固定跑完 100 epochs 后单次 eval）。
- **预算/安全**：1 训练运行，预计 ~3–5min ≤90min/次；预算 guard 按状态日预算（train_runs_today 4→5、train_minutes_today 11.17→~15–16.5，cap600）；0 采集/0 live/桌面未触碰；不触碰 GIMP/QGIS/explorer/用户文件/凭据/系统设置；旧结果/旧 checkpoint/vocab80/M758 不改；checkpoint/output 仅写新路径。
- **dry-check**：验证 data split 行数/标签/参数数 188,588、配置/新 debug checkpoint 路径、预算 guard、输出路径；不训练不写结果。

### 2.3 `807-ok` 离线判据（全部通过，fresh M764 单次评测）
1. 执行门：M806_PREREG 存在；脚本 `--dry-check` 通过；params=188,588≤10⁸；train 44 screens/288 rows、eval 40 screens/264 pairs（240 key + 24 replace；Replace All 4/Find Next 4/Close 4/Tools 40）；1 train run；0 采集/0 live/桌面未触碰；只写新 checkpoint/output，旧 M765/旧结果未改；JSON/MD/check_status_numbers/命名 commit+push。
2. **能力指标**：key_menu overall **≥228/240 (95%)**；**Tools ≥36/40 (90%)**（旧 21/40）；其他 5 key menus（File/Edit/Search/View/Settings）各 **≥38/40 (95%)**；Replace All **4/4**；replace_dialog：**Find Next ≥3/4**（旧 0/4）、**Close ≥3/4**（旧 0/4）、Find what: ≥3/4、Replace with: ≥3/4、Replace ≥3/4；replace_dialog overall **≥20/24 (83.3%)**（旧 16/24）。
3. 报告：每标签 n/hits/hit_rate/gt_rank_median/gt_margin_median/failures/confusion；train_seconds/eval_seconds/total_seconds；checkpoint sha256/bytes；confusion 明确记录旧弱项改善/任何回归；**诚实边界：NPP 仍 in-domain 第 7 应用（非 held-out 泛化证明）；仅 M761/M696 训练/M764 fresh eval 口径（0 新采集）；不宣称通用 GUI/10¹⁰ parity；infer 时间仅报告不做 1/100 主张；未重跑 Qwen**。
- **partial/negative**：任一判据未达 → `807-partial`，新 checkpoint 保留为诚实负结果资产（不覆盖旧 M765 v2），不宣称能力提升；按 §5 换路/降级（不盲重复同配置；可改试不同固定配置或回到 M805 成果/新 lever）；旧结果/边界不变。
- **若 `807-ok`**：新 checkpoint 成为候选，下一 docs/offline 步写 M808 live 预注册（或直接预注册）：**6-step 可逆菜单序列 File→Edit→Search→View→Settings→Tools（GT Tools [362,23,46,19]）+ SendInput Unicode 纯键盘 ReplaceAll 可逆磁盘闭环 + 预测 Close 按钮（GT [1419,729,137,23]）点击验证对话框关闭**；同一 own NPP/文档、0 训练/0 采集、1 live 会话；判据（草案）：≥2/3 trials 链全成功、菜单 18/18 strict/restored/pred_in_client/menu_opened、ReplaceAll 正/反/after-kill exact、Close 预测 ≥2/3 in_gt 且点击后 dialog_closed=true、Find/Replace/ReplaceAll 预测各 6/6 in_gt、SendInput Unicode 12/12 字段、无剪贴板/无 UIA/cleanup/guard0/nonown0/errors[]；若 807-partial 则 M808 不执行，记录 blocker/换路。

## 3. 边界与预算
- M806 本步 docs/offline only：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果 JSON/checkpoint/vocab80/M758/M767/M768/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/v3.4/v3.5/v3.6/v3.7；不触碰 GIMP/QGIS/explorer/用户文件/凭据/系统设置。
- Firefox 路线已关闭（v1 49/84、v2 56/84、ensemble 62/84 均 <80%；无 Firefox live；负结果资产）；NPP 仍 in-domain 专家路线；M805 805-ok 保留；M765 v2 旧 checkpoint 绝不覆盖。
- 预算：今日 2026-12-31 train_runs_today=4、train_minutes_today=11.17（cap600）、collect_sessions_today=4（cap unlimited）、live_sessions_today=16 不变（M806 0/0/0）；M807 预计 1 train run ~3–5min，0 采集/0 live，desktop untouched；预计 train_runs_today=5、train_minutes_today≈14.5–16.5（cap600）；M808 之后另计 1 live（预计 live 16→17）。
- 下一步 M807：写 `experiments/computer_use/m807_npp_expert_v3_targeted.py`（基于 M765 脚本派生，新路径/配置）→ `--dry-check`（不训练）→ 执行 1 次离线训练+fresh M764 评测（0 采集/0 live/desktop untouched；预算 guard）→ 判定 `807-ok` 或 partial；保存 JSON/checkpoint/证据、更新 GOAL v3.230/report v3.257/M486/state v1074（train 5/新分钟数，collect 4 live 16）、check_status_numbers、命名 commit/push、observer ingest。
