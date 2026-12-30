# M758 预注册（23 目标 guarded live 套件 v2：预期系统打印对话框分类/显式关闭/restore 验证；同 M757 路由/7 checkpoint；0 训练/0 采集）

> 日期：2026-12-30（M757 partial 后，状态 next_action = M758；**本轮运行开始 17:38:51 距 last_run 2026-12-30T17:37:46 = 1m05s <20min → 防抖动窗口：本轮只做预注册 + 脚本 + state prep，不启动 live/训练/采集；M758 live 留待下一轮（距 prep last_run ≥20min）**）
> 背景：M757 首次 23/23 目标达标、strict 68/69、restored 68/69，新 M756 模型 live `打印` 分支 Sumatra pred [46,42] in GT 3/3 + 旧打印 12/12 严格；但正确点击 Sumatra `打印` 打开 Windows 系统打印对话框被 non-own 新窗 guard 判 guard_violations=3/nonown_new=3，且 trial1 `SumatraPDF - 打印` ApplicationFrameWindow (pid 9724) Esc 未关闭导致 restore 截图 pd_restore 2.33682 restored=False → 按预注册判 partial，M749 仍最终最佳完整结果。M758 只修协议（预期系统打印对话框分类/显式关闭/restore 验证），不改模型/路由/判据阈值，不事后放宽安全护栏。

## 1. 要产出的命名文件
- `results/paper/M758_PREREG.md`（本预注册）
- `experiments/computer_use/m758_new_sumatra_live_suite_v2_guarded.py`（live 脚本；本轮仅生成 + py_compile，不运行）
- 运行后：`results/computer_use/m758_new_sumatra_live_suite_v2_guarded.json` / `M758_RESULTS.md` / `artifacts/computer_use/m5v/noncanvas_m672/m758_scratch/` 截图
- 更新：`GOAL_MILESTONES.md`（v3.175）、`M5_REAL_GUI_REPORT.md`（v3.202）、`M486_CLAIM_GAP_ANALYSIS.md`、`H_PRIME_CAPSTONE_20261230.md`（若 758-ok 成新最佳则 addendum）、`AUTONOMY_STATE.json`（本轮 prep v1017；live 后 v1018）
- 预算：0 训练/0 采集；M758 live ~25–27min；今日 2026-12-30 train 1 run/4.42min (cap600)、collect 1。

## 2. 路由/模型/协议（与 M757 相同，仅修预期打印对话框处理）
- **7 冻结 checkpoint 并集**：6 旧模型 + M756 `policy_gui_ground_m756_crop_v12_sumatra.pt`（各 197,360 params，旧 vocab80，断言 7 个 vocab 一致；并集 **7×197,360=1,381,520 ≤10⁸**；0 训练）。
- **目标词路由**：`打印` → M756 `new_alone` 单模型（197,360）；`打开`、`媒体(M) Alt+M` → M687+M698 2 模型（394,720）；其余 20 目标 → 6 旧冻结模型均值（1,184,160，不含新模型）；记录 `ensemble_branch`。
- **基本协议**：6 应用 23 目标×3=69 trials；client-area 2px mask + generic feedback + Esc/WM_CLOSE own windows + restore check + own cleanup；M752 稳健性（基线双截图稳定门 max5/0.6s/pd<=0.01、LO 60s、ensure_fg 重试≤3）；post-click waits VLC1.2/LO2.0/Sumatra1.6；restore waits M749（VLC Esc0.6/neutral1.2；LO Esc0.8/close1.2/neutral0.8；Sumatra Esc0.8/close1.2/neutral0.8）；不触碰 explorer/GIMP/QGIS/用户文档。
- **M758 协议修正（仅针对正确 `打印` 点击的预期系统打印对话框）**：
  1. **分类**：点击后等待 1.6s，取 `before_wins` 之后新可见顶层窗口（非 own PID）；**仅当 target == `打印`** 且 `title` 含 `打印`/`Print`/`SumatraPDF` 且（`class ∈ {ApplicationFrameWindow, Windows.UI.Core.CoreWindow, #32770}` 或进程名 `PrintDialog.exe`）→ 归类为 `expected_print_dialogs`（记录 hwnd/title/class/pid/process；**不计入 guard_violation/nonown_other**）。trial1 `SumatraPDF - 打印`/ApplicationFrameWindow 与 trial2/3 `Windows 打印`/CoreWindow/PrintDialog.exe 均预期匹配。
  2. **显式关闭**：先 `Esc` 等待 0.8s；对仍可见的 `expected_print_dialogs` 逐个 `PostMessage(hwnd, WM_CLOSE)` 并等待 0.6s（最多 3 轮；若仍可见且该 hwnd 为当前前景窗，则 `Alt+F4` 后再 WM_CLOSE，记录每轮 method/closed）；记录 `closed_expected_print_dialogs` 与尝试次数；own 新窗关闭仍按原逻辑（Esc + own WM_CLOSE）；非 Expected 的 non-own 新窗仍按原 guard 处理（其中仅标题含 `安全`/`Security` 的仍 WM_CLOSE 清理；其它不主动关闭，标 guard_violation）。
  3. **Restore 验证（最多 3 attempts）**：每 attempt 等待/移动中性、若 expected 对话框仍可见先尝试关闭；成功条件 = 无 own 新窗（`M724.new_windows` 0）**且无可见 expected_print_dialogs** 且 `pd_restore<0.05`；记录 `restore_attempts`、`pd_restore`、`restored`；若 expected 对话框未关闭导致失败记录 `print_dialog_close_failed`/restore_fail_reason（不记 guard violation）。
  4. **总体统计**：`nonown_new_windows_total` 仅统计 nonown_other（预期打印对话框单独 `expected_print_dialogs_total` 计数）；`guard_violations` 仅统计真正非预期非自己新窗/越界点击；verdict `758-ok` = `ok_targets >= 23` 且 `total_ok >= 68` 且 `total_rs >= 68` 且 `guard_violations == 0` 且 `nonown_total == 0`；meta 记录 `expected_print_dialogs_total`、`expected_print_dialogs_note`、`state_version_before=1017`、ensemble_params=1,381,520、路由/waits/robustness。

## 3. 判据
- **758-ok（新最佳完整结果）**：桌面探测通过；69 trials 完成；0 训练/0 采集；**23/23 目标 ≥2/3 严格、strict ≥68/69、restored ≥68/69、guard_violations=0、nonown_new_windows_total=0 (nonown_other)**；预期系统打印对话框 3 次均记录并关闭/桌面恢复（`expected_print_dialogs_total` 记录，无残留可见窗口）；own 进程/temp 清理；JSON/MD/check_status_numbers 通过；命名 commit/push unpushed0。若 758-ok 成新最佳：更新 capstone addendum（确认 23/23 目标/strict/restored/guard0/infer，保留 M749 历史结果，更新诚实边界：SumatraPDF 不再 holdout、targeted in-domain、10¹⁰ 离线未测、screenshot-only 通用 GUI 未解）。
- **partial（未达 758-ok）**：桌面不可用/任何真正 guard/nonown_other>0/目标<23/strict<68/restored<68/预期打印对话框未关闭或未记录 → 记录 partial，**保持 M749 为最终最佳完整结果**，不宣称 Sumatra `打印` 已修复；诊断失败原因，不盲目重复相同配置（同动作连续失败 3 次按 §5 换路/降级）；若 758-ok 达成则新 checkpoint 路线成为新最佳完整结果。
- **本轮（prep）成功判据**：M758_PREREG.md + M758 脚本生成、py_compile 通过；验证路由/7 checkpoint/预期打印对话框分类/关闭/restore 判据/verdict 758-ok/state_version_before 1017；未启动 live/训练/采集；state prep v1017 last_run 更新、预算保持 train 1/4.42min collect 1；命名 commit/push，unpushed=0。**不把 prep 当作 live 结果。**

## 4. 边界
- 仅 live guarded 评估（0 训练/0 采集）；桌面探测通过才运行；不触碰 explorer/GIMP/QGIS/用户已有窗口/文件/凭据；不修改旧结果 JSON/MD；不删除用户数据；系统打印对话框只在 target==`打印` 且匹配标题/class/PrintDialog.exe 时归类，其它非自己新窗严格 guard；不 kill 系统进程（只关闭匹配的打印对话框 hwnd；PrintDialog 后台无可见窗口不强杀）。
- SumatraPDF 不再显式 holdout（M755/M756 targeted in-domain），不是 held-out 泛化证明；10¹⁰ 本地不可用/离线未测 boundary 不变；M749 在 758-ok 前仍为最终最佳完整结果；不宣称 screenshot-only 通用 GUI 已解。
