# M810 预注册（M809 809-ok 后下一 lever：M811 对称靶向 NPP v4 离线训练修复 M807 View-in-dialog 与 Replace 按钮混淆（6 个 replace-dialog 标签均 ≥40/epoch + Replace pos_weight 25），保留 Tools/Find Next/Close/ReplaceAll 能力；M810 本步 docs/offline + capstone v3.8 addendum；0 训练/0 采集/0 live）

> 日期：2026-12-31（M809 `809-ok` 后，状态 next_action=M810；运行开始 22:38:52 距 last_run 2026-12-31T22:20:11 = 18m41s <20min → 按 §7.1 防抖动仅做 docs/offline 小额工作（本步文档 + 预注册；不训练/不采集/不 live）；0 训练/0 采集/0 live/桌面未触碰；未修改旧结果/checkpoint/vocab80/M758/M767/M768/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/v3.4/v3.5/v3.6/v3.7；旧 M765 canonical 与 M807 partial checkpoint 均不改）

> 背景：M809 `809-ok` 用 M807 partial checkpoint 受限 live 成功验证 Tools/Close/ReplaceAll/非对话框 View（6-step 菜单 18/18 strict/restored/pred_in_client/menu_opened、Close 6/6 in_gt/clicked/dialog_closed、ReplaceAll 6/6 in_gt、12/12 sendinput_unicode、零剪贴板/无 UIA、215.6s），但 M807 checkpoint 离线仍是 `807-partial`：View 36/40（4 个失败全在 replace_dialog 状态 pred [1490,746] 落入 Close GT，因 Close 在 replace 样本中占比过高/pos_weight 25：M807 replace crops = FindNext40+Close40+4×15=140，Close+FindNext 占 80/140=57%）；Replace 按钮 0/4（pred [1482,674] 落入 Replace All GT，因 Replace 只过采样 ≥15、Replace All 15，二者未区分）。M810 按 §9.1 评估下一 lever：**M811 对称靶向 NPP v4 训练**（固定新配置，解决上述两处混淆，保留 Tools/FindNext/Close/ReplaceAll/fields 强项），同时本轮做 **capstone v3.8 addendum 收口**（合并 M806–M809）。

## 1. 候选只读评估（docs/offline；0 桌面/0 采集/0 训练/0 live）
- **候选 (a)（选定）：M811 对称靶向 NPP v4 离线训练（固定新配置；现有 M761/M696 训练 + M764 fresh eval；0 新采集；新 checkpoint `policy_gui_ground_m811_npp_v4.pt` 不覆盖旧 M765/M807）**
  - 组件分析：M807 的 `Close` 过采样 40 + pos_weight 25 覆盖了 replace_dialog 状态 View 的判决（View 36/40 中 4 失败全为 replace_dialog → Close）；`Replace` 仅 ≥15 过采样/pos_weight 20 被 `Replace All` 吸走（0/4）。对称修复：**6 个 replace-dialog 标签全部 ≥40 rows/label/epoch**（Replace All/Find Next/Replace/Close/Find what:/Replace with:；replace crops = 6×40=240，Close+FindNext 占比 80/240=33% 而非 57%，降低 Close 对 View 的支配）；**Replace 也获 pos_weight 25**（Find Next/Close/Replace=25，其余 20）使 Replace 与 Replace All 可区分；Tools 仍 ≥40（train 43 已满足，pos_weight 20）；epochs100/batch32/Adam lr1e-3/seed0/mild aug/edge pad≤64/BCE 同 M807；max_train_ann_per_ep 2000（fresh epoch 498 crops，extra 210，<2000）；单次 fresh eval 无选择。
  - 价值/边界：若 811-ok 恢复 View ≥38/40 且 Replace ≥3/4 同时保留 Tools≥36/40/FindNext≥3/4/Close≥3/4/ReplaceAll 4/4，则得到更强统一小模型，下一 M812 live 可加入 Replace 单次替换中间磁盘验证（Replace 后 OLD=1/NEW=1 再 Replace All → NEW=2/OLD=0）+ Close dialog_closed + 6-step 菜单；**诚实边界：NPP 仍 in-domain 第 7 应用（非 held-out 泛化证明）；仅指定菜单/控件任务；只用现有 M761/M696/M764 数据（0 新采集）；新 checkpoint 仅候选，若 partial 保留为负结果资产不覆盖旧 M765/M807、不盲重复同配置；旧 M809/M807/M805 证据/边界保留**。
- **候选 (b) capstone v3.8 addendum 收口**：本轮同时作为 docs 收口执行（合并 M806–M809），不单独占下一 live/训练步。
- **候选 (c) 第 8 开源 app**：不选（M775 无安全候选；Firefox 路线关闭负结果资产；GIMP/QGIS 不触碰）。
- **候选 (d) 重复 M809/M805/M803 或 M807 配置**：不选（已成功/已评估；M807 同配置不盲重复）。
- **候选 (e) 其他 NPP 新任务/通用化评测**：暂不选——先修复 M807 已知混淆以得到更强统一模型；若 M811 partial 再按 §5 换路（可收口/评测/换任务）。

## 2. M811 训练预注册（对称靶向 NPP v4 离线训练 + fresh M764 离线评测；`811-ok` 或 partial；0 采集/0 live/桌面未触碰；1 训练运行）
### 2.1 命名产物
- `experiments/computer_use/m811_npp_expert_v4_symmetric.py`（基于 M807 派生；新路径/新配置；先 `--dry-check` 不训练不写产物）
- `results/computer_use/m811_npp_crop_v4.json`（配置/结果/耗时/checkpoint sha256/bytes/预算 before）
- 新 checkpoint：`artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m811_npp_v4.pt`（独立路径；**绝不覆盖 M765 v2 / M807 v3 / 任何旧 checkpoint**）
- 更新 GOAL v3.234、report v3.261、M486、state v1078（train_runs_today 5→6、train_minutes_today +实际训练分钟、collect 4、live 17 不变）

### 2.2 数据/模型/训练配置（固定，无评测选择）
- **数据（只读现有）**：train M761 40 screens + M696 4 screens = 44 screens/288 rows；eval-only fresh M764 40 screens/264 pairs（240 key menu + 24 replace dialog：Tools 40、Replace All 4、Find Next 4、Close 4、Replace 4、Find what:/Replace with: 4 each；无路径/sha 泄漏）；GT/edge padding≤64/mask [2,0,2558,1390] 与 M765/M807 一致。
- **模型**：`GuiGroundV5(12)` = **188,588 params ≤10⁸**；split=fresh；seed=0。
- **对称靶向配置（相对 M807 的唯一固定改动）**：epochs **100**（同 M807）；batch 32；Adam lr 1e-3；seed 0；mild aug/edge pad≤64/BCE 同 M807；**rare-label oversampling：所有 6 个 replace-dialog 标签（Replace All/Find Next/Replace/Close/Find what:/Replace with:）与 Tools 均 >=40 rows/label/epoch**（其他 5 个 key menu 保持 >=15；fresh epoch = 288 + 6×35 = **498 crops**，extra 210；Tools train 43 已满足）；**per-sample pos_weight=25 对 Find Next、Close、Replace，其余（含 Tools/Replace All/fields）20**；max_train_ann_per_ep 2000；跑完 100 epochs 后单次 fresh eval（无 early stop/eval 选择）。
- **预算/安全**：1 训练运行，预计 ~6–7min ≤90min/次；预算 guard 按状态日 cap600 分钟（train_runs_today 5→6、train_minutes_today 14.85→~19.4–20.0，cap600）；0 采集/0 live/桌面未触碰；只写新 checkpoint/output；旧结果/checkpoint/vocab80/M758 不改；不触碰 GIMP/QGIS/explorer/用户文件/凭据/系统设置。

### 2.3 `811-ok` 离线判据（全部通过，fresh M764 单次评测）
1. 执行门：M810_PREREG 存在；脚本 `--dry-check` 通过（split 44/288 vs 40/264、params 188,588、新鲜 epoch 498 crops/extra 210、rare 6 replace labels + Tools >=40）；1 train run；0 采集/0 live/桌面未触碰；旧 M765/M807/旧结果未改；只写新 checkpoint/output；JSON/MD/check_status_numbers/命名 commit+push。
2. **能力指标**：key_menu overall **≥228/240 (95%)**；**Tools ≥36/40 (90%)**；**其他 5 key menus（File/Edit/Search/View/Settings）各 ≥38/40 (95%)（View 恢复）**；**Replace All 4/4**；**Find Next ≥3/4**；**Close ≥3/4**；**Find what: ≥3/4；Replace with: ≥3/4；Replace ≥3/4（修复）**；**replace_dialog overall ≥20/24 (83.3%)**。
3. 报告：每标签 n/hits/hit_rate/gt_rank_median/gt_margin_median/failures/confusion；train_seconds/eval_seconds/total_seconds；checkpoint bytes/sha256；诚实边界：NPP 仍 in-domain 第 7 应用（非 held-out 泛化证明）；仅指定菜单/控件任务；训练只用现有 M761/M696/M764（0 新采集）；不宣称通用 GUI/10¹⁰ parity；infer 仅报告不做 1/100 主张；未重跑 Qwen。
- **partial/negative**：任一判据未达 → `811-partial`，新 checkpoint 保留为负结果资产，不覆盖旧 M765/M807，不宣称提升；按 §5 换路/降级（不盲重复同配置；可收口/评测/换任务）；旧结果/边界不变。
- **若 `811-ok`**：下一 docs/offline 写 M812 live 预注册（或直接预注册）：**M812 live** 使用 811 checkpoint，同一 own NPP/文档：6-step 菜单 File→Edit→Search→View→Settings→Tools + SendInput Unicode ReplaceAll 可逆磁盘闭环 + **预测 Replace 按钮单次替换中间磁盘验证（点击 Replace 前磁盘 OLD=2/NEW=0 → 点击后预期 OLD=1/NEW=1；再 Replace All → NEW=2/OLD=0）+ 预测 Close 按钮 dialog_closed**；0 训练/0 采集 1 live；判据草案：≥2/3 trials 链全成功、菜单 18/18、Replace 单次中间态 OLD=1/NEW=1 3/3、Replace All 正/反/after-kill exact、Close 6/6 in_gt/clicked/dialog_closed、预测 Replace/ReplaceAll/Find/ReplaceWith/Close 全 in_gt、12/12 sendinput_unicode、无剪贴板/无 UIA/cleanup/guard0/nonown0/errors[]；若 811-partial 则 M812 不执行，记录 blocker/换路。

## 3. 边界与预算
- M810 本步 docs/offline only（+ capstone v3.8 addendum）：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果/checkpoint/vocab80/M758/M767/M768/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/v3.4/v3.5/v3.6/v3.7；不触碰 GIMP/QGIS/explorer/用户文件/凭据/系统设置。
- Firefox 路线已关闭（v1 49/84、v2 56/84、ensemble 62/84 均 <80%；无 Firefox live；负结果资产）；NPP 仍 in-domain 专家路线；旧 M765 v2 canonical 与 M807 partial 资产均保留不改；M809 809-ok 保留。
- 预算：今日 2026-12-31 train_runs_today=5、train_minutes_today=14.85（cap600）、collect_sessions_today=4（cap unlimited）、live_sessions_today=17 不变（M810 0/0/0）；M811 预计 1 train run ~6–7min（0 采集/0 live/desktop untouched），预计 train_runs_today=6、train_minutes_today≈19.4–20.0（cap600）。
- 下一步 M811：写 `experiments/computer_use/m811_npp_expert_v4_symmetric.py`（基于 M807 派生，新路径/配置）→ `--dry-check`（不训练）→ 执行 1 次离线训练+fresh M764 评测（0 采集/0 live/desktop untouched；预算 guard）→ 判定 `811-ok` 或 partial；保存 JSON/checkpoint/证据、更新 GOAL v3.234/report v3.261/M486/state v1078（train 6/新分钟数，collect 4 live 17）、check_status_numbers、命名 commit/push、observer ingest。
