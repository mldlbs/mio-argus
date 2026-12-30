# M754 预注册（SumatraPDF `打印` OOD 边界离线阻塞仪诊断：6 冻结 checkpoint + 已保存 base 截图；0 训练/0 采集/0 live/desktop-free）

> 日期：2026-12-30（M753 capstone v2.0 完成后，状态 next_action = M754；当前 15:08:54 距 last_run 2026-12-30T14:44:52 = 24m02s ≥20min，防抖动窗口已过；本轮为纯离线分析，仍 0 训练/0 采集/0 live、不触碰桌面）
> 背景：M749 为最终最佳完整结果（22/23 目标、66/69 严格、restored 69/69、guard 0、infer median 2.95s）；唯一严格边界 **SumatraPDF `打印` 0/3**（GT [30,26,28,26]；M749/M752 2 模型分支 pred [630,50] pd_after<0.01 restored 3/3；M746/M747 6 模型分支 pred [362,22] 错点击；单 checkpoint M687/M689/M693/M698/M702 也 0/3；此前记录 GT logits -4.6 至 -10.4）。按 §9.1 这是 **blocking-instrument**：不先量化冻结 6 checkpoint 是否还有任何 GT 信号，就无法决定是离线修复还是换数据/反馈路线；不重复冻结 SumatraPDF `打印` live 试验。

## 1. 要产出的命名文件
- `experiments/computer_use/m754_sumatra_print_ood_offline_diagnosis.py`（离线只读脚本；torch/numpy/PIL；不 import pyautogui/win32；不启动应用/不截图/不点击/不训练）
- `results/computer_use/m754_sumatra_print_ood_offline_diagnosis.json`（逐图/逐 checkpoint/集成/子集扫描指标 + 决策）
- `results/computer_use/M754_RESULTS.md`（结果与 go/no-go 判定）
- `results/paper/GOAL_MILESTONES.md`（追加 v3.171）
- `results/paper/M5_REAL_GUI_REPORT.md`（追加 v3.198）
- `results/paper/M486_CLAIM_GAP_ANALYSIS.md`（追加 M754 条）
- `results/paper/AUTONOMY_STATE.json`（version 1011→1012；attempts/attention/goal_metrics/next_action；预算不变：2026-12-30 train 0/600min、collect 0）
- 本预注册 `results/paper/M754_PREREG.md`。

## 2. 协议（精确复现 M749/M736 推理）
- 冻结 checkpoint（6 个，各 197,360 params，同一旧中文 vocab80）：
  `policy_gui_ground_m687_crop_v5.pt`、`policy_gui_ground_m689_crop_v5_seed1.pt`、`policy_gui_ground_m690_crop_v7.pt`、`policy_gui_ground_m693_crop_v8.pt`、`policy_gui_ground_m698_crop_v10.pt`、`policy_gui_ground_m702_crop_v11_dedup.pt`（`artifacts/computer_use/m5v/phase1_screenshot_target_v1/`）。
- 目标词：`打印`（vocab index 从 checkpoint `vocab` 读取并断言存在）；GT 矩形从保存 JSON 读取（[30,26,28,26]）；client_rect 从 JSON 读取（[2,-6,2558,1389]）。
- 全屏滑窗与 M749 `_heat_of_one` 完全一致：2560×1440 RGB；512×288 crop；raw_max stride x=128/y=96；cell 4px；grid 640×360（GH=360, GW=640）；221 positions；`GuiGroundV5` 前向取 target word logit；client-area mask 按 M749 规则 `gxs=(c+0.5)*4, gys=(r+0.5)*4` 在 `[x0,x1]×[y0,y1]` 内；masked top1 同 M749。
- 截图集合：**主集** = M749 与 M752 保存的 `sumatrapdf:打印` base 截图各 3 张（共 6 张）；**复现集** = 追加 M740/M746/M747/M748/M750/M751 已保存 base 截图各 3 张（共 24 张）；全部来自已有 `*_scratch`，不新截图/不新采集；不复制/修改旧截图。若某旧 JSON 缺字段则以已存在路径补全；若图片尺寸不符则记录跳过（预期全为 2560×1440）。
- 每图×每 checkpoint 指标：raw 全屏 top1（xy/logit）；masked top1（xy/logit/是否在 GT）；GT 区域内最佳格（xy/logit）；GT 最佳在 masked grid 的 1-based 排名（1 + 严格大于它的格数）；GT 最佳 logit 与 masked top1 logit 的 margin；top-k（k=1,3,5,10,20,50）是否含 GT；保存 top-5 masked 候选（xy/logit/in_gt）。
- 集成指标：2 模型 M687+M698 均值、6 模型均值、`max6`、`median6`；另对 6 checkpoint 的 **63 个非空均匀子集**做离线子集扫描（用同一批截图，仅诊断是否有任何固定子集把 GT 推上 top1/高排名；不作为新方法声明、不做权重拟合/过拟合调参）。在全部 24 张图上统计每个子集 masked top1 命中 GT 的图像数、主集命中数、主集最小 GT 排名、主集平均 GT margin。
- 截图一致性：主集/全部截图尺寸核对；与 M749 r1 的 mean abs diff（0–255 尺度及 /255 归一化）量化 UI 稳定性（仅诊断，不改变结果）。

## 3. 判据
- **754-ok**：脚本在离线模式成功运行（0 训练/0 采集/0 live/桌面未触碰；仅读已有截图与冻结 checkpoint）；JSON/MD 包含逐图逐 checkpoint GT logit/rank/margin/top-k、2/6 模型集成、63 子集扫描、截图一致性、明确的 go/no-go 决策；`python experiments/paper/check_status_numbers.py` 通过；仅 add 命名文件并 commit/push，unpushed=0。
- **GO（冻结内可修）**：若存在可信冻结信号——定义为主集 6 张图中某单 checkpoint 或某固定均匀子集至少 5/6 张 masked top1 命中 GT，或 GT 最佳 masked 排名中位 ≤3 且 margin 中位 ≥ -0.5——则在结果中给出 next-route 预注册建议（离线 guard/校准/子集路由），但本轮不执行新 live/训练。
- **NO-GO（需换数据/反馈路线）**：若所有单 checkpoint 与所有 63 均匀子集在主集 0/6 或 ≤1/6 张 top1 命中 GT，且 GT 最佳排名/margin 差（如中位排名 >20 或 margin < -2.0）→ 记录 **frozen-only recovery blocker**，建议下一路线 = **定向 SumatraPDF `打印` 新训练数据采集 + 新 197k checkpoint 训练**（剥离原 holdout 口径，作为新预注册实验，例如 M755）或**新通用语义反馈/verifier 路线**；**不再重复冻结 SumatraPDF `打印` live 试验**。
- **partial/fail**：脚本失败/缺图/字段不全/任何训练/采集/live/桌面调用/修改旧结果/过度声明 → 记录并降级；不得用离线诊断结果替换 M749 主结果或宣称 SumatraPDF `打印` 已修复。

## 4. 边界
- 仅离线读取已有截图与冻结 checkpoint；不训练/不采集/不 live/不桌面；不触碰 explorer/GIMP/QGIS；不修改既有 JSON/MD 结果。
- 离线诊断不新增 live 指标；M749 主结果不变；10^10 仍本地不可用/离线未测 boundary；不宣称 screenshot-only 通用 GUI 已解。
- 若结论为 NO-GO：本轮只写 blocker + 建议路线；真正的采集/训练必须另写预注册并遵守桌面/采集预算与安全协议，不在本轮执行。
