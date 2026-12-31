# M785 结果：Firefox 定向 Alt 菜单栏采集 round2（第 8 个开源 app 分阶段试点 recipe v2 stage 1）**`785-capture-ok`（38 唯一 Alt 屏全部含 7 菜单栏标签精确 rect；6 menu-open 屏；5 chrome 控件各 38 clean rows；隐私遮罩/cleanup/guard0/nonown0/errors[]；0 训练/0 live；1 采集会话 186.7s）**

> 日期：2026-12-31（M784 预注册后，状态 next_action=M785；运行开始 10:38:59 距 last_run 2026-12-31T10:11:11 = 27m48s ≥20min；桌面探测 OK 2560×1440；运行前无已有用户 Firefox 进程 `ff_procs []`；按 `M784_PREREG.md` §2 执行；py_compile 通过；0 训练/0 live）
> 成本：**1 次采集会话**（186.7s ≈3.11min）；0 训练/0 live；今日 2026-12-31 预算：train_runs_today=2 / train_minutes_today=4.39（cap600）、collect_sessions_today=3→4（cap unlimited）、live_sessions_today=8。
> 证据：`experiments/computer_use/m785_firefox_menu_capture.py`（py_compile 通过后本运行执行）→ `results/computer_use/m785_firefox_menu_capture.json`；截图 38 PNG `artifacts/computer_use/m5v/noncanvas_ground/m785_firefox_screens/`；词表复用 `results/computer_use/m782_firefox_vocab.json` V_ff=12（未改）；预注册 `results/paper/M784_PREREG.md`。

## 1. 会话/协议（首次尝试即通过，无 partial）
- **安全**：记录 base user Firefox pids（本次 `[]`）绝不 kill；仅 own temp profile `m785_ff_*` + `firefox.exe -profile <temp> -no-remote about:preferences`；own 主窗最大化/前台；每屏冷截屏后 own Firefox 窗口 rect [0,0,2560,1400] 外底 40px 置黑（102,400 px；38/38 outside_black_verified=true）；仅本地 about:preferences；不登录/不下载/不改系统设置/不触碰用户文件/凭据/GIMP/QGIS/explorer。
- **采集**：UIA 点击 Settings 侧栏 **15 分类**（Account and sync/Home and startup/Search/Privacy and security/Passwords and autofill/Appearance/Downloads/Tabs and browsing/Accessibility/Languages/AI controls/Permissions and data/Firefox Labs/About Firefox/More from Mozilla），每分类按 `Alt` 显示菜单栏后捕获 alt 屏；本地 Settings 搜索框（UIA Edit [316,149,604,32]）依次输入 **16 个通用查询词**（tracking/privacy/sync/home/search/general/language/browser/security/cookies/theme/update/downloads/passwords/tabs/accessibility；仅本地过滤、不保存设置）每个按 Alt 捕获，最后清空并捕获 cleared alt；随后依次打开 **7 个菜单** File/Edit/View/History/Bookmarks/Tools/Help（仅打开后 Esc，不点任何命令）捕获 menu-open 屏。**全部 38 屏 alt_visible=true**；人工/视觉抽检（cat_02_alt）确认顶部真实可见 File/Edit/View/History/Bookmarks/Tools/Help 菜单栏与 Settings Search 页面。
- **跳过重复**：menu_open_History 与前一状态 sha 相同跳过 1 次（菜单打开异常/未变化，诚实记录；menu-open 实际唯一屏 6 ≥5 达标）。

## 2. 结果（`m785_firefox_menu_capture.json`）
| 指标 | 结果 | 判据/说明 |
|---|---:|---|
| **唯一 Alt 菜单屏** | **38**（38 PNG；skipped_duplicates 1） | ≥30 PASS |
| 全部屏含 7 菜单栏标签精确 rect | **38/38**（File[0,0,32,20]/Edit[32,0,34,20]/View[66,0,39,20]/History[105,0,54,20]/Bookmarks[159,0,76,20]/Tools[235,0,41,20]/Help[276,0,39,20]） | ≥30/30 全含 PASS |
| menu-open 屏 | **6**（File/Edit/View/Bookmarks/Tools/Help；History 跳过重复） | ≥5 PASS |
| Settings 分类点击 | **15/15** | 导航有效 |
| 本地搜索查询 | **16/16 + cleared**（全部本地过滤，清空） | 无网络搜索/无设置保存 |
| chrome 5 控件 clean rows（unique rect/screen） | Open a new tab / Search and manage tabs / Reload / Sidebars / Extensions **各 38** | 每标签 ≥30 PASS |
| 词表 | 复用 `m782_firefox_vocab.json` V_ff=12（7 菜单 + 5 可见 chrome 控件）；旧 vocab80 未改 | PASS |
| 隐私遮罩 | **38/38** outside_black_verified=true（每屏 102,400 px 黑遮罩） | PASS |
| cleanup/guard | base pids [] 未被 kill；own pids 10 个全 kill；remaining_delta=[]；temp removed；own visible=[]；guard_violations=0；nonown_new_windows=[]；errors=[]；cleanup_ok=true | PASS |
| **判定** | **`785-capture-ok`**（criteria 全 true） | 可进入 M786（recipe v2） |

- 数据覆盖：M785 新 38 Alt 屏与 M782 canonical 40 屏（含 23 Alt）互补；M786 按预注册将 **train = M782 train 27 屏 + M785 全部 38 屏**（菜单每标签 11+38=49 rows；chrome 27+38=65 rows；总每 epoch rows=7×49+5×65=668，≤800；无需 rare oversample 补充菜单（≥30 已满足）；edge_pad 0（in-image clamp）），**eval 固定 M782 eval 13 屏（84 menu + 65 chrome，与 M783 完全同集可对比 v1 49/84）**；M785 屏不入 eval；路径/sha 无交集。

## 3. 诚实边界
- Firefox 仍为 **in-domain 定向专家路线（非 held-out 泛化证明）**；degraded scope 仍无 about:addons 屏（M785 仅 Settings 分类/本地搜索/菜单）；M785 仅采集 0 训练/0 live，不宣称任何能力/通用 GUI；菜单栏栏位/字小/WS 资源限制等边界保留。
- 38 屏均为 own temp profile + own-window masked；无用户默认 profile/标签/书签/密码/扩展数据；无其他应用/桌面入训练数据；不登录/不下载/不改系统设置；未触碰 GIMP/QGIS/explorer/用户文件/凭据/系统设置。
- M758/M768/M765/M767/M771 partial/M773/M776/M779/M780/M782/M783/v3.4 结果与边界原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；无 1/100 live 延迟主张；未对 Qwen 重跑对照（8B≠10¹⁰）。
- 预算：今日 2026-12-31 train_runs_today=2、train_minutes_today=4.39（cap600）、collect_sessions_today=4（cap unlimited）、live_sessions_today=8。

## 4. 下一步（M786：Firefox recipe v2 训练+离线评估；按 M784_PREREG §3；0 采集/0 live/桌面无关；1 GPU train run）
- 写 `experiments/computer_use/m786_firefox_expert_v2.py`（先 py_compile + `--dry-check`；训练前 `nightly_audit.py --fast` exit 0 crop_fit/label_health PASS；内置预算闸门 weekday 600min/nonweekday 3 runs）→ 断言 M782 `782-capture-ok` + M785 `785-capture-ok`；固定 eval=M782 eval 13 屏（84 menu/65 chrome），train=M782 train 27 屏 + M785 38 Alt 屏（菜单每标签 49、chrome 65，总 rows 668/epoch；M785 不入 eval；路径/sha 无交集）；`GuiGroundV5(12)`=188,588 params≤10⁸；配方 v2：in-image clamp 采样（无负坐标 replicate padding；GT box 可 flush 边缘；edge_pad_count=0 断言）、菜单每标签每 epoch ≥30 oversample、MAX_TRAIN_ANN_PER_EP=800、epoch crops 668≤800、M687.aug_batch + scale jitter 0.85–1.15、EPOCHS=60/BATCH32/Adam LR1e-3/SEED0/POS_W20/BCEWithLogits/Firefox mask [0,0,2560,1400]；训练预计 ~5–7min ≤90min；判据 `786-ok` 需 training_ok + 断言 + 菜单 7 标签 fresh eval 整体 top1 ≥80.0%（≥68/84，对比 v1 49/84）；chrome 仅诊断；partial→`786-partial` 不 live/§5 不盲重复/回退候选 b NPP 5-step。保存 checkpoint `policy_gui_ground_m786_firefox_v2.pt`、`results/computer_use/m786_firefox_crop_v2.json`、`M786_RESULTS.md`；更新 GOAL v3.208/report v3.235/M486/state v1052（train_runs_today 2→3、train_minutes_today 4.39→+实际、collect 4、live 8）；check_status_numbers + 命名 commit/push + observer ingest。

## 5. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-31 | v1.0 | M785 Firefox 定向 Alt 菜单栏采集 round2 **`785-capture-ok`（首次尝试通过；1 采集会话 186.7s；0 训练/0 live）**：38 唯一 Alt 屏（全部 38/38 含 7 菜单栏标签精确 rect）；15 Settings 分类 + 16 本地搜索查询（本地过滤清空）+ 7 菜单打开 Esc（menu_open 唯一 6；History 重复跳 1）；5 chrome 控件各 38 clean rows；复用 V_ff=12；隐私遮罩 38/38（每屏 102,400 px）；cleanup/guard0/nonown0/errors[]（base []、10 own pids killed、temp removed、无可见 Firefox）；边界 Firefox in-domain 非 held-out、degraded 无 about:addons、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/v3.4/10¹⁰ 离线边界不变；无通用 GUI/1/100 主张；预算今日 train 2/4.39min collect 4 live 8；下一步 M786 recipe v2 训练+离线评估（固定 eval M782 eval13 对比 v1 49/84；目标 ≥68/84；1 GPU run） |
