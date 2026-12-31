# M791 结果：Firefox 双冻结模型等权热图集成固定 eval 离线评估（0 训练/0 采集/0 live；desktop-free）**partial（集成菜单 7 标签 62/84=73.81% <80% 判据≥68/84；v1 49/84→v2 56/84→ens 62/84；chrome 集成 62/65=95.38%；不进入 M792 live；按预注册关闭当前 Firefox 路线）**

> 日期：2026-12-31（M790 预注册后，状态 next_action=M791；运行开始 13:39:06 距 last_run 2026-12-31T13:11:41 = 27m25s ≥20min；py_compile + `--dry-run` 通过后执行；0 训练/0 采集/0 live/桌面未触碰；离线推理 136.7s GPU）
> 成本：**0 训练 / 0 采集 / 0 live**；离线评估 136.5s + 其他 = 总 136.7s≈2.28min（desktop-free）；今日 2026-12-31 预算：train_runs_today=4 / train_minutes_today=11.17（cap600）、collect_sessions_today=4（cap unlimited）、live_sessions_today=9 不变。
> 证据：`experiments/computer_use/m791_firefox_ensemble_eval.py` → `results/computer_use/m791_firefox_ensemble_eval.json`；预注册 `results/paper/M790_PREREG.md` §2；冻结 checkpoints：v1 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m783_firefox_v1.pt`（759,845 bytes，188,588 params）、v2 `policy_gui_ground_m786_firefox_v2.pt`（759,973 bytes，188,588 params）；合计 **377,176 params ≤10⁸**；旧结果/checkpoint/vocab80/M758 等未改。

## 1. 模型/数据/协议
- 两个冻结 `GuiGroundV5(12)` checkpoint（v1/v2，`n_params=188,588` each，合计 377,176；同 V_ff=12 词表/同 mask [0,0,2560,1400]；均不含训练/微调；脚本断言通过）；两模型均未见过 eval 屏。
- **固定 eval**：M782 canonical `m782_firefox_capture.json` eval 13 屏（seqs [2,6,10,13,17,21,25,29,33,36,38,40,1]，12 Alt+1 非 Alt）/149 pairs = 菜单 7×12=84 + chrome 13×5=65，与 M783/M786 完全同集；V_ff=12 来自 `m782_firefox_vocab.json`。
- **固定集成公式（预注册，不调权重/不按标签选择/不用 oracle）**：逐 pair 用 M749/M736/M754 sliding raw_max 512×288 stride128×96 cell4px 分别计算 `heat_v1`、`heat_v2`；`heat_ens = 0.5 * (heat_v1 + heat_v2)`（float32 等权平均）；同 client_mask/gt_mask 上 `M754._metrics` 计算 top1/in_gt/rank/margin/topk；单模型结果作为基线复现报告。
- 单模型基线复现：v1 菜单 **49/84=58.33%**（chrome 38/65=58.46%）、v2 菜单 **56/84=66.67%**（chrome 51/65=78.46%），与 M783/M786 记录完全一致。

## 2. 离线评估结果（`m791_firefox_ensemble_eval.json`）
| 指标 | v1 单独 | v2 单独 | **等权集成 ens** | 判据/说明 |
|---|---:|---:|---:|---|
| 菜单 7 标签 hits/84 | 49 (58.33%) | 56 (66.67%) | **62 (73.81%)** | **<80% / ≥68/84 FAIL**（+13 vs v1，+6 vs v2） |
| File | 10/12 | 5/12 | **11/12 (91.7%)** | 集成修复 File |
| Edit | 0/12 | 10/12 | **10/12 (83.3%)** | 集成保持 v2 |
| View | 10/12 | 10/12 | **10/12 (83.3%)** | |
| History | 9/12 | 10/12 | **10/12 (83.3%)** | |
| Bookmarks | 1/12 | 10/12 | **10/12 (83.3%)** | 集成保持 v2 |
| Tools | 9/12 | 11/12 | **10/12 (83.3%)** | |
| **Help** | 10/12 | 0/12 | **1/12 (8.3%)** | 集成仍系统性失败：9/12 预测 [50,10] 落 Edit GT [32,0,34,20]，2/12 背景 |
| 菜单混淆（ens） | — | — | background_or_non_task_gt 13、Edit 9 | 失败 22 条（Help 11 + 其余 6 标签共 11） |
| chrome 5 标签诊断 hits/65 | 38 (58.46%) | 51 (78.46%) | **62 (95.38%)** | 仅诊断；Extensions 13/13、Search and manage tabs 13/13、Open a new tab 12/13、Reload 12/13、Sidebars 12/13 |
| **判定** | — | — | **`partial`**（criteria 仅 ensemble_menu_overall_top1_ge_0.80_68_of_84=False） | **不进入 M792 live** |

- **结果解读（只读）**：等权集成确实利用了 v1/v2 互补性：菜单 49/56→62/84（File 5→11、Edit/Bookmarks 保持 10、Tools/History/View 10；chrome 38/51→62/65=95.38% 大幅改善）。但 **Help** 成为唯一系统性瓶颈：v1 Help 10/12、v2 Help 0/12（v2 在 Edit GT 处给 Help 输出强峰）；固定等权平均下 v2 的 Edit 峰压过 v1 的 Help 峰，9/12 仍预测 [50,10]（Edit GT），另 2/12 背景；Help 仅 1/12 → 总 62/84 仍差 6 命中未达 ≥68/84。按预注册禁止调权重/按标签选择/oracle，故不校正、不重调集成权重、不 live。
- **§5/预注册处理**：`791-partial` → **不进入 M792 live、不宣称 Firefox 可用/通用 GUI**；按 M790_PREREG §2：**关闭当前 Firefox 路线**（v1 49/84、v2 56/84、ensemble 62/84 均 <80%；不盲训/不盲调；checkpoints/JSON 保留为诚实负结果资产；Firefox 仍未加入主 app 计数、无 about:addons 数据）；回退 M790_PREREG 候选 (c)：**NPP 组合链扩展（5-step 可逆菜单序列 + Replace All 可逆多步磁盘闭环，同一 own NPP/doc；冻结 M765 v2；0 训练/0 采集）**，需另行预注册（下一 M792 docs/offline）或其他新预注册。

## 3. 诚实边界
- Firefox 仍为 **in-domain 定向专家路线（非 held-out 泛化证明）**；两模型共享 M782 数据源；degraded scope 无 about:addons 数据；M791 仅离线 partial、0 训练/0 采集/0 live，不宣称 live/通用 GUI 能力；M782/M783/M785/M786 结果/checkpoints/JSON 原样保留（负结果资产）。
- M758/M768/M765/M767/M771 partial/M773/M776/M779/M780/M782/M783/M785/M786/M788/v3.4/v3.5 结果与边界原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；无 1/100 live 延迟主张（集成推理 2× 仅报告）；未对 Qwen 重跑对照（8B≠10¹⁰）；未触碰 GIMP/QGIS/explorer/用户文件/凭据/系统设置/桌面。
- 预算：今日 2026-12-31 train_runs_today=4、train_minutes_today=11.17（cap600）、collect_sessions_today=4（cap unlimited）、live_sessions_today=9；M791 0 训练/0 采集/0 live。

## 4. 下一步（M792：fallback 下一 lever 评估/预注册；docs/offline only；0 训练/0 采集/0 live/桌面未触碰）
- 写 `results/paper/M792_PREREG.md`：按 M790_PREREG 回退候选 (c) **NPP 组合链扩展 = 5-step 可逆菜单序列 File→Edit→Search→View→Settings + Replace All 可逆多步磁盘闭环**（同一 own NPP/文档 3 trials；冻结 M765 recipe v2 `policy_gui_ground_m765_npp_v2.pt` 188,588 params；0 训练/0 采集；Part1 纯 screenshot-only 5-step 菜单序列（沿用 M788 协议 File→Edit→Search→View→Settings，15 steps）；Part2 Replace All 可逆多步磁盘闭环（沿用 M773 v2/M779 协议：Ctrl+H own Replace dialog→screenshot-only 预测 Find what:/Replace with:/Replace All→UIA Edit `set_edit_text`+回读==token→点击 Replace All→own 消息框安全处理→Esc/WM_CLOSE→Ctrl+S→磁盘验证正向 exact expected_forward NEW=2/OLD=0 sha `9e78d289...`→反向 Find=M770_NEW/Replace=M770_OLD→回读 gate→Replace All→Ctrl+S→磁盘验证 exact original bytes/sha256 `7f39230c...`→own kill_tree→after-kill exact original→temp 删除；判据 ≥2/3 trials 组合成功（Part1 菜单 5/5 strict AND Part2 正/反/after-kill exact）、菜单聚合 step strict ≥14/15、restored 15/15、pred_in_client 15/15、Replace All 6/6 in_gt、UIA 回读 12/12、cleanup/guard0/nonown0/errors[]、clipboard 未使用/未记录；in-domain NPP 诚实边界，重复已验证能力但形成 5-step 菜单+磁盘语义反馈多任务链（feedback diversity/长链组合））；若不可行则记录 blocker 换路；更新 GOAL v3.214/report v3.241/M486/state v1058；check_status_numbers + 命名 commit/push + observer ingest。

## 5. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-31 | v1.0 | M791 Firefox 双冻结模型等权热图集成离线评估 **partial（集成菜单 62/84=73.81% <80% ≥68/84；v1 49/84→v2 56/84→ens 62/84；chrome 集成 62/65=95.38%；0 训练/0 采集/0 live；desktop-free 136.7s）**：两冻结 GuiGroundV5(12)=188,588 each 合计 377,176≤10⁸；V_ff=12；mask [0,0,2560,1400]；固定 eval M782 eval13 149 pairs/84 menu/65 chrome 同 M783/M786；固定公式 heat_ens=0.5*(heat_v1+heat_v2) 无调权重/无 oracle；单模型基线复现 v1 49/84 v2 56/84；集成菜单各标签 File 11/12、Edit/View/History/Bookmarks/Tools 各 10/12、Help 1/12（9/12 预测 [50,10] Edit GT、2/12 背景）；混淆 background 13、Edit 9；chrome Extensions/Search and manage tabs 13/13、Open a new tab/Reload/Sidebars 12/13；失败解读 Help 系统性瓶颈（v1 Help 10/12 但 v2 Edit 峰压过；固定等权不调）；partial → 不进入 M792 live、按预注册关闭当前 Firefox 路线（v1/v2/ens 均 <80% 不盲训/不盲调；checkpoints/JSON 负结果资产；Firefox 未加入 app 计数）；边界 Firefox in-domain 非 held-out、共享 M782 数据、degraded 无 about:addons、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/v3.4/v3.5/10¹⁰ 离线不变、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 9 不变；下一步 M792 docs/offline fallback 预注册（NPP 5-step 菜单+Replace All 组合链） |
