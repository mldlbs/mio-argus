# M781 预注册（下一 goal-level lever：第 8 个开源 app Firefox 有界分阶段可行性试点预注册；M781 本步 docs/offline 0 训练/0 采集/0 live；执行步 M782 capture → M783 train/offline eval → M784 live）

> 日期：2026-12-31（M780 capstone v3.4 后，状态 next_action = M781；运行开始 08:08:49 距 last_run 2026-12-31T07:39:46 = 29m03s ≥20min；本步 **docs/offline only**：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果/checkpoint/vocab80/M758/M767/M768/M771/M773/M776/M779/M780/v3.4）
> 背景：M780 capstone v3.4 已收口 7 应用 28 目标 768-ok（旧 vocab80 路线）+ NPP Replace All 可逆多步磁盘闭环 773-ok + NPP 多步可逆菜单序列 776-ok + NPP 组合链 779-ok（in-domain 第 7 应用）；剩余缺口=广义 H'（跨应用泛化/通用 GUI/反馈语义盲区）、10¹⁰ 离线 parity 未测、应用覆盖仅 7（第 8 app 在 M775/M778 仅只读评估后推迟：无 ready app，需新采集/训练+恢复安全）。按 §9.1 评估下一 lever 并预注册。

## 1. 候选只读评估（docs/offline；0 桌面/0 采集/0 训练/0 live）
- **候选 (a)（选定）：第 8 个开源 app Firefox 有界分阶段可行性试点**（Stage M782 采集 → M783 新独立词表小模型训练+离线评估 → M784 guarded live；每阶段有硬 halt 门，不达标即停，不盲采/不盲训/不盲 live）
  - **既有只读证据**：
    - M696 采集：Firefox 2 屏 / 129 UIA 标注（preferences_page 58、addons_page 71），英文 UIA 标签含菜单栏 `File/Edit/View/History/Bookmarks/Tools/Help`（M696 rect：File[0,0,32,20]/Edit[32,0,34,20]/View[66,0,39,20]/History[105,0,54,20]/Bookmarks[159,0,76,20]/Tools[235,0,41,20]/Help[276,0,39,20]）及 preferences/addons 控件；与旧 vocab80 0 匹配（英文 UI），需独立新词表/新 checkpoint。
    - M703–M710 live：Firefox 可用 own temp profile `firefox.exe -profile <temp> -no-remote` 隔离启动并只清理 own delta pids（M673 helper）；M704/M705 about:preferences 搜索框（Edit-only rect [316,149,604,32]）输入 `tracking` 命中 3–4 条 track 文本，清除+Esc 后 **visual restore pd_restore 0.00225–0.00304 (<0.05)**、nav 不变；M707/M708 about:addons 搜索 2/3–3/3，pd_restore 0.043–0.044 (<0.05)，动态 chrome UIA 残差 1–4 个（地址栏右键项等，已知边界）；M710 统一套件 Firefox prefs 2/3、addons 3/3。即：**视觉恢复与 own temp profile 隔离有既有证据**；缺口=无 Firefox 英文任务词表小模型（截图 grounding）+ 未见 screenshot-only 菜单策略 live，且 Firefox 菜单栏默认隐藏需 Alt 显示（需在 M782 采集验证）。
    - 风险与边界：动态 chrome（地址栏/右键项）导致 UIA 残差不稳 → live 恢复判据坚持视觉 `pd_restore<0.05` + nav/页面不变 + 动态 UIA 残差仅记录（沿用 M705/M708 边界）；菜单栏需 Alt 显示 → 采集/ live 必须先验证 Alt 可见菜单栏及 7 标签 UIA rects 与截图一致，否则 halt；不触碰用户默认 profile/用户 Firefox 进程/凭据/系统设置。
  - **为什么选 Firefox**：英文 UIA 干净且菜单栏 7 标签 rect 明确；视觉恢复已有 0.002–0.044 证据（<0.05）；own temp profile 隔离成熟；相比 VS Code（Electron 异步基线不稳/Save As 2/3–3/3）恢复风险更低。试点直接推进 **apps 覆盖 7→8（+跨应用泛化证据）**，检验小模型 recipe 能否扩展到新真实开源应用，符合 H' 的跨应用通用性方向。
- **候选 (b) NPP 5-step 更长菜单序列 / 组合链扩展**（frozen M765 v2；0 训练/0 采集）：可行低风险，但主要重复已验证 NPP 菜单步骤（M767 15/15、M776 9/9、M779 9/9），新增跨应用泛化价值有限；保留为 **fallback lever**（若 Firefox 试点在任一 halt 门失败则回退）。
- **候选 (c) 其他第 8 应用**（只读复核，M775 结论保留）：Pinta UIA 0/0+标定 fail/undo 残差（M338–M340）；Tiled UIA 15/2 稀疏；Everything 无闭环价值；VS Code Electron 异步基线不稳/Save As 2/3–3/3（M703–M710）且 UIA 207 但恢复协议需重做；Obsidian UIA 4 阻塞；Inkscape/Scribus/Blender/FreeCAD/KiCad 仅旧 M4/M5 非点击剂量数据、重/恢复/安全风险高；draw.io 无 exe；GIMP/QGIS 不触碰。均不优先。
- **选择理由**：Firefox 试点在既有证据上成本可控（1 次 own-profile 采集 + 1 次 ~2–4min 小模型训练 + 1 次 guarded live，均分阶段硬门），直接推进应用覆盖/跨应用泛化；优于重复 NPP in-domain 序列或高风险/证据不足的其他应用。诚实边界：Firefox 仍为 **in-domain 定向专家路线（非 held-out 泛化证明）**；不替代 10¹⁰ parity（本地无权重/离线未测）；不宣称通用 GUI 已解。

## 2. M782 采集预注册（Firefox own-profile 采集；`782-capture-ok`；needs_desktop=true；1 采集会话，0 训练/0 live）
### 2.1 命名产物
- `experiments/computer_use/m782_firefox_capture.py`（先 py_compile；仅采集时运行；内置桌面探测 2560×1440）
- `results/computer_use/m782_firefox_capture.json`、`results/computer_use/M782_RESULTS.md`、`results/computer_use/m782_firefox_vocab.json`（独立新词表 JSON）
- 截图/临时：`artifacts/computer_use/m5v/noncanvas_ground/m782_firefox_screens/`（仅 own Firefox 窗口区域，非窗口桌面黑遮罩）；临时 profile 验证后删除
- 更新 GOAL v3.203、report v3.230、M486、state v1047（collect_sessions_today +1 记 1；0 训练/0 live）
### 2.2 安全与会话协议
- 运行前记录已有用户 Firefox pids（`M673.get_firefox_pids()` 作为 base_pids），**绝不 kill 用户 Firefox**；仅 kill own delta pids（`M673.kill_pids(delta, marker=...)`）；不触碰默认 profile/用户标签/书签/密码/扩展。
- 仅 own 临时 profile：`tempfile.mkdtemp(prefix="m782_ff_")`；启动 `firefox.exe -profile <temp> -no-remote about:preferences`；最大化/前台（`ensure_fg_retry`）；仅 own 主窗截图。
- 隐私：截图后立即将 own Firefox 主窗 client/窗口 rect 之外区域置黑（或仅保存 own 窗口裁剪+offset；保存图不得包含其他应用/桌面/用户数据）；仅访问本地 `about:preferences`、`about:addons`、`about:blank` 等本地页面；不登录、不联网登录、不下载/安装、不改系统设置。
- 采集状态（每状态截图 2560×1440 黑遮罩图 + UIA 标注，保存在 JSON，不训练）：`about:preferences` 各面板（General/Home/Search/Privacy & Security 等可用面板）、`about:preferences` 搜索框状态（空/聚焦，不输入敏感内容）、`about:addons`（主/搜索框空）、主页面按 `Alt` 显示菜单栏（File/Edit/View/History/Bookmarks/Tools/Help）与菜单打开/关闭状态（仅打开后 Esc 关闭、不点命令）。目标 ≥30 张唯一屏（train ≥20 + fresh eval ≥10），每状态去重；同一状态可做轻微滚动/焦点变化但不得将 eval 屏与 train 屏路径重叠。
- UIA 标注：复用 M764/M696 `annotate_hwnds` 思路，过滤可见英文标签且 rect 在 own 窗口内、面积合理；保存 `text/role/rect/enabled`；生成独立词表 `V_ff=12` 候选标签（必须含菜单栏 7 标签 `File/Edit/View/History/Bookmarks/Tools/Help`；其余 5 个从 Firefox 稳定英文控件中按出现次数/唯一 rect 选，如 Search 框/偏好面板标签；若某候选 rect 歧义或非英文则剔除并替换，最终 12 标签写入 `m782_firefox_vocab.json`，与旧 vocab80 独立）。
- 判据 `782-capture-ok`：桌面探测 2560×1440 OK；无已有用户 Firefox 被 kill（base/delta 记录）；仅 own temp profile；≥30 唯一屏/≥10 fresh eval 屏且 train/eval 截图路径无交集；**7 个菜单栏标签在每个 Alt 菜单屏的 UIA rect 存在且与已知 rect 一致（至少 ≥6 个 Alt 菜单屏含全部 7 标签；File/Edit/View/History/Bookmarks/Tools/Help 每个 ≥6 屏）**；V_ff=12 标签各 ≥20 clean rows（train+eval 总计兼报告 split 计数）；隐私遮罩校验（非窗口区域像素全黑或仅保存窗口裁剪）；cleanup 核对（own delta pids 全 kill、temp profile 删除、无可见 own Firefox 窗口、guard_violations=0、nonown_new_windows_total=0、errors=[]）；JSON/MD/check_status_numbers/命名 commit+push。
- **M782 halt**：桌面不可用/已有用户 Firefox 处理失败/Alt 菜单栏不显示或 7 标签 rect 不一致/<30 屏/<10 eval 屏/V_ff 标签不足 → `782-partial`，**不进入训练/live**；记录 partial、保留旧结果、回退候选 (b) NPP fallback；不盲采/不重复同配置。
- 预算：1 采集会话（own temp Firefox，预计 ~5–10min）；0 训练/0 live；needs_desktop=true；今日 2026-12-31 预算 collect 0→1（cap unlimited）、train 1/1.95min、live 8 不变；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置。

## 3. M783 训练+离线评估预注册（Firefox recipe v1；`783-ok`；0 采集/0 live；桌面无关；1 GPU train run）
### 3.1 命名产物
- `experiments/computer_use/m783_firefox_expert_v1.py`（先 py_compile + `--dry-check`；训练前必须 `python experiments/paper/nightly_audit.py --fast` exit 0 且 crop_fit/label_health PASS；内置预算闸门：仅当 M782 verdict=`782-capture-ok`、budget date 当前日、train_minutes_today+预计 ≤ 当日上限 [工作日 600min；单次 ≤90min] 且 `train_runs_today` 未违反当日规则时允许）
- checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m783_firefox_v1.pt`；`results/computer_use/m783_firefox_crop_v1.json`、`results/computer_use/M783_RESULTS.md`；更新 GOAL v3.204、report v3.231、M486、state v1048（1 GPU run，预计 2–5min，0 采集/0 live）
### 3.2 数据/模型/配方
- 数据仅用 M782 own-window masked 截图（**不使用 M696 Firefox 全屏截图训练，避免隐私与遮罩不一致**）：train = M782 train split（≥20 屏），eval-only = M782 fresh eval split（≥10 屏，路径无交集）；清理 task 标注：7 个菜单栏标签在 Alt 菜单屏的精确菜单栏 rect（File/Edit/View/History/Bookmarks/Tools/Help），其余 5 标签仅在对应状态屏的 clean 唯一控件 rect（歧义/多 rect 排除）；每标签 train ≥20 行、eval ≥10 行（断言）。
- 独立词表 `m782_firefox_vocab.json` V_ff=12（旧 vocab80/旧 7 checkpoint/M758 路线不改）；模型 `GuiGroundV5(12)` = **188,588 params ≤10⁸**（脚本断言）。
- 配方沿用 NPP recipe v2（v1 for Firefox）：EPOCHS=70、BATCH=32、Adam LR=1e-3、SEED=0、POS_W=20、MAX_TRAIN_ANN_PER_EP=1400、mild aug、BCEWithLogits、edge padding MAX_PAD=64（replicate）、rare-label oversample 每标签每 epoch 至少 15、每 epoch crops ≤400 断言；单 GPU 训练预计 2–5min（≤90min）；记录 loss/edge_pad_count/seconds。
- 离线评估协议：M749/M736/M754 精确 sliding raw_max stride 128×96、cell 4px、crop 512×288；Firefox mask = own 主窗 client rect（M782 meta 记录，脚本断言与已知 2560×1440 一致）；计算 masked top1、gt_rank_masked、gt_margin_to_masked_top1、各标签 hits/n/混淆；菜单栏 7 标签整体+各 label 报告，其余 5 标签诊断报告。
- 判据 `783-ok`：`training_ok`（train_seconds ≤5400；params==188,588≤10⁸；0 采集/0 live/desktop untouched；audit gate PASS）；**菜单栏 7 标签 fresh eval 整体 top1 ≥80.0%**（≥10 屏×7=≥70 实例，需 ≥56/70；每个标签报告 hits/n 诊断目标 ≥70%）；V_ff 其余标签报告诊断不强制；train/eval 截图路径无交集断言通过；JSON/MD/check_status_numbers/命名 commit+push。
- **M783 partial/negative**（训练失败/超 90min/菜单栏整体 <80%/audit fail）→ `783-partial`，**不进入 live**；按 §5 换路/降级（扩采/调配方/回退 NPP fallback；不盲目重复同配置）；旧结果/边界不变。
- 预算：今日 2026-12-31 train_runs_today 1→2、train_minutes_today 1.95→约 4–7min（≤600）；collect 1 不变；live 8 不变；0 采集/0 live；needs_desktop=false。

## 4. M784 guarded live 预注册（Firefox own-profile 可逆菜单序列 + preferences 搜索恢复；`784-ok`；0 训练/0 采集；needs_desktop=true；1 live 会话）
### 4.1 命名产物
- `experiments/computer_use/m784_firefox_live_guarded.py`（先 py_compile + `--dry-run` 验证 checkpoint/vocab/targets/GT/计划；仅 live 时运行）；结果 `results/computer_use/m784_firefox_live_guarded.json`、`results/computer_use/M784_RESULTS.md`；截图/临时 `artifacts/computer_use/m5v/noncanvas_m672/m784_scratch/`；更新 GOAL v3.205、report v3.232、M486、state v1049（1 live 会话；0 训练/0 采集）
### 4.2 模型/会话/协议
- 仅单冻结 M783 checkpoint（V_ff=12，188,588 params；0 训练/不微调）；旧 checkpoint/vocab80/M758/M767/M768/M771/M773/M776/M779/M780 未改。
- 每 trial 独立 own Firefox temp profile（`m784_ff_*`）+ `-profile <temp> -no-remote about:preferences`；记录 base 用户 Firefox pids 并不 kill；仅 own delta pids kill_tree/kill_pids；最大化/前台校验；已有用户 Firefox 不触碰；桌面探测 2560×1440；仅 own 前端；own temp 删除；非 own 新窗严格 guard0/nonown0/errors[]；clipboard 不使用（若搜索输入策略需要剪贴板 fallback 必保存/恢复且 never log/left_own_token=false；优先 UIA set_edit_text+readback）。
- **每 trial 同一 own Firefox/页面顺序执行**：
  - **Part 1 可逆菜单序列（纯 screenshot-only，3 steps：File → View → Tools）**：每 step：确保 own Firefox 前台无 own extra/菜单 → 按 `Alt` 显示菜单栏并等 0.5s → 基线双截图稳定门（max5/0.6s/pd≤0.01）→ screenshot-only sliding raw_max（M783 模型 + Firefox mask，GT 仅评分用 M782 采集 rect：File[0,0,32,20]/View[66,0,39,20]/Tools[235,0,41,20]）预测目标标签 → pred 不在 GT/client 不盲点（失败安全退出）→ 点击 pred → 1.2s → 验证菜单打开（pd_after>0.01 或 own popup/menu UIA 项可见；记录 menu_opened）→ Esc → restore 循环≤3（无可见菜单/own extra、own Firefox 前台、`pd_restore<0.05`；必要时重按 Alt 使菜单栏状态与基线一致）→ 下一步（同一 Firefox/同一页面，不重启）；step strict = pred_in_gt + menu_opened + restored。
  - **Part 2 可逆 preferences 搜索（语义反馈 + 视觉恢复）**：仅当 M782 vocab 中具有唯一 clean rect 的搜索框标签（preferences Edit 搜索框；M704 已知 rect [316,149,604,32]，M782 必须确认唯一 clean 标注，否则 Part 2 降级为诊断/跳过并记录）→ 截图-only 预测搜索框（GT/客户端 gate；pred 不在 GT/client 不盲点）→ 点击 / UIA 定位 Edit → 输入策略 A **UIA Edit `set_edit_text("tracking")` + readback==token**（B 剪贴板保存-恢复粘贴 fallback 仅文本/空，永不记录内容/立即恢复；C 无回读→不继续/安全关闭）；验证 UI 响应（UIA 文本命中 `tracking`/`Enhanced Tracking Protection`/`track` 等 ≥1 或 pd_after>0.01）；清除（UIA set_edit_text("") 或 Ctrl+A Backspace + readback 空）；Esc；等待静置；视觉恢复 `pd_restore<0.05`、页面/nav 不变、无设置保存/无偏好改动磁盘；动态 chrome UIA 残差（地址栏右键项等）按 M705/M708 边界仅记录不强制 0；记录 readback/response/restore/残差。
  - 每 trial 记录：Part1 3 steps 明细（pred_xy/in_gt/in_client/logit/rank/margin/infer_seconds/menu_opened/pd_after/restore_attempts/pd_restore/failure_reasons）+ Part2 明细（search pred/readback/response/restore/pd_restore/dynamic_uia_residual/failure_reasons）+ steps_count/seconds/errors；全局 launched/own pids killed、temp 删除、无可见 own Firefox、cleanup_ok、guard0/nonown0/errors[]。
- 判据 `784-ok`（全部通过）：执行门 M781_PREREG/M782 `782-capture-ok`/M783 `783-ok` 存在；脚本 py_compile/`--dry-run`；桌面探测 OK；1 live 会话；0 训练/0 采集；仅 own temp profile；cleanup_ok=true/guard0/nonown0/errors[]/clipboard 未残留；**≥2/3 trials 组合成功 = Part1 3/3 steps strict AND Part2 成功（若 Part2 可执行；若 M782 无唯一搜索框标签则 Part2 仅诊断且不计入组合成功，需在报告明确）**；Part1 聚合 step strict ≥8/9、restored ≥9/9、pred_in_client 9/9；Part2 若执行：每个实际输入 readback_ok=true==token、UI 响应命中、视觉恢复 pd_restore<0.05、页面/nav 不变、无设置保存；报告每 trial/step/phase 预测/恢复/残差/秒数；不做 1/100 延迟主张；JSON/MD/check_status_numbers/命名 commit/push。
- **M784 partial/negative**：任一判据未达 → `784-partial`，不宣称第 8 应用 live 可用/不进入 v3.5 主结果；按 §5 换路/降级（分析失败组件/回退候选 (b) NPP 5-step 或重新预注册）；旧结果/边界不变。
- 预算：1 live 会话（预计 ~2–5min）；0 训练/0 采集；needs_desktop=true；今日 live_sessions_today 8→9（若执行日同 2026-12-31）；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置。

## 5. 边界与预注册纪律
- M781 本步 docs/offline only：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果 JSON/checkpoint/vocab80/M758/M767/M768/M771/M773/M776/M779/M780/capstone v3.4；不触碰 GIMP/QGIS/用户文件/凭据/系统设置。
- Firefox 仍为 **in-domain 定向专家路线（非 held-out 泛化证明）**；即使 `784-ok` 也仅证明指定可逆菜单序列/搜索任务在 Firefox own-profile 上成立，不覆盖全部 Firefox 控件/通用 GUI；动态 chrome/UIA 残差/视觉恢复边界如实记录。
- 10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；不宣称 1/100 live GUI 延迟；M782/M783/M784 未对 Qwen 重跑对照（8B≠10¹⁰）。
- 预算：今日 2026-12-31 train_runs_today=1、train_minutes_today=1.95（cap600）、collect_sessions_today=0（cap unlimited）、live_sessions_today=8 不变（M781 0/0/0）；后续 M782 记 1 采集；M783 记 1 GPU run；M784 记 1 live；每步先检查 §7.1 防抖动与预算闸门。
- 下一步：M782 先写 `experiments/computer_use/m782_firefox_capture.py`（py_compile + 桌面探测 + 用户 Firefox base pids 记录）→ 按 §2 执行 1 次 own-profile 采集（needs_desktop=true；本步 0 训练/0 live）；结果 `782-capture-ok` 或 partial；随后 M783/M784；回退候选 (b) NPP 5-step 仅在 halt 时启用并另行预注册。
