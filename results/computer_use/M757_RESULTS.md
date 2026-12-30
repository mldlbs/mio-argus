# M757 结果：新 SumatraPDF 专家 checkpoint 23 目标 guarded live 套件 v1 **partial（首次 23/23 目标达标；strict 68/69；operational 68/69；restored 68/69；1 项 restore 失败 + guard_violations=3/nonown_new=3 均为正确 `打印` 点击打开的系统打印对话框被 non-own snapshot guard 误判；0 训练/0 采集；1557.6s≈26.0min）**——新 M756 checkpoint 在 live `打印` 分支 **pred [46,42] in GT [30,26,28,26] 3/3 Sumatra**、旧 4 个 `打印` 目标 12/12 严格、所有 23 目标 ≥2/3 达标；**按预注册 757-ok 要求 guard=0/nonown=0，实际 guard 3/nonown 3 → 判定 partial（不事后放宽判据）；M749（22/23 目标、66/69 严格、restored 69/69、guard 0）仍为最终最佳完整结果**；下一步 M758 修正系统打印对话框预期处理 + restore 关闭验证后再 live（0 训练/0 采集）

> 日期：2026-12-30（M757 prep 后，状态 next_action = M757；运行开始 17:08:53 距 last_run 2026-12-30T16:40:48 = 28m05s ≥20min；桌面探测 OK；按预注册 `M757_PREREG.md` 执行）
> 成本：**0 训练 / 0 采集**（live guarded 1 次，1557.6s≈26.0min；今日 2026-12-30 train 1 run/4.42min cap600，collect 1 cap unlimited）；仅 own 进程/temp profile/temp PDF；无错误/无 window/foreground 失败；未触碰 explorer/GIMP/QGIS/用户文档。
> 证据：`experiments/computer_use/m757_new_sumatra_live_suite_v1_guarded.py` → `results/computer_use/m757_new_sumatra_live_suite_v1_guarded.json`；截图 `artifacts/computer_use/m5v/noncanvas_m672/m757_scratch/`；预注册 `results/paper/M757_PREREG.md`。

## 1. 路由/配置（执行与预注册一致）
- 7 个冻结 checkpoint（各 197,360 params，同一旧 vocab80）：6 旧模型 + **M756 `policy_gui_ground_m756_crop_v12_sumatra.pt`**；并集 **7×197,360=1,381,520 ≤10⁸**；0 训练。
- 固定目标词路由：`打印` → M756 `new_alone` 单模型（197,360）；`打开`、`媒体(M) Alt+M` → M687+M698 2 模型（394,720）；其余 20 目标 → 6 旧模型均值（1,184,160，不含新模型）；记录 `ensemble_branch`（new_m756_print_alone / 2model_open_media_m687_m698 / 6model_frozen_all）。
- 协议：6 应用 23 目标×3=69 trials；client-area 2px mask + 非自己新窗 snapshot guard + generic feedback + Esc/WM_CLOSE own windows + restore check + own cleanup；M752 稳健性（基线双截图稳定门、LO 60s 超时、ensure_fg 重试≤3）；post-click waits VLC1.2/LO2.0/Sumatra1.6s；restore waits M749；base_stability_tries 全 1、foreground_tries 全 1、errors []。

## 2. 结果（`m757_new_sumatra_live_suite_v1_guarded.json`）
| 应用 | 目标数 | 目标达标 | 严格成功 | operational | restored | 关键说明 |
|---|---:|---:|---:|---:|---:|---|
| VLC | 7 | 7/7 | **21/21** | 21/21 | 21/21 | 帮助 6 模型 3/3 [418,34] in GT；媒体 2 模型 3/3 等全部 3/3 |
| Writer | 4 | 4/4 | **12/12** | 12/12 | 12/12 | 含 `打印` 新分支 3/3 严格（infer 0.45s） |
| Calc | 5 | 5/5 | **15/15** | 15/15 | 15/15 | 含 `打印` 新分支 3/3 严格（infer 0.45–0.46s） |
| Impress | 2 | 2/2 | **6/6** | 6/6 | 6/6 | 含 `打印` 新分支 3/3 严格（infer 0.44–0.45s） |
| Draw | 3 | 3/3 | **9/9** | 9/9 | 9/9 | 含 `打印` 新分支 3/3 严格（infer 0.44–0.46s） |
| SumatraPDF | 2 | **2/2** | **5/6** | 5/6 | **5/6** | `打开` 2 模型 3/3 严格 [18,38] in GT；**`打印` 新分支 pred [46,42] in GT [30,26,28,26] 3/3 严格预测**，trial2/3 strict+restored（pd_r 0.00158/0.00253），**trial1 pd_after 2.18758 / pd_restore 2.33682 restored=False**；三 trial guard_violation=true 均因系统打印对话框 non-own 新窗 |
| **合计** | **23** | **23/23（100%）** | **68/69（98.55%）** | **68/69** | **68/69** | **pred_in_client 69/69，errors []，infer 0.43–3.06s median 2.68s**，时长 1557.6s≈26.0min（trial 9.73–36.09s）；**guard_violations=3，nonown_new_windows_total=3** |

- **判定**：`757-ok` 判据 = `ok_targets >= 23` 且 `total_ok >= 68` 且 `total_rs >= 68` 且 `guard_violations=0` 且 `nonown_total=0`。实际 ok_targets **23/23**（首次全部 23 目标达标）、strict **68/69**（≥68）、restored **68/69**（≥68），**但 guard_violations=3、nonown_new_windows_total=3 → partial**（不事后修改判据）；**M749 仍是最终最佳完整结果**（22/23 目标、66/69 严格、operational 66/69、restored 69/69、guard 0、nonown 0、infer median 2.95s）。
- **积极信号（诚实记录）**：M756 新 checkpoint live `打印` 分支：Sumatra `打印` **3/3 pred in GT**（[46,42]，logit 正确目标；infer 0.43–0.45s），旧 4 个 `打印` 目标（Writer/Calc/Impress/Draw）**12/12 严格成功**（各 3/3）；非 `打印` 20 目标保持完整（VLC/Writer/Calc/Impress/Draw 全 3/3）；总体 23/23 目标达标、68/69 strict/restored、infer median 2.68s（优于 M749 2.95s）。但 trial1 restore 与 guard 判据未过，不能宣称 757-ok。

## 3. Guard violation 诊断（系统打印对话框被 non-own guard 误判 + trial1 restore 未关闭）
- 正确点击 Sumatra `打印` 后，Windows 打开系统打印对话框（**非 Sumatra 自身 PID** 的新可见窗口）：
  - trial1：`{'hwnd': 51320220, 'title': 'SumatraPDF - 打印', 'class': 'ApplicationFrameWindow', 'pid': 9724}`（`pid 9724` 为 explorer/ApplicationFrame 宿主进程）；
  - trial2/3：`{'title': 'Windows 打印', 'class': 'Windows.UI.Core.CoreWindow', 'pid': 35012}`（`PrintDialog.exe`，`C:\Windows\SystemApps\Windows.PrintDialog_...`，create_time 17:34:32）。
- 这 3 个窗口是**正确 `打印` 点击的预期 OS 打印对话框**（不是误点 taskbar/安全中心/其他应用），但 M757 脚本的非自己新窗快照 guard 将任何非 own PID 新可见窗都判 `guard_violation=true` 并计入 nonown（3）；`new_windows`（仅 own pid）为空；`wins_after_esc` 0、`new_windows_after_close` 0 只查 own 窗口，未专项处理系统打印对话框。
- trial1 `restored=False` 原因：restore 截图时系统打印对话框仍可见（`pd_restore 2.33682`），Esc 未在 trial1 关闭该 ApplicationFrameWindow（trial2/3 Esc 关闭了 PrintDialog 窗，pd_r 0.00158/0.00253）。脚本随后 own 进程清理；当前可见窗口核对无 `打印/print/sumatra` 窗口；`PrintDialog.exe` pid 35012 仍作为无可见窗口的后台 UWP 进程存在（非 own PID/system app，未强杀；无桌面残留窗口）；无 Sumatra/soffice/vlc 残留进程；GIMP/QGIS/explorer 未触碰。
- **结论**：M757 失败不是新 checkpoint grounding 失败，而是 live 协议未把“正确打印点击触发的系统打印对话框”作为预期可关闭 side-effect 处理；下步需显式分类/关闭/验证并重跑（M758）。

## 4. 诚实边界
- **M749 仍为最终最佳完整结果**（22/23 目标、66/69 严格、restored 69/69、guard 0、nonown 0、infer median 2.95s）；M757 为 partial（23/23 目标、strict/restored 68/69、guard 3/nonown 3、infer median 2.68s），不替代 M749 主证据，不宣称 Sumatra `打印` 已 live 修复或 screenshot-only 通用 GUI 已解。
- 新 checkpoint 是 M755 定向数据训练的 in-domain 专家（**SumatraPDF 不再作为显式 holdout**），非 held-out 泛化证明；10¹⁰ 本地不可用/离线未测 boundary 不变；其余 20 非 `打印` 目标路由保持 M749 原样（本套件已复验 68/69 全目标除 Sumatra print trial1 restore 外全成功）。
- 0 训练/0 采集；仅 live guarded；未修改旧结果 JSON/MD；未删除用户数据；系统 PrintDialog 后台进程未强杀（无可见窗口；后续清理核对）。

## 5. 下一步（M758：预注册后重跑 23 目标 guarded live；0 训练/0 采集；先修协议不改模型）
- **M758 预注册方案（下一轮先写 `M758_PREREG.md` 再执行）**：
  1. 同 M757 路由/7 checkpoint 并集 1,381,520 ≤10⁸ / 0 训练/0 采集/同 M749+M752 稳健性/wait；
  2. **预期系统打印对话框处理**：仅当目标词 == `打印` 时，点击后检测到的“新可见窗口”若满足 `class in {ApplicationFrameWindow, Windows.UI.Core.CoreWindow, #32770}` 且标题含 `打印`/`Print`/`SumatraPDF`（或 PID 名 `PrintDialog.exe`）则归类为 `expected_print_dialogs`（记录 hwnd/title/class/pid），**不计入 guard/nonown 违规**；对其显式 `PostMessage(WM_CLOSE)`/Esc/Alt+F4 关闭并等待；任何其它非自己新窗仍严格计入 `guard_violations`/`nonown_other`（不得放宽安全护栏）；若点击后出现非预期窗口/安全窗/其它应用窗仍立即判 guard violation；
  3. **restore 验证**：restore 前必须确认所有 own 新窗 + 预期系统打印对话框均已不可见（按窗口/标题再检查，必要时循环关闭/重试等待 ≥1.2–2.0s）；恢复条件 = 无 own 新窗 + 无预期打印对话框 + `pd_restore<0.05`；记录 `expected_print_dialogs` / `closed_expected_print_dialogs` / `restore_attempts`；其余协议不变；
  4. 判据 `758-ok` = **23/23 目标 ≥2/3 严格、strict ≥68/69、restored ≥68/69、guard_violations=0、nonown_other=0**（expect 69/69 strict/restored，预期系统打印对话框 3 次均已记录并关闭/桌面恢复；若 758-ok 成新最佳：更新 capstone addendum 确认新最佳（23/23 目标、strict/restored、guard0、infer）、保留 M749 历史结果、更新诚实边界；若仍 partial 保持 M749 主结果并诊断，不盲目重复；同一动作连续失败 3 次按 §5 换路）；
  5. 预算：0 训练/0 采集；预计 ~26min live；今日 train 1/4.42min、collect 1；desktop=True；own 进程/temp 清理；不触碰 explorer/GIMP/QGIS；10¹⁰ 离线 boundary 不变。

## 6. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M757 新 Sumatra 专家 23 目标 guarded live 套件 v1 **partial（23/23 目标达标，strict 68/69，operational 68/69，restored 68/69，guard 3/nonown 3，infer median 2.68s，1557.6s，0 训练/0 采集）**：新 M756 模型 live 打印分支 Sumatra pred [46,42] in GT 3/3、旧打印 4 目标 12/12 严格、23 目标全部 ≥2/3；但正确打印点击触发系统打印对话框（trial1 ApplicationFrameWindow 'SumatraPDF - 打印' pid9724；trial2/3 PrintDialog.exe 'Windows 打印' pid35012）被 non-own guard 误判 3 次且 trial1 restore 未关闭 pd_r2.33682 → 按预注册 guard0/nonown0 未达判 partial，M749 仍最终最佳完整结果；下一步 M758 预注册系统打印对话框预期分类/关闭/restore 验证后重跑（0 训练/0 采集）；M749 主结果不变 |
