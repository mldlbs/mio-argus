# M775 预注册（下一 goal-level lever 评估/预注册：8 个开源 app 可行性只读评估 → 选择 Notepad++ 多步可逆菜单序列 live；M775 仅 docs/offline 0 训练/0 采集/0 live；M776 执行 live）

> 日期：2026-12-31（M774 capstone v3.2 后，状态 next_action = M775；运行开始 05:08:53 距 last_run 2026-12-31T04:39:48 = 29m05s ≥20min；本轮 **docs/offline only**：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果/checkpoint/vocab80/M758/M767/M768/M771/M773/capstone v3.2）
> 背景：M774 capstone v3.2 已收口 7 应用 28 目标 768-ok + NPP Replace All 可逆多步磁盘闭环 773-ok（均 in-domain；UIA 输入/回读）；剩余缺口=广义 H'（通用 GUI/反馈语义盲区）、10¹⁰ 离线 parity 未测、多步/长序列任务覆盖有限（当前 NPP live 仅 5 个单步菜单 767-ok + Replace All 3/3 闭环 773-ok）；按 §9.1 需要下一 lever，本轮只读评估并预注册。

## 1. 候选只读评估（docs/offline，0 桌面/0 采集/0 训练/0 live）
### 候选 A：第 8 个开源 app
- 已安装开源/桌面应用只读枚举（`AppData\Local\Programs` / `Program Files` / `oss_gui`）：已有 7 应用（VLC/Writer/Calc/Impress/Draw/SumatraPDF/Notepad++）；其他：Pinta 3.1（`Pinta\bin\Pinta.exe` 161,280 bytes）、Tiled 1.12（`Tiled\tiled.exe` 241,576 bytes）、Everything（`Everything\Everything.exe` 1,785,000 bytes）、Firefox、VS Code、Obsidian、Inkscape、Scribus、Blender、FreeCAD、KiCad、draw.io（Program Files draw.io 目录无 exe）；GIMP/QGIS 保持不触碰。
- **既有证据（只读复核）**：
  - **Pinta 3.1**：M338 只读探针 UIA 具名控件 **0 / 0**（GTK，无可用 UIA 标签/GT）；M339 空文档标定 fail（基线黑屏/绘制无变化）；M340 partial（重试渲染可，但 Ctrl+Z 未恢复残差 846,320 px）→ **不满足可见标签 GT + 可逆恢复安全要求，排除**。
  - **Tiled 1.12**：M338 UIA 具名 **15 / 2**（较少，且无可验证菜单栏标签/恢复闭环证据）；需新采集/训练且 GT 风险高 → **暂不优先**。
  - **Everything**：单文件搜索工具（1.785MB），UI 以搜索框/结果列表为主，无可逆菜单/可验证闭环证据；作为第 8 应用 grounding/恢复价值低 → **暂不优先**。
  - **Firefox**：英文 UIA 较丰富（M696 129 标注/preferences/addons），但 M703–M710 多次 restore/UIA 波动（preferences 2/3–3/3、addons 2/3–3/3；动态 chrome 残差；英文标签不在旧 vocab80）；需新独立词表/训练+新采集，恢复协议风险高。
  - **VS Code**：英文 UIA 207 标注（M696），但 Electron 异步基线不稳定（M703–M710 base UIA 8 轮不稳定/Save As 2/3–3/3）；需新训练/采集+恢复协议改造。
  - **Obsidian**：M696 UIA 仅 **4** 控件（`--force-renderer-accessibility` 仍近零）→ 路线阻塞。
  - **Inkscape / Scribus / Blender / FreeCAD / KiCad**：仅有旧 M4/M5 非点击/剂量任务数据（M337–M505 等），**不是可见标签 grounding 数据**；应用重/恢复/安全风险高；GIMP/QGIS 不触碰。
  - **draw.io**：本机 Program Files draw.io 无 exe（未安装可用二进制）→ 不可用。
- **结论 A**：当前没有**无需新数据/新训练且恢复安全、UIA GT 干净**的第 8 应用候选；Firefox/VS Code 需较大新采集+新独立 checkpoint+恢复协议重做，风险/成本高；本轮不选第 8 app（不盲采/不盲训）；记录为后续可选路线（需单独可行性预注册）。

### 候选 B（选定）：Notepad++ 多步可逆菜单序列（existing frozen M765 recipe v2 checkpoint；0 训练/0 采集）
- **可行性**：M767 live 已验证 NPP 5 个单步可逆菜单（File/Edit/Search/View/Settings）15/15 strict/op/restored/pred_in_client，screenshot-only mask [2,0,2558,1390]，guard0/nonown0/errors[]，infer median 0.39s；M773 已验证 NPP 多步可逆（Replace All 磁盘闭环）3/3；M765 离线 fresh M764 key menu 92.08%（File/Edit/Search/View/Settings 40/40 各 100%）。多步菜单序列可在**同一次 own NPP 会话**中连续执行多个菜单 step（每步独立截图预测→点击→验证菜单打开→Esc→restore≤3→下一步），用现有单冻结 checkpoint 188,588 params，**无需新训练/采集**；直接推进多步/序列任务覆盖（步骤数/环境反馈），安全可控（仅 own NPP + own temp ASCII 文档；不点菜单内命令；无副作用）。
- **选择理由**：相比第 8 app 需新数据/新训练/高恢复风险，候选 B 成本低、安全已验证、可立即执行、能推进步骤/序列能力；保持 NPP in-domain 诚实边界（非 held-out 泛化证明，不替代第 8 app 泛化；后续仍可单独预注册第 8 app 可行性）。

## 2. M776 执行预注册（NPP 多步可逆菜单序列 guarded live；0 训练/0 采集；needs_desktop=true）
### 2.1 命名产物
- `experiments/computer_use/m776_npp_multistep_menu_sequence_guarded.py`（先写/py_compile/`--dry-run`；仅 live 时运行）
- `results/computer_use/m776_npp_multistep_menu_sequence_guarded.json`、`results/computer_use/M776_RESULTS.md`
- 截图/临时：`artifacts/computer_use/m5v/noncanvas_m672/m776_scratch/`（每 trial/step 截图；temp txt 验证后删除）
- 更新 GOAL v3.197、report v3.224、M486、state v1041；预算 live 第 5 次（0 训练/0 采集）。

### 2.2 模型/协议
- 单冻结 M765 recipe v2 checkpoint `policy_gui_ground_m765_npp_v2.pt`（V_task=12，188,588 params≤10⁸；split=fresh；0 训练/不微调）；old vocab80/旧 7 checkpoint/M758/M767/M768/M771/M773 未改。
- 仅 own Notepad++ `oss_gui\Notepad++\notepad++.exe -multiInst -nosession` + own scratch ASCII 临时文档 `m776_live_doc.txt`（无用户数据；启动前已有用户 NPP 进程 abort；桌面探测 2560×1440；仅 own 前台；own kill_tree/temp 清理；非 own 新窗严格 guard0/nonown0/errors[]）。
- **多步序列**：每 trial 在**同一 own NPP 会话**内顺序执行 3 个可逆菜单 step（固定顺序 `File → View → Settings`；全部为 M767 已验证强项，避开离线的 Tools 52.5% 弱项；3 trials ×3 steps=**9 sequential steps**）。每 step：
  1. 确认 own NPP 主窗前台、无菜单/对话框/own extra window；基线双截图稳定门（max5/0.6s/pd≤0.01，move 中性）作为该 step baseline；截图当前主窗；
  2. screenshot-only M749/M736/M754 sliding raw_max stride128×96 cell4px 512×288，NPP mask [2,0,2558,1390] 预测目标菜单标签（File/View/Settings；GT 菜单栏 rect 仅评分：File[0,23,33,19]、View[122,23,41,19]、Settings[302,23,60,19]）；记录 pred_xy/in_gt/in_client/logit/rank/margin/infer_seconds；pred 不在 GT/client 不盲点→step 失败安全退出；
  3. 点击策略预测点；等 1.2s；验证菜单打开（own popup/extra window 或 pd_after>0.01；记录 menu_opened/pd_after）；Esc 关闭；restore 循环≤3：无 own 新窗（own_extra_windows=0）、无可见菜单/对话框、own NPP 前台、pd_restore<0.05；记录 restore_attempts/pd_restore；step strict = pred_in_gt + menu_opened + restored；
  4. 立即进行下一步（重新 baseline 稳定门+截图预测；同一 NPP/同一文档，不重启进程；每 step 独立截图/预测/点击/Esc/restore）；每 trial 完成后 own kill_tree、temp 删除、非 own 新窗 guard、NPP 残留检查；
- 每 trial 记录 3 steps 明细/steps_count（≥3 步动作序列，每 step ≥6 子动作）/trial 秒数/errors/guard/nonown/cleanup；全局 launched pids/kill/无 NPP 进程/无可见 NPP/temp_txt_left=[]。

### 2.3 判据 `776-ok`
1. 执行门：M775_PREREG 存在；M776 脚本 py_compile/`--dry-run` 通过；桌面探测 OK；无已有用户 NPP 进程；1 live 会话；0 训练/0 采集；仅 own NPP/own scratch；cleanup_ok=true（无 own NPP 进程/无可见 own 窗口/temp 删除）、guard_violations=0、nonown_new_windows_total=0、errors=[]；JSON/MD/check_status_numbers/命名 commit+push；
2. **多步序列**：≥**2/3 trials 全部 3 个 step strict 成功**（trial_strict = 3/3 steps；即至少 2 个 trial 的 3-step 序列全部 strict）；**step-level strict ≥8/9**；**restored ≥9/9**（每 step 无 own 新窗/无可见菜单/对话框/own 前台/pd_restore<0.05）；**pred_in_client 9/9**；
3. 报告每 trial/step 的 pred_xy/in_gt/rank/margin/logit/infer_seconds/menu_opened/pd_after/restore_attempts/pd_restore/失败原因；`File`/`View`/`Settings` 各 3 次；infer 时间只报告，不做 1/100 延迟主张；
4. 边界：NPP 仍第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明；本任务仅 3-step 可逆菜单序列，不覆盖 Replace All/全部 NPP 控件/通用 GUI）；M758 6 应用 23 目标、M767/M768 7 应用 28 目标、M771 partial、M773 773-ok 可逆多步磁盘闭环、v3.2 capstone 结果与边界原样保留；10¹⁰ 离线未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；无 1/100 live GUI 延迟主张；M776 未对 Qwen 重跑对照（8B≠10¹⁰）。
- **partial/negative**：任一判据未达 → 记 partial，不宣称多步菜单序列可用；按 §5 换路/降级（不盲目重复同配置；可调整序列/步数或转向其他 lever，如第 8 app 可行性预注册）；旧结果/边界不变。
- **若 `776-ok`**：新增 NPP 多步可逆菜单序列 live 证据（in-domain；0 训练/0 采集），记录步骤数/序列成功率与每步延迟；更新报告/GOAL/state/capstone addendum（v3.3 可选），按 §9.1 继续评估下一 lever（第 8 开源 app 可行性预注册/更长序列/其他任务族）。

## 3. 边界与预算
- M775 仅 docs/offline（0 训练/0 采集/0 live/桌面未触碰）；未修改旧结果 JSON/checkpoint/vocab80/M758/M767/M768/M771/M773/capstone v3.2；不触碰 GIMP/QGIS/用户文件/凭据/系统设置。
- NPP 仍第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明）；M758 6 应用 23 目标与 M768 7 应用 28 目标结果原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；不宣称 1/100 live GUI 延迟。
- 预算：今日 2026-12-31 train_runs_today=1、train_minutes_today=1.95（cap600）、collect_sessions_today=0（cap unlimited）、live_sessions_today=4（M767+M768+M771+M773）不变；M776 预计 1 live 会话 ~1–2min（3 trials×3 steps），0 训练/0 采集，needs_desktop=true。
