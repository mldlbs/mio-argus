# M776 结果：Notepad++ 多步可逆菜单序列 guarded live（File → View → Settings，3 trials×3 steps=9 sequential steps）**776-ok（canonical attempt2：trials 3/3 全 3-step strict；step-level strict 9/9；restored 9/9；pred_in_client 9/9；pred_in_gt 9/9；guard0/nonown0/errors[]；61.7s；0 训练/0 采集）** — attempt1 partial（trial1 3/3 通过；trials2/3 因脚本 temp doc 未按 trial 重建导致 own extra window 启动失败；修复后 attempt2 3/3 全通过；attempt1 JSON 保留）

> 日期：2026-12-31（M775 预注册后，状态 next_action=M776；运行开始 05:38:52 距 last_run 2026-12-31T05:10:20 = 28m32s ≥20min；桌面探测 OK 2560×1440；无已有用户 Notepad++ 进程；按 `M775_PREREG.md` 执行；0 训练/0 采集）
> 成本：**0 训练 / 0 采集**；**2 次 live 会话**（attempt1 partial 33.4s + attempt2 canonical 61.7s；共 95.1s≈1.59min；today live_sessions_today 4→6，含 attempt1/attempt2；M767+M768+M771+M773+M776a1+M776a2）；今日 2026-12-31 预算：train_runs_today=1 / train_minutes_today=1.95（cap600）、collect_sessions_today=0（cap unlimited）；仅 own NPP/own scratch ASCII；未触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置；未保存设置/未点菜单内命令。
> 证据（canonical attempt2）：`experiments/computer_use/m776_npp_multistep_menu_sequence_guarded.py`（已修复 temp doc 每 trial 重建；py_compile + `--dry-run` 通过后执行）→ `results/computer_use/m776_npp_multistep_menu_sequence_guarded.json`；attempt1 保留 `results/computer_use/m776_npp_multistep_menu_sequence_guarded_attempt1_partial.json`；截图 `artifacts/computer_use/m5v/noncanvas_m672/m776_scratch/`（27 PNG：每 trial×step base/after/restore）；预注册 `results/paper/M775_PREREG.md`；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`（759,781 bytes，未修改）。

## 1. 模型/协议
- **模型**：单冻结 M765 recipe v2 checkpoint（V_task=12，`GuiGroundV5(12)`=188,588 params≤10⁸；split=fresh；0 训练/不微调）。
- **应用/会话**：仅 own NPP `-multiInst -nosession` + own scratch ASCII doc `m776_live_doc.txt`（8 行无用户数据；每 trial 重建，trial 后删除）；每 trial 独立 own NPP/最大化/前台校验；trial 后 own `kill_tree`；非 own 新窗严格 guard0；清理核对。
- **多步序列**：每 trial 同一 own NPP/文档内固定顺序 3 个可逆菜单 step `File → View → Settings`（3 trials×3=9 sequential steps）；每 step：确保 own 前台且无 own extra window → 基线双截图稳定门（max5/0.6s/pd≤0.01，全部 base_stability_tries=1）→ screenshot-only sliding raw_max mask [2,0,2558,1390] 预测目标菜单（治理点仅评分；pred 不在 GT/client 不盲点）→ 点击策略预测点 → 1.2s 验证菜单打开（own popup/extra window 或 pd_after>0.01）→ Esc → restore 循环≤3（无 own 新窗/无可见菜单/对话框/own NPP 前台/pd_restore<0.05）→ 下一步（同一 NPP/文档，不重启）。
- **UIA**：本任务未使用 UIA 选点/输入；纯 screenshot-only 策略预测点击 + 通用窗口/pixel feedback 验证/恢复；own 进程/temp 清理。

## 2. 结果（canonical attempt2，`m776_npp_multistep_menu_sequence_guarded.json`）
| 指标 | 结果 | 判据/说明 |
|---|---:|---|
| trials（每 trial 3 steps） | 3（每 trial 29 actions，19.26–19.62s） | 1 live session 61.7s |
| trials 全 3-step strict | **3/3** | ≥2/3 PASS |
| step-level strict | **9/9**（File 3/3、View 3/3、Settings 3/3） | ≥8/9 PASS |
| restored steps | **9/9**（全部 restore_attempts=1；pd_restore 0.00196–0.00497） | 9/9 PASS |
| pred_in_client / pred_in_gt | **9/9 / 9/9**（全部 rank1/margin0；logit File 6.2926/View 4.5838/Settings 4.2988） | 9/9 PASS |
| pred_xy | File 全 [18,34]；View 全 [146,38]；Settings 全 [330,34] | 3/3 各目标一致 |
| menu_opened / own_new_windows_after_click | 9/9 True / 每次 1 | 记录 |
| pd_after / pd_restore | 0.31297–1.3534 / 0.00196–0.00497 | <0.05 restore |
| infer_seconds | 0.39–0.60s（多数 0.39–0.40s） | 仅报告，不做 1/100 延迟主张 |
| cleanup/guard | own pids [41824,30740,32216] 全 kill_tree alive=[]；temp_txt_left=[]；npp_processes_after=[]；own_visible_windows=[]；27 scratch PNG；guard_violations=0；nonown=0；errors=[]；cleanup_ok=true | 全部通过 |
| **判定** | **776-ok**（criteria 全部 true） | 多步序列 live 证据成立 |

- **attempt1 partial（诚实记录，保留 JSON）**：首次执行（33.4s）trial1 完成 3/3 步 strict（File[18,34]/View[146,38]/Settings[330,34]），但 trials2/3 在 step1 前因 `own_extra_window_before_step` 失败（NPP 启动后存在 own 额外窗口；根因=脚本只在 trial 循环外写一次 temp doc 并在 trial1 结束删除，trials2/3 启动不存在文件导致 own 额外窗口/提示）。修复：将 `m776_live_doc.txt` 写入移入每 trial（每 trial 重建，trial 后删除）；其余协议/模型/判据不变；重跑 attempt2 得到 776-ok。attempt1 `trials_full_3step_strict=1/3`、`step_strict=3/5`、`restored=3/5`、`pred_in_client=3/5`，按 776-ok 判据本为 partial；canonical 以修复后 attempt2 为准并保留两个 JSON，不追溯改写 attempt1。2 次 live 会话均计入今日预算（live_sessions_today=6）。

## 3. 诚实边界
- NPP 仍第 7 个开源 app **in-domain 专家路线（非 held-out 泛化证明）**；本任务仅 3-step 可逆菜单序列（File/View/Settings，纯 screenshot-only 菜单选点 + 窗口/pixel feedback），不覆盖 Replace All/文件编辑/全部 NPP 控件/通用 GUI；离线弱项 Tools 52.5%、Find Next 0/4、Close 0/4 仍在。
- M758 6 应用 23 目标、M767/M768 7 应用 28 目标、M771 partial、M773 NPP Replace All 可逆多步磁盘闭环 773-ok、M774 capstone v3.2 结果与边界原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；infer 时间仅报告，不做 1/100 live GUI 延迟主张；M776 未对 Qwen 重跑对照（8B≠10¹⁰）；0 训练/0 采集。
- 预算：今日 2026-12-31 train_runs_today=1、train_minutes_today=1.95（cap600）、collect_sessions_today=0（cap unlimited）、live_sessions_today=6（含 M776 attempt1/attempt2）；M776 总 live 95.1s。

## 4. 下一步（M777：capstone v3.3 addendum 文档收口；docs/offline 0 训练/0 采集/0 live）
- 更新 `results/paper/H_PRIME_CAPSTONE_20261230.md` 加入 v3.3 addendum（M775 8th app read-only 评估推迟 + NPP 多步可逆菜单序列 776-ok 9/9 sequential steps/3 trials；attempt1 脚本 bug partial 保留；纯 screenshot-only 菜单选点；边界保留）；更新 GOAL v3.198/report v3.225/M486/state v1042；之后按 §9.1 评估下一 lever（更长序列/第 8 app 可行性预注册/其他任务族）。
- 预算：今日 train 1/1.95min、collect 0、live 6；M777 docs only 0/0/0。

## 5. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-31 | v1.0 | M776 NPP 多步可逆菜单序列（File→View→Settings，3 trials×3=9 sequential steps）**776-ok（attempt2 canonical；61.7s；0 训练/0 采集）**：trials 3/3 全 3-step strict；step strict 9/9；restored 9/9（restore_attempts 全 1，pd_restore 0.00196–0.00497）；pred_in_client/pred_in_gt 9/9（File[18,34]/View[146,38]/Settings[330,34] 各 3/3，rank1/margin0）；menu_opened 9/9；cleanup_ok/guard0/nonown0/errors[]/own 3 pid 清理/temp 删除/无可见 NPP/27 scratch PNG；attempt1 partial 因 temp doc 未按 trial 重建（trial1 3/3，trials2/3 own extra window 启动失败；33.4s；JSON 保留）→ 修复后 attempt2 776-ok；2 次 live 会话计入 live_sessions_today=6；边界 NPP in-domain 非 held-out 仅 3-step 序列、无 UIA 选点、M758/M768/M773/v3.2/10¹⁰ 离线 boundary 不变；无通用 GUI/1/100 延迟主张、未重跑 Qwen；下一步 M777 capstone v3.3 addendum 文档收口（0/0/0） |
