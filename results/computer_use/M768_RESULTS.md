# M768 结果：7 应用 28 目标 guarded live 合并套件（旧 6 应用 23 目标 M758 路线原样 + Notepad++ 5 可逆菜单 M767 分支）**768-ok（合计 28/28 目标达标；strict 84/84=100%；operational 84/84；restored 84/84=100%；pred_in_client 84/84；pred_in_gt 84/84；guard 0；nonown_other 0；errors []；expected_print_dialogs 3 记录/关闭/visible_after=0；合并 1,570,108 params≤10⁸；0 训练/0 采集；1 次 live 1620.1s≈27.0min）**

> 日期：2026-12-31（M767 767-ok 后，状态 next_action=M768；运行开始 01:11:11 距 last_run 2026-12-31T00:46:06 = 25m05s ≥20min；桌面探测 OK 2560×1440；无已有用户 app 进程；按 `M768_PREREG.md` 执行；旧 6 应用分支 + NPP 分支串联在 1 次 live 会话内完成；0 训练/0 采集）
> 成本：**0 训练 / 0 采集**；1 次 guarded live 会话 1620.1s≈27.0min（84 trials）；今日 2026-12-31 预算：train_runs_today=1 / train_minutes_today=1.95（cap600）、collect_sessions_today=0（cap unlimited）、live_sessions_today=2（M767 1 + M768 1）；仅 own 进程/temp profile/temp doc/temp PDF；未触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置；无设置保存/无文件修改/无危险菜单命令（旧分支仅目标点击 + Esc/own WM_CLOSE 恢复；NPP 分支仅菜单栏目标点击 + Esc 关闭）。
> 证据：`experiments/computer_use/m768_7app_28target_live_suite_guarded.py`（py_compile + `--dry-run` 通过后后台运行，exit 0）→ `results/computer_use/m768_7app_28target_live_suite_guarded.json`；分支中间结果 `artifacts/computer_use/m5v/noncanvas_m672/m768_scratch/m758_old_branch.json` / `m767_npp_branch.json`；截图 185 文件在 `artifacts/computer_use/m5v/noncanvas_m672/m768_scratch/`；预注册 `results/paper/M768_PREREG.md`。

## 1. 路由/模型/协议（0 训练/不微调；两分支原样）
- **旧 6 应用 23 目标分支（M758 路线原样）**：7 冻结 checkpoint 并集 **1,381,520 params≤10⁸**（6 旧模型 + M756 `policy_gui_ground_m756_crop_v12_sumatra.pt`；各 197,360 params，旧 vocab80 一致断言）；路由 `打印`→M756 new_alone 197,360；`打开`/`媒体(M) Alt+M`→M687+M698 2 模型 394,720；其余 20→6 冻结模型均值 1,184,160；M758 协议原样（6 应用 23 目标×3=69 trials；client-area 2px mask + generic feedback + Esc/WM_CLOSE own windows + restore check + own cleanup；M752 稳健性基线双截图稳定门 max5/0.6s/pd≤0.01、LO 60s 超时、ensure_fg≤3；post-click waits VLC1.2/LO2.0/Sumatra1.6；restore waits 原样；仅 target==`打印` 的预期系统打印对话框分类/关闭/restore 验证，其它非 own 新窗严格 guard）。
- **Notepad++ 5 目标分支（M767 协议原样）**：单模型 `policy_gui_ground_m765_npp_v2.pt`（V_task=12，`GuiGroundV5(12)` = **188,588 params≤10⁸**；split=fresh；0 训练/不微调）；目标 `File/Edit/Search/View/Settings` ×3=15 trials；仅 own NPP `-multiInst -nosession` + 1 个新自建 ASCII 临时文档 `m768_live_doc.txt`；每 trial 独立启动/最大化/前台校验/基线双截图稳定门→screenshot-only sliding raw_max（M749/M736/M754 stride128×96 cell4px 512×288，NPP mask `[2,0,2558,1390]` 含菜单栏；UIA 仅安全/菜单打开验证不选点）→点击预测点→1.2s 验证菜单打开→Esc 关闭→restore 循环≤3（无 own 新窗/无可见菜单/对话框/own NPP 前台/pd_restore<0.05）→own kill_tree；GT 菜单栏 rect（仅评分）：File[0,23,33,19]/Edit[33,23,36,19]/Search[69,23,53,19]/View[122,23,41,19]/Settings[302,23,60,19]。
- **合并模型**：1,381,520 + 188,588 = **1,570,108 params≤10⁸**（8 个冻结 checkpoint；0 训练/0 采集）；两分支独立推理/独立 guard/独立恢复；先旧 6 应用 69 trials 再 NPP 15 trials；总计 28 目标×3=**84 trials**。

## 2. 结果（`m768_7app_28target_live_suite_guarded.json`）
| 应用 | 目标数 | 目标达标（≥2/3 strict） | strict | operational | restored | 说明 |
|---|---:|---:|---:|---:|---:|---|
| VLC | 7 | **7/7** | **21/21** | 21/21 | 21/21 | 帮助/媒体/视图/工具/播放/播放列表/字幕 全部 3/3 |
| Writer | 4 | **4/4** | **12/12** | 12/12 | 12/12 | 直接导出 PDF/查找与替换/打印/拼写 3/3 |
| Calc | 5 | **5/5** | **15/15** | 15/15 | 15/15 | 查找与替换/打印/拼写/直接导出 PDF/打印预览 3/3 |
| Impress | 2 | **2/2** | **6/6** | 6/6 | 6/6 | 直接导出 PDF/打印 3/3 |
| Draw | 3 | **3/3** | **9/9** | 9/9 | 9/9 | 直接导出 PDF/打印/图像 3/3 |
| SumatraPDF | 2 | **2/2** | **6/6** | 6/6 | 6/6 | 打开 pred[18,38] 3/3；打印 pred[46,42] 3/3；expected_print_dialogs 3 记录/关闭/visible_after=0 |
| **Notepad++** | **5** | **5/5** | **15/15** | 15/15 | 15/15 | File[18,34]/Edit[50,38]/Search[102,34]/View[146,38]/Settings[330,34] 各 3/3 |
| **合计** | **28** | **28/28（100%）** | **84/84（100%）** | **84/84** | **84/84（100%）** | **pred_in_client 84/84，pred_in_gt 84/84，guard_violations=0，nonown_new_windows_total=0，errors=[]，expected_print_dialogs_total=3/visible_after=0，cleanup_ok=true** |

- **分支结果**：
  - **旧 6 应用分支**：verdict `758-ok`（与 M758 原协议一致）：targets≥2/3 **23/23**、strict **69/69**、operational **69/69**、restored **69/69**、guard0、nonown0、expected_print_dialogs **3**（Sumatra `打印` 3 trials 均记录/关闭、`expected_print_dialogs_visible_after=0`、pd_restore 0.00260/0.00025/0.00191）；耗时 **1485.4s**（≈24.76min）；infer median **2.3s**（0.38–2.63s；6 模型分支较慢）；base/foreground tries 记录正常。
  - **Notepad++ 分支**：verdict `767-ok`：targets≥2/3 **5/5**、strict **15/15**、operational **15/15**、restored **15/15**、pred_in_client **15/15**、guard0/nonown0/errors[]、cleanup_ok=true（固定后的 M767 脚本已正常记录 base_stability_tries/foreground_tries）；耗时 **134.0s**；infer median **0.39s**（0.38–0.40s）；pd_restore 0.00171–0.00378，restore_attempts 全 1；pred 同 M767：File[18,34]/Edit[50,38]/Search[102,34]/View[146,38]/Settings[330,34] 各 3/3。
- **判据 `768-ok` 全部通过**：gate M767 767-ok=true；M768_PREREG exists=true；one_live_session=true；no_training_no_collection=true；trials_completed_84=true；total_targets_ge_27_of_28=true（28/28）；strict_total_ge_82_of_84=true（84/84）；restored_total_ge_82_of_84=true（84/84）；pred_in_client_eq_84=true；npp_branch_no_regression=true（5/5、15/15、15/15）；old_6app_branch_maintained=true（23/23、69/69、69/69）；expected_print_dialogs_no_visible_residual=true（3 记录、visible_after=0）；guard_violations_zero=true；nonown_new_windows_zero=true；cleanup_ok=true；errors_empty=true。
- **清理/护栏**：wrapper 检查 leftover_app_processes=[]、nonown_new_windows_after_both=[]、wrapper_cleanup_ok=true；无可见 VLC/LO/SumatraPDF/Notepad++ 窗口（visible_app_windows=[]）、无相关 app 进程；NPP 15 pid 全 kill_tree、temp doc 删除；旧分支 own profiles/temp PDF 清理；185 scratch 截图/中间文件（gitignored artifacts）；0 采集/0 live 训练；无可见残留。
- **诚实边界**：NPP 仍第 7 个开源 app **in-domain** 专家路线（非 held-out 泛化证明；仅 5 个可逆菜单目标；离线 Tools 52.5%/Find Next 0/4/Close 0/4 弱项仍在，不宣称 NPP 全部控件可用）；M758 6 应用 23 目标原结果/路线保留（旧分支本次原样复现 758-ok，M758 仍为历史独立结果）；M749 历史保留；10¹⁰ 本地不可用/离线未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；infer 时间仅报告（旧分支 median 2.3s、NPP median 0.39s），不做 1/100 延迟主张。

## 3. 下一步（M769：capstone v3.1 文档收口；0 训练/0 采集/0 live）
- 更新 `results/paper/H_PRIME_CAPSTONE_20261230.md`（或 v3.1 addendum）与 GOAL/report/M486/state，纳入 **7 应用 28 目标 768-ok** 合并结果：8 冻结 checkpoint 并集 **1,570,108 params≤10⁸**（旧 6 应用 7 模型 1,381,520 + NPP 单模型 188,588），28/28 目标、84/84 strict/operational/restored/pred_in_client、guard0/nonown0、expected print dialogs 3 记录/关闭、0 训练/0 采集、live 27.0min；明确边界：NPP in-domain 第 7 应用非 held-out、仅 5 可逆菜单、Tools/Find Next/Close 离线弱项、10¹⁰ 本地不可用/离线未测、screenshot-only 通用 GUI 未解、无 1/100 延迟主张；保留旧 M758/M749 历史；之后路线由 §9.1 目标闸门决定（应用数已从 6 到 7；广义 H'/10¹⁰ parity/通用 GUI 仍未解；可继续新开源 app/多步任务/环境反馈语义扩展等）。
- 预算：今日 2026-12-31 train 1/1.95min（cap600）、collect 0、live 2；M769 docs only 0/0/0。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-31 | v1.0 | M768 7 应用 28 目标 guarded live **768-ok**：旧 6 应用 M758 路线原样 23/23 目标、69/69 strict/op/restored、print dialogs 3/visible_after 0、1485.4s；NPP M767 分支原样 5/5 目标、15/15 strict/op/restored/pred_in_client、134.0s；合计 28/28 目标、84/84 strict/op/restored/pred_in_client/pred_in_gt、guard0/nonown0/errors[]、cleanup_ok；合并 1,570,108 params≤10⁸；0 训练/0 采集；1 live 会话 1620.1s≈27.0min；185 scratch 文件、无 app 进程/可见窗口残留；M758/M749 历史保留；NPP in-domain 非 held-out、仅 5 可逆菜单、Tools/Find Next/Close 弱项与 10¹⁰ 离线 boundary 如实记录；下一步 M769 capstone v3.1 文档收口（0 训练/0 采集/0 live） |
