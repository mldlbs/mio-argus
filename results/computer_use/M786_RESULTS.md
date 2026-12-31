# M786 结果：Firefox recipe v2 训练+离线评估（第 8 个开源 app 分阶段试点 recipe v2 stage 2）**partial（训练门/断言全通过；菜单 7 标签 fresh eval 56/84=66.67% <80% 判据（≥68/84）；chrome 诊断 51/65=78.46%；0 采集/0 live；2 GPU runs 含 attempt1 中止 + canonical attempt2；不进入 M787 live）**

> 日期：2026-12-31（M785 `785-capture-ok` 后，状态 next_action=M786；运行开始 11:08:53 距 last_run 2026-12-31T10:44:29 = 24m24s ≥20min；训练前 `nightly_audit.py --fast` exit 0，crop_fit PASS、label_health PASS（11:10/11:20）；0 采集/0 live/桌面未触碰）
> 成本：**2 GPU train runs**（attempt1 aborted 204.6s 因 float box-bound assertion bug 在 torch.save 前中止，无 checkpoint/结果 JSON；attempt2 canonical train 202.4s + eval 67.3s + 其他 = 273.6s）；train 合计 407.0s ≈6.78min；今日 2026-12-31 预算：train_runs_today 2→4、train_minutes_today 4.39→11.17（+6.78min，cap600）、collect_sessions_today=4、live_sessions_today=8。
> 证据：`experiments/computer_use/m786_firefox_expert_v2.py`（py_compile + `--dry-check` 通过后执行；attempt1 后修正 float eps clamp 再跑）→ `results/computer_use/m786_firefox_crop_v2.json`、`results/computer_use/m786_firefox_crop_v2_attempt1_aborted.json`；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m786_firefox_v2.pt`（759,973 bytes）；预注册 `results/paper/M784_PREREG.md` §3；词表复用 `m782_firefox_vocab.json` V_ff=12。

## 1. 模型/数据/配方（按预注册）
- 数据门：M782 `782-capture-ok` canonical 40 屏 + M785 `785-capture-ok` 38 Alt 屏；M785 全入 train 不入 eval；**固定 eval = M782 eval 13 屏（12 Alt+1 非 Alt）/149 pairs（菜单 12×7=84、chrome 13×5=65），与 M783 v1 完全同集**；train = M782 train 27 屏 + M785 38 屏 = 65 屏（668 rows/epoch：菜单每标签 49×7=343、chrome 每标签 65×5=325）；路径/sha 无交集（脚本断言通过）。
- 模型 `GuiGroundV5(12)`=**188,588 params ≤10⁸**；配方 v2：in-image clamp 采样（无负坐标 replicate padding；GT box 可 flush crop 边缘；**edge_pad_count=0、boxes_bad=0、skipped=0**）、MAX_TRAIN_ANN_PER_EP=800（epoch crops 668≤800；菜单每标签 49≥30，无 rare oversample extra=0）、scale jitter 0.85–1.15 + M687.aug_batch、EPOCHS=60/BATCH=32/Adam LR=1e-3/SEED=0/POS_W=20/BCEWithLogits、Firefox mask [0,0,2560,1400]；audit PASS；训练 BCE 0.28126（epoch1）→0.01220（epoch60）；train 202.4s；total crops 40,080；checkpoint 759,973 bytes。
- **attempt1 aborted（保留 JSON，诚实记录）**：204.6s、60 epochs 完成后在 `boxes_bad` 断言 (0,2,0) 中止（2/40,080 crops 因 float 边界 eps 超出 CH/CW 一点点；edge_pad=0、skipped=0）；位于 `torch.save` 之前，未写 checkpoint/结果 JSON；修正：在 `sample_crop_aug_v2` 对缩放后 box 坐标做 1e-5 eps 校验并 clamp 到 [0,CW]/[0,CH]；重跑 attempt2 canonical 得到完整结果；两次 GPU run 均计入今日预算/attempts。

## 2. 离线评估结果（canonical attempt2，`m786_firefox_crop_v2.json`）
| 指标 | 结果 | 判据/说明 |
|---|---:|---|
| training_ok + asserts_ok | **true**（train 202.4s≤5400、params 188,588、edge_pad 0、skipped 0、boxes_bad 0、epoch crops 668≤800、0 采集/0 live/desktop untouched、audit PASS） | PASS |
| **菜单 7 标签 fresh eval 整体 top1** | **56/84 = 66.67%**（v1 49/84=58.33%；+7 命中） | **<80.0% / ≥68/84 FAIL** |
| 菜单各标签 hits/n | **Tools 11/12 (91.7%)、Bookmarks 10/12 (83.3%)、Edit 10/12 (83.3% v1 0/12)、History 10/12 (83.3%)、View 10/12 (83.3%)、File 5/12 (41.7% v1 10/12)、Help 0/12 (0% v1 10/12)** | v2 修复 Edit/Bookmarks 但 File/Help 回退 |
| 菜单混淆 | background_or_non_task_gt 15（File 失败 7 条等）、**Edit 11（Help 10/12 预测 [50,10] 落 Edit GT [32,0,34,20]）**、Search and manage tabs 2 | Help→Edit 系统性混淆；File→背景 |
| chrome 5 标签诊断（不强制） | **51/65 = 78.46%**（Extensions 13/13、Open a new tab 13/13、Search and manage tabs 13/13、Sidebars 12/13、**Reload 0/13**） | 诊断；Reload 失败 13 条预测 [2406,66] 落 Search and manage tabs |
| eval 实例/路径 | 149 pairs（84 menu + 65 chrome），固定 M782 eval 13 屏；train/eval 路径/sha 无交集；M785 不入 eval | PASS |
| **判定** | **`partial`**（decision criteria 仅 menu_overall_top1_ge_0.80_68_of_84=False） | **不进入 M787 live** |

- **失败归因（只读）**：v2 配方修复了 M783 的 Edit 0/12 与 Bookmarks 1/12（→各 10/12），整体 49→56/84，但增益被新回退抵消：Help 0/12 全部预测 [50,10]（Edit GT 内，rank2 margin -1.04）与 File 5/12（7 条预测背景不同位置，rank2-9）；chrome Reload 0/13 预测 [2406,66]（Search and manage tabs GT）。说明 188k 单模型在 12 类同屏小字菜单栏 + 5 chrome 控件、65 屏/40k crops 数据上仍不稳定：菜单栏 7 个小目标外观相近、位置先验主导，增补 M785 的 38 Alt 屏（多为 Settings 查询/菜单打开外观）反而改变标签间边界；v1/v2 失败标签互补（v1 Edit/Bookmarks 弱，v2 Help/File 弱），总 top1 仍差 12 命中未达 ≥68/84。该路线已连续两次配方失败（M783 v1 partial、M786 v2 partial；另有 attempt1 脚本中止）；按 §5 不再盲调配方/不 live。
- **§5/预注册处理**：`786-partial` → 不进入 M787 live、不宣称第 8 应用可用；不盲重复；回退 M784_PREREG 候选 (b)：**NPP 5-step 可逆菜单序列（冻结 M765 v2，0 训练/0 采集，纯 screenshot-only）**，需另行预注册（下一 M787 docs/offline）。保留 checkpoint/JSON 作为诚实负结果资产；旧结果/边界不变。

## 3. 诚实边界
- Firefox 仍为 **in-domain 定向专家路线（非 held-out 泛化证明）**；degraded scope 无 about:addons 屏；M786 仅离线 partial、0 采集/0 live，不宣称 live/通用 GUI 能力；M782/M783/M785 结果与边界原样保留；attempt1 aborted 保留 JSON 不追溯改写。
- M758/M768/M765/M767/M771 partial/M773/M776/M779/M780/M782/M783/M785/v3.4 结果与边界原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；无 1/100 live 延迟主张；未对 Qwen 重跑对照（8B≠10¹⁰）；未触碰 GIMP/QGIS/explorer/用户文件/凭据/系统设置；未修改旧 checkpoint/vocab80/M758 路线。
- 预算：今日 2026-12-31 train_runs_today=4（含 attempt1 aborted + attempt2 canonical）、train_minutes_today=11.17（+6.78min，cap600）、collect_sessions_today=4（cap unlimited）、live_sessions_today=8。

## 4. 下一步（M787：fallback 下一 lever 评估/预注册；docs/offline only；0 训练/0 采集/0 live/桌面未触碰）
- 写 `results/paper/M787_PREREG.md`：按 §5/M784_PREREG 回退候选 (b) **NPP 5-step 可逆菜单序列**（冻结 M765 recipe v2 `policy_gui_ground_m765_npp_v2.pt` 188,588 params；纯 screenshot-only；同一 own NPP/文档 3 trials×5 steps `File→Edit→Search→View→Settings` =15 sequential steps；每 step 基线稳定门→sliding mask [2,0,2558,1390] 预测目标菜单→点击→1.2s 菜单打开验证→Esc→restore≤3 pd_restore<0.05→下一步；判据 ≥2/3 trials 全部 5/5 steps strict、聚合 step strict ≥14/15、restored 15/15、pred_in_client 15/15、cleanup/guard0/nonown0/errors[]；0 训练/0 采集；in-domain NPP 诚实边界，重复已验证菜单但推进步骤长度/序列覆盖）；或记录 Firefox 路线 blocker 并换路；更新 GOAL v3.209/report v3.236/M486/state v1053；check_status_numbers + 命名 commit/push + observer ingest。

## 5. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-31 | v1.0 | M786 Firefox recipe v2 训练+离线评估 **partial（训练门/断言全通过；菜单 7 标签 fresh eval 56/84=66.67% <80% ≥68/84；chrome 诊断 51/65=78.46%；0 采集/0 live；2 GPU runs 含 attempt1 aborted + canonical attempt2；不进入 live）**：数据 M782 40 + M785 38（train65/668 rows：菜单49×7、chrome65×5）；固定 eval M782 eval13（149 pairs/84 menu/65 chrome 与 M783 同集）；GuiGroundV5(12)=188,588 params；配方 v2 in-image clamp 采样 edge_pad 0/boxes_bad 0/skipped 0、MAX 800、scale jitter 0.85–1.15、EPOCHS60、loss 0.28124→0.01220、train 202.4s+eval 67.3s=273.6s、checkpoint 759,973 bytes；菜单 v2 vs v1：Tools 11/12、Bookmarks 10/12（v1 1/12）、Edit 10/12（v1 0/12）、History 10/12、View 10/12、File 5/12（v1 10/12）、Help 0/12（v1 10/12）；混淆 Edit 11（Help→Edit [50,10]）、background 15；chrome Extensions/Open a new tab/Search and manage tabs 各 13/13、Sidebars 12/13、Reload 0/13；attempt1 aborted 204.6s boxes_bad=2 float eps 断言中止（无 checkpoint/JSON；修正 eps clamp；保留 JSON）；失败归因：菜单栏小字同类目标 188k 模型不稳定，两种配方失败标签互补仍差 12 命中；§5 两次配方失败+attempt1 中止：不盲调不 live，回退候选 b NPP 5-step；边界 Firefox in-domain 非 held-out、degraded 无 addons、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/v3.4/10¹⁰ 离线不变、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 8；下一步 M787 docs/offline fallback 预注册（NPP 5-step 冻结 M765） |
