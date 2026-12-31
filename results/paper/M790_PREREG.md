# M790 预注册（capstone v3.5 后的下一 goal-level lever：Firefox 8th app 双冻结模型等权热图集成 policy（v1+v2）固定 eval 离线评估（M791，0 训练/0 采集）→ 条件 M792 集成 guarded live；候选 b 菜单专用 7 类重训 / 候选 c NPP 组合链扩展 fallback；M790 本步 docs/offline 0 训练/0 采集/0 live）

> 日期：2026-12-31（M789 capstone v3.5 后，状态 next_action=M790；运行开始 13:10:23 距 last_run 2026-12-31T12:41:09 = 29m14s ≥20min；本步 **docs/offline only**：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果/checkpoint/vocab80/M758/M767/M768/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/v3.4/v3.5）
> 背景：capstone v3.5 汇总 M788 `788-ok`（NPP 5-step 15/15）与 Firefox 第 8 app 试点负结果/blocker：M783 recipe v1 同 eval 菜单 7 标签 49/84=58.33%（Edit 0/12、Bookmarks 1/12；File/Help/View 10/12；History/Tools 9/12）；M786 recipe v2 同 eval 56/84=66.67%（修复 Edit 0→10/12、Bookmarks 1→10/12、Tools 11/12、History/View 10/12，但 Help 0/12 全部预测 Edit GT [50,10]、File 5/12、chrome Reload 0/13）；v1/v2 失败标签**互补**（v1 强 File/Help、v2 强 Edit/Bookmarks/Tools/History/View）；两模型均冻结 188,588 params（合计 377,176 ≤10⁸），同一 V_ff=12 词表与同一固定 eval M782 eval13（12 Alt+1 非 Alt，149 pairs：菜单 84 + chrome 65），且均未见过 eval 屏。按 §9.1 评估下一 lever。

## 1. 候选只读评估（docs/offline；0 桌面/0 采集/0 训练/0 live）
- **候选 (a)（选定）：Firefox 双冻结模型等权热图集成 policy（M783 v1 + M786 v2；0 训练/0 采集；固定 eval 离线评估 M791 → 条件 M792 集成 guarded live）**
  - 形式：单一集成 policy = 两个冻结 `GuiGroundV5(12)` checkpoint（v1 `policy_gui_ground_m783_firefox_v1.pt` 759,845 bytes；v2 `policy_gui_ground_m786_firefox_v2.pt` 759,973 bytes；各 188,588 params，合计 **377,176 params ≤10⁸**；同 V_ff=12 词表/同 mask [0,0,2560,1400]）。对每个目标词 wi 与 eval 实例：分别在各自模型用 M749/M736/M754 sliding raw_max 生成字段热图 `heat_v1`/`heat_v2`（512×288 crop stride128×96 cell4px，640×360 grid）；**预注册固定组合公式：`heat_ens = 0.5 * (heat_v1 + heat_v2)`**（等权平均，不调权重/不按标签选择/不用 oracle/不选最佳模型；单模型结果作为基线报告）。在相同 client_mask/gt_mask 上计算 top1/in_gt/rank/margin/混淆。
  - 选择理由：v1/v2 失败标签互补（v1 File 10/12+Help 10/12；v2 Edit 10/12+Bookmarks 10/12+Tools 11/12+History/View 10/12），等权集成有望在固定 84 菜单实例上把命中从 49/56 提升到 ≥68/84；**0 训练/0 采集/0 新数据**（仅离线推理，约 2–4min GPU，desktop-free）；总参数 377,176 仍远小于 10⁸；不盲重复旧配方（新 policy 组合假设，显式预注册公式）；固定 eval 与 M783/M786 完全同集可公平对比。
  - 边界：Firefox 仍 in-domain 定向专家路线（非 held-out 泛化证明）；两模型均在同一 M782 数据源上训练（v2 另加 M785），集成不是新应用/新任务泛化；推理时间为 2× 单模型（仅报告，不做 1/100 延迟主张）；degraded scope 无 about:addons 数据；若集成仍 <80%，Firefox 路线在当前 <10⁸/现有数据下关闭并换路（不再盲训）。
- **候选 (b) Firefox 菜单专用 7 类重训（去掉 5 个 chrome 控件，V_ff_menu=7 小模型）**：可减少 12 类稀释（chrome 5 类占 325/668 train rows），但仍需 1 GPU train run 且 M785 数据已用尽、Help/File 回归原因未完全确定；成本/风险高于零训练集成；保留为 (a) 失败后的可选新预注册路线，不本轮选。
- **候选 (c) NPP 组合链扩展（5-step 可逆菜单序列 + Replace All 可逆多步磁盘闭环，同一 own NPP/doc；冻结 M765 v2；0 训练/0 采集）**：可行高概率（M788 5-step 15/15 + M773/M779 Replace All 3/3），但完全 in-domain NPP 重复已验证能力，跨应用泛化价值低；保留为 (a) 失败后的 fallback lever（另行预注册）。
- **候选 (d) 其他第 8 app/10¹⁰ 对照**：其他第 8 app 按 M775 复核数据/恢复风险更高；10¹⁰ 本地无权重离线不可测；不选。

## 2. M791 离线集成评估预注册（`791-ok`；0 训练/0 采集/0 live；桌面无关）
### 2.1 命名产物
- `experiments/computer_use/m791_firefox_ensemble_eval.py`（先 py_compile + `--dry-run` 验证两 checkpoint/vocab/params/eval 集/公式/无写 checkpoint；仅离线评估时运行）
- `results/computer_use/m791_firefox_ensemble_eval.json`、`results/computer_use/M791_RESULTS.md`（可选 `results/computer_use/M791_PREP.md` 如本轮仅 prep）
- 更新 GOAL v3.213、report v3.240、M486、state v1057（0 训练/0 采集/0 live；预算不变）
### 2.2 数据/模型/协议
- 固定 eval 集：M782 canonical `m782_firefox_capture.json` 中与 M783/M786 完全相同的 eval 13 屏（seqs [2,6,10,13,17,21,25,29,33,36,38,40,1]；12 Alt+1 非 Alt；149 pairs = 菜单 7×12=84 + chrome 13×5=65）；仅用于评估，不入训练（0 训练）；V_ff=12 词表来自 `m782_firefox_vocab.json`；两 checkpoint 必须 arch=GuiGroundV5、n_params=188,588、vocab=V_ff、mask [0,0,2560,1400]；合计 377,176 params ≤10⁸（断言）。
- 对每个 eval pair：独立加载两模型计算 `heat_v1 = M754._heat_of_one(model_v1, img_t, wi, dev, bs=64)` 与 `heat_v2`（同一图像/词索引）；`heat_ens = 0.5*(heat_v1+heat_v2)`（float32 平均，固定公式）；用相同 client_mask/gt_mask 与 M754._metrics 计算 `masked_top1`（xy/logit/in_gt）、`gt_rank_masked`、`gt_margin_to_masked_top1`、topk；失败混淆同 M783/M786（pred_in_other_gt）。记录单模型 v1/v2 基线结果作为对照（预期复现 49/84 与 56/84；若数值/加载差异如实记录不强制）。
- **判据 `791-ok`（全部通过）**：执行门 M790_PREREG 存在；脚本 py_compile + `--dry-run` 通过；两 checkpoint 资产/参数/词表/eval 集断言通过；0 训练/0 采集/0 live/desktop untouched；**集成 policy 菜单 7 标签 fresh eval 整体 top1 ≥80.0% 即 ≥68/84**（同固定 eval；14/84 提升目标）；报告各标签 hits/n（File/Edit/Search? 注：Firefox 菜单为 File/Edit/View/History/Bookmarks/Tools/Help 7 标签）、混淆、失败 pred_xy；chrome 5 标签集成结果仅诊断报告；报告单模型基线对比；JSON/MD/check_status_numbers/命名 commit+push。
- **M791 partial/negative**：任一判据失败（集成菜单 top1 <68/84 或资产/断言失败）→ `791-partial`，**不进入 M792 live**；按 §5 记录并**关闭当前 Firefox 路线（v1/v2/ensemble 均未达 80%；不盲训）**；回退候选 (c) NPP 组合链扩展（另行预注册）或其他新预注册；旧结果/边界不变。
- 预算：M791 离线推理（预计 ~2–4min GPU；desktop-free；0 训练/0 采集/0 live）；今日 2026-12-31 预算不变（train 4/11.17min、collect 4、live 9）。

## 3. M792 条件 live 预注册框架（仅当 `791-ok`；另行细化执行预注册）
- 仅当 M791 `791-ok` 后执行；own Firefox temp profile per trial（同 M781 §4 安全协议：base 用户 Firefox pids 不 kill、仅 own delta kill、own 窗口外黑遮罩/仅本地 about:preferences、cleanup/guard0/nonown0/errors[]、0 训练/0 采集、needs_desktop=true）；使用**两冻结模型等权热图集成**（377,176 params ≤10⁸；不微调）；任务 Part1 纯 screenshot-only 可逆 Alt 菜单序列 File→View→Tools（3 steps；GT File[0,0,32,20]/View[66,0,39,20]/Tools[235,0,41,20]；每 step 基线稳定门→对每个目标词计算两模型热图并 0.5 平均→masked top1 pred 若 in GT/client 才点击→1.2s 验证菜单打开→Esc→restore≤3 pd_restore<0.05→下一步；Part2 preferences 搜索若 M782 无唯一 clean 搜索框标签则跳过/诊断（同 M781 §4 边界））；判据框架：≥2/3 trials 3/3 steps strict、聚合 step strict ≥8/9、restored 9/9、pred_in_client 9/9、menu_opened ≥8/9、cleanup/guard0/nonown0/errors[]；若 partial 不宣称 Firefox live 可用/记录并回退。M792 执行前另写完整预注册/脚本并检查 §7.1 防抖动与桌面。

## 4. 边界与纪律
- M790 本步 docs/offline only：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果/checkpoint/vocab80/M758/M767/M768/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/v3.4/v3.5；不触碰 GIMP/QGIS/explorer/用户文件/凭据/系统设置。
- Firefox 仍 in-domain 定向专家路线（非 held-out 泛化证明）；degraded scope 无 about:addons 数据；两模型共享 M782 数据源；即使 791-ok 仅离线同 eval 结果，不宣称 live/通用 GUI；动态 chrome/UIA 残差边界保留。
- 10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；不宣称 1/100 live 延迟（集成推理时间 2× 单模型仅报告）；未对 Qwen 重跑对照（8B≠10¹⁰）。
- 预算：今日 2026-12-31 train_runs_today=4、train_minutes_today=11.17（cap600）、collect_sessions_today=4（cap unlimited）、live_sessions_today=9 不变（M790 0/0/0）；M791 0 训练/0 采集/0 live（离线推理）；M792 若执行记 live +1。
- 下一步 M791：写 `experiments/computer_use/m791_firefox_ensemble_eval.py`（py_compile + `--dry-run`）→ 若 §7.1 允许（≥20min 或离线评估按小额只读；离线 eval 无训练/采集可执行；若 <20min 可先 prep/dry-run 并记录）执行固定 eval 离线集成评估（0 训练/0 采集/0 live；预计 ~2–4min GPU）；判定 `791-ok` 或 partial；保存 JSON/MD、更新 GOAL v3.213/report v3.240/M486/state v1057、check_status_numbers、命名 commit/push、observer ingest。
