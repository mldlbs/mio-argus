# M778 预注册（下一 goal-level lever 评估/预注册：选择 Notepad++ 组合链——3-step 可逆菜单序列 + Replace All 可逆多步磁盘闭环；M778 仅 docs/offline 0 训练/0 采集/0 live；M779 执行 live）

> 日期：2026-12-31（M777 capstone v3.3 后，状态 next_action = M778；运行开始 06:38:59 距 last_run 2026-12-31T06:09:48 = 29m11s ≥20min；本轮 **docs/offline only**：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果/checkpoint/vocab80/M758/M767/M768/M771/M773/M776/v3.3）
> 背景：M777 capstone v3.3 已收口 7 应用 28 目标 768-ok + NPP Replace All 可逆多步磁盘闭环 773-ok（UIA 输入+回读）+ NPP 多步可逆菜单序列 776-ok（File→View→Settings 3 trials×3 steps=9/9，纯 screenshot-only 菜单选点）；剩余缺口=广义 H'（通用 GUI/反馈语义盲区）、10¹⁰ 离线 parity 未测、更长/多任务链覆盖有限。按 §9.1 评估下一 lever 并预注册。

## 1. 候选只读评估（docs/offline，0 桌面/采集/训练/live）
- **候选 (a) NPP 5-step 更长可逆菜单序列（File→Edit→Search→View→Settings）**：现有冻结 M765 recipe v2 checkpoint 已覆盖 5 强项菜单（M765 离线各 40/40；M767 单步 15/15；M776 3-step 9/9）；可行且纯 screenshot-only，但主要重复已验证菜单步骤，新增任务族/反馈语义有限；可作为 fallback lever。
- **候选 (b)（选定）NPP 组合链：3-step 可逆菜单序列 + Replace All 可逆多步磁盘语义反馈闭环（同一 own NPP/文档会话，3 trials）**：
  - 复用已验证 M776 菜单序列（File→View→Settings，screenshot-only 选点+菜单打开验证+Esc+restore≤3 pd_restore<0.05）与 M773 Replace All 闭环 v2（screenshot-only grounding Find what:/Replace with:/Replace All；UIA Edit `set_edit_text`+回读 12/12；正向 exact expected_forward NEW=2/OLD=0；反向 exact original bytes/sha256；after-kill exact；磁盘语义验证器）；**同一 own NPP + own scratch ASCII doc** 在一次 live 会话内完成「3-step 菜单序列 → Replace All 正反向磁盘闭环」组合任务（3 trials；每 trial 3 menu steps + 2 replace phases）。
  - 价值：推进**多任务链/更长动作序列/多反馈类型**（窗口+pixel 菜单反馈 + 磁盘语义反馈），针对步骤覆盖与环境反馈语义盲区；复用现有冻结 M765 v2 单模型（188,588 params）；**0 训练/0 采集**；风险低（M776/M773 已各自验证；仅 own NPP/own scratch；安全清理/guard 复用）。
  - 诚实边界：菜单部分纯 screenshot-only 选点；Replace All 输入/回读用 UIA（与 M773 相同，不宣称纯截图端到端无需 UIA 输入）；NPP 仍 in-domain 第 7 应用（非 held-out 泛化证明）；仅指定组合链，不覆盖全部 NPP 控件/通用 GUI。
- **候选 (c) 第 8 app 可行性试点**：M775 已只读评估（Pinta UIA 0/0+标定 fail/undo 残差；Tiled 稀疏 15/2；Everything 无闭环；Firefox/VS Code restore/UIA 不稳需新数据+训练；Obsidian UIA 4；Inkscape/Scribus/Blender/FreeCAD/KiCad 旧非点击数据+风险；GIMP/QGIS 不触碰）→ 仍需新采集/新训练与恢复协议重做，成本/风险高，本轮不选；后续可单独预注册可行性试点。
- **选择理由**：候选 (b) 在已有 0 训练/0 采集冻结资产上组合两个已验证能力，直接提升多步/多任务链与反馈多样性，安全可控可立即执行；优于重复 5-step 菜单或高风险第 8 app；保留候选 (a) 为 fallback。

## 2. M779 执行预注册（NPP 组合链 live；0 训练/0 采集；needs_desktop=true）
### 2.1 命名产物
- `experiments/computer_use/m779_npp_menu_replaceall_chain_guarded.py`（先写/py_compile/`--dry-run`；仅 live 执行时运行）
- `results/computer_use/m779_npp_menu_replaceall_chain_guarded.json`、`results/computer_use/M779_RESULTS.md`
- 截图/临时：`artifacts/computer_use/m5v/noncanvas_m672/m779_scratch/`（每 trial/step 菜单与 Replace 对话框/restore 截图；temp txt 验证后删除）
- 更新 GOAL v3.199、report v3.226、M486、state v1043；预算 live 第 7 次（0 训练/0 采集）。

### 2.2 模型/会话/协议
- 单冻结 M765 recipe v2 checkpoint `policy_gui_ground_m765_npp_v2.pt`（V_task=12，188,588 params≤10⁸；split=fresh；0 训练/不微调）；旧 vocab80/旧 7 checkpoint/M758/M767/M768/M771/M773/M776 未改。
- 仅 own Notepad++ `oss_gui\Notepad++\notepad++.exe -multiInst -nosession` + own scratch ASCII 文件 `m779_live_doc.txt`（每 trial 重建/删除；内容 `M770_OLD alpha\r\nM770_OLD beta\r\nkeep M770 tail\r\n`，2 处 `M770_OLD`，CRLF，len47，原 sha256 `7f39230c...`；无用户数据）；已有用户 NPP 进程 abort；桌面探测 2560×1440；仅 own 前台；own kill_tree/temp 清理；非 own 新窗严格 guard0/nonown0/errors[]。
- 每 trial **同一 own NPP/文档**顺序执行：
  - **Part 1 菜单序列（同 M776 协议；纯 screenshot-only）**：3 steps `File → View → Settings`；每 step：确认前台无 extra → 基线双截图稳定门 max5/0.6s/pd≤0.01 → screenshot-only sliding raw_max mask [2,0,2558,1390] 预测目标菜单（GT 仅评分 File[0,23,33,19]/View[122,23,41,19]/Settings[302,23,60,19]；pred 不在 GT/client 不盲点）→ 点击 pred → 1.2s 验证菜单打开（own popup/extra 或 pd_after>0.01）→ Esc → restore 循环≤3（无 own 新窗/无可见菜单/对话框/own 前台/pd_restore<0.05）→ 下一步；记录每 step pred/in_gt/rank/margin/logit/infer/menu_opened/pd_after/restore_attempts/pd_restore；step strict=pred_in_gt+menu_opened+restored。
  - **Part 2 Replace All 可逆多步磁盘闭环（同 M773 协议 v2）**：Ctrl+H 打开 own Replace 对话框（#32770）→ 截图 → screenshot-only 预测 Find what:/Replace with:/Replace All → **输入策略 A UIA Edit `set_edit_text`+回读==token**（Find Edit≈[1089,605,203,15]/Replace Edit≈[1089,634,232,15]；若 A 不支持/回读失败则 B 剪贴板保存-恢复粘贴 fallback 仅文本/空剪贴板、不记录/不外传原文、立即恢复；A/B 均不能回读确认 → **不点击 Replace All**、记录 input_readback_failed、安全关闭；禁止未验证键盘模拟直点）→ 点击策略预测 Replace All [1419,660,137,23] pred（in_gt 才点）→ 1.0s → 仅处理 own 消息框 Enter/OK 或安全关闭 → Esc/own WM_CLOSE 关闭 → own 主窗前台 → Ctrl+S → 等待 → **读磁盘验证正向 exact expected_forward**（NEW=2/OLD=0，sha `9e78d289...`）→ 反向 phase Find=`M770_NEW`/Replace=`M770_OLD` → 回读 gate → Replace All → 消息框/关闭/Ctrl+S → **读磁盘验证反向 exact original**（OLD=2/NEW=0，bytes/sha256 `7f39230c...`）→ own kill_tree → after-kill 磁盘验证 exact original → temp 删除；记录每 phase 预测/输入方法/回读/clipboard restore/磁盘 hash/counts/message box/代码 steps。
  - 每 trial 记录：menu steps 3 + replace phases 2、总 steps/动作数、trial 秒数、errors/guard/nonown/cleanup；全局 launched pids/kill/无 NPP 进程/无可见 NPP/temp_txt_left=[]；clipboard 若用 B 则 restored=true/left_own_token=false，否则 used_any=false。

### 2.3 判据 `779-ok`
1. 执行门：M778_PREREG 存在；M779 脚本 py_compile/`--dry-run` 通过；桌面探测 OK；无已有用户 NPP 进程；1 live 会话；0 训练/0 采集；仅 own NPP/own scratch；cleanup_ok=true（无 own NPP 进程/无可见 own 窗口/temp 删除）、guard_violations=0、nonown_new_windows_total=0、errors=[]、clipboard_left_own_token=false（若用 B 则 restored=true）；JSON/MD/check_status_numbers/命名 commit+push；
2. **组合链 trial 成功**：≥**2/3 trials** 同时满足 **Part 1 菜单 3/3 steps strict** AND **Part 2 Replace All 正向+反向+after-kill 磁盘语义验证成功**；
3. **菜单部分聚合**：step-level strict ≥**8/9**；restored ≥**9/9**；pred_in_client **9/9**；`Replace All` 预测≥**5/6** in_gt；输入回读：每个实际尝试 Replace All 的 phase 均 Find what:/Replace with: `readback_ok=true` 且==目标 token；
4. 报告每 trial 的菜单 steps + Replace phases 的 pred_xy/in_gt/rank/margin/logit/infer_seconds/input_method/readback/clipboard restore/磁盘 hash/counts/总 steps/秒数/失败原因；不宣称 1/100 延迟；边界：NPP 仍 in-domain 第 7 应用（非 held-out 泛化证明；仅指定组合链，不覆盖全部 NPP 控件/通用 GUI）；菜单部分纯 screenshot-only，Replace All 输入/回读用 UIA（不宣称纯截图端到端）；M758/M767/M768/M771 partial/M773/M776/v3.3 结果与边界原样保留；10¹⁰ 离线未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；M779 未对 Qwen 重跑对照（8B≠10¹⁰）。
- **partial/negative**：任一判据未达 → 记 partial，不宣称组合链可用；按 §5 换路/降级（不盲目重复同配置；可回退候选 (a) 5-step 更长菜单序列或重新预注册第 8 app 可行性试点，或分析失败组件；旧结果/边界不变）。
- **若 `779-ok`**：新增 NPP「菜单序列 + Replace All 可逆多步磁盘闭环」组合链 live 证据（in-domain；0 训练/0 采集；纯 screenshot-only 菜单 + UIA 回读输入 + 磁盘语义验证），更新报告/GOAL/state/capstone addendum（v3.4 可选），并继续按 §9.1 评估下一 lever。

## 3. 边界与预算
- M778 仅 docs/offline（0 训练/0 采集/0 live/桌面未触碰）；未修改旧结果 JSON/checkpoint/vocab80/M758/M767/M768/M771/M773/M776/v3.3；不触碰 GIMP/QGIS/用户文件/凭据/系统设置。
- NPP 仍第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明）；M758 6 应用 23 目标与 M768 7 应用 28 目标结果原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；不宣称 1/100 live GUI 延迟。
- 预算：今日 2026-12-31 train_runs_today=1、train_minutes_today=1.95（cap600）、collect_sessions_today=0（cap unlimited）、live_sessions_today=6（M767+M768+M771+M773+M776a1+M776a2）不变；M779 预计 1 live 会话 ~2–3min（3 trials；每 trial 3 menu steps + 2 replace phases），0 训练/0 采集，needs_desktop=true。
