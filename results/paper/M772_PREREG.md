# M772 预注册（M771 partial 离线诊断 + 改输入策略：UIA Edit 设值回读 / 剪贴板保存-恢复粘贴；M772 仅 docs/offline 0 训练/0 采集/0 live；M773 执行 live 重试）

> 日期：2026-12-31（M771 partial 后，状态 next_action = M772；运行开始 03:38:59 距 last_run 2026-12-31T03:13:24 = 25m35s ≥20min；本轮 **docs/offline only**：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果/checkpoint/vocab80/M758/M768/capstone v3.1）
> 依据：M771 `partial`（grounding 18/18 in_gt/rank1；正向磁盘 0/3 OLD=2/NEW=0 sha 不变；无消息框/无异常；反向/after-kill equals_original 仅 no-op 平凡相等不作恢复证据；cleanup/guard0/nonown0/errors[] 通过）。按 M770_PREREG partial 规则与 §5：**不盲目重复同配置**；本轮只读诊断 + 新输入策略预注册，新执行步 M773。

## 1. M771 只读诊断（docs/offline，无桌面/live）
- **证据**：`m771_npp_replaceall_closedloop_guarded.json`、`M771_RESULTS.md`、`m771_scratch/` 9 PNG、`m764_npp_capture/m764_npp_doc05_replace_dialog.png`、M764/M761 数据集标注。
- **布局/grounding 排除**：对 M771 trial1 forward dialog 截图与 M764 doc05 replace_dialog 截图做逐像素只读对比：整体 mean abs diff=0.4567（非对话框区域微小差异），**dialog 区域 (1000,550,1650,800) mean abs diff=0.0**；`find_field` (1086,602,1312,623) diff=0.0、`replace_field` (1086,631,1341,652) diff=0.0、`replace_all` (1419,660,1556,683) diff=0.0；字段区 min/mean 灰度与 M764 相同（字段为空，无文本像素差异）。→ **对话框几何/布局/GT/截图完全一致；不是布局漂移或预测点错误**（M771 grounding 18/18 in_gt/rank1，Replace All pred [1494,674] 在 GT [1419,660,137,23] 内）。
- **M764 UIA 控件证据**（同一 Replace 对话框，用于新输入策略）：`Find what:` 有 `Edit [1089,605,203,15]` + `ComboBox [1086,602,226,21]`；`Replace with:` 有 `Edit [1089,634,232,15]` + `ComboBox [1086,631,255,21]`；`Replace All` Button [1419,660,137,23]（另外 Replace All in All Opened Documents [1419,689,137,34] / Close [1419,729,137,23] 不在本次任务点击范围）。→ UIA 可定位两个输入 Edit 控件，具备设值+回读校验条件。
- **排除磁盘验证/保存逻辑**：M771 反向/after-kill 均读取成功且 equals_original；M706 用相同 Ctrl+H→Replace All→Esc→Ctrl+S→磁盘读取流程 3/3 成功（区别是 M706 用剪贴板粘贴输入、UIA ranker 选按钮、输入框由按钮几何推算）；M771 正向点击 Replace All 后磁盘完全未变且无消息框（M706 亦无消息框，故无消息框不是异常），无异常/errors[]。→ **失败隔离在输入阶段**：`pyautogui.write` + shift-minus 下划线/Ctrl+A 在当前输入法/焦点下很可能未把 `M770_OLD`/`M770_NEW` 写入 Replace 对话框 Edit 字段（或写入内容不匹配），导致 Replace All 无可替换项（no-op）；不是 grounding、不是对话框布局、不是磁盘验证器错误。诚实说明：仅凭截图/JSON 不能 100% 断言具体哪一字符/焦点失败，因此新策略加入**输入回读校验**，不依赖未经验证的键盘模拟。

## 2. M773 执行预注册（NPP Replace All 可逆多步闭环 live 重试；0 训练/0 采集；needs_desktop=true）
### 2.1 命名产物
- `experiments/computer_use/m773_npp_replaceall_closedloop_v2_guarded.py`（先写/py_compile/`--dry-run`；仅 live 执行时运行）
- `results/computer_use/m773_npp_replaceall_closedloop_v2_guarded.json`、`results/computer_use/M773_RESULTS.md`
- 截图/临时：`artifacts/computer_use/m5v/noncanvas_m672/m773_scratch/`（每 trial base/forward_dialog/reverse_dialog/after 截图；temp txt 验证后删除）
- 更新 GOAL v3.193、report v3.220、M486、state v1037；预算记录 live 第 4 次（0 训练/0 采集）。

### 2.2 模型/grounding/磁盘协议（与 M771 相同，除输入策略外不变）
- 单冻结 M765 recipe v2 checkpoint `policy_gui_ground_m765_npp_v2.pt`（V_task=12，188,588 params≤10⁸；split=fresh；0 训练/不微调）。
- own NPP `-multiInst -nosession` + own scratch ASCII 文件（3 行含 2 处 `M770_OLD`，CRLF；记录原始 sha256 `7f39230c...`/len）；已有用户 NPP 进程 abort；桌面探测 2560×1440；仅 own 前台操作；不保存设置/不用用户文件/不碰 explorer/GIMP/QGIS/凭据。
- screenshot-only M749/M736/M754 sliding raw_max stride128×96 cell4px 512×288 mask [2,0,2558,1390] 预测 Find what: [1086,602,226,21]、Replace with: [1086,631,255,21]、Replace All [1419,660,137,23]；记录 pred_xy/in_gt/in_client/logit/rank/margin/infer_seconds；pred 不在 GT/client 不盲点；Replace All 点击仍用策略预测点（不换 UIA 选按钮）；UIA 仅用于输入字段设值/回读与安全/清理验证，不用于 Replace All 选点。
- 正向严格磁盘验证 expected_forward（NEW=2/OLD=0、字节/sha256 与 expected_forward 全等）；反向严格原文件 bytes/sha256（OLD=2/NEW=0、len 相等）；own kill_tree 后 after-kill 磁盘仍 exact original；own temp 删除；非 own 新窗严格 guard0/nonown0/errors[]/cleanup_ok；3 trials；1 live 会话。

### 2.3 **新输入策略（核心变更；必须回读校验后才点 Replace All）**
1. 打开 own Replace 对话框（Ctrl+H；own #32770 Replace）并截图做三控件 grounding 预测；三控件 pred 均须 in_gt/in_client，否则记录失败、Esc/own WM_CLOSE 安全关闭、不点 Replace All。
2. **输入回读校验（强制 gate）**：对 Find what: 与 Replace with: 两个字段依次采用以下策略之一，**仅当成功写入并回读等于目标 token 时才继续；否则不点击 Replace All，安全关闭对话框并记录失败原因**：
   - **策略 A（首选，无剪贴板副作用）：UIA Edit 设值 + 回读**。用 pywinauto UIA 包裹 own 对话框 `dh`，按 control_type=`Edit` 且 text/name 匹配 `Find what:`/`Replace with:`（辅以 rect 在对应 ComboBox GT 内：Find Edit≈[1089,605,203,15]、Replace Edit≈[1089,634,232,15]）定位 Edit；尝试 ValuePattern.SetValue(token) / `set_edit_text(token)`；随后读取回读值（ValuePattern.CurrentValue / window_text() / get_value()）；要求回读字符串 == token（记录 input_method=`uia_set_value`、readback_ok、回读 token 本身——token 为 own 非敏感 ASCII）。若 UIA 设值不支持/抛异常/回读不等于 token，进入策略 B。
   - **策略 B（M706 已验证过的粘贴路线，剪贴板保存-恢复）**：仅当当前剪贴板为文本格式或空时可用（用 win32clipboard 只读取类型/文本入内存；**不记录/不打印/不外传剪贴板原文内容**，只记录 `clipboard_orig_kind`=text/empty 与长度）；将剪贴板临时设为仅含 own ASCII token（`M770_OLD` 或 `M770_NEW`），点击该字段策略预测点（in_gt）→ `Ctrl+A` → `Ctrl+V`，随后**立即恢复原剪贴板**（win32clipboard 写回原文本；若原本为空则清空；记录 `clipboard_restored=true`、`clipboard_left_own_token=false`）；再尝试 UIA Edit 回读要求 == token；回读不可用或不等则进入策略 C/失败（不得盲点 Replace All）。若原剪贴板为非文本格式（图片/文件等）→ 禁用策略 B（记录 `clipboard_nontext_skip`），直接策略 C/失败，避免破坏用户剪贴板。
   - **策略 C（不盲点 fallback）**：若 A/B 均不能回读确认 token → **不点击 Replace All**，记录 `input_readback_failed`、关闭 own 对话框、按失败 phase 处理；**禁止用未验证的 pyautogui.write 直接点击 Replace All**（M771 失败配置不重复）。
3. 两字段均 `readback_ok=true` 且值正确后，再点击策略预测的 Replace All [1494,674]；等待 1.0s；仅处理 own 消息框（Enter/OK 或安全关闭，不点删除）；Esc/own WM_CLOSE 关闭 Replace 对话框；own 主窗前台；Ctrl+S；等待；**读取磁盘**按 M771 同标准验证正向/反向/after-kill；kill own NPP；删除 own scratch；逐 trial 记录 input_method/readback/clipboard restore/grounding/disk/steps/seconds/errors/guard/nonown/cleanup。
4. 剪贴板安全：任何时刻不记录/不落盘用户剪贴板内容；仅在内存暂存并在 phase/trial 结束恢复；若进程异常中断，在 finally 中尝试恢复；JSON 只记录 kind/empty/len/restored 标志。不保存 NPP 设置/历史；不使用用户文档；不点击菜单内危险命令。

### 2.4 判据 `773-ok`
1. 执行门：M772_PREREG 存在；M773 脚本 py_compile/`--dry-run` 通过；桌面探测 OK；无已有用户 NPP 进程；1 live 会话；0 训练/0 采集；仅 own NPP/own scratch；cleanup_ok=true（无 own NPP 进程/无可见 own 窗口/scratch 已删除）；guard_violations=0；nonown_new_windows_total=0；errors=[]；剪贴板 `clipboard_left_own_token=false`（若用过策略 B 则 restored=true）；JSON/MD/check_status_numbers/命名 commit+push；
2. **可逆磁盘语义闭环**：≥**2/3** trials 正向+反向磁盘验证成功（正向 exact expected_forward 且 NEW=2/OLD=0；反向 exact original bytes/sha256 且 OLD=2/NEW=0/len 相等；after-kill 仍 exact original）；
3. **grounding**：`Replace All` 预测≥**5/6** 次 in_gt（正/反向各 3 次；目标 [1419,660,137,23]）；Find what:/Replace with: 预测报告 in_gt 次数（诊断）；
4. **输入回读**：每个实际尝试 Replace All 的 phase 均要求 Find what:/Replace with: 两字段 `readback_ok=true` 且值等于目标 token（记录 input_method 与 readback；任何未回读通过即不点击 Replace All）；报告每 trial 的 input_method/clipboard restored/磁盘 hash/counts/steps/seconds/失败原因；不宣称 1/100 延迟；NPP 仍 in-domain 第 7 应用（非 held-out 泛化证明；本任务仅 Replace All 可逆闭环，不覆盖全部 NPP 控件；M758/M767/M768/M769 capstone v3.1/M771 partial 结果与边界保持不变；10¹⁰ 离线未测 boundary 不变）。
- **partial/negative**：任一判据未达 → 记 partial，不宣称 screenshot-only Replace All 闭环可用；按 §5 分析原因并换路/降级（若 UIA 设值/剪贴板粘贴+回读仍失败，则判定该输入路线不可行，记录 blocker 并选择其他 lever，如第 8 开源 app 或多步可逆菜单序列；不盲目重复同配置）；旧结果/边界不变。
- **若 `773-ok`**：新增 NPP Replace All 可逆多步磁盘语义闭环 live 证据（in-domain；0 训练/0 采集），更新报告/GOAL/state/capstone addendum（v3.2 可选），继续 §9.1 下一 lever。

## 3. 边界与预算
- M772 仅 docs/offline（0 训练/0 采集/0 live/桌面未触碰）；未修改旧结果 JSON/checkpoint/vocab80/M758/M767/M768/capstone v3.1/M771 partial 结果；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置。
- NPP 仍第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明）；M758 6 应用 23 目标与 M768 7 应用 28 目标结果原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；不宣称 1/100 live GUI 延迟。
- 预算：今日 2026-12-31 train_runs_today=1、train_minutes_today=1.95（cap600）、collect_sessions_today=0（cap unlimited）、live_sessions_today=3（M767+M768+M771）不变；M773 预计 1 live 会话 ~1–3min（3 trials），0 训练/0 采集，needs_desktop=true。
