# M757 预注册（新 SumatraPDF 专家 checkpoint 23 目标 guarded live 套件 v1：`打印`→M756 new_alone；`打开`/`媒体`→M687+M698；其余 20→6 冻结模型；0 训练/0 采集）

> 日期：2026-12-30（M756 离线 756-ok 后，状态 next_action = M757；**本轮运行开始 16:38:52 距 last_run 2026-12-30T16:19:02 = 19m50s <20min → 防抖动窗口：本轮只做预注册 + 脚本 + state prep，不启动 live/训练/采集；M757 live 留待下一轮（距 prep last_run ≥20min）**）
> 背景：M756 离线 756-ok（选中 `new_alone` 197,360 params；离线 Sumatra `打印` 保存 base 主集 6/6、全 24/24 top1 GT 命中；旧打印 12/12；baseline 2 模型 0/6、0/24）；M749 仍是最终最佳完整 live 结果（22/23 目标、66/69 严格、restored 69/69、guard 0、infer median 2.95s），在 M757 live 通过前不变。SumatraPDF 已显式不再 holdout（targeted augmentation/in-domain）。

## 1. 要产出的命名文件
- `results/paper/M757_PREREG.md`（本预注册）
- `experiments/computer_use/m757_new_sumatra_live_suite_v1_guarded.py`（live 脚本；本轮仅生成+py_compile，不运行）
- 运行后：`results/computer_use/m757_new_sumatra_live_suite_v1_guarded.json` / `M757_RESULTS.md` / `artifacts/computer_use/m5v/noncanvas_m672/m757_scratch/` 截图
- 更新：`GOAL_MILESTONES.md`（v3.174）、`M5_REAL_GUI_REPORT.md`（v3.201）、`M486_CLAIM_GAP_ANALYSIS.md`、`H_PRIME_CAPSTONE_20261230.md`（若 757-ok 成新最佳则加 addendum；否则保持 M749 主结果）、`AUTONOMY_STATE.json`（本轮 prep v1015；live 后 v1016）
- 预算：0 训练/0 采集；M757 live ~25–27min；今日 2026-12-30 train 1 run/4.42min（cap 600）、collect 1（cap unlimited）

## 2. 路由/参数/协议（与 M749 + M752 稳健性合并）
- **Checkpoint 并集**：6 冻结 checkpoint（`policy_gui_ground_m687_crop_v5.pt`、`m689_crop_v5_seed1.pt`、`m690_crop_v7.pt`、`m693_crop_v8.pt`、`m698_crop_v10.pt`、`m702_crop_v11_dedup.pt`）+ **M756 新 checkpoint `policy_gui_ground_m756_crop_v12_sumatra.pt`**；各 197,360 params，同一旧中文 vocab80（加载时断言 7 个 vocab 顺序一致）；并集 **7×197,360=1,381,520 ≤10⁸**；0 训练（全部冻结）。
- **固定目标词路由（仅用户指令标签，不用 GT/窗口/UIA 决策）**：
  - `打印` → **M756 `new_alone` 单模型（197,360 params）**（5 个 `打印` 目标：Writer/Calc/Impress/Draw/SumatraPDF 全部走新分支；离线验证 Sumatra 6/6+24/24、旧打印 12/12）
  - `打开`、`媒体(M) Alt+M` → **M687+M698 2 模型均值（394,720 params）**（M749 原分支）
  - 其余 20 目标 → **6 冻结模型均值（1,184,160 params；不含新模型）**（M749 原 6 模型分支）
  - 记录每行 `ensemble_branch`：`new_m756_print_alone` / `2model_open_media_m687_m698` / `6model_frozen_all`
- 协议（继承 M752）：6 应用 23 目标×3=69 trials；决策无 UIA/GT（Impress 模板模态关闭用主窗 UIA `关闭` 按钮，沿用既有）；全屏 2560×1440 sliding raw_max stride 128×96 cell 4px 512×288 + universal client-area mask（GetClientRect+ClientToScreen 内缩 2px），仅 client 内点击；先基线双截图稳定门 `stable_base_screenshot(max_tries=5, interval=0.6, pd<=0.01)`；`ensure_fg_retry(tries=3, 0.5s)`；LO 启动 `wait_hwnd(SALFRAME, timeout=60)`；点击后交互等待 VLC 1.2s / LO 2.0s / Sumatra 1.6s；恢复等待 M749（VLC Esc 0.6s/neutral 1.2s；LO Esc 0.8s/WM_CLOSE 后 1.2s/neutral 0.8s；Sumatra Esc 0.8s/1.2s/0.8s）；通用反馈（新窗/Qt popup/float32 pd_after>0.01）；Esc + 自己新窗 WM_CLOSE；恢复检查无自己新窗 + float32 `pd_restore<0.05`；点击前后可见顶层窗口快照检测非自己新窗；own `kill_tree`/temp profile/temp PDF 清理；截图 `m757_*`；不触碰 explorer/GIMP/QGIS/用户文件；仅 own 进程/temp。
- 输出 meta 记录 `ensemble_params=1,381,520`、三路分支参数、routing_rule、post_click_waits、robustness、restore_waits、infer_median、seconds、state_version_before=1015、n_targets=23、n_trials=69、cleanup flags。

## 3. 判据
- **757-ok（新最佳完整结果）**：
  1. 69 trials 完成；0 训练/0 采集；仅 own 进程/temp 清理；`guard_violations=0`、`nonown_new_windows_total=0`；JSON/MD/`check_status_numbers` 通过；命名 commit/push 且 unpushed=0；
  2. **`targets_with_at_least_2_of_3_success` ≥ 23/23（所有 23 个目标 ≥2/3 严格成功）**；
  3. **`total_trials_success` ≥ 68/69** 且 **`total_restored` ≥ 68/69**（期望 69/69；Sumatra `打印` ≥2/3 严格；旧 4 个 `打印` 目标期望各 3/3；其余 22 目标保持既有）；
  4. 记录实际 per-app/per-target、strict/operational/restored、guard0/nonown0、infer median、elapsed、errors；若 757-ok 成新最佳：更新 capstone addendum 确认新最佳 vs M749（M749 保留为历史 22/23 完整结果），不夸大（10¹⁰ 离线未测、Sumatra 新 checkpoint 为 targeted in-domain 非 held-out 泛化、screenshot-only 通用 GUI 未解）。
- **partial（未达 757-ok）**：桌面不可用/任何 guard/nonown>0/目标<23 或 strict<68 或 restored<68 → 记录 partial；**保持 M749 为最终最佳完整结果**，不宣称 Sumatra `打印` 已修复，按 §5 诊断（不盲目重复同一失败配置；可能在 M758 换路/降级）；若 757-ok 但某目标偶然单 trial 失败 (68/69) 仍达判据但需诚实记录 68/69 非 69/69。
- **本轮（prep）成功判据**：M757_PREREG.md + M757 脚本生成且 py_compile 通过、路由/7 checkpoint/评估判据/稳健性检查正确；未启动 live/训练/采集；state prep v1015 last_run 更新、预算保持 train 1/4.42min collect 1；commit/push 命名文件，unpushed=0。**不把 prep 当作 live 结果。**

## 4. 边界
- 仅 live guarded 评估（0 训练/0 采集）；桌面探测通过才运行；不触碰 explorer/GIMP/QGIS/用户已有窗口/文件/凭据；不修改旧结果 JSON/MD；不删除用户数据。
- SumatraPDF 不再显式 holdout；M756 新 checkpoint 为 targeted in-domain 专家；10¹⁰ 本地不可用/离线未测 boundary 不变；不宣称 screenshot-only 通用 GUI 已解；M749 在 757-ok 前保持最终最佳完整结果。
