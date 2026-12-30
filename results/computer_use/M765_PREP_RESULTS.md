# M765 结果：Notepad++ recipe v2 预注册 + 训练/评估脚本 prep（docs/offline only；0 训练/0 采集/0 live；dry-check 通过；训练排队 M766 新训练日）

> 日期：2026-12-30（M764 `764-capture-ok` 后，状态 next_action = M765 docs/offline prep；运行开始 21:39:46 距 last_run 21:14:29 = 25m17s ≥20min，但 **§7.1 当日 train_runs_today=3（10.46min）已达「≥3 次 或 累计≥90min」上限 → 今日不再训练**；本轮仅 docs/offline prep，0 训练/0 采集/0 live/桌面未触碰）
> 证据：`results/paper/M765_PREREG.md`、`experiments/computer_use/m765_npp_expert_v2.py`、`python -m py_compile` 通过、`python -u experiments/computer_use/m765_npp_expert_v2.py --dry-check` 通过（0.21s）、正常训练模式预算闸门拒绝测试（exit 1，无 checkpoint/无训练 JSON 生成）。

## 1. 本轮产出与验证
- **`results/paper/M765_PREREG.md`**：recipe v2 预注册（V_task=12；GuiGroundV5(12)=188,588 params≤10⁸；清理 GT；edge replicate padding≤64px；70 epochs/rare-label oversample≥15/epoch；fresh split 训练 M761 40+M696 NPP 4=44 屏/288 清理行，eval-only M764 40 新屏/264 实例（240 key + 24 replace，Replace All 4）；fallback 原 split 训练 30 屏/198 行，eval 14 屏/90 实例（78 key + 12 replace，Replace All 2）；判据 `765-ok` = train≤5400s、params 188,588≤10⁸、0 采集/0 live/桌面未触碰、audit PASS、key menu overall≥80%、Replace All≥2/3（fresh 4 屏需≥3/4；fallback 2 屏需 2/2））。
- **`experiments/computer_use/m765_npp_expert_v2.py`**：实现 recipe v2；`--dry-check` 仅离线校验（不建优化器/不跑模型前向/不写 checkpoint/不写训练 JSON/不触碰桌面）；正常模式内置预算闸门（若状态 budget date == 今日且 train_runs_today≥3 或 train_minutes_today≥90 → 直接拒绝退出）。`py_compile` exit 0。
- **dry-check 校验结果**（`--dry-check` exit 0，0.21s，training_performed=false/checkpoint_written=false/output_json_written=false/collection_performed=false/live_performed=false/desktop_untouched=true）：
  - V_task=12（File/Edit/Search/View/Settings/Tools/Replace All/Find Next/Replace/Close/Find what:/Replace with:），`GuiGroundV5(12)` params=**188,588**（期望 188,588，≤10⁸）；m764 verdict `764-capture-ok`，auto split=`fresh`。
  - **fresh split**：train screens=44（m761 40 + m696 4），train cleaned rows=288（每 key 43、每 replace 5，12 unique labels）；eval screens=40（m764 40），eval pairs=264（key 240 = 每 key 40；replace 24 = 每 replace 4；Replace All 4）；train/eval 截图路径无交集、sha 无交集（no_path_overlap=true/no_sha_overlap=true）；每 epoch oversample 后 crops=**348**（额外 60），每标签 ≥15（min=15），skipped=0，boxes_ok=true，模拟 edge_pad_count=224。
  - **fallback split**：train screens=30（m761 docs1–3），train cleaned rows=198（每 key 30、每 replace 3）；eval screens=14（m761 doc04 10 + m696 4），eval pairs=90（key 78 = 每 key 13；replace 12 = 每 replace 2；Replace All 2）；no_path_overlap/no_sha_overlap=true；每 epoch crops=**270**（额外 72），每标签 ≥15（min=15），skipped=0，boxes_ok=true，模拟 edge_pad_count=154。
  - **edge padding 校验**：File rect [0,23,33,19] 30 次采样全部为越界 edge crop（file_rect_edge_pad_tests=30/30），`crop_padded` replicate padding 输出形状 (3, rh, rw) uint8 并 resize 至 (3, 288, 512)，box 在 crop 内（padded_crop_shape_ok=true/box_in_crop_ok=true，max_pad=64）；Replace All rect [1419,660,137,23] crop 形状校验通过。
  - **预算闸门测试**：正常模式运行被拒绝（exit 1）：`budget date == today 2026-12-30 with train_runs_today=3 train_minutes_today=10.46 (daily >=3 runs or >=90min cap reached; wait new training day/budget reset; only --dry-check is allowed today)`；确认无 `policy_gui_ground_m765_npp_v2.pt`、无 `m765_npp_crop_v2.json` 生成。
- **计数修正（诚实记录）**：M764_PREREG/M764_RESULTS 早期草案估算 fresh 训练 352 行/fallback 243 行是按 M762 原始 V_NPP=80 匹配标注估算；清理后 12 个 task 标签的精确行数为 **fresh 288 行 / fallback 198 行**，eval 实例 fresh **264**（240 key + 24 replace，Replace All 4）/fallback **90**（78 key + 12 replace，Replace All 2）；已在 M765_PREREG §2 与脚本断言中固化。

## 2. 下一步（M766：新训练日/预算重置后执行 recipe v2 训练+评估）
- **必须等新训练日/预算重置**：若下一轮仍是 2026-12-30 且 budget date=2026-12-30、train_runs_today=3（或 train_minutes_today≥90）→ **禁止训练**，只做只读/健康检查/文档，保持 M766 排队；若日期进入新一天（或预算已重置为 train_runs_today=0/train_minutes_today=0）→ 先确认 `M765_PREREG.md` 存在、运行 `python experiments/paper/nightly_audit.py --fast` 且 crop_fit/label_health PASS、确认无其他训练在跑，再执行：
  - `python -u experiments/computer_use/m765_npp_expert_v2.py --split auto --audit-note "crop_fit PASS, label_health PASS (<time>)"`
  - 1 GPU train run ≤90min（预计 3–6min；70 epochs × 348 crops），0 采集/0 live/桌面无关；产出 checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`、`results/computer_use/m765_npp_crop_v2.json`、`results/computer_use/M765_RESULTS.md`（M766 执行步结果，判据 `765-ok`）；预算新训练日记录 1 run 与 train_seconds。
  - 判据 `765-ok`：train_seconds≤5400；params=188,588≤10⁸；0 采集/0 live/desktop untouched；audit PASS；**key menu overall top1 ≥80.0%**（fresh 240 实例；fallback 78）且 **Replace All ≥2/3**（fresh 4 屏需 ≥3/4；fallback 2 屏需 2/2）；每 key label/所有 replace 标签报告；失败含 `pred_in_other_gt` 混淆。
  - 若 `765-ok` → M767 预注册 NPP screenshot-only guarded live 套件（5 可逆菜单 File/Edit/Search/View/Settings ×3=15 trials；先写 M767_PREREG；0 训练/0 采集）→ M768 7 应用 28 目标合并；若 partial/negative → 不 live、按 §5 换路/降级（不盲目重复同配方）；旧 M758 主结果/路线不变；10¹⁰ 离线未测 boundary 不变；不宣称 NPP 可用或通用 GUI 已解。
- **预算**：2026-12-30 今日 train_runs_today=3/10.46min（§7.1 上限已达，今日不再训练）、collect_sessions_today=4（cap unlimited）；本轮 M765 0 训练/0 采集/0 live；M766 新训练日 1 GPU run。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M765 prep 完成（docs/offline only 0 训练/0 采集/0 live）：写 `M765_PREREG.md` + `m765_npp_expert_v2.py`；py_compile 通过；`--dry-check` 0.21s 通过（V_task=12/GuiGroundV5=188,588 params；fresh train 44 屏/288 行/eval 40 屏/264 实例 key240+replace24/Replace All 4/oversample 348 crops min15/no leak；fallback train 30 屏/198 行/eval 14 屏/90 实例 key78+replace12/Replace All 2/oversample 270；edge padding 30/30 File 越界 crop 形状通过；正常模式预算闸门拒绝 exit 1 且无 ckpt/JSON 写出）；修正清理后 task 行数 288/198；M758 主结果/路线不变；10¹⁰ 离线 boundary 不变；今日 §7.1 训练上限已达；下一步 M766 新训练日执行训练评估 |
