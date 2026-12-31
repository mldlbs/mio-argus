# M787 预注册（M786 Firefox recipe v2 partial 后的 fallback 下一 lever：NPP 5-step 可逆菜单序列 live（M788），冻结 M765 recipe v2；候选 b；M787 本步 docs/offline 0 训练/0 采集/0 live）

> 日期：2026-12-31（M786 partial 后，状态 next_action=M787；运行开始 11:38:53 距 last_run 2026-12-31T11:21:20 = 17m33s <20min；本步 **docs/offline only**：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果/checkpoint/vocab80/M758/M767/M768/M771/M773/M776/M779/M780/M782/M783/M785/M786/v3.4）
> 背景：Firefox 第 8 应用 recipe 两次配方失败（§5）：M783 v1 菜单 7 标签 fresh eval 49/84=58.33%；M786 v2（固定同 eval M782 eval13 84 实例）56/84=66.67% <80%（≥68/84），虽修复 Edit 0→10/12、Bookmarks 1→10/12，但 Help 10→0/12（全预测 [50,10] 落 Edit GT）与 File 10→5/12 回退，chrome Reload 12→0/13；M786 attempt1 另有 boxes_bad float eps 断言中止（保留 JSON，两次 GPU run 均计入预算）。按 §5 两次配方失败不盲调/不 live；Firefox 路线记录 blocker（188k 单模型在 12 类同屏小字菜单栏+5 chrome 控件不稳定；无 about:addons 数据；检查点/JSON 保留为诚实负结果资产）；回退 M784_PREREG 候选 (b) NPP 5-step 可逆菜单序列（冻结 M765 recipe v2，0 训练/0 采集，低风险，in-domain 第 7 应用）。

## 1. 候选只读评估（docs/offline；0 桌面/0 采集/0 训练/0 live）
- **候选 (b)（选定）：NPP 5-step 可逆菜单序列 live（冻结 M765 recipe v2 checkpoint，0 训练/0 采集，纯 screenshot-only）**
  - 既有证据：M765 离线 fresh eval 中 File/Edit/Search/View/Settings 各 40/40=100%（key menu 92.08%；Tools 52.5%、Find Next/Close 0/4 弱项已在 M765 记录且不选）；M767 NPP 单步 5 菜单 15/15 strict/restored/pred_in_client；M776 3-step 序列 File→View→Settings 3 trials×3=9/9 strict/restored（61.7s，attempt1 partial 33.4s 保留）；M779 组合链（3-step 菜单+Replace All）3/3 trials、菜单 9/9 strict/restored（103.6s）；M784/M785/M786 Firefox 路线以上已验证 NPP 冻结资产未改。
  - 价值/边界：把已验证的 NPP 菜单序列从 3-step（M776）扩展到 **5-step（File→Edit→Search→View→Settings，3 trials×5=15 sequential steps）**，推进步骤长度/序列覆盖；纯 screenshot-only 选点+菜单打开验证+Esc 恢复；0 训练/0 采集，低风险可立即执行；**诚实边界：NPP 仍第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明）；重复已验证菜单，不修复 Firefox 第 8 app 泛化 blocker；不覆盖 Replace All/全部 NPP 控件/通用 GUI**。
- **候选 (a) Firefox recipe v3/其他 Firefox 配方**：不选——已连续两次配方失败（M783 v1、M786 v2）+ attempt1 中止；§5 不盲重复；无新数据/新架构预注册前不继续烧训练预算；记录 blocker（若未来重启需新预注册：例如更大模型/分离菜单模型、但 >10⁸ 风险、更多数据/不同任务；或转入 10⁸ 内别的 lever）。
- **候选 (c) 其他 lever（其他第 8 app/语义反馈/10¹⁰ 对照）**：不选——其他第 8 app 按 M775 复核数据/恢复风险更高；10¹⁰ 本地无权重离线不可测；本轮先执行低风险 fallback 保持步骤覆盖推进，后续再评估新路线。

## 2. M788 执行预注册（NPP 5-step 可逆菜单序列 guarded live；`788-ok`；0 训练/0 采集；needs_desktop=true；1 live 会话）
### 2.1 命名产物
- `experiments/computer_use/m788_npp_5step_menu_sequence_guarded.py`（先 py_compile + `--dry-run` 验证 checkpoint/vocab/targets/GT/计划；仅 live 时运行）
- `results/computer_use/m788_npp_5step_menu_sequence_guarded.json`、`results/computer_use/M788_RESULTS.md`
- 截图/临时：`artifacts/computer_use/m5v/noncanvas_m672/m788_scratch/`（每 trial/step base/after/restore 截图；temp ASCII txt 验证后删除）
- 更新 GOAL v3.210、report v3.237、M486、state v1054（live_sessions_today 8→9；0 训练/0 采集）
### 2.2 模型/会话/协议
- **模型**：单冻结 M765 recipe v2 checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`（V_task=12，`GuiGroundV5(12)`=188,588 params≤10⁸；split=fresh；**0 训练/不微调**）；旧 vocab80/旧 7 checkpoint/M758/M767/M776/M779/v3.4 等未改。
- **应用/会话**：仅 own Notepad++ `notepad++.exe -multiInst -nosession` + own scratch ASCII 临时文档 `m788_live_doc.txt`（每 trial 重建/删除；纯菜单任务不输入/不保存文档内容；无用户数据；启动前若已有用户 NPP 进程 abort；桌面探测 2560×1440；own 最大化/前台校验；仅 own 前台；own kill_tree/temp 删除；非 own 新窗严格 guard0/nonown0/errors[]；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置；不使用剪贴板）。
- **5-step 可逆菜单序列（纯 screenshot-only；同 M776/M779 协议）**：每 trial 同一 own NPP/文档内顺序执行 5 个可逆菜单 step：**`File → Edit → Search → View → Settings`**（全部 M765 离线 40/40 强项；3 trials ×5 steps=**15 sequential steps**）。每 step：
  1. 确认 own NPP 主窗前台、无菜单/对话框/own extra window（有则 Esc/安全关闭后重新确认，仍异常则 step 失败退出）；基线双截图稳定门（max5/0.6s/pd≤0.01，move 中性）作为 step baseline；截图当前主窗；
  2. screenshot-only M749/M736/M754 sliding raw_max stride128×96 cell4px 512×288，NPP mask `[2,0,2558,1390]` 预测目标菜单标签（GT 仅评分：**File [0,23,33,19]、Edit [33,23,36,19]、Search [69,23,53,19]、View [122,23,41,19]、Settings [302,23,60,19]**）；记录 pred_xy/in_gt/in_client/logit/rank/margin/infer_seconds；pred 不在 GT/client 不盲点→step 失败安全退出；
  3. 点击策略预测点（仅 pred 合法才点）；等待 1.2s；验证菜单打开（own popup/extra window 或 pd_after>0.01；记录 menu_opened/pd_after）；
  4. `Esc` 关闭菜单；restore 循环≤3：无 own 新窗（own_extra_windows=0）、无可见菜单/对话框、own NPP 前台、`pd_restore<0.05`；记录 restore_attempts/pd_restore；step strict = pred_in_gt + menu_opened + restored；
  5. 立即进行下一步（同一 NPP/同一文档，不重启进程；每 step 独立截图/预测/点击/Esc/restore）；
- 每 trial 完成：own kill_tree、temp 删除、非 own 新窗 guard、NPP 残留检查；记录每 trial 5 steps 明细/steps_count（每 trial ≥5 步动作序列，每 step 多子动作）/trial 秒数/errors/guard/nonown/cleanup；全局 launched pids/kill/无 NPP 进程/无可视 NPP/temp_txt_left=[]；clipboard_used_any=false。
### 2.3 判据 `788-ok`（全部通过）
1. 执行门：M787_PREREG 存在；M788 脚本 py_compile/`--dry-run` 通过；桌面探测 OK 2560×1440；无已有用户 NPP；1 live 会话；0 训练/0 采集；仅 own NPP/own scratch；cleanup_ok=true（无 own NPP 进程/无可视 own 窗口/temp 删除）、guard_violations=0、nonown_new_windows_total=0、errors=[]；JSON/MD/check_status_numbers/命名 commit+push。
2. **多步序列**：**≥2/3 trials 全部 5/5 steps strict 成功**（trial_strict = 5/5 steps strict；即至少 2 个 trial 的 5-step 序列全部 strict）；**聚合 step-level strict ≥14/15**；**restored 15/15**（每 step 无 own 新窗/无可见菜单/对话框/own 前台/pd_restore<0.05）；**pred_in_client 15/15**；**menu_opened ≥14/15**（若菜单打开验证失败但后续恢复仍需记录）。
3. 报告：每 trial/step 的 pred_xy/in_gt/in_client/rank/margin/logit/infer_seconds/menu_opened/pd_after/restore_attempts/pd_restore/失败原因；File/Edit/Search/View/Settings 各 3 次 hits；infer 时间仅报告，不做 1/100 延迟主张；与 M776 3-step 9/9 对比（序列长度 3→5）。
4. 边界：NPP 仍第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明；仅 5-step 可逆菜单序列，不覆盖 Replace All/全部 NPP 控件/通用 GUI）；Firefox 第 8 app 路线 blocker 记录（M783 v1 49/84、M786 v2 56/84 两次配方失败 + M786 attempt1 aborted；检查点/JSON 保留为诚实负结果资产；不 live）；M758 6 应用 23 目标、M767/M768 7 应用 28 目标、M771 partial、M773 773-ok、M776 776-ok/attempt1 partial、M779 779-ok/attempt1 partial、M780 v3.4、M782/M783/M785/M786 结果与边界原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；M788 未对 Qwen 重跑对照（8B≠10¹⁰）。
- **partial/negative**：任一判据未达 → `partial`，不宣称 5-step 序列可用；按 §5 换路/降级（不盲重复同配置；分析失败组件/回退其他 lever/记录 Firefox blocker；旧结果/边界不变）。
- **若 `788-ok`**：新增 NPP 5-step 可逆菜单序列 live 证据（in-domain；0 训练/0 采集；15 sequential steps、步骤长度 3→5），更新报告/GOAL/state/capstone addendum（v3.5 可选），并继续按 §9.1 评估下一 lever（Firefox blocker 处理/其他应用或任务族/成本与泛化边界）。

## 3. 边界与预算
- M787 本步 docs/offline only：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果 JSON/checkpoint/vocab80/M758/M767/M768/M771/M773/M776/M779/M780/M782/M783/M785/M786/v3.4；不触碰 GIMP/QGIS/explorer/用户文件/凭据/系统设置。
- Firefox 路线 blocker 明确记录（§5 两次配方失败 + attempt1 中止；不盲重复；未来重启需新预注册）；NPP 仍 in-domain 专家路线（非 held-out 泛化证明）。
- 预算：今日 2026-12-31 train_runs_today=4、train_minutes_today=11.17（cap600）、collect_sessions_today=4（cap unlimited）、live_sessions_today=8 不变（M787 0/0/0）；M788 预计 1 live 会话 ~1.5–2.5min（15 steps），0 训练/0 采集，needs_desktop=true；预计 live_sessions_today=9。
- 下一步 M788：写 `experiments/computer_use/m788_npp_5step_menu_sequence_guarded.py`（先 py_compile + `--dry-run`）→ 按 §2 执行 1 次 guarded live（needs_desktop=true；0 训练/0 采集；先检查 §7.1 防抖动与桌面探测、已有用户 NPP abort）→ 判定 `788-ok` 或 partial；保存 JSON/MD、更新 GOAL v3.210/report v3.237/M486/state v1054（live 8→9）、check_status_numbers、命名 commit/push、observer ingest。
