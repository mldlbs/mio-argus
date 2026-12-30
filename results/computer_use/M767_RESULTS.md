# M767 结果：Notepad++ screenshot-only guarded live 套件（5 可逆菜单 ×3=15 trials）**767-ok（strict 15/15=100%；restored 15/15=100%；operational 15/15；pred_in_client 15/15；targets≥2/3 5/5；guard 0；nonown_other 0；errors []；infer 0.38–0.62s median 0.39s；134.8s≈2.25min；0 训练/0 采集）**——单模型 M765 recipe v2 checkpoint 188,588 params≤10⁸；仅 own NPP + own temp doc；15 个 own pid 全清理/temp 删除/无可见 NPP 残留；M758 6 应用 23 目标主结果/路线不变；下一步 M768 7 应用 28 目标合并（`M768_PREREG.md` 已备；先写/编脚本再执行；0 训练/0 采集）

> 日期：2026-12-31（M766 765-ok 后，状态 next_action=M767；运行开始 00:38:53 距 last_run 2026-12-31T00:15:18 = 23m35s ≥20min；桌面探测 OK 2560×1440；无已有用户 Notepad++ 进程；按 `M767_PREREG.md` 执行；0 训练/0 采集）
> 成本：**0 训练 / 0 采集**；1 次 guarded live 会话 134.8s≈2.25min（15 trials）；今日 2026-12-31 预算：train_runs_today=1 / train_minutes_today=1.95（cap600）、collect_sessions_today=0（cap unlimited）、live_sessions_today=1；仅 own NPP/temp doc；未触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置；无设置保存/无文件修改/无菜单内命令点击。
> 证据：`experiments/computer_use/m767_npp_live_suite_guarded.py`（py_compile + `--dry-run` 通过后执行）→ `results/computer_use/m767_npp_live_suite_guarded.json`；截图 `artifacts/computer_use/m5v/noncanvas_m672/m767_scratch/`（45 PNG：每 trial base/after/restore）；预注册 `results/paper/M767_PREREG.md`；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`（759,781 bytes，未修改）。

## 1. 协议与安全执行
- **模型**：单冻结模型 `policy_gui_ground_m765_npp_v2.pt`（M765 recipe v2，V_task=12，`GuiGroundV5(12)` = **188,588 params≤10⁸**；split=fresh；加载断言 n_params=188588/vocab 12/arch GuiGroundV5；0 训练/不微调）；旧 vocab80/旧 7 checkpoint/M758 路线未改。
- **应用/会话**：仅 own Notepad++ `oss_gui\Notepad++\notepad++.exe -multiInst -nosession` + 1 个新自建 ASCII 临时文档 `m767_live_doc.txt`（8 行无用户数据）；每 trial 独立启动 own NPP/最大化/前台校验/基线双截图稳定门（max5/0.6s/pd≤0.01）→ 推理点击 → 验证菜单打开 → Esc 关闭 → restore 循环≤3 → own `kill_tree`；启动前无已有用户 NPP 进程（abort check）；桌面探测 OK 2560×1440。
- **策略推理**：screenshot-only full-screen sliding raw_max（M749/M736/M754 精确协议：stride 128×96、cell 4px、crop 512×288、NPP mask `[2,0,2558,1390]` 含原生菜单栏）；UIA 仅用于安全/菜单打开验证，不用于选点；目标 5 个可逆菜单 `File/Edit/Search/View/Settings` ×3=15 trials（顺序固定；不含 Tools/Replace/Close/Find Next 等弱项/副作用动作）；GT 菜单栏 rect（仅评分）：File[0,23,33,19]/Edit[33,23,36,19]/Search[69,23,53,19]/View[122,23,41,19]/Settings[302,23,60,19]。
- **清理/护栏**：15 个 launched_pids（15416/16052/21920/26832/40388/29576/40636/11460/36324/2340/16120/40868/41680/12796/29672）全部 `kill_tree`，alive=[]；temp txt 已删除（temp_txt_removed=true）；own_new_windows_after_cleanup=[]、nonown_new_windows_after_cleanup=[]、npp_processes_after_cleanup=[]、无可见 Notepad++ 窗口；cleanup_ok=true；guard_violations=0、nonown_new_windows_total=0、errors=[]；无设置保存/无文件修改/无危险菜单点击/未触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置；仅 own 最大化 NPP + own temp text（无全桌面训练采集）。

## 2. 结果（`m767_npp_live_suite_guarded.json`）
| 目标 | trials | strict | operational | restored | pred_in_client | pred_in_gt | guard | pred_xy（3/3 一致） | pd_restore 范围 | infer (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| File | 3 | **3/3** | 3/3 | 3/3 | 3/3 | 3/3 | 0 | [18.0, 34.0] | 0.00098–0.00231 | 0.40–0.62 |
| Edit | 3 | **3/3** | 3/3 | 3/3 | 3/3 | 3/3 | 0 | [50.0, 38.0] | 0.00174–0.00313 | 0.38–0.39 |
| Search | 3 | **3/3** | 3/3 | 3/3 | 3/3 | 3/3 | 0 | [102.0, 34.0] | 0.00295–0.00398 | 0.39 |
| View | 3 | **3/3** | 3/3 | 3/3 | 3/3 | 3/3 | 0 | [146.0, 38.0] | 0.00186–0.00249 | 0.38–0.41 |
| Settings | 3 | **3/3** | 3/3 | 3/3 | 3/3 | 3/3 | 0 | [330.0, 34.0] | 0.00250–0.00373 | 0.39–0.41 |
| **合计** | **15** | **15/15（100%）** | **15/15** | **15/15（100%）** | **15/15** | **15/15** | **0** | 全部 rank1/margin 0.0 | 全部 <0.05；restore_attempts 全 1 | 0.38–0.62 median 0.39 |

- **判据 `767-ok` 全部达成**：gate M766 765-ok=true；trials_completed 15/15；targets_with_at_least_2_of_3=**5/5**（≥4/5）；strict total **15/15**（≥13/15）；restored total **15/15**（≥14/15）；pred_in_client **15/15**；guard_violations **0**；nonown_new_windows **0**；cleanup_ok=true；errors=[]；总时长 **134.8s**；infer 0.38–0.62s median 0.39s（仅报告，不做 1/100 延迟主张）。
- **每 trial 细节**：全部 15 trials pred 在目标菜单栏 GT 内且 rank=1/margin=0.0（logit File 6.2926 / Edit 3.3829 / Search 3.4379 / View 4.5838 / Settings 4.2988）；点击后 `pd_after` 0.31–1.67（菜单打开，own_new_windows_after_click=1 每次）、menu_opened=True；Esc 后 restored=True、restore_attempts=1、pd_restore 0.00098–0.00398；restore 截图已存 45 PNG。
- **诚实记录（脚本元数据遗漏，非判据失败）**：本次 JSON 的 `base_stability_tries` / `foreground_tries` 字段为 None——原因：`run_trial()` 返回新 dict 替换了主循环外层 row，遗漏复制这两个已计算并用于控制流的字段；基线稳定门/前台校验实际均通过（每 trial 均进入点击且成功/restored）。`m767_npp_live_suite_guarded.py` 已修复为保留这两个字段并把 rank/margin 加入 summary（py_compile 通过），供 M768/未来运行使用；本结果不重跑 live（保持 1 次 live 会话），767-ok 判据不依赖该两字段。其余每 trial pred_xy/in_gt/rank/margin/menu_opened/restored/pd_restore/infer_seconds 均已完整记录。

## 3. 下一步（M768：7 应用 28 目标合并，按 `M768_PREREG.md`；0 训练/0 采集）
- 硬门已满足：M767 verdict=`767-ok` 已提交；`M768_PREREG.md` 已备。M768 执行：先写/py_compile `experiments/computer_use/m768_7app_28target_live_suite_guarded.py`（旧 6 应用 23 目标 M758 路线原样 + NPP 5 目标 M767 分支原样；两分支独立推理/guard/restore；合并 1,570,108 params≤10⁸；28 目标×3=84 trials；预计 live ~30–40min；桌面探测 2560×1440 必需；0 训练/0 采集）；若桌面不可用/已有用户 own app 进程则 abort/queue；判据 `768-ok` = 合计 28 目标≥27/28 达标、strict≥82/84、restored≥82/84、pred_in_client 84/84、NPP 分支不回退（5 目标≥4/5、strict≥13/15、restored≥14/15）、旧 6 应用分支保持（23 目标≥22/23、strict≥67/69、restored≥68/69）、expected_print_dialogs 记录/关闭/无可见残留、guard0/nonown_other0/errors[]；未达 partial 不宣称 7 应用合并新最佳、保留 M758/M767 结果、按 §5 换路/降级；若通过 → M769 更新 H_PRIME_CAPSTONE v3.1/报告/GOAL（明确边界）。
- **边界**：NPP 仍为第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明；仅 5 个可逆菜单目标；离线 Tools 52.5%/Find Next 0/4/Close 0/4 弱项仍在，不宣称 NPP 全部控件可用）；M758 6 应用 23 目标主结果/路线不变；10¹⁰ 本地不可用/离线未测 boundary 不变；广义 H' 未证明；不宣称通用 GUI 已解或 1/100 延迟；今日 2026-12-31 预算 train 1/1.95min（cap600）、collect 0、live 1。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-31 | v1.0 | M767 Notepad++ screenshot-only guarded live **767-ok**：单模型 188,588 params V_task=12；5 可逆菜单 File/Edit/Search/View/Settings ×3=15 trials；strict/op/restored/pred_in_client/pred_in_gt 全 15/15=100%；targets≥2/3 5/5；guard0/nonown0/errors[]；cleanup_ok（15 pid 全杀/temp 删除/无可见 NPP/无 NPP 进程）；infer 0.38–0.62s median 0.39s；134.8s；0 训练/0 采集；pred_xy File[18,34]/Edit[50,38]/Search[102,34]/View[146,38]/Settings[330,34] 各 3/3；pd_restore 全 <0.05 restore_attempts 全 1；base_tries/foreground_tries 序列化遗漏已记录并修复脚本；M758 主结果/10¹⁰ 离线 boundary 不变；下一步 M768 7 应用 28 目标合并（先写/编脚本+桌面探测；0 训练/0 采集） |
