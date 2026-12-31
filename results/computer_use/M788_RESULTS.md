# M788 结果：NPP 5-step 可逆菜单序列 guarded live（回退 lever，冻结 M765 recipe v2）**`788-ok`（canonical 首次通过；3/3 trials 全部 5/5 steps strict；聚合 step strict 15/15；restored 15/15；pred_in_client 15/15；menu_opened 15/15；0 训练/0 采集；1 live 会话 94.9s）**

> 日期：2026-12-31（M787 预注册后，状态 next_action=M788；运行开始 12:08:52 距 last_run 2026-12-31T11:40:54 = 27m58s ≥20min；桌面探测 OK 2560×1440；运行前无已有用户 Notepad++ 进程 `npp_procs []`；py_compile + `--dry-run` 通过后按 `M787_PREREG.md` §2 执行；0 训练/0 采集）
> 成本：**1 live 会话**（94.9s ≈1.58min）；0 训练/0 采集；今日 2026-12-31 预算：train_runs_today=4 / train_minutes_today=11.17（cap600）、collect_sessions_today=4（cap unlimited）、live_sessions_today 8→9。
> 证据：`experiments/computer_use/m788_npp_5step_menu_sequence_guarded.py` → `results/computer_use/m788_npp_5step_menu_sequence_guarded.json`；截图 `artifacts/computer_use/m5v/noncanvas_m672/m788_scratch/`（45 PNG：3 trials×5 steps×3 base/after/restore）；预注册 `results/paper/M787_PREREG.md`；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`（759,781 bytes，未改动，冻结）。命名说明：脚本初始由 M776 模板继承时输出常量暂为 `m788_npp_multistep_menu_sequence_guarded.json`，运行后按预注册路径重命名/修正脚本为 `m788_npp_5step_menu_sequence_guarded.json`；JSON 内容未改写，compile/dry-run 复核通过。

## 1. 模型/会话/协议
- **模型**：单冻结 M765 recipe v2 checkpoint `policy_gui_ground_m765_npp_v2.pt`（V_task=12，`GuiGroundV5(12)`=188,588 params≤10⁸；split=fresh；**0 训练/不微调**）；旧 vocab80/旧 7 checkpoint/M758 路线未改。
- **应用/会话**：仅 own Notepad++ `-multiInst -nosession` + own scratch ASCII doc `m788_live_doc.txt`（8 行临时文本；每 trial 重建/删除；无用户数据）；启动前确认无已有用户 NPP；own 最大化/前台（foreground_tries 全 1）；每 trial own kill_tree/temp 删除；非 own 新窗严格 guard0/nonown0/errors[]；不使用剪贴板；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置。
- **5-step 可逆菜单序列（纯 screenshot-only）**：每 trial 同一 own NPP/文档内顺序执行 **`File → Edit → Search → View → Settings`**，3 trials×5=**15 sequential steps**；每 step：前台无 extra → 基线双截图稳定门（max5/0.6s/pd≤0.01；base_stability_tries 全 1）→ screenshot-only sliding raw_max stride128×96 cell4px 512×288 mask [2,0,2558,1390] 预测目标菜单（GT 仅评分 File[0,23,33,19]/Edit[33,23,36,19]/Search[69,23,53,19]/View[122,23,41,19]/Settings[302,23,60,19]；pred 不在 GT/client 不盲点）→ 点击 pred → 1.2s 验证菜单打开（own popup/extra 或 pd_after>0.01）→ Esc → restore 循环≤3（无 own 新窗/无可见菜单对话/own 前台/pd_restore<0.05）→ 下一步（同一 NPP/doc 不重启）；记录每 step 明细/每 trial 45 actions/秒数。

## 2. 结果（`m788_npp_5step_menu_sequence_guarded.json`）
| 指标 | 结果 | 判据/说明 |
|---|---:|---|
| trials | **3**（trial 秒数 31.33 / 30.16 / 30.13；每 trial 45 actions） | 1 live 会话 94.9s |
| **trials 全部 5/5 steps strict** | **3/3** | ≥2/3 PASS |
| **聚合 step strict** | **15/15**（100%） | ≥14/15 PASS |
| **restored** | **15/15**（restore_attempts 全 1；pd_restore 0.00148–0.00477 <0.05） | 15/15 PASS |
| **pred_in_client** | **15/15** | 15/15 PASS |
| pred_in_gt | **15/15**（每标签 3/3；pred File[18,34]/Edit[50,38]/Search[102,34]/View[146,38]/Settings[330,34] 各 3 次一致且均 in GT/client） | 报告/评分 |
| **menu_opened** | **15/15**（pd_after 0.31183–1.67766；own_new_windows_after_click 最大 1） | ≥14/15 PASS |
| 各标签 hits（strict/n） | File 3/3、Edit 3/3、Search 3/3、View 3/3、Settings 3/3 | 报告 |
| infer | 0.42–0.65s（median ≈0.43s） | 仅报告，不做 1/100 延迟主张 |
| cleanup/guard | launched pids [10644,14920,388] alive=[]；npp_processes_after=[]；temp_txt_left=[]；own visible=[]；global_nonown_new=[]；guard_violations=0；nonown_new_windows_total=0；errors=[]；cleanup_ok=true；45 scratch PNG；temp doc 已删除 | 全部通过 |
| **判定** | **`788-ok`**（criteria 全 true） | 5-step 可逆菜单序列 live 证据成立 |

- 与 M776（3-step File→View→Settings 9/9 strict）对比：步骤长度 3→5，序列覆盖扩展到 Edit/Search，15 sequential steps 全 strict/restored/pred_in_client/menu_opened；纯 screenshot-only 选点，无 UIA 输入；无盲点（全部 pred_in_gt+pred_in_client）；单模型 188,588 params 不变。

## 3. 诚实边界
- **NPP 仍第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明）**；本任务仅 5-step 可逆菜单序列（File/Edit/Search/View/Settings），不覆盖 Replace All/全部 NPP 控件/通用 GUI；离线弱项 Tools 52.5%、Find Next 0/4、Close 0/4 仍在；重复已验证菜单，不修复 Firefox 第 8 app 泛化 blocker（M783 v1 49/84、M786 v2 56/84 partial/attempt1 aborted，检查点/JSON 保留为诚实负结果资产，不 live）。
- M758 6 应用 23 目标、M767/M768 7 应用 28 目标、M771 partial、M773 773-ok、M776 776-ok/attempt1 partial、M779 779-ok/attempt1 partial、M780 v3.4、M782/M783/M785/M786 结果与边界原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；infer 时间仅报告，**不做 1/100 live GUI 延迟主张**；M788 未对 Qwen 重跑对照（8B≠10¹⁰）；0 训练/0 采集。
- 预算：今日 2026-12-31 train_runs_today=4、train_minutes_today=11.17（cap600）、collect_sessions_today=4（cap unlimited）、live_sessions_today=9（M788 第 9 次 live）。

## 4. 下一步（M789：capstone v3.5 addendum 文档收口；docs/offline only；0 训练/0 采集/0 live）
- 更新 `results/paper/H_PRIME_CAPSTONE_20261230.md` 为 v3.5（标题/范围/日期块 + 顶部 `## v3.5 Addendum`；保留 v3.4/v3.3/v3.2/v3.1 正文）：汇总 M780–M788：Firefox 第 8 app 分阶段试点（M782 782-capture-ok degraded 40 屏；M783 recipe v1 partial 49/84；M785 785-capture-ok 38 Alt 屏；M786 recipe v2 partial 56/84 + attempt1 aborted — 两次配方失败记录 blocker、检查点/JSON 保留负结果资产、不 live）；回退 lever NPP 5-step（M787 预注册；M788 **788-ok** 3/3 trials 5/5 steps、15/15 strict/restored/pred_in_client/menu_opened、94.9s、0 训练/0 采集）；边界全部保留（NPP in-domain 非 held-out、Firefox blocker/负结果、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/v3.4 保留、10¹⁰ 离线未测、广义 H' 未证明、无通用 GUI/1/100 主张、未重跑 Qwen）；更新 GOAL v3.211/report v3.238/M486/state v1055；之后按 §9.1 继续评估下一 lever（Firefox 新预注册/其他应用或任务族/成本与泛化边界）。

## 5. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-31 | v1.0 | M788 NPP 5-step 可逆菜单序列 guarded live **`788-ok`（canonical 首次通过；0 训练/0 采集；1 live 94.9s）**：单冻结 M765 recipe v2 188,588 params V_task=12；own NPP -multiInst -nosession + own scratch ASCII m788_live_doc.txt（每 trial 重建/删除）；每 trial 同一 NPP/doc File→Edit→Search→View→Settings 3 trials×5=15 sequential steps（每 trial 45 actions、31.33/30.16/30.13s）；3/3 trials 5/5 strict；聚合 step strict 15/15；restored 15/15（attempts 全 1；pd_restore 0.00148–0.00477）；pred_in_client 15/15；pred_in_gt 15/15（File[18,34]/Edit[50,38]/Search[102,34]/View[146,38]/Settings[330,34]）；menu_opened 15/15（pd_after 0.31183–1.67766）；infer 0.42–0.65s 仅报告；cleanup/guard0/nonown0/errors[]（pids [10644,14920,388] killed、temp removed、无可见 NPP、45 PNG）；命名修正（输出常量重命名 m788_npp_5step_menu_sequence_guarded.json，脚本同步）；边界 NPP in-domain 非 held-out、仅 5-step 菜单不覆盖 Replace All/全部控件/通用 GUI、Firefox blocker 保留、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/v3.4/10¹⁰ 离线边界不变、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 9；下一步 M789 capstone v3.5 addendum 文档收口（0/0/0） |
