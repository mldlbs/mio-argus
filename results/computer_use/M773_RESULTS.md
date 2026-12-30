# M773 结果：Notepad++ Replace All 可逆多步磁盘语义反馈闭环 v2 live **773-ok（3/3 trials 正向+反向+after-kill 磁盘语义验证成功；screenshot-only grounding 18/18 in_gt/rank1；UIA Edit 设值+回读 12/12 字段写入全通过；clipboard 未使用；cleanup/guard0/nonown0/errors[]；61.3s；0 训练/0 采集）**

> 日期：2026-12-31（M772 预注册后，状态 next_action=M773；运行开始 04:08:52 距 last_run 2026-12-31T03:40:27 = 28m25s ≥20min；桌面探测 OK 2560×1440；无已有用户 Notepad++ 进程；按 `M772_PREREG.md` 执行 1 次 guarded live（3 trials）；0 训练/0 采集）
> 成本：**0 训练 / 0 采集**；1 次 live 会话 **61.3s**（3 trials 19.30–19.35s/trial，33 steps/trial）；今日 2026-12-31 预算：train_runs_today=1 / train_minutes_today=1.95（cap600）、collect_sessions_today=0（cap unlimited）、live_sessions_today=4（M767+M768+M771+M773）；仅 own NPP/own scratch ASCII 文件；未触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置；未保存设置；未使用剪贴板（未读取/未写入/未记录剪贴板内容）。
> 证据：`experiments/computer_use/m773_npp_replaceall_closedloop_v2_guarded.py`（py_compile + `--dry-run` 通过后执行）→ `results/computer_use/m773_npp_replaceall_closedloop_v2_guarded.json`；截图 `artifacts/computer_use/m5v/noncanvas_m672/m773_scratch/`（15 PNG：每 trial base/forward_dialog/after_forward/reverse_dialog/after_reverse）；预注册 `results/paper/M772_PREREG.md`；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`（759,781 bytes，未改动）。

## 1. 模型/协议/新输入策略
- **模型**：单冻结 M765 recipe v2 checkpoint（V_task=12，`GuiGroundV5(12)`=188,588 params≤10⁸；split=fresh；0 训练/不微调）。
- **应用/会话**：仅 own Notepad++ `-multiInst -nosession` + own scratch ASCII 文件（3 行含 2 处 `M770_OLD`，CRLF，original sha256 `7f39230c...`，len 47）；每 trial 独立启动/最大化/前台校验/基线稳定门；own kill_tree/temp 删除；非 own 新窗严格 guard0。
- **screenshot-only grounding**：M749/M736/M754 sliding raw_max stride128×96 cell4px 512×288 mask [2,0,2558,1390] 预测 Find what:/Replace with:/Replace All；Replace All 点击仍用策略预测点（UIA 仅用于输入字段设值/回读与安全验证，不用于选点）；pred 不在 GT/client 不盲点。
- **新输入策略（M772 预注册）**：**策略 A（首选）UIA Edit 设值+回读** 生效——pywinauto UIA 包裹 own Replace 对话框（#32770），定位 `Find what:` Edit [1089,605,203,15] 与 `Replace with:` Edit [1089,634,232,15]，调用 `set_edit_text(token)` 并回读校验；**12/12 字段写入全部 readback==token**（3 trials ×正/反向×2 字段）；策略 B 剪贴板保存/恢复粘贴未触发（clipboard.used_any=false；clipboard_all_restored=true；clipboard_left_own_token_any=false；content_never_logged=true）；策略 C 未触发（无未回读点击）。正向/反向每 phase 两字段回读值正确（Find=`M770_OLD`/`M770_NEW`，Replace=`M770_NEW`/`M770_OLD`），随后才点击策略预测 Replace All [1494,674]。
- **磁盘语义验证**：每 phase Ctrl+S 后读取 own scratch 文件 bytes/hash/counts；kill own NPP 后再次读取。

## 2. 结果（`m773_npp_replaceall_closedloop_v2_guarded.json`）
| 指标 | 结果 | 判据/说明 |
|---|---:|---|
| trials | 3（每 trial 33 steps，19.30–19.35s） | 1 live session 61.3s |
| closed-loop 成功（正+反+after-kill） | **3/3** | ≥2/3 PASS |
| 正向磁盘 exact expected_forward | **3/3**（NEW=2/OLD=0，len 47，sha256 `9e78d289421ca66cafb3ea57ee3ef2be74f5a1230313c4f39086477cf50e16c8`） | 需 exact expected |
| 反向磁盘 exact original | **3/3**（OLD=2/NEW=0，len 47，sha256 `7f39230cb07aeee571bf0722b10640836fd80130526c63ebbea73dfc0afa57b1` 与原文件逐字节相等） | 需 exact original |
| after-kill 磁盘 | **3/3 equals_original**（sha256 同 `7f39230c...`） | 需 exact original |
| `Replace All` grounding | **6/6 in_gt**（pred 全 [1494,674] in GT [1419,660,137,23]；rank1/margin0；logit 2.9886） | ≥5/6 PASS |
| `Find what:` grounding | **6/6 in_gt**（正向 [1102,614]、反向 [1158,614] in GT [1086,602,226,21]；rank1/margin0；logit 0.1606） | 诊断项 |
| `Replace with:` grounding | **6/6 in_gt**（正向 [1102,642]、反向 [1162,642] in GT [1086,631,255,21]；rank1/margin0；logit 0.0420） | 诊断项 |
| 输入回读 gate | **12/12 字段写入 readback_ok=true 且值==目标 token**（输入方法全 `uia:set_edit_text`） | 每 phase 两字段全通过 |
| clipboard | used_any=false、all_restored=true、left_own_token_any=false、content_never_logged=true | 安全通过（未触碰剪贴板） |
| message box | detected=false（同 M706 正常；不视为异常） | 记录 |
| dialog | Replace #32770 打开/关闭均正常（dialog_closed=true） | 记录 |
| cleanup/guard | own pids [38308,31932,10740] 全 kill_tree alive=[]；temp_txt_left=[]；npp_processes_after=[]；own_visible_windows=[]；guard_violations=0；nonown_new_windows_total=0；errors=[]；cleanup_ok=true；15 scratch PNG | 全部通过 |
| **判定** | **773-ok**（criteria 全部 true） | **新增 in-domain NPP Replace All 可逆多步磁盘语义反馈闭环 live 证据** |

- **每 trial 细节**：trial1/2/3 均 forward_ok=true、reverse_ok=true、after_kill_ok=true、success=true；正向输入 Find=`M770_OLD`/Replace=`M770_NEW` 回读通过→Replace All→Ctrl+S→磁盘 NEW=2/OLD=0；反向 Find=`M770_NEW`/Replace=`M770_OLD` 回读通过→Replace All→Ctrl+S→磁盘逐字节恢复原文；after-kill 仍原文；temp 删除；nonown=[]；npp_processes_after_trial=[]；own_visible_windows=[]。
- **诚实边界**：M771 partial 保留（`pyautogui.write` 输入失败；不追溯改写）；M772 离线诊断证明布局/grounding 正确、失败在输入阶段；M773 用 UIA Edit 设值+回读修复输入，**screenshot-only 仅用于三控件选点，输入/回读用 UIA（own Replace 对话框），不宣称纯截图端到端无需 UIA 输入**；NPP 仍第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明；本任务仅 Replace All 可逆闭环，不覆盖全部 NPP 控件/文件编辑）；M758 6 应用 23 目标、M767/M768 7 应用 28 目标、M769 capstone v3.1 结果与边界原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；infer 时间仅报告，不做 1/100 延迟主张；M773 未对 Qwen 重跑对照（Qwen 对照口径不变，8B≠10¹⁰）。

## 3. 下一步（M774：capstone v3.2 addendum 文档收口；docs/offline 0 训练/0 采集/0 live）
- 更新 `results/paper/H_PRIME_CAPSTONE_20261230.md` 加入 v3.2 addendum（或 v3.2 小节）：记录 M770 lever 选择、M771 partial 输入失败、M772 像素诊断+输入策略预注册、M773 773-ok 3/3 可逆多步磁盘语义闭环（UIA 输入+回读；screenshot-only grounding 18/18；3/3 forward/reverse/after-kill 磁盘 exact；cleanup/guard0/nonown0/errors[]；61.3s；0 训练/0 采集），并明确边界（in-domain 第 7 应用非 held-out；仅 Replace All 专用闭环；输入用 UIA 非纯截图键盘；M771 partial 保留；M758/M768/M769 v3.1 主结果不变；10¹⁰ 离线未测；广义 H' 未证明；无通用 GUI/1/100 延迟主张）；更新 GOAL v3.195/report v3.222/M486/state v1039；之后按 §9.1 评估下一 lever（如多步可逆菜单序列/第 8 开源 app）。
- 预算：今日 2026-12-31 train 1/1.95min、collect 0、live 4；M774 docs only 0/0/0。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-31 | v1.0 | M773 NPP Replace All 可逆多步磁盘语义闭环 v2 **773-ok**：3/3 trials 正向 exact expected_forward（NEW=2/OLD=0 sha 9e78d289…）+ 反向 exact original bytes/sha256（7f39230c…）+ after-kill exact；screenshot-only grounding 18/18 in_gt/rank1（Replace All 6/6 [1494,674] in GT[1419,660,137,23]；Find what 6/6；Replace with 6/6）；新输入策略 A UIA Edit `set_edit_text`+回读 12/12 字段全通过（Find Edit[1089,605,203,15]/Replace Edit[1089,634,232,15]）；clipboard 未使用/未记录内容；message box 无（M706 同正常）；own 3 pid 清理/temp 删除/无可见 NPP/15 scratch PNG；cleanup_ok/guard0/nonown0/errors[]；61.3s；0 训练/0 采集；M771 partial 保留；边界如实（NPP in-domain 非 held-out、仅 Replace All 闭环、输入 UIA 非纯截图；M758/M768/v3.1/10¹⁰ 离线 boundary 不变）；下一步 M774 capstone v3.2 addendum 文档收口（0/0/0） |
