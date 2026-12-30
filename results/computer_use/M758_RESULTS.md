# M758 结果：23 目标 guarded live 套件 v2（预期系统打印对话框分类/关闭/restore 验证）**758-ok（新最佳完整结果：23/23 目标；strict 69/69=100%；operational 69/69；restored 69/69=100%；guard 0；nonown_other 0；expected_print_dialogs=3 全部记录/关闭/无可见残留；infer 0.38–2.50s median 2.29s；1479.2s≈24.65min；0 训练/0 采集）**——7 冻结 checkpoint 并集 1,381,520 ≤10⁸；路由 `打印`→M756 new_alone 197,360、`打开`/`媒体`→M687+M698 394,720、其余 20→6 冻结模型 1,184,160；新模型 live 5 个 `打印` 目标 15/15 严格（Sumatra pred [46,42] in GT 3/3；旧 4 应用 12/12）；M749 保留为历史 22/23 完整结果；**SumatraPDF 已显式不再 holdout（targeted in-domain，非 held-out 泛化证明）**；下一步 M759 capstone v3.0 文档收口（0 训练/0 采集/0 live）

> 日期：2026-12-30（M758 prep 后，状态 next_action = M758；运行开始 18:08:53 距 last_run 2026-12-30T17:41:12 = 27m41s ≥20min；桌面探测 OK；按预注册 `M758_PREREG.md` 执行）
> 成本：**0 训练 / 0 采集**（live guarded 1 次，1479.2s≈24.65min；今日 2026-12-30 train 1 run/4.42min cap600，collect 1 cap unlimited）；仅 own 进程/temp profile/temp PDF；errors []、base_stability_tries/foreground_tries 全 1；未触碰 explorer/GIMP/QGIS/用户文档。
> 证据：`experiments/computer_use/m758_new_sumatra_live_suite_v2_guarded.py` → `results/computer_use/m758_new_sumatra_live_suite_v2_guarded.json`；截图 `artifacts/computer_use/m5v/noncanvas_m672/m758_scratch/`；预注册 `results/paper/M758_PREREG.md`。

## 1. 路由/配置（与 M757 相同 + 预期系统打印对话框处理）
- 7 冻结 checkpoint（各 197,360 params，同一旧 vocab80）：6 旧模型 + **M756 `policy_gui_ground_m756_crop_v12_sumatra.pt`**；并集 **7×197,360=1,381,520 ≤10⁸**；0 训练。
- 固定目标词路由：`打印` → M756 `new_alone` 单模型（197,360）；`打开`、`媒体(M) Alt+M` → M687+M698 2 模型（394,720）；其余 20 目标 → 6 旧冻结模型均值（1,184,160，不含新模型）。
- 协议：6 应用 23 目标×3=69 trials；client-area 2px mask + generic feedback + Esc/WM_CLOSE own windows + restore check + own cleanup；M752 稳健性（基线双截图稳定门 max5/0.6s/pd<=0.01、LO 60s 超时、ensure_fg 重试≤3）；post-click waits VLC1.2/LO2.0/Sumatra1.6；restore waits M749（VLC Esc0.6/neutral1.2；LO 0.8/1.2/0.8；Sumatra 0.8/1.2/0.8）。
- **M758 协议修正**：仅当目标词 == `打印` 时，点击后新可见非 own 窗口若标题含 `打印`/`Print`/`SumatraPDF` 且 class ∈ {`ApplicationFrameWindow`,`Windows.UI.Core.CoreWindow`,`#32770`} 或进程名 `PrintDialog.exe` → `expected_print_dialogs`（记录 hwnd/title/class/pid/process/match；不计 guard/nonown_other）；Esc 后仍可见则 WM_CLOSE/Alt+F4 最多 3 轮关闭；restore 循环≤3 attempts 要求无 own 新窗 + 无可见 expected 打印对话框 + `pd_restore<0.05`；任何其它非自己新窗仍严格 guard_violation/nonown_other。

## 2. 结果（`m758_new_sumatra_live_suite_v2_guarded.json`）
| 应用 | 目标数 | 目标达标 | 严格成功 | operational | restored | 关键说明 |
|---|---:|---:|---:|---:|---:|---|
| VLC | 7 | 7/7 | **21/21** | 21/21 | 21/21 | 帮助 6 模型 3/3；媒体 2 模型 3/3；全部 3/3 |
| Writer | 4 | 4/4 | **12/12** | 12/12 | 12/12 | 含 `打印` 新分支 3/3 严格（infer 0.38–0.41s） |
| Calc | 5 | 5/5 | **15/15** | 15/15 | 15/15 | 含 `打印` 新分支 3/3 严格（infer 0.38–0.39s） |
| Impress | 2 | 2/2 | **6/6** | 6/6 | 6/6 | 含 `打印` 新分支 3/3 严格（infer 0.39–0.40s） |
| Draw | 3 | 3/3 | **9/9** | 9/9 | 9/9 | 含 `打印` 新分支 3/3 严格（infer 0.39s） |
| SumatraPDF | 2 | **2/2** | **6/6** | 6/6 | **6/6** | `打开` 2 模型 3/3 严格 [18,38] in GT [2,26,28,26] pd_r 0.00123/0.00027/0.00073；**`打印` 新分支 pred [46,42] in GT [30,26,28,26] 3/3 严格（infer 0.38–0.39s）**，pd_after 2.33615/2.33605/2.33564，**pd_restore 0.00052/0.00113/0.00103**，restored 3/3；expected_print_dialogs [1,1,1] 全部记录并关闭（Esc 关闭，restore_attempts 全 1） |
| **合计** | **23** | **23/23（100%）** | **69/69（100%）** | **69/69** | **69/69（100%）** | **pred_in_client 69/69，errors []，guard_violations=0，nonown_new_windows_total=0（nonown_other），expected_print_dialogs_total=3，infer 0.38–2.50s median 2.29s，时长 1479.2s≈24.65min（trial 9.17–35.09s）** |

- **判定**：`758-ok` 判据全部达成——`ok_targets=23/23`、`total_ok=69/69`、`total_rs=69/69`、`guard_violations=0`、`nonown_total=0`；expected_print_dialogs 3 次全部记录并关闭/无可见残留；0 训练/0 采集；JSON/MD/`check_status_numbers`/commit/push 待收口。
- **新最佳完整结果**：M758（23/23 目标、strict 69/69=100%、operational 69/69、restored 69/69=100%、guard 0、nonown 0、infer 0.38–2.50s median 2.29s、1479.2s）超过 M749 历史最佳（22/23 目标、66/69 严格、operational 66/69、restored 69/69、guard 0、infer median 2.95s、1478.1s）；**M749 保留为历史 22/23 完整结果**。
- **新 M756 模型 live `打印` 分支**：全部 5 个 `打印` 目标（Writer/Calc/Impress/Draw/SumatraPDF）**15/15 严格**；Sumatra `打印` pred [46,42] in GT [30,26,28,26] 3/3（offline 预测 [46,42] 在 live 复现；logit 正确目标）；旧 4 应用 `打印` 12/12 严格；新模型 infer 0.38–0.41s/步（M749 2 模型打印分支 ~0.97–1.05s；M757 新模型 ~0.43–0.46s），不仅修复严格率也降低延迟；整体 infer median 2.29s（M749 2.95s）。
- **预期系统打印对话框处理复核**：3 次 Sumatra `打印` 每次记录 1 个 `expected_print_dialogs`：`{'title':'SumatraPDF - 打印','class':'ApplicationFrameWindow','pid':9724,'process':'explorer.exe','match':{'title_ok':true,'class_ok':true,'pid_ok':false}}`；记录后 `Esc` 已关闭（`closed_expected_print_dialogs` round 0 `already_closed`；`close_attempts` round 0 `already_closed`），`expected_print_dialogs_remaining_after_close=[]`、`expected_print_dialogs_visible_after=0`、`restore_attempts=1`、`guard_violation=false`、`nonown_other_after_click=[]`、`nonown_new_windows=[]`；`pd_restore` 0.00052/0.00113/0.00103。其它 66 trials `expected_print_dialogs` 0，guard 全部 false。
- **清理/安全**：运行后可见 `打印/print/sumatra` 窗口为空；无 own Sumatra/soffice/vlc 进程残留；GIMP/QGIS/explorer 未触碰；`PrintDialog.exe` pid 35012（M757 遗留后台 UWP，无可见窗口）仍存活但非 own PID/system app 未强杀；无窗口残留/无隐私采集；仅 own 进程/temp profile/temp PDF 清理。

## 3. 诚实边界（更新）
- **SumatraPDF 不再作为显式 holdout**：M755/M756 定向数据训练使新 checkpoint 为 in-domain/targeted expert；M758 69/69 是该 in-domain 6 应用 23 目标旧 vocab80 套件的新最佳完整 live 结果，**不是 held-out 泛化证明**。旧 M687/M698/M749 held-out 口径结果（含 Sumatra `打印` 0/3 strict 边界）仍作为历史证据保留。
- SumatraPDF `打印` 严格边界已通过 M756 新 checkpoint live 修复（M757 pred GT 3/3 但 restore/guard partial；M758 3/3 strict+restored+expected print dialog 记录/关闭/guard0）；generic feedback 语义盲区仍存在（strict 成功依赖离线 GT/task oracle；operational/可恢复 ≠ 语义严格成功）；Impress `拼写` side-effect 边界仍排除；任务仍为 6 应用/23 目标旧中文 vocab80 静态/菜单目标、固定目标词路由（非学习路由器）；**不宣称 screenshot-only 通用 GUI 已解**。
- 10¹⁰ 本地不可用/离线未测 boundary 不变；不宣称 live GUI 成本 1/100（本次完整套件 infer median 2.29s vs 本地 Qwen 1600×900 3.61s ≈1.58× 中位；`打印` 分支 0.38–0.41s ≈8.8–9.5× 快但为分支级；历史 M4 synthetic ~1/112 独立；参数/存储精确比例在 M759 capstone 更新表述）；0 训练/0 采集；未修改旧结果 JSON/MD（除文档/状态汇总）。
- 运行后仅 M758 新结果；所有旧结果保留；未删除用户数据；未强杀系统进程。

## 4. 下一步（M759：capstone v3.0 文档收口，docs-only，0 训练/0 采集/0 live）
- **M759（下一轮可于防抖动窗口内做文档）**：更新 `results/paper/H_PRIME_CAPSTONE_20261230.md` v3.0（或 M758 addendum）——确认 **M758 新最佳完整结果**（7 checkpoint 并集 1,381,520≤10⁸；路由 `打印`→M756 197,360、`打开`/`媒体`→M687+M698 394,720、其余 20→6 冻结 1,184,160；23/23 目标、strict/operational/restored 69/69、guard0 nonown0、expected_print_dialogs 3 记录/关闭、infer median 2.29s、1479.2s；0 训练/0 采集），记录 M749 历史 22/23 结果、M755–M758 数据/训练/live 证据链、M757 partial→M758 协议修正、SumatraPDF 不再 holdout 口径、旧 Sumatra 打印边界历史、Qwen 8B 公平对照（同 63 图/21 目标 6/63 vs M740 60/63；M758 新套件不重跑 Qwen，诚实注明）、精确参数/存储/延迟/成本诚实边界、10¹⁰ 离线未测 boundary、generic feedback 语义盲区/Impress 拼写/旧 vocab80 范围、安全/清理记录（M735、M757 PrintDialog 遗留后台无可见窗口、M758 预期打印对话框处理）；同步 GOAL v3.176/report v3.203/M486/state v1019；不新增实验/训练/采集/live；check_status_numbers + named commit/push。之后 H' 广义目标（10¹⁰ parity + 通用 GUI）仍未证明，10¹⁰ 本地不可用/离线 boundary 未测；继续寻找新 lever/路线（如更多应用/任务泛化、语义反馈等）需按 §5/§9.1 新预注册，不重复已停路线。
- 预算：M758 0 训练/0 采集；今日 2026-12-30 train 1 run/4.42min（cap600）、collect 1；M759 0 训练/0 采集/0 live，docs-only。

## 5. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M758 23 目标 guarded live 套件 v2 **758-ok 新最佳完整结果（23/23 目标、strict 69/69=100%、op 69/69、restored 69/69=100%、guard0、nonown0、expected_print_dialogs 3 记录/关闭、infer 0.38–2.50s median 2.29s、1479.2s、0 训练/0 采集）**：7 checkpoint 并集 1,381,520≤10⁸；打印→M756 new_alone、打开/媒体→M687+M698、其余20→6冻结；新模型打印分支 5 目标 15/15 严格（Sumatra pred [46,42] in GT 3/3；旧4应用12/12）；trial1 restore 修复 pd_r 0.00052–0.00113；M749 保留历史 22/23；Sumatra 不再显式 holdout；M757→M758 协议修正（预期系统打印对话框记录/关闭/restore 验证）；无可见窗口/own 进程残留；下一步 M759 capstone v3.0 文档收口（0 训练/0 采集/0 live） |
