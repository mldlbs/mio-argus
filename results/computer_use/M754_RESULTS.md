# M754 结果：SumatraPDF `打印` OOD 边界离线阻塞仪诊断 **754-ok（诊断完成；决策 = PARTIAL weak/inconclusive frozen signal，非 GO 非 NO_GO；0 训练/0 采集/0 live/桌面未触碰；离线 GPU 99.3s）**——**6 冻结 checkpoint 与全部 63 个均匀子集在主集 6 张 base 上均 0/6 masked top1 命中 GT（全 24 张 0/24）；但 2 模型 M687+M698 均值存在弱 GT 信号：GT 最佳格 [38,50]（in GT [30,26,28,26]）logit -3.0316、masked 排名 12–14（median 13 / 230,400 格）、距 top1 [630,50]（logit -2.6717）margin -0.3599、GT 在 top-20 命中 6/6；6 模型均值 GT 最佳格同 [38,50] logit -3.8074、排名 38–41（median 39.5）、margin -0.7551、top-50 6/6；单 checkpoint 最佳 m698 排名 14–16、margin -0.7248、top-20 6/6；即冻结模型有弱 GT 区域信号但无 top1 可恢复信号，不重复冻结 Sumatra `打印` live 试验；下一步 M755 新路线预注册+定向 SumatraPDF `打印` 工具栏新数据采集（新数据杠杆，0 训练/0 live 本轮）**

> 日期：2026-12-30（M753 capstone v2.0 后，状态 next_action = M754；运行开始 15:08:54 距 last_run 2026-12-30T14:44:52 = 24m02s ≥20min；按预注册 `M754_PREREG.md` 执行离线 blocking-instrument）
> 成本：**0 训练 / 0 采集 / 0 live**；纯离线读取已有 base 截图 24 张 + 6 冻结 checkpoint（每个 197,360 params，并集 1,184,160 ≤10⁸），离线 GPU 99.3s；未调用 pyautogui/win32/应用进程，桌面未触碰，无 GIMP/QGIS/explorer 操作；未修改任何旧结果 JSON/MD。
> 证据：`experiments/computer_use/m754_sumatra_print_ood_offline_diagnosis.py` → `results/computer_use/m754_sumatra_print_ood_offline_diagnosis.json`；预注册 `results/paper/M754_PREREG.md`。

## 1. 方法与精确复现
- 目标词 `打印`（vocab idx 12，vocab80）；GT [30,26,28,26]；client_rect [2,-6,2558,1389]；与 M749/M736 完全一致的全屏滑窗：2560×1440 RGB、512×288 crop、raw_max stride 128×96、cell 4px、grid 640×360（230,400 格）、221 positions；client mask 按中心点 `(c+0.5)*4`/`(r+0.5)*4` 落在 client 内；`GuiGroundV5` 前向取目标词 logit。
- 图像：主集 = M749 与 M752 已保存 `sumatrapdf:打印` base 截图各 3 张（共 6 张）；复现集 = 追加 M740/M746/M747/M748/M750/M751 各 3 张（共 24 张）；全部 2560×1440、存在且未修改（无 missing）。
- **复现校验**：离线 2 模型均值在 M749/M752 主集 6/6 输出 masked top1 [630,50]（与 live JSON pred_xy [630,50] 完全一致，match=true）；离线 6 模型均值 [362,22] 与 M746/M747 记录一致；离线单模型 [90,34]/[406,50]/[38,14] 等与历史记录同向。
- **截图一致性**：24 张 base 相对 M749 r1 的 mean abs diff = 0–0.0212（0–255 尺度）/ 归一化 ≤8.3e-5（mean_abs_norm），全为 2560×1440；SumatraPDF `打印` base 状态在 8 个套件间几乎相同（仅个别像素/光标差异），结果全 24 张重复同一边界，非截图变化导致。

## 2. 主集 6 张（M749/M752）逐 checkpoint 与集成指标
| 模型/集成 | masked top1（xy；主集分布） | top1 命中 GT | GT 最佳 logit（median） | GT 排名 masked（median，min–max） | GT margin（median） | top-20 命中 | top-50 命中 |
|---|---|---:|---:|---|---:|---:|---:|
| m687_crop_v5 | [90,34] ×6 | 0/6 | -3.2683 | 33（32–34） | -1.0177 | 0/6 | 6/6 |
| m689_seed1 | [358,22] ×6 | 0/6 | -4.6284 | 90（89–91） | -1.7027 | 0/6 | 0/6 |
| m690_crop_v7 | [38,14] ×4；[1054,206] ×2 | 0/6 | -3.6727 | 327（315–334） | -4.1397（min -4.4205） | 0/6 | 0/6 |
| m693_crop_v8 | [38,14] ×4；[1054,206] ×2 | 0/6 | -3.3035 | 372.5（358–377） | -4.3851（min -4.6088） | 0/6 | 0/6 |
| m698_crop_v10 | [406,50] ×6 | 0/6 | -2.523 | **14（14–16）** | -0.7248 | **6/6** | **6/6** |
| m702_dedup | [38,14] ×6 | 0/6 | -3.156 | 106（104–108） | -2.6226 | 0/6 | 0/6 |
| **2model M687+M698** | **[630,50] ×6** | **0/6** | **-3.0316（GT best [38,50] in GT）** | **13（12–14）** | **-0.3599** | **6/6** | **6/6** |
| 6model all | [362,22] ×6 | 0/6 | -3.8074（GT best [38,50]） | 39.5（38–41） | -0.7551 | 0/6 | 6/6 |
| max6 | [38,14] ×4；[1054,206] ×2 | 0/6 | -2.523 | 216.5（206–220） | -3.6045（min -3.8282） | 0/6 | 0/6 |
| median6 | [38,14] ×6 | 0/6 | -3.736 | 57（55–59） | -2.4165 | 0/6 | 0/6 |

- 2 模型 top-5 masked 候选为 [630,50] (-2.6717)、[2534,18] (-2.7837)、[362,22] (-2.7878)、[90,34] (-2.8477)、[1262,22] (-2.8573)，均不在 GT；GT 最佳 [38,50] 在 top-20 内（排名 12–14），但 top-10 0/6。
- **全部 24 张（M740–M752 8 套件）**：统计与主集一致——2model 0/24 top1 命中、排名 12–14（median 13）、margin -0.3599、top-20 24/24；6model 0/24 top1 命中、排名 38–41（median 40）、margin -0.7551、top-50 24/24；6 个单 checkpoint 均 0/24 top1 命中。
- **63 个非空均匀子集扫描**（6 checkpoint 的所有组合，全程离线同一批图）：**0 个子集在主集 6 张或全部 24 张上获得任何 top1 GT 命中**（max_primary_top1_hits_gt=0，max_all_top1_hits_gt=0）；最佳子集仍是 2 模型 `m687_crop_v5+m698_crop_v10`（primary rank min 12/median 13，margin -0.3599），其次单 m698（rank 14，margin -0.7248）、3 模型 m687+m689+m698（rank 17，margin -0.7122）；其余更差。均匀加权/固定子集离线无 top1 修复信号。
- 与 M745/capstone 旧记录对照：本轮精确重放测得按本口径 GT 最佳格 logit 为 -2.523（m698）至 -4.6284（m689），2 模型 -3.0316、6 模型 -3.8074；旧 capstone 写的 "-4.6 至 -10.4" 不是同一可复现口径（旧记录可能来自特定 crop/区域 logit），已在 capstone 边界行以本轮可复现指标更新；**SumatraPDF `打印` 0/3 strict、restored 3/3 的结论不变**。

## 3. 判定（按 `M754_PREREG.md` §3）
- **754-ok（仪表/诊断完成）**：离线脚本成功运行（0 训练/0 采集/0 live/桌面未触碰）；JSON/MD 含逐图逐 checkpoint GT logit/rank/margin/top-k、2/6 集成、63 子集扫描、截图一致性、go/no-go 决策；`check_status_numbers` 通过；命名文件 commit/push，unpushed=0。
- **决策 = PARTIAL_weak_or_inconclusive_frozen_signal（非 GO，非 NO_GO）**：
  - GO 条件：max primary top1 hits ≥5（实际 **0**）或 best median rank ≤3 且 median margin ≥ -0.5（最佳 unit 2model：median rank **13** >3，margin **-0.3599** ≥-0.5；rank 条件不满足）→ GO=false。
  - NO_GO 条件：无 GO 且 max primary top1 hits ≤1（0，满足）且（best median rank >20 或 best median margin < -2.0）；最佳 median rank **13 ≤20**、最佳 median margin **-0.3599 > -2.0** → NO_GO=false。
  - 因此按预注册判为 **弱/不确定冻结信号**：存在弱 GT 区域信号（2model top-20 6/6、rank≈13、margin -0.36；m698 top-20 6/6、rank 14），但无任何单 checkpoint/固定均匀子集达到 top1 命中；不能靠继续重复冻结 Sumatra `打印` live 试验期待翻转，也不应宣称已找到冻结内修复。
- **诚实边界**：M749 最终最佳完整结果（22/23 目标、66/69 严格、restored 69/69、guard 0、infer median 2.95s）**不变**；SumatraPDF `打印` 仍 0/3 strict（M749/M752 2 模型 pred [630,50] pd_after<0.01 restored 3/3）；10¹⁰ 仍本地不可用/离线未测 boundary；不宣称 screenshot-only 通用 GUI 已解。

## 4. 下一步（M755，按预注册边界：先写 explicit next-route prereg 再行动；不重复冻结 live）
- **M755 = 新路线预注册 + 定向 SumatraPDF `打印` 工具栏新数据采集**（0 训练/0 live；collection-only，写 `results/paper/M755_PREREG.md` 后再执行；桌面探测通过才做）：
  - 用新采集的 SumatraPDF maximized 多状态界面（如主工具栏/菜单/不同 PDF 文档状态；仅 own temp PDF/profile，仅 kill 自己进程；不触碰 explorer/GIMP/QGIS）补齐 `打印` 及其他 toolbar 控件 GT 标注（UIA 仅用于 GT，不用于策略决策）；目标 **≥12 张不同 2560×1440 截图、≥200 条标注、其中 `打印` GT 箱 ≥12 个**，保存到 `artifacts/computer_use/m5v/noncanvas_m672/m755_scratch/`（或新 capture 子目录）与 `results/computer_use/m755_sumatra_toolbar_dataset.json`。
  - 明确口径：新模型训练将包含 SumatraPDF，因此 **SumatraPDF 不再作为显式 holdout**；它成为 in-domain targeted augmentation（诚实记录，不冒充 held-out 泛化）；M749 主结果不修改，新模型作为新路线单独评估（M756 预注册训练 197,360 参数新 checkpoint + 离线在 M749/M752 保存 base 图上验证 GT top1/top-20 与 23 目标套件后再 prereg live）。
  - 备选路线（若采集不可用/不安全）：转向**通用语义反馈/verifier 路线**（解决 operational ≠ semantic strict 盲区），但本轮不执行；不重复冻结 Sumatra `打印` live 试验。
- **M755 闸门**：`moves` = apps/strict grounding：用定向新数据关闭唯一严格边界 SumatraPDF `打印`（新数据杠杆，0 训练/0 live）；`expected_delta` = 新数据集 ≥12 不同屏幕/≥200 标注/≥12 `打印` GT（0 训练/0 live；M749 指标不变）；`stop_rule` = 仅采集、必须先预注册、桌面不可用则 abort 保留 blocker、有效屏幕/标注不足则 partial 不训练、只操作 own 进程/temp、check_status_numbers + 命名 commit/push。预算：0 训练，采集 1 次（今日 2026-12-30 collection 0→预计 1，限额 unlimited）。

## 5. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M754 离线阻塞仪诊断 **754-ok（诊断完成；0 训练/0 采集/0 live/桌面未触碰，99.3s GPU 离线）**：24 张已有 SumatraPDF `打印` base（主集 M749/M752 6 张，复现集 M740–M752 24 张）+ 6 冻结 checkpoint（union 1,184,160 ≤10⁸）；精确复现 2model [630,50] 6/6 match live；全部单 checkpoint 与 63 均匀子集 0/6（0/24）top1 命中；弱 GT 信号：2model GT best [38,50] logit -3.0316、rank 12–14（median 13）、margin -0.3599、top-20 6/6；6model rank 38–41 median 39.5、margin -0.7551、top-50 6/6；m698 rank 14–16、margin -0.7248、top-20 6/6；按预注册判 **PARTIAL weak/inconclusive frozen signal**（非 GO 非 NO_GO）；不重复冻结 live；下一步 M755 预注册 + 定向 SumatraPDF `打印` 新数据采集（≥12 屏/≥200 标注/≥12 GT；明确破坏 Sumatra holdout 口径）；M749 主结果不变；capstone 边界行补 M754 精确重放指标；state v1012 |
