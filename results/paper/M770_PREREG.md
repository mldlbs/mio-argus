# M770 预注册（下一 goal-level lever 规划：Notepad++ Replace All 可逆多步磁盘语义反馈闭环；M770 仅 docs/offline 规划/预注册 0 训练/0 采集/0 live；M771 执行 live）

> 日期：2026-12-31（M769 capstone v3.1 后，状态 next_action = M770；运行开始 02:38:53 距 last_run 2026-12-31T02:10:29 = 28m24s ≥20min；本轮 **docs/offline only**：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果/checkpoint/vocab80）
> 选择理由（§9.1）：M769 capstone v3.1 已收口 7 应用 28 目标 768-ok（1,570,108 params≤10⁸；28/28 目标、84/84 strict/op/restored；guard0/nonown0；0 训练/0 采集）；剩余缺口为广义 H'（通用 GUI/通用反馈语义盲区）、NPP 仅 5 个单步可逆菜单、10¹⁰ 本地无权重/离线 parity 未测 boundary。下一步选择 **Notepad++ Replace All 可逆多步磁盘语义反馈闭环**作为新 goal-level lever：在已冻结的 M765 recipe v2 单模型（188,588 params；离线 Replace All 4/4=100%、Find what: 4/4、Replace with: 4/4）基础上，把任务从单步菜单扩展到**多步、可逆、文件磁盘语义验证**（forward old→new 精确替换；reverse new→old 逐字节恢复原文），直接针对「通用环境反馈语义盲区/步数」缺口，且不需要新训练/采集，风险可控（仅 own NPP + own scratch ASCII 文件）；NPP 仍为 in-domain 第 7 应用（非 held-out 泛化证明），不宣称通用 GUI/10¹⁰。

## 1. 本轮（M770）产物与判据
- 本轮只写 `results/paper/M770_PREREG.md`（本文件）；更新 GOAL v3.191、report v3.218、M486、`AUTONOMY_STATE.json` v1035（预算不变：2026-12-31 train 1/1.95min、collect 0、live 2；0 训练/0 采集/0 live/桌面未触碰）；`check_status_numbers` + 命名 commit/push。
- 本轮成功判据：预注册包含 M771 执行协议/判据/安全/回退；可行性/风险评估结论明确；0 训练/0 采集/0 live；不修改旧结果/checkpoint/vocab80/M758/M767/M768 结果；不改写 capstone v3.1 边界。
- **可行性/风险评估（docs/offline 只读）**：
  - 已有证据：M706（`M706_RESULTS.md`/`m706_notepadpp_replace_closedloop.json`）早期 UIA 版已证明 Notepad++ Replace All 正反向磁盘逐字节恢复 **3/3 成功**（89.8s；M220 7,745-param UIA ranker；正向 NEW=2/OLD=0；反向 equals_original=True 3/3；Ctrl+H/输入框几何/消息框处理/`Ctrl+S`/读取磁盘），但**不是 screenshot-only**。
  - M765 recipe v2 离线 fresh M764 eval（`m765_npp_crop_v2.json`）：`Replace All` **4/4=100%**（pred 全部 [1494,674] in GT [1419,660,137,23]）、`Find what:` **4/4=100%**（pred [1102,614] in [1086,602,226,21]）、`Replace with:` **4/4=100%**（pred [1102,642] in [1086,631,255,21]）、`Replace` 4/4；`Find Next` 0/4、`Close` 0/4 弱项不影响本任务（不使用这两个控件）。M767 live 仅验证 5 可逆菜单 15/15，**未 live 验证 Replace 对话框控件**（诚实注明；M771 是首次 screenshot-only Replace All live）。
  - 安全风险：(a) 输入框点击焦点/坐标偏差 → 用 screenshot-only 预测点点击三控件（Find what:/Replace with:/Replace All），点击前校验 in_client/in_gt；若预测不在 GT/对话框未打开则记录失败、Esc 清理，不盲目盲点；(b) 消息框/保存提示 → 只处理 own NPP 对话框（Enter/OK 或 Esc；不点删除/不覆盖用户文件）；(c) 文件副作用 → 仅操作 own 新建 scratch ASCII 文件（`artifacts/.../m771_scratch/m771_t{trial}.txt`，含 2 处 `M770_OLD`），`Ctrl+S` 只保存该 own 文件；不使用用户文档、不保存设置、不改系统；(d) 键盘输入 → 用 `pyautogui.write` 直接输入纯 ASCII token（old=`M770_OLD`, new=`M770_NEW`），不使用剪贴板，避免触碰用户剪贴板；(e) 清理 → own NPP `kill_tree`、临时文件在磁盘验证后删除、非 own 新窗严格 guard0。结论：**可行且安全可控，进入 M771 预注册执行；无需新训练/采集**。

## 2. M771 执行预注册（Notepad++ Replace All 可逆多步磁盘语义反馈闭环 live；0 训练/0 采集）
### 2.1 命名产物
- `experiments/computer_use/m771_npp_replaceall_closedloop_guarded.py`（先写/py_compile/`--dry-run`；仅 live 执行时运行）
- `results/computer_use/m771_npp_replaceall_closedloop_guarded.json`、`results/computer_use/M771_RESULTS.md`
- 截图/临时：`artifacts/computer_use/m5v/noncanvas_m672/m771_scratch/`（每 phase 截图/最终 scratch 清理记录；temp txt 执行后删除）
- 更新 GOAL v3.192、report v3.219、M486、state v1036；预算记录 live 1 次（0 训练/0 采集）。

### 2.2 模型/词表/协议（0 训练/不微调）
- 单冻结 checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`（M765 recipe v2，V_task=12，`GuiGroundV5(12)`=188,588 params≤10⁸；split=fresh；0 训练/不微调；旧 vocab80/旧 7 checkpoint/M758/M767/M768 结果未改）。
- 截图推理：M749/M736/M754 精确 full-screen sliding raw_max（stride 128×96、cell 4px、crop 512×288；NPP mask `[2,0,2558,1390]` 含原生菜单栏；UIA 仅安全/对话框状态验证，不用于策略选点）。
- 控件 GT/预测（仅评分/安全边界）：`Find what:` [1086,602,226,21]、`Replace with:` [1086,631,255,21]、`Replace All` [1419,660,137,23]；策略对三控件分别预测 top1 click point，点击前记录 pred_xy/in_gt/in_client/logit/rank/margin/infer_seconds；若 pred 不在对应 GT 或不在 client mask → 不点击该控件，记 failure 并安全退出（Esc/关 own 对话框），避免盲点。
- 应用/会话：仅 own Notepad++ `oss_gui\Notepad++\notepad++.exe -multiInst -nosession <scratch>`；3 trials；每 trial 新建 own temp ASCII 原文件（如 `M770_OLD alpha\nM770_OLD beta\nkeep M770 tail\n`，2 处 `M770_OLD`；记录原始字节/sha256/长度）；启动前/每 trial 前若已有用户 Notepad++ 进程 → abort/queue；桌面探测 2560×1440 必需；仅 own NPP 前台时操作；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置。

### 2.3 每 trial 多步闭环协议（正向+反向；磁盘语义验证）
1. 启动 own NPP 打开 own scratch 文件；最大化/前台校验；基线双截图稳定门（max5/0.6s/pd≤0.01）；记录原始文件内容/sha256/OLD count=2。
2. **正向 phase**：安全 focus editor（own client 中心单次点击仅移动 caret，不输入；或 Ctrl+Home 移动光标）→ `Ctrl+H` 打开 Replace 对话框（等待 own 新窗，超时 abort/记失败）；截图；策略截图预测 `Find what:` 点 → 点击 in_gt 预测点 → `Ctrl+A` → `pyautogui.write("M770_OLD")`；策略预测 `Replace with:` 点 → 点击 in_gt 预测点 → `Ctrl+A` → `pyautogui.write("M770_NEW")`；策略预测 `Replace All` 点 → 点击 in_gt 预测点；等待 1.0s；若出现 own 消息框（替换完成提示）→ 只按 Enter/OK 或安全关闭（不点其他按钮）；Esc 关闭 Replace 对话框；确保 own 主窗前台；`Ctrl+S`；等待 0.6s；**读取磁盘 own scratch 文件** → 要求 count(NEW)=2、count(OLD)=0、内容严格等于 expected_forward（原文 old→new）；记录 forward_disk_ok、sha256、counts、steps。
3. **反向 phase**：再次安全聚焦主窗 → `Ctrl+H`；同样 screenshot-only 预测/填写 `Find what:`=`M770_NEW`、`Replace with:`=`M770_OLD`；预测点击 `Replace All`；消息框处理；Esc；`Ctrl+S`；等待；**读取磁盘验证** → 要求内容与原文件**逐字节一致**（sha256 完全相等、OLD=2/NEW=0、length 相等）；记录 reverse_disk_ok、equals_original、sha256。
4. 关闭 own NPP `kill_tree`（等待进程消失）；再次读取磁盘确认反向恢复内容未被后续刷新覆盖（final_after_kill_equals_original）；删除 own scratch temp 文件；记录清理。
5. 每 trial 记录：trial 秒数、每 phase steps/动作序列（≥8 步：开对话框、ground+填 Find、ground+填 Replace、ground+点 Replace All、消息框/关闭、保存、磁盘验证、反向同）、三控件每 phase 预测（6 次 grounding 预测/trial：Find what:/Replace with:/Replace All ×正/反向）、pred_in_gt、infer_seconds、消息框处理、磁盘前/正向/反向/after-kill 内容/计数/hash、errors、guard_violation、nonown_new_windows、base_stability_tries/foreground_tries、restore/cleanup；保存 phase 截图（dialog forward/reverse、after forward/restore）到 scratch。
- 安全护栏：只 own NPP/own scratch；非 own 新窗严格 guard0/nonown_other0；不点用户文件/不覆盖非 own；若 Replace 对话框未找到/own 消息框异常/预测不在 GT → 记 error、Esc/own WM_CLOSE 安全关闭、own kill_tree/temp 清理；不强制继续盲点；0 训练/0 采集；不保存 NPP 设置/历史/会话（`-multiInst -nosession`）；不使用剪贴板。
- 桌面不可用/已有用户 NPP 进程：abort live，写 partial/queue（不启动/不触碰用户进程）；保持 0 训练/0 采集；旧结果不变。

### 2.4 判据 `771-ok`
1. 执行门：M770_PREREG 存在；M771 脚本 py_compile/`--dry-run` 通过、桌面探测 OK、无已有用户 NPP 进程；1 次 live 会话；0 训练/0 采集；仅 own NPP/own scratch；cleanup_ok=true（无 own NPP 进程/无可见 own 窗口/scratch 已删除）、guard_violations=0、nonown_new_windows_total=0、errors=[]；JSON/MD/check_status_numbers/命名 commit+push；
2. **可逆磁盘语义闭环**：≥**2/3** trials 正向+反向均磁盘验证成功（正向 exact expected_forward 且 NEW=2/OLD=0；反向 exact equals_original 逐字节/sha256 相等；after-kill 仍 exact original）；
3. **screenshot-only grounding**：`Replace All` 预测≥**5/6** 次 in_gt（正/反向各 3 次；目标 [1419,660,137,23]）；`Find what:`/`Replace with:` 预测报告 in_gt 次数（诊断；不强制 6/6，但若因输入框预测失败导致 trial 失败如实记录）；每 trial 报告三控件 pred_xy/in_gt/rank/margin/logit/infer_seconds；
4. 报告每 trial 多步动作数/秒数/磁盘 hash/counts/消息框/失败原因；不宣称 1/100 延迟；NPP 仍 in-domain 第 7 应用（非 held-out 泛化证明；本任务仅 Replace All 可逆闭环，不覆盖 NPP 全部控件/文件编辑；M758/M767/M768/M769 capstone v3.1 结果与边界保持不变；10¹⁰ 离线未测 boundary 不变）。
- **partial/negative**：任一判据未达 → 记 partial，不宣称 screenshot-only Replace All 闭环可用；按 §5 换路/降级（不盲目重复同配置；可改输入框 grounding/几何备选/预注册新方案）；旧 M758/M768/capstone v3.1 不变；不进入 7-app/28-target 合并结果（该结果冻结不变）。
- **若 `771-ok`**：新增「Notepad++ Replace All 可逆多步磁盘语义反馈闭环」live 证据（in-domain；0 训练/0 采集），更新报告/GOAL/state 与 capstone addendum（v3.2 可选），并继续按 §9.1 评估下一 lever（如多步可逆菜单序列/第 8 开源 app；仍保持 10¹⁰ 离线 boundary 与通用 GUI 未解诚实边界）。

## 3. 边界与预算
- 本轮 M770 仅 docs/offline（0 训练/0 采集/0 live/桌面未触碰）；未修改旧结果 JSON/checkpoint/vocab80/M758/M767/M768/capstone v3.1；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置。
- NPP 仍第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明）；M758 6 应用 23 目标与 M768 7 应用 28 目标结果原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；不宣称 1/100 live GUI 延迟。
- 预算：今日 2026-12-31 train_runs_today=1、train_minutes_today=1.95（cap600）、collect_sessions_today=0（cap unlimited）、live_sessions_today=2（M767+M768）不变；M771 预计 1 live 会话 ~1–3min（3 trials），0 训练/0 采集，needs_desktop=true。
