# M756 预注册（离线训练新 SumatraPDF 专家 checkpoint + 离线评估；1 次 GPU 训练 ≤90min；0 采集/0 live/桌面无关；先预注册再训练）

> 日期：2026-12-30（M755 采集完成后，状态 next_action = M756；当前 16:08:51 距 last_run 2026-12-30T15:45:13 = 23m38s ≥20min；防抖动已过；预算：今日 2026-12-30 train 0/600min、collect 1（cap unlimited）；开跑前 `nightly_audit.py --fast` 已核验 crop_fit PASS / label_health PASS，无并发训练）
> 背景：M754 离线诊断显示冻结 6 checkpoint/63 均匀子集在 SumatraPDF `打印` 上 0/6 top1 命中，仅弱 GT 信号（2 模型 GT 最佳 rank 12–14 median 13、margin -0.3599、top-20 6/6）；M755 已采集 36 唯一 2560×1440 新截图、792 条 UIA GT 标注、36 个 `打印` GT 箱（全部 [30,26,28,26]），vocab80 匹配 72 条（`打印`36 + `打开`36）。按 §9.1 这是新数据杠杆：离线训练新 197,360-param GuiGroundV5 checkpoint，先在保存的 M749/M752 base 截图离线验证 GT top1，再决定是否进入 live。

## 1. 要产出的命名文件
- `results/paper/M756_PREREG.md`（本预注册）
- `experiments/computer_use/m756_sumatra_expert_crop_v12.py`（离线训练+离线评估脚本；不 import pyautogui/win32、不启动应用、不截图/点击/采集/live）
- `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m756_crop_v12_sumatra.pt`（新 checkpoint，197,360 params，V=80 旧中文 vocab80）
- `results/computer_use/m756_sumatra_expert_crop_v12.json`（训练配置/loss/时间 + 离线评估逐图/候选指标 + 判定）
- `results/computer_use/M756_RESULTS.md`
- `results/paper/GOAL_MILESTONES.md`（追加 v3.173）
- `results/paper/M5_REAL_GUI_REPORT.md`（追加 v3.200）
- `results/paper/M486_CLAIM_GAP_ANALYSIS.md`（追加 M756 条）
- `results/paper/AUTONOMY_STATE.json`（version 1013→1014；attempts/attention/goal_metrics/next_action；budget train_runs_today 0→1、train_minutes_today ≈实际训练分钟；collect 保持 1）

## 2. 数据构造（显式口径：SumatraPDF 不再 holdout；评测截图绝不入训练）
- 基础数据：M698 原 5 个数据集 `m679_real_dataset.json`、`m683_real_dataset.json`、`m685_real_dataset.json`、`m686_real_dataset.json`、`m696_real_dataset.json`（共 97 screens；原 matched 2127 = 2009 train + 118 holdout [117 sumatrapdf +1 obsidian]）。
- 新增定向数据：`m755_sumatra_toolbar_dataset.json`（36 screens；792 rows；vocab80 匹配 72 = `打印`36 + `打开`36；其余 720 条非 vocab80 过滤；app=sumatrapdf；全部 36 screen 2560×1440）。
- **Holdout 口径变更（显式记录）**：M698 原 HOLDOUT_APPS={sumatrapdf, firefox, explorer, obsidian, freecad}；M756 **移除 sumatrapdf**（现为 targeted augmentation/in-domain），HOLDOUT_APPS={firefox, explorer, obsidian, freecad}。因此原 M696 中 117 条 matched SumatraPDF 标注 + M755 72 条 matched 标注（36 打印+36 打开）全部进入训练；合并总 matched = 2127+72=**2199**（train=2198，holdout=1 obsidian；train screens=133 =97+36）。**明确：M749/M752 保存的 `sumatrapdf:打印` base 截图及 M740–M752 任何 base 评测截图皆不进入训练/不复制进训练集**；训练只用 M679–M686、M696、M755 的 screenshots/annotations。
- 训练标签/词表：与 M698 完全相同的旧中文 vocab80（从 M687 checkpoint 读取，断言 V=80）；`norm_label` 过滤；只保留 vocab80 匹配项。

## 3. 训练配方（精确 M698 配方，1 次 GPU run ≤90min）
- 模型：`M687.GuiGroundV5(V=80)`，197,360 params（断言 params==197360，≤10⁸）。
- 超参：EPOCHS=35，BATCH=32，Adam LR=1e-3，SEED=0（torch/numpy/random 固定），POS_W=20.0，MAX_TRAIN_ANN_PER_EP=1400，样本增广 `M687.sample_crop_aug` + `M687.aug_batch`（温和 M687 协议），loss `binary_cross_entropy_with_logits(sel, M687.boxes_to_target(bb), pos_weight=20)`；每 epoch 从 train_s 随机抽 min(1400, len) 条标注、crop-aug、shuffle、mini-batch；不早停/不加额外 trick；0 采集/0 live。
- 输出 checkpoint：`policy_gui_ground_m756_crop_v12_sumatra.pt`（保存 state_dict/vocab/vocab_map/n_params/epochs/batch/lr/version='m756_crop_v12_sumatra' 等）；记录 loss_history、train_seconds、elapsed、train_by_app、n_screens=133、matched=2199 等。
- 开跑闸门：`nightly_audit.py --fast` crop_fit/label_health PASS（已核验）、本预注册存在、无其他训练运行；单次训练计时 ≤90min；若超时/失败则立即记 partial，不补救式再训（同一次最多 1 训练 run）。

## 4. 离线评估协议（与 M749/M736 精确一致；仅读保存图，0 live/0 桌面）
- 全屏滑窗：2560×1440 RGB、512×288 crop、raw_max stride 128×96、cell 4px、grid 640×360、221 positions、目标词 `打印`；client mask 按中心 `(c+0.5)*4`/`(r+0.5)*4` 在 client_rect [2,-6,2558,1389] 内；返回 masked top1、GT 最佳 logit/rank/margin、top-20/50 命中。
- **Eval A（Sumatra `打印`）**：M740–M752 已保存的 24 张 `sumatrapdf:打印` base 截图（主集 = M749/M752 各 3 张共 6；复现集 = 全部 24；GT 从保存 JSON 读取 [30,26,28,26]；离线 2 模型基线已复现 live [630,50] 6/6）。
- **Eval B（旧 `打印` 回归检查）**：M749 保存的 4 个旧 `打印` 目标 base 截图 = `writer:打印`、`calc:打印`、`impress:打印`、`draw:打印` 各 3 张，共 12 张；GT/client_rect 从 M749 JSON 读取；用于验证若把 live `打印` 分支替换为候选，旧 4 个 `打印` 目标不退化（其它 20 个非 `打印` 目标路由保持 M749 原样，不复评）。
- **候选 `打印` 分支**（均仅用模型均值/固定路由，不做权重拟合；评估同一批保存图）：
  1. `new_alone` = M756（197,360 params）
  2. `new_plus_m687` = mean(M756, M687)（394,720）
  3. `new_plus_m698` = mean(M756, M698)（394,720）
  4. `new_plus_m687_m698` = mean(M756, M687, M698)（592,080）
  5. baseline `m687_plus_m698` = M687+M698（394,720，M749 原 `打印` 分支；仅对照，不计入新路由）
  另报告 M687/M698 单模型诊断；若候选在 Eval A 命中 GT 但 Eval B 未达判据不得选为 live 候选。
- 输出逐图/逐目标/聚合指标及失败预测坐标；不修改任何旧 JSON/MD。

## 5. 判据
- **756-ok（离线通过）**：
  1. 训练完成且 `train_seconds ≤ 5400s`（单次 ≤90min）；新 checkpoint params=197,360 ≤10⁸；0 采集/0 live/桌面未触碰；`nightly_audit --fast` 已 PASS；JSON/MD 生成并 `check_status_numbers` 通过；命名文件 commit/push，unpushed=0。
  2. 至少一个候选满足 **Sumatra 判据**：Eval A 主集 6 张 masked top1 GT 命中 **≥5/6**，且全部 24 张历史 base **≥20/24**（对比 M749 2 模型/6 模型均 0/6、0/24）。
  3. 同一候选满足 **旧打印不退化**：Eval B 12 张 masked top1 GT 命中 **≥11/12**，且 Writer/Calc/Impress/Draw 每个 `打印` 目标 **≥2/3**（保 live ≥2/3 目标阈值；理想 12/12）。
  4. 候选选择：达标候选中按参数量从小到大优先 `new_alone`（197,360）> `new_plus_m687`/`new_plus_m698`（394,720）> `new_plus_m687_m698`（592,080）；同参数量按 Sumatra 主集命中数、旧打印命中数、较低平均 rank 排序；记录 `selected_candidate`。
- **756-partial/negative**：训练失败/超时；或所有候选 Sumatra 主集 top1 <5/6（或全部 <20/24）；或所有候选旧打印 <11/12/任一目标 <2/3 → 记录 **partial/negative**，**不进入 live**，不重复相同配方盲目再训；按 §5 换路/降级（例如过采样 `打印`、更多不同 Sumatra 状态/视图数据、微调 seed/配方的新预注册），M749 主结果不变；不宣称 Sumatra `打印` 已修复或 screenshot-only 通用 GUI 已解；10¹⁰ 离线 boundary 不变。
- 若 **756-ok**：下一 M757 预注册 23 目标 guarded live 套件（0 训练/0 采集；`打印`→selected_candidate，`打开`/`媒体(M) Alt+M`→M687+M698 2 模型，其余 20→6 模型 1,184,160；并集 6 frozen + new = 7×197,360=1,381,520 ≤10⁸；live 判据 ≥23/23 目标、strict/op/restored/guard 等，具体 M757 预注册细化）；本轮不执行 live。

## 6. 边界
- 仅离线训练/离线评估已有保存截图；不采集/不 live/不桌面；不触碰 explorer/GIMP/QGIS/用户文件；不修改旧结果 JSON/MD；不删除用户数据。
- SummitPDF 不再作为显式 holdout 的变更只影响新路线口径；现有 M687/M698/M749 主结果按原口径保留不变（M749 22/23 目标、66/69 严格、restored 69/69、guard 0、infer median 2.95s）。
- 预算：1 次训练 run（预计 ~5–10min，≤90min；今日 2026-12-30 train 0/600min → 1 run / ~实际分钟；collect 保持 1，0 新采集）；10¹⁰ 本地不可用/离线未测 boundary 不变。
