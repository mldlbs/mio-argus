# M766 预检（新训练日执行 recipe v2 前的零训练评测仪器 smoke check；本轮仍受今日 §7.1 训练上限阻塞，0 训练/0 采集/0 live/桌面未触碰）

> 日期：2026-12-30（M767 条件预注册 prep 后，状态 next_action = M766；运行开始 22:38:52 距 last_run 2026-12-30T22:10:49 = 28m03s ≥20min；但今日 2026-12-30 train_runs_today=3/10.46min 已达 §7.1「当日训练≥3次 或 累计≥90min」上限 → **M766 训练仍禁止，保持排队**；按 §7.1 上限允许的「分析、评测（零训练）、写作」，本轮做 **blocking-instrument** 零训练评测 smoke check，不启动训练/采集/live/桌面）
> 证据：`results/computer_use/m766_eval_smoke.json`（本轮生成）、`experiments/computer_use/m765_npp_expert_v2.py`（未修改）、`results/paper/M765_PREREG.md`、`results/paper/M767_PREREG.md`（上轮已备）。

## 1. 本轮动作：M765 evaluate() 代码路径零训练 smoke check（blocking-instrument）
- **动机（为何标 blocking-instrument）**：M765 的 `--dry-check` 只验证 split/params/oversample/edge padding，**没有执行 `evaluate()` 路径**（M754 sliding `_heat_of_one`/`_metrics`、cleaned GT pair 评估、per-label 聚合、`pred_in_other_gt` 混淆）；M762 曾因聚合 bug 在训练完成后崩溃浪费一次 GPU run。M766 训练完成后会立即走同一 `evaluate()`；若该路径有形状/键/聚合 bug 会浪费新训练日一次 run。故在零训练条件下用**未训练的随机 `GuiGroundV5(12)` seed0** 跑 fresh M764 子集验证仪器；**不是能力结果，hits 不可解释，不写入任何 capability claim**。
- **执行**：`python -X utf8` 内联调用 `m765_npp_expert_v2.build_split('fresh')` → 取 `m764_5_main` + `m764_5_replace_dialog` 两屏共 **18 pairs**（key_menu 12、replace_dialog 6、Replace All 1）；`M687.GuiGroundV5(12)` seed0 随机初始化（**0 优化器/0 梯度/0 checkpoint 保存**）→ `M765.evaluate(model, sub_built, dev)`；CUDA 设备；7.7s eval / 7.91s total；未写训练结果 JSON/未覆盖 `m765_npp_crop_v2.json`/未写 checkpoint/未触碰桌面/未采集。
- **断言/结果（`m766_eval_smoke.json`）**：`status=instrument-smoke-ok`；`training_performed=false`、`checkpoint_written=false`、`collection_performed=false`、`live_performed=false`、`desktop_untouched=true`；params=188,588；pairs_total=18（key 12 / rep 6 / ra 1）；所有 per-pair metrics 字段存在（masked_top1/gt_rank_masked/gt_margin_to_masked_top1/topk_hit_gt）；聚合 hits 与 per_pair 一致；19 条 failure 行均含 `pred_in_other_gt` 列表；无异常/无错误；`sample_metrics` 已记录（仅结构示例）。未训练随机模型 hits 仅用于验证代码路径，不代表任何能力。
- **边界**：本轮 0 训练/0 采集/0 live/桌面未触碰；未修改 M765 脚本/旧结果/checkpoint/vocab80；未修改 M758 路线/主结果；10¹⁰ 离线 boundary 不变；不宣称 NPP 策略可用或通用 GUI 已解。

## 2. M766 新训练日执行前 preflight checklist（下次运行按此执行；今日不可训练）
1. **预算硬门（先查）**：读 `results/paper/AUTONOMY_STATE.json` `budget` + 当前日期；若 `budget.date == 今日` 且（`train_runs_today >= 3` 或 `train_minutes_today >= 90`）→ **禁止训练**，只做只读/健康检查/文档并保持 M766 排队；脚本正常模式也会直接拒绝（exit 1）。只有新训练日/预算重置（`train_runs_today=0`、`train_minutes_today=0`，或日期变化后确认预算允许）才可执行。
2. **确认无其他训练/采集在跑**；桌面无需（`needs_desktop=false`）。
3. **审计开跑闸门**：`python experiments/paper/nightly_audit.py --fast`，要求 `crop_fit` PASS + `label_health` PASS（记录时间到 `--audit-note`；若任一 FAIL 则不开训，先修/记录 blocker）。
4. **确认预注册存在**：`results/paper/M765_PREREG.md`（recipe v2 判据 `765-ok`）；M767 条件预注册 `results/paper/M767_PREREG.md` 已备（仅 M766 `765-ok` 后执行）。
5. **执行训练+离线评估（1 GPU train run ≤90min；预计 3–6min；0 采集/0 live/桌面无关）**：
   `python -u experiments/computer_use/m765_npp_expert_v2.py --split auto --audit-note "crop_fit PASS, label_health PASS (<time>)"`
   - fresh split：train M761 40 + M696 NPP 4 = 44 屏 / 288 cleaned rows；eval-only M764 40 fresh 屏 / 264 pairs（key 240 + replace 24 + Replace All 4）；V_task=12；GuiGroundV5(12)=188,588 params；70ep/batch32/lr1e-3/seed0/pos20/max1400/rare oversample≥15/epoch/mild aug/BCE；edge padding max64；eval mask [2,0,2558,1390]。
   - 预期输出：checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`、`results/computer_use/m765_npp_crop_v2.json`、`results/computer_use/M765_RESULTS.md`；记录 `train_seconds`、loss_history、edge_pad_count、key menu overall、Replace All、每 key label/所有 replace label、failures `pred_in_other_gt`。
6. **判定与状态**：`765-ok` 需 train_seconds≤5400、params=188,588≤10⁸、0 采集/0 live/desktop untouched、audit PASS、**key menu overall top1 ≥80.0%**（fresh 240；fallback 78）且 **Replace All ≥2/3**（fresh 4 屏需 ≥3/4；fallback 2 屏需 2/2）。更新 GOAL/report/M486/state（新训练日预算 date 重置、train_runs=1、train_minutes 记录、collect 0/live 0；state 版本递增）；`check_status_numbers` + 命名 commit/push。
7. **分支**：若 `765-ok` → 写并 py_compile `experiments/computer_use/m767_npp_live_suite_guarded.py`（按 M767_PREREG；仅 own NPP/temp doc；5 可逆菜单 ×3=15 trials；判据 targets≥4/5、strict≥13/15、restored≥14/15、pred_in_client 15/15）→ 下一轮桌面可用时执行 M767 live（先探测桌面/无用户 NPP）；若 partial/negative → **不 live**，记 partial，按 §5 换路/降级（新预注册改数据/模型/配方，不盲目重复同配方）；M758 主结果/路线不变；10¹⁰ 离线 boundary 不变。
8. **预算记录（本轮 2026-12-30）**：train_runs_today=3/10.46min（§7.1 上限已达，不再训练）、collect_sessions_today=4（cap unlimited）不变；本轮 0 训练/0 采集/0 live。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M766 preflight（零训练 blocking-instrument 评测 smoke check）：M765 evaluate() 路径在 fresh M764 子集（m764_5_main + m764_5_replace_dialog，18 pairs：key12/rep6/RA1）用未训练随机 GuiGroundV5(12) seed0 验证通过（CUDA 7.7s；params 188,588；metrics/聚合/19 failure 混淆字段均通过；无训练/checkpoint/采集/live/桌面）；`m766_eval_smoke.json` 已写；今日 §7.1 train_runs=3 上限仍禁训，M766 保持排队；M767_PREREG 已备；预算 collect=4/train=3/10.46min 不变 |
