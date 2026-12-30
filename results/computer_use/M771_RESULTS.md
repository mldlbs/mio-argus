# M771 结果：Notepad++ Replace All 可逆多步磁盘语义反馈闭环 live **partial（未达 `771-ok`：0/3 trials 正向磁盘替换成功；grounding 18/18 通过、cleanup/guard0/errors[] 通过；0 训练/0 采集；82.7s）** — 正向点击替换后磁盘仍为原文（OLD=2/NEW=0；无消息框；无异常）；反向 "ok 3/3" 仅因正向未改动文件（no-op 平凡等于原文），**不构成恢复成功证据**；按 §5 不盲目重复同配置，下一步 M772 离线诊断+改输入策略预注册

> 日期：2026-12-31（M770 预注册后，状态 next_action=M771；运行开始 03:08:51 距 last_run 2026-12-31T02:40:40 = 28m11s ≥20min；桌面探测 OK 2560×1440；无已有用户 Notepad++ 进程；按 `M770_PREREG.md` 执行 1 次 guarded live（3 trials）；0 训练/0 采集）
> 成本：**0 训练 / 0 采集**；1 次 live 会话 82.7s（3 trials ~26–27s/trial）；今日 2026-12-31 预算：train_runs_today=1 / train_minutes_today=1.95（cap600）、collect_sessions_today=0（cap unlimited）、live_sessions_today=3（M767+M768+M771）；仅 own NPP/own scratch ASCII 文件；未触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置；未保存设置/未用剪贴板。
> 证据：`experiments/computer_use/m771_npp_replaceall_closedloop_guarded.py`（py_compile + `--dry-run` 通过后执行）→ `results/computer_use/m771_npp_replaceall_closedloop_guarded.json`；截图 `artifacts/computer_use/m5v/noncanvas_m672/m771_scratch/`（9 PNG：每 trial base/forward_dialog/reverse_dialog）；预注册 `results/paper/M770_PREREG.md`；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`（759,781 bytes，未改动）。

## 1. 执行/结果（`m771_npp_replaceall_closedloop_guarded.json`）
- **模型/协议**：单冻结 M765 recipe v2 checkpoint（V_task=12，188,588 params，split=fresh）；own NPP `-multiInst -nosession` + own scratch ASCII 文件（原文 3 行含 2 处 `M770_OLD`，CRLF，sha256 `7f39230c...`）；screenshot-only sliding raw_max mask [2,0,2558,1390] 预测三控件；纯 ASCII 键盘输入（无剪贴板）；pred 不在 GT/client 不盲点；own 消息框仅 Enter/OK；Esc/own WM_CLOSE 关闭；Ctrl+S；磁盘验证；own kill_tree；after-kill 磁盘验证；temp 删除；guard0/nonown0。
- **结果表**：
| 指标 | 结果 | 判据/说明 |
|---|---:|---|
| trials | 3（每 trial 31 步，26.17–26.98s） | 1 live session 82.7s |
| screenshot-only grounding：`Replace All` | **6/6 in_gt**（pred 全为 [1494,674] in GT [1419,660,137,23]；rank1） | ≥5/6 PASS；正/反向各 3 次 |
| `Find what:` grounding | **6/6 in_gt**（正向全 [1102,614]；反向 [1142,614]/[1102,614]/[1102,614] in GT [1086,602,226,21]） | 诊断项；均 in_gt/rank1 |
| `Replace with:` grounding | **6/6 in_gt**（全 [1102,642] in GT [1086,631,255,21]） | 诊断项；均 in_gt/rank1 |
| 正向磁盘验证 | **0/3**（OLD=2/NEW=0；sha256 仍为原文 `7f39230c...`；无消息框 detected=False；Replace 对话框 #32770 打开并关闭；Ctrl+S 已执行；无异常） | 需 ≥2/3 FAIL → partial |
| 反向磁盘验证 | 3/3 equals_original | **仅因正向未改动文件（no-op），平凡等于原文；不构成恢复成功证据** |
| closed-loop success（正向+反向+after-kill） | **0/3** | 需 ≥2/3 FAIL |
| after-kill 磁盘验证 | 3/3 equals_original | 同因 forward no-op；非有效恢复证据 |
| cleanup / guard | cleanup_ok=true；own pids [41644,13880,7124] 全 kill_tree alive=[]；temp_txt_left=[]；npp_processes_after=[]；无可见 NPP；guard_violations=0；nonown_new_windows_total=0；errors=[]；own_visible_windows_after_trial=[] | 安全清理通过 |
| 判定 | **partial**（criteria: disk_closed_loop_success_ge_2=false；replace_all_predictions_eq_6=true；replace_all_in_gt_ge_5=true；cleanup_ok=true；guard=0；nonown=0；errors=[]） | **未达 771-ok；不宣称 screenshot-only Replace All 闭环可用** |

- **每 trial 细节**：trial1/2/3 均 forward ok=false（failure_reasons=['forward_disk_verify_failed']），reverse ok=true（no-op），after_kill_ok=true（no-op）；三控件每 phase 预测 in_gt/in_client=true、rank1、logit Replace All 2.9886 / Find what 0.1606 / Replace with 0.0420；message_box detected=False（无弹窗）；dialog title `Replace` class `#32770` 均打开并关闭；steps=31；errors[]=[]；guard_violation=false；temp_txt_removed=true。
- **诚实诊断（初步，未改配置重跑）**：grounding（截图选点）全部 18/18 成功，失败集中在**文本输入/激活或保存环节**：三控件点击预测点均 in_gt，但正向 Replace All 后磁盘完全未变（OLD=2/NEW=0，无消息框，无异常）。候选原因：`pyautogui.write` 在当前输入法/焦点下未把 `M770_OLD`/`M770_NEW` 正确写入对话框输入框（或下划线/大写输入不匹配、Ctrl+A 焦点问题），或点击输入框后焦点/文本未生效；无证据表明模型选点或磁盘验证逻辑错误（反向/after-kill 均按代码执行，只是 no-op）。按 `M770_PREREG.md` 的 partial 规则与 §5：**不盲目重复同配置**；不宣称 Replace All 闭环成功；不将 reverse/after-kill 的平凡 equals_original 当作恢复能力。

## 2. 下一步（M772：离线诊断 + 改输入策略预注册；docs/offline 0 训练/0 采集/0 live）
- 写 `results/paper/M772_PREREG.md`：分析 M771 的 9 张截图/JSON（离屏只读，不启动桌面/live），设计**可验证的输入策略变更**（候选：① own token 剪贴板粘贴并保存/恢复用户剪贴板（仅写 own token，M706 曾用剪贴板粘贴成功）；② UIA ValuePattern/Edit 控件设值并回读校验；③ 安全字段点击/清空/输入加回读校验；不得盲点/不得触碰用户数据）；预注册 M773 live 重试判据（仍要求 ≥2/3 trials 正向 exact expected_forward NEW=2/OLD=0 + 反向 exact original + after-kill exact；Replace All pred_in_gt ≥5/6；cleanup/guard0/nonown0/errors[]；先写/py_compile/dry-run 脚本、桌面探测、仅 own NPP/scratch、释放/恢复剪贴板、无残留）；若输入策略无法安全验证则记录 blocker/换下一 lever。
- 边界：M771 partial 如实保留；M770/M769 capstone v3.1/M758/M768 结果与边界不变；NPP 仍 in-domain 非 held-out；10¹⁰ 离线未测 boundary 不变；今日预算 train 1/1.95min、collect 0、live 3；M772 0/0/0。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-31 | v1.0 | M771 NPP Replace All 可逆多步磁盘语义闭环 live **partial**（0 训练/0 采集；82.7s）：screenshot-only grounding 18/18（Replace All 6/6、Find what: 6/6、Replace with: 6/6 全 in_gt/rank1）；正向磁盘 0/3（OLD=2/NEW=0 sha 不变、无消息框、无异常）；反向/after-kill equals_original 3/3 仅为 no-op 平凡相等不作恢复证据；closed_loop 0/3 不达 ≥2/3；cleanup_ok/guard0/nonown0/errors[]/own 3 pid 清理/temp 删除/无可见 NPP/9 scratch PNG；不宣称 Replace All 闭环可用；按 §5 不盲目重跑，下一步 M772 离线诊断+改输入策略预注册（docs/offline 0/0/0） |
