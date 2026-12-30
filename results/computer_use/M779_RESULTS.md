# M779 结果：Notepad++ 组合链（3-step 可逆菜单序列 File→View→Settings + Replace All 可逆多步磁盘闭环，同一 own NPP/文档会话）**779-ok（canonical attempt2：3/3 trials 组合链成功；菜单 3/3 trials×3 steps=9/9 strict/restored/pred_in_client；Replace All 6/6 in_gt；UIA 回读 12/12；正向/反向/after-kill 磁盘 exact 3/3；guard0/nonown0/errors[]；103.6s；0 训练/0 采集）** — attempt1 partial（`where_ok` NameError bug，27.5s；JSON 保留；修复后 attempt2 779-ok）

> 日期：2026-12-31（M778 预注册后，状态 next_action=M779；运行开始 07:09:00 距 last_run 2026-12-31T06:40:01 = 28m59s ≥20min；桌面探测 OK 2560×1440；无已有用户 Notepad++ 进程；按 `M778_PREREG.md` 执行；0 训练/0 采集）
> 成本：**0 训练 / 0 采集**；**2 次 live 会话**（attempt1 partial 27.5s + attempt2 canonical 103.6s；共 131.1s≈2.19min；today live_sessions_today 6→8：M767+M768+M771+M773+M776a1+M776a2+M779a1+M779a2）；今日 2026-12-31 预算：train_runs_today=1 / train_minutes_today=1.95（cap600）、collect_sessions_today=0（cap unlimited）；仅 own NPP/own scratch ASCII 文件；未触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置；未保存设置；未使用剪贴板（未读取/未记录内容）。
> 证据（canonical attempt2）：`experiments/computer_use/m779_npp_menu_replaceall_chain_guarded.py`（已修复 `where_ok` NameError；py_compile + `--dry-run` 通过后执行）→ `results/computer_use/m779_npp_menu_replaceall_chain_guarded.json`；attempt1 保留 `results/computer_use/m779_npp_menu_replaceall_chain_guarded_attempt1_partial.json`；截图 `artifacts/computer_use/m5v/noncanvas_m672/m779_scratch/`（39 PNG：每 trial 菜单 base/after/restore + Replace dialog/after 图）；预注册 `results/paper/M778_PREREG.md`；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`（759,781 bytes，未改动）。

## 1. 模型/协议
- **模型**：单冻结 M765 recipe v2 checkpoint（V_task=12，`GuiGroundV5(12)`=188,588 params≤10⁸；split=fresh；0 训练/不微调）。
- **应用/会话**：仅 own NPP `-multiInst -nosession` + own scratch ASCII 文件 `m779_live_doc.txt`（`M770_OLD alpha`/`M770_OLD beta`/`keep M770 tail`，CRLF，2 处 `M770_OLD`，len47，orig sha256 `7f39230c...`；每 trial 重建/删除；无用户数据）；每 trial 独立启动/最大化/前台校验；trial 后 own kill_tree/temp 删除；非 own 新窗严格 guard0；清理核对。
- **Part 1 菜单序列（同 M776；纯 screenshot-only）**：同一 own NPP/文档内顺序 3 steps `File → View → Settings`；每 step：确保前台无 extra → 基线双截图稳定门（max5/0.6s/pd≤0.01）→ screenshot-only sliding raw_max mask [2,0,2558,1390] 预测目标菜单（GT 仅评分 File[0,23,33,19]/View[122,23,41,19]/Settings[302,23,60,19]；pred 不在 GT/client 不盲点）→ 点击 pred → 1.2s 验证菜单打开（own popup/extra 或 pd_after>0.01）→ Esc → restore 循环≤3（无 own 新窗/无可见菜单/对话框/own 前台/pd_restore<0.05）→ 下一步；UIA 不用于菜单选点。
- **Part 2 Replace All 可逆多步磁盘闭环（同 M773 v2）**：Ctrl+H 打开 own Replace 对话框（#32770）→ screenshot-only sliding 预测 Find what:/Replace with:/Replace All → 输入策略 A **UIA Edit `set_edit_text`+回读==token**（Find Edit [1089,605,203,15]/Replace Edit [1089,634,232,15]；12/12 字段回读通过）；策略 B 剪贴板保存-恢复粘贴未触发（used_any=false；content_never_logged=true）；策略 C 未触发；点击策略预测 Replace All [1494,674]（6/6 in_gt）→ 1.0s → own 消息框仅 Enter/OK 或安全关闭（本次无消息框，同 M706 正常）→ Esc/own WM_CLOSE 关闭 → 主窗前台 → Ctrl+S → **读磁盘验证正向 exact expected_forward**（NEW=2/OLD=0，sha `9e78d289...`）→ 反向 Find=`M770_NEW`/Replace=`M770_OLD` → 回读 gate → Replace All → Ctrl+S → **读磁盘验证反向 exact original**（bytes/sha256 `7f39230c...`）→ own kill_tree → **after-kill 磁盘 exact original** → temp 删除。

## 2. 结果（canonical attempt2，`m779_npp_menu_replaceall_chain_guarded.json`）
| 指标 | 结果 | 判据/说明 |
|---|---:|---|
| trials（每 trial 56 actions，33.31–33.60s） | 3 | 1 live session 103.6s |
| **组合链成功 trials** | **3/3**（菜单 3/3 strict AND Replace All 正/反/after-kill exact） | ≥2/3 PASS |
| 菜单 step strict | **9/9**（File/View/Settings 各 3/3；pred File[18,34]/View[146,38]/Settings[330,34]；rank1/margin0） | ≥8/9 PASS |
| 菜单 restored | **9/9**（restore_attempts 全 1；pd_restore 0.00237–0.00431） | 9/9 PASS |
| 菜单 pred_in_client | **9/9** | 9/9 PASS |
| Replace All 预测 in_gt | **6/6**（正/反向各 3；pred 全 [1494,674] in GT [1419,660,137,23]；rank1/margin0；logit 2.9886） | ≥5/6 PASS |
| Find what: / Replace with: 预测 | **6/6 / 6/6** in_gt（pred [1102,614]/[1158,614] 与 [1102,642]/[1162,642]；rank1/margin0） | 诊断/输入定位 |
| 输入回读 gate | **12/12 字段 readback_ok=true 且==目标 token**（全 `uia:set_edit_text`） | 每 phase 全通过 |
| 正向磁盘 exact expected_forward | **3/3**（NEW=2/OLD=0，len47，sha `9e78d289421ca66cafb3ea57ee3ef2be74f5a1230313c4f39086477cf50e16c8`） | 3/3 PASS |
| 反向磁盘 exact original | **3/3**（OLD=2/NEW=0，len47，sha `7f39230cb07aeee571bf0722b10640836fd80130526c63ebbea73dfc0afa57b1` 逐字节相等） | 3/3 PASS |
| after-kill 磁盘 | **3/3 equals_original**（sha 同 `7f39230c...`） | 3/3 PASS |
| clipboard | used_any=false、all_restored=true、left_own_token_any=false、content_never_logged=true | 安全通过（未触碰剪贴板） |
| 菜单 pd_after / infer | pd_after 0.31–1.35；infer 0.39–0.59s | 仅报告，不做 1/100 主张 |
| cleanup/guard | own pids [32460,28084,36304] 全 kill_tree alive=[]；temp_txt_left=[]；npp_processes_after=[]；own_visible_windows=[]；39 scratch PNG；guard_violations=0；nonown=0；errors=[]；cleanup_ok=true | 全部通过 |
| **判定** | **779-ok**（criteria 全部 true） | 组合链 live 证据成立 |

- **attempt1 partial（诚实记录，JSON 保留）**：首次执行（27.5s）在 trial 1 完成 menu step1 File 后抛 `NameError: name 'where_ok' is not defined`（脚本内联判断函数名未定义 bug；trials 2/3 同类），`combined_trials=0/3`、异常中止；无持久副作用（own 进程/temp 清理；无可见 NPP）。修复：将 `if not where_ok(step_row): break` 改为内联 `if (not (step_row.get("pred_in_gt") and step_row.get("pred_in_client"))) or step_row.get("error"): break`；其余模型/协议/判据不变；重跑 attempt2 得 779-ok。attempt1 JSON 保留不追溯改写；2 次 live 会话均计入 live_sessions_today=8；M779 总 live 131.1s。

## 3. 诚实边界
- NPP 仍第 7 个开源 app **in-domain 专家路线（非 held-out 泛化证明）**；本任务仅指定组合链（3-step 菜单序列 + Replace All 可逆多步磁盘闭环），不覆盖全部 NPP 控件/通用 GUI；离线弱项 Tools 52.5%、Find Next 0/4、Close 0/4 仍在。
- 菜单部分纯 screenshot-only 选点；Replace All 输入/回读使用 UIA（与 M773 相同），**不宣称纯截图端到端无需 UIA 输入**；M771 partial 与 v3.2/v3.3 capstone 边界保留。
- M758 6 应用 23 目标、M767/M768 7 应用 28 目标、M771 partial、M773 773-ok、M776 776-ok/attempt1 partial、M777 capstone v3.3 结果与边界原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；infer 时间仅报告，不做 1/100 live GUI 延迟主张；M779 未对 Qwen 重跑对照（8B≠10¹⁰）；0 训练/0 采集。
- 预算：今日 2026-12-31 train_runs_today=1、train_minutes_today=1.95（cap600）、collect_sessions_today=0（cap unlimited）、live_sessions_today=8（含 M776/M779 attempt1/attempt2）；M779 总 live 131.1s。

## 4. 下一步（M780：capstone v3.4 addendum 文档收口；docs/offline 0 训练/0 采集/0 live）
- 更新 `results/paper/H_PRIME_CAPSTONE_20261230.md` 加入 v3.4 addendum（M778 候选评估/选择组合链 + M779 779-ok 3/3 组合链：菜单 9/9 pure screenshot-only + Replace All 6/6 grounding/UIA 回读 12/12/磁盘 exact 3/3；attempt1 NameError bug partial 保留；总 103.6s；0 训练/0 采集；边界保留）；更新 GOAL v3.201/report v3.228/M486/state v1045；之后按 §9.1 继续评估下一 lever。
- 预算：今日 train 1/1.95min、collect 0、live 8；M780 docs only 0/0/0。

## 5. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-31 | v1.0 | M779 NPP 组合链（3-step 菜单 File→View→Settings + Replace All 可逆多步磁盘闭环，同一 own NPP/文档会话）**779-ok（canonical attempt2；103.6s；0 训练/0 采集）**：组合链 3/3；菜单 9/9 strict/restored/pred_in_client（File[18,34]/View[146,38]/Settings[330,34]）；Replace All 6/6 in_gt [1494,674] in GT[1419,660,137,23]；Find what/Replace with 6/6 各；UIA 回读 12/12 字段；clipboard 未使用/未记录；正向 exact expected_forward NEW=2/0 sha 9e78d289 3/3；反向 exact original 7f39230c 3/3；after-kill exact 3/3；cleanup_ok/guard0/nonown0/errors[]/own 3 pid killed/temp removed/no visible NPP/39 PNG；attempt1 partial 27.5s `where_ok` NameError bug 保留 JSON → 修复后 attempt2 779-ok；2 live 会话计入 live_sessions_today=8（总 131.1s）；边界 NPP in-domain 非 held-out 仅组合链、菜单纯 screenshot-only/Replace 输入 UIA 诚实、M758/M768/M771/M773/M776/v3.3/10¹⁰ 离线 boundary 不变；无通用 GUI/1/100 主张、未重跑 Qwen；下一步 M780 capstone v3.4 addendum 文档收口（0/0/0） |
