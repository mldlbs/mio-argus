# M756 结果：新 SumatraPDF 专家 checkpoint 离线训练+离线评估 **756-ok（选中 `new_alone`：197,360 params，≤10⁸；0 采集/0 live/桌面未触碰；1 次 GPU 训练 265.2s≈4.42min + 离线评估 54.4s；总 337.5s）**——**新 checkpoint 在已保存 Sumatra `打印` base 截图主集 6/6 top1 命中 GT（24/24 全历史命中）且旧 `打印` 12/12（Writer/Calc/Impress/Draw 各 3/3）全部命中，冻结 2 模型基线仍 0/6、0/24；**M749 主结果暂不变（等 M757 live 验证）；SumatraPDF 已显式不再 holdout（targeted augmentation/in-domain）；下一步 M757 预注册 23 目标 guarded live 套件（0 训练/0 采集）**

> 日期：2026-12-30（M755 采集后，状态 next_action = M756；运行开始 16:08:51 距 last_run 2026-12-30T15:45:13 = 23m38s ≥20min；按预注册 `M756_PREREG.md` 先预注册、开跑前 `nightly_audit.py --fast` crop_fit PASS/label_health PASS、无并发训练）
> 成本：**1 次 GPU 训练 run（265.2s≈4.42min ≤90min；今日 2026-12-30 train 0→1 run / 4.42min）、0 采集（collect 保持 1）、0 live、桌面未触碰**；离线 GPU RTX 3060；总 337.5s≈5.6min；未触碰 explorer/GIMP/QGIS/用户文件；未修改旧结果 JSON/MD。
> 证据：`experiments/computer_use/m756_sumatra_expert_crop_v12.py` → `results/computer_use/m756_sumatra_expert_crop_v12.json`；新 checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m756_crop_v12_sumatra.pt`（796,805 bytes）；预注册 `results/paper/M756_PREREG.md`。

## 1. 数据与训练（精确 M698 配方 + M755 定向新数据；SumatraPDF 不再 holdout）
- 数据：M698 原 5 数据集（M679/M683/M685/M686/M696，97 screens；原 matched 2127 = 2009 train + 118 holdout [117 sumatrapdf +1 obsidian]）+ M755 新 SumatraPDF 数据（36 screens/792 rows；vocab80 匹配 72 = `打印`36 + `打开`36）；合并 **133 screens**；HOLDOUT_APPS 移除 sumatrapdf → {firefox, explorer, obsidian, freecad}；**matched 2199（train 2198，holdout 1 obsidian）**；train by app：Writer 1040、Calc 613、VLC 227、**SumatraPDF 189**（M696 117 + M755 72）、Impress 62、Draw 57、NPP 10；train label counts：`打印` **75**（旧 39 + M755 36）、`打开` **97**（旧 61 + M755 36）。
- **无泄漏断言**：M749/M752 保存的 Sumatra `打印` base 截图与 M740–M752 历史 base、M749 旧 `打印` base 均不进入训练（脚本逐条 `eval screenshot leaked into train` assert 通过）；训练仅用 M679–M686/M696/M755 的 screenshots/annotations。
- 配方（与 M698 完全一致）：`GuiGroundV5(V=80)`，**197,360 params**（断言，≤10⁸）；35 epochs，batch 32，Adam lr 1e-3，seed 0（torch/numpy/random 固定），POS_W=20.0，MAX_TRAIN_ANN_PER_EP=1400，M687 mild aug（`sample_crop_aug`/`aug_batch`/`boxes_to_target`），BCEWithLogits；训练 1 次，**train_seconds 265.2s≈4.42min**（≤90min）；loss_history BCE epoch1 **0.22296** → epoch35 **0.03190**（35 epochs 记录）；checkpoint 保存 version `m756_crop_v12_sumatra`、vocab80、n_params=197360。
- 门禁：`nightly_audit.py --fast` 16:10 核验 **crop_fit PASS / label_health PASS**、git_sync PASS、无并发训练；0 采集/0 live。

## 2. 离线评估（仅读保存 base 截图；M749/M736 精确全屏滑窗 + client mask；0 live）
- 协议：2560×1440 RGB、512×288 crop、raw_max stride 128×96、cell 4px、512×288、grid 640×360（230,400 格）、221 positions、target `打印`、client mask [2,-6,2558,1389]；离线 2 模型基线 `m687_plus_m698` 在 Sumatra 主集仍 [630,50] 0/6（rank median 13、margin -0.3599，与 M754 完全一致）；旧 `打印` 基线 12/12。
- **Eval A（Sumatra `打印`）**：主集 = 保存的 M749/M752 各 3 张 = 6；全历史 = M740–M752 共 **24** 张（eval-only，不在训练）；GT [30,26,28,26]。
- **Eval B（旧 `打印` 回归）**：M749 保存的 `writer:打印`/`calc:打印`/`impress:打印`/`draw:打印` 各 3 张 = **12** 张；GT/client_rect 从 M749 JSON 读取。

| 候选 `打印` 分支 | 参数 | Sumatra 主集 top1 | Sumatra 全 24 | 旧打印 12 张 | 旧 4 目标各自 | 判定 |
|---|---:|---:|---:|---:|---|---|
| **`new_alone`（M756 单模型）** | **197,360** | **6/6** | **24/24** | **12/12** | Writer/Calc/Impress/Draw 各 **3/3** | **PASS（选中）** |
| `new_plus_m687` | 394,720 | 6/6 | 24/24 | 12/12 | 各 3/3 | PASS |
| `new_plus_m698` | 394,720 | 6/6 | 24/24 | 12/12 | 各 3/3 | PASS |
| `new_plus_m687_m698` | 592,080 | 6/6 | 24/24 | 12/12 | 各 3/3 | PASS |
| baseline `m687_plus_m698`（M749 打印分支） | 394,720 | 0/6 | 0/24 | 12/12 | 各 3/3 | 不选（Sumatra 失败） |

- **选中 `new_alone`（197,360 params，最低参数量）**：Sumatra 主集 6/6 top1 [46,42]（in GT [30,26,28,26]；logit 3.4958；rank median 1、margin median 0）；全 24/24 同 [46,42]；旧 `打印` 12/12：Writer/Calc/Impress [194,70]（in GT [177,48,33,35]）、Draw [226,66]（in GT [210,48,33,35]）；全部 top1 直接命中，无失败。
- **判定**：`756-ok` 全部满足——train_seconds 265.2 ≤5400；params 197360 ≤10⁸；0 采集/0 live/桌面未触碰；audit gate PASS；至少一个候选满足 Sumatra 主集 ≥5/6 且全 24 ≥20/24（new_alone 6/6、24/24）；同候选旧打印 ≥11/12 且每目标 ≥2/3（new_alone 12/12、各 3/3）；按最低参数量选 `new_alone`。**注意：这是离线评估结果，尚未 live 验证；M749 最终最佳完整结果（22/23 目标、66/69 严格、restored 69/69、guard 0、infer median 2.95s）在 M757 live 通过前保持不变。**

## 3. 口径与诚实边界
- **显式 holdout 变更**：M755 新数据进入训练后 SumatraPDF 不再是显式 holdout（targeted augmentation/in-domain）；**新 checkpoint 不是 held-out 泛化证明**，只在已保存的相似 SumatraPDF 工具栏布局 base 图上离线验证（M740–M752 24 张 UI 几乎相同；训练用的是 M755 自建文档新截图，与 eval 保存图不同路径/内容，但同 app/同工具栏布局）；旧 M687/M698/M749 结果仍按原训练口径记录，不追溯改写。新 checkpoint 仅用于新路线 `打印` 分支预注册，不改变旧主结果。
- 10¹⁰ 本地不可用/离线未测 boundary 不变；不宣称 screenshot-only 通用 GUI 已解或 Sumatra `打印` 已 live 修复；未见其他目标回退（旧 4 个 `打印` 目标 12/12；其余 20 非 `打印` 目标路由不变，未在 M756 重新 live/离线全量评估）。
- 仅离线训练/离线读保存图；0 采集/0 live/0 桌面；不修改旧结果；check_status_numbers 与命名 commit/push 待收口。

## 4. 下一步（M757：先写 `M757_PREREG.md`，23 目标 guarded live 套件；0 训练/0 采集）
- **M757 方案（不在此轮执行）**：6 应用 23 目标×3=69 trials guarded live screenshot-only 套件；路由按目标词：`打印` → **M756 `new_alone`（197,360 params）**；`打开`、`媒体(M) Alt+M` → M687+M698 2 模型（394,720）；其余 20 目标 → 6 模型（1,184,160）；**并集 6 frozen + new = 7×197,360=1,381,520 ≤10⁸**；0 训练/0 采集；沿用 M749 协议（client-area 2px mask 护栏、非自己新窗 guard、generic feedback、Esc/WM_CLOSE own 窗口、恢复检查、own 清理）+ M752 环境稳健性（基线双截图稳定门、LO 启动 60s 超时、ensure_fg 重试≤3）+ 已验证 post-click waits（VLC 1.2 / LO 2.0 / Sumatra 1.6s）+ M749 restore waits；判据 `757-ok` = **23/23 目标 ≥2/3 严格、strict ≥68/69、restored ≥68/69、guard 0、nonown 0**（期望 69/69 严格/restored；若失败则记录 partial 并保持 M749 主结果，不宣称修复，不重复失败配置）。
- 预算：0 训练/0 采集；M757 live 预计 ~25–27min（今日 train 1 run/4.42min，collect 1）；needs_desktop=true；桌面探测通过才执行；仅 own 进程/temp profile/temp PDF，GIMP/QGIS/explorer 不触碰。

## 5. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M756 新 SumatraPDF 专家 checkpoint 离线训练+评估 **756-ok（选中 new_alone 197,360 params ≤10⁸；1 GPU train 265.2s≈4.42min；0 采集/0 live/桌面未触碰；总 337.5s）**：133 screens（M698 97 + M755 36），matched 2199（train 2198，holdout 1 obsidian），SumatraPDF 显式移除 holdout（train Sumatra 189，含 M755 72 = 打印36+打开36；train label 打印75/打开97）；M698 精确配方 35ep/batch32/lr1e-3/seed0/pos20/max1400；loss 0.22296→0.03190；离线新 checkpoint `new_alone` Sumatra 主集 6/6、全 24/24 top1 GT 命中 [46,42]（基线 0/6、0/24），旧打印 12/12（各目标 3/3），全部候选通过但按最低 params 选 new_alone；M749 主结果暂不变，等 M757 live 预注册验证 | 
