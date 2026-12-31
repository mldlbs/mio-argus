# M782 结果：Firefox own-profile 采集（第 8 个开源 app 分阶段试点 stage 1）**`782-capture-ok`（canonical attempt3，degraded scope：about:addons states 未采到，已诚实记录；40 唯一屏 train 27 / fresh eval 13；23 Alt 菜单屏全部含 7 菜单栏标签精确 rect；V_ff=12 各 ≥20 clean rows；隐私黑遮罩/cleanup/guard0/nonown0/errors[]；0 训练/0 live；3 采集会话）**

> 日期：2026-12-31（M781 预注册后，状态 next_action=M782；运行开始 08:38:49 距 last_run 2026-12-31T08:11:42 = 27m07s ≥20min；桌面探测 OK 2560×1440；运行前无已有用户 Firefox 进程 `ff_procs []`；按 `M781_PREREG.md` §2 执行；0 训练/0 live）
> 成本：**3 次采集会话**（attempt1 partial 118.7s + attempt2 partial 104.5s + attempt3 canonical 110.9s = 334.1s ≈5.57min；无训练/无 live/无用户数据）；今日 2026-12-31 预算：train_runs_today=1 / train_minutes_today=1.95（cap600）、collect_sessions_today=3（cap unlimited）、live_sessions_today=8；仅 own Firefox temp profile `m782_ff_*` + own-window-outside black mask；未触碰用户 Firefox/默认 profile/凭据/系统设置/GIMP/QGIS/explorer/其他应用。
> 证据（canonical attempt3）：`experiments/computer_use/m782_firefox_capture.py`（py_compile 通过；导航改 Settings sidebar UIA 分类点击，不再用未验证的 Ctrl+L）→ `results/computer_use/m782_firefox_capture.json`、`results/computer_use/m782_firefox_vocab.json`；截屏 40 PNG `artifacts/computer_use/m5v/noncanvas_ground/m782_firefox_screens/`；attempt1/2 partial 保留 `results/computer_use/m782_firefox_capture_attempt1_partial.json` (`m782_firefox_capture_attempt2_partial.json`)、`m782_firefox_vocab_attempt1_partial.json` (`..._attempt2_partial.json`) 与截图目录 `m782_firefox_screens_attempt1_partial/`、`m782_firefox_screens_attempt2_partial/`；预注册 `results/paper/M781_PREREG.md`。

## 1. 模型/会话/协议（attempt3 canonical）
- **会话安全**：记录 base user Firefox pids（本次 `[]`）绝不 kill；仅 own temp profile `m782_ff_*`；`firefox.exe -profile <temp> -no-remote about:preferences` 启动 1.53s 找到 `MozillaWindowClass` 主窗，最大化/前台（2560×1440；窗口 rect [0,0,2560,1400]，bottom 40px 遮罩 102,400 px，所有屏 outside_black_verified=true；非 own 窗口区域全黑，仅 own Firefox 内容）。
- **状态采集（degraded scope）**：通过 UIA 点击 Settings 侧栏 15 个分类（Account and sync / Home and startup / Search / Privacy and security / Passwords and autofill / Appearance / Downloads / Tabs and browsing / Accessibility / Languages / AI controls / Permissions and data / Firefox Labs / About Firefox / More from Mozilla）各捕获 no-alt + Alt 菜单栏状态（最短 3 类另加 scrolled）；随后本地 Settings 搜索框（UIA Edit `￼` rect [316,149,604,32]）输入 `tracking`、`privacy`（本地过滤，不保存设置）并清空，捕获 no-alt/Alt；在 Settings 页打开 File/View/Tools/Help/Bookmarks 菜单（只打开后 Esc，不点任何命令）捕获 5 个 menu-open 屏；全部仅本地 `about:preferences` 页面，无登录/下载/系统设置修改。
- **未捕获 about:addons（deviations，诚实记录）**：attempt1 因 Ctrl+L 地址栏 Enter 未生效/未验证导致 35 屏均为 Settings 页 + 地址栏下拉（自检发现，invalid for training，保留 partial；视觉自检在 M783 前完成，未进入训练）；attempt2/3 修复导航后 Settings 分类/搜索/菜单 40 屏有效，但侧栏 `Extensions and themes` 不在 UIA 树、`Ctrl+Shift+A` 未切换活动页（title 仍 Settings；无 addons 屏），按 §5 三次失败即停/降级，不再重复采集；`addons_page_loaded=false` 记录为诊断。M781 硬判据 `782-capture-ok` 全部通过（见 §2）；M783 仅用 M782 有效 40 屏，不含 addons 屏。
- **UIA 标注/独立词表**：每屏保存 UIA 标注（text/label/role/rect/enabled）；`V_ff=12` 独立词表 `m782_firefox_vocab.json`：**7 菜单栏标签** `File/Edit/View/History/Bookmarks/Tools/Help`（Alt 屏精确 rect [0,0,32,20]/[32,0,34,20]/[66,0,39,20]/[105,0,54,20]/[159,0,76,20]/[235,0,41,20]/[276,0,39,20]）+ **5 可见浏览器 chrome 控件** `Open a new tab / Search and manage tabs / Reload / Sidebars / Extensions`；与旧 vocab80 独立；旧 checkpoint/vocab80/M758 路线未改。

## 2. 结果（canonical attempt3，`m782_firefox_capture.json`）
| 指标 | 结果 | 判据/说明 |
|---|---:|---|
| **唯一屏** | **40**（40 PNG；skipped_duplicates 7） | ≥30 PASS |
| train / fresh eval 屏 | **27 / 13**（路径无交集） | train≥20 / eval≥10 PASS |
| Settings 分类点击 | **15/15** 全部成功（no-alt+Alt） | 导航有效验证 |
| Alt 菜单屏 | **23**（含 menu-open 5 屏） | ≥6 PASS |
| Alt 含 7 菜单栏标签精确 rect | **23/23 屏全含全部 7 标签** | ≥6 屏 PASS |
| V_ff=12 clean rows | File/Edit/View/History/Bookmarks/Tools/Help **各 23**（7×23）；Open a new tab/Search and manage tabs/Reload/Sidebars/Extensions **各 40**（5×40） | 每标签 ≥20 PASS |
| Settings 搜索状态 | tracking / privacy / cleared（no-alt+Alt 各 6 屏；本地过滤） | 仅本地，不保存设置 |
| about:addons states | **0**（deviated；见 §1） | 诊断记录，degraded scope |
| 隐私遮罩 | **40/40** outside_black_verified=true；每屏 masked 102,400 px（窗口 rect [0,0,2560,1400] 外置黑） | PASS |
| cleanup / guard | own pids [2816,16552,21356,21532,25272,26136,36644,41332,41544] 全 kill；remaining_delta=[]；temp removed；own visible=[]；guard_violations=0；nonown_new_windows=[]；errors=[]；cleanup_ok=true | PASS |
| **判定** | **`782-capture-ok`**（criteria 全 true；degraded scope 记录） | 可进入 M783（仅用 40 屏） |

- **Attempt1 partial（保留）**：118.7s，verdict partial（`attempt1_invalid_navigation_partial`）；`Ctrl+L` URL 输入后 Enter 未导航（截图为地址栏下拉 + Settings 页）；35 屏对训练无效（自检发现，未用于训练）；仅 own temp profile/遮罩；cleanup/guard 正常；自动词表曾误选隐藏 UIA 标签（AI controls 等），attempt2 起固定为 5 个可见 chrome 控件。
- **Attempt2 partial（保留）**：104.5s，40 有效 Settings 屏（与 attempt3 同构；非 canonical），但 `Extensions and themes` 不在 UIA 导致 addons 未采到；verdict partial（`attempt2_partial_missing_addons`）；cleanup/guard 正常。
- **Attempt3 canonical**：110.9s；40 有效屏；attempt2 同构数据 + menu-open 5 屏（Help 打开重复 1 次跳过）；`Ctrl+Shift+A` addons 仍未加载，按 §5 停采并降级，记录 deviation；全部硬判据通过。

## 3. 诚实边界
- **degraded scope**：about:addons 屏未捕获（3 次采集失败后按 §5 停止；原因=侧栏链接不在 UIA、Ctrl+Shift+A 未切换活动页）；M783 仅用 Settings 15 分类 + 本地搜索 + Alt 菜单/菜单打开 40 屏训练/评估；M784 live 若执行仅覆盖 Settings/Alt menu 任务，不覆盖 about:addons；后续如需要 addons 应另行预注册修复导航（不盲目重复同配置）。
- Firefox 仍为 **in-domain 定向专家路线（非 held-out 泛化证明）**；M782 仅为数据采集（0 训练/0 live），不宣称任何能力/通用 GUI；M784 若成功也仅指定可逆菜单序列/搜索任务成立；菜单纯 screenshot-only、搜索输入若用 UIA 则如实记录。
- 动态 chrome/UIA 残差边界保留；M758/M768/M765/M767/M771 partial/M773/M776/M779/M780/v3.4 结果与边界原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；无 1/100 live 延迟主张；未对 Qwen 重跑对照（8B≠10¹⁰）。
- 隐私：仅 own Firefox 窗口内像素（窗口外黑遮罩）；仅本地 about:preferences 页面；无用户默认 profile/标签/书签/密码/扩展数据；无其他应用/桌面数据入训练；不登录/不下载/不改系统设置；未触碰 GIMP/QGIS/explorer/用户文件。
- 预算：今日 2026-12-31 train_runs_today=1、train_minutes_today=1.95（cap600）、collect_sessions_today=3（cap unlimited；M782 三次采集会话 334.1s）、live_sessions_today=8。

## 4. 下一步（M783：Firefox recipe v1 训练+离线评估；按 M781_PREREG §3；0 采集/0 live/桌面无关；1 GPU train run）
- 写 `experiments/computer_use/m783_firefox_expert_v1.py`（先 py_compile + `--dry-check`；训练前 `nightly_audit.py --fast` exit 0 且 crop_fit/label_health PASS；内置预算闸门）；仅用 M782 40 屏（train 27 / fresh eval 13，路径无交集）与 `m782_firefox_vocab.json` V_ff=12；`GuiGroundV5(12)`=188,588 params≤10⁸；配方沿用 NPP recipe v2（70 epochs/BATCH32/Adam LR1e-3/SEED0/POS_W20/MAX_TRAIN_ANN_PER_EP1400/mild aug/BCEWithLogits/edge pad MAX_PAD64/rare oversample≥15/每 epoch crops≤400）；离线 sliding raw_max stride128×96 cell4px 512×288 + Firefox mask `[0,0,2560,1400]`（M782 窗口 rect；脚本断言/记录）；判据菜单栏 7 标签 fresh eval 整体 top1 ≥80.0%（13 eval 屏×7=91 实例需 ≥73/91；每标签报告 hits/n），其余 5 标签诊断报告；train/eval 无交集；0 采集/0 live；判定 `783-ok` 或 partial（partial 不 live）。
- 结果/文档：`results/computer_use/m783_firefox_crop_v1.json`、`results/computer_use/M783_RESULTS.md`；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m783_firefox_v1.pt`；更新 GOAL v3.204/report v3.231/M486/state v1048（train +1、collect 3、live 8）；check_status_numbers + 命名 commit/push + observer ingest。

## 5. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-31 | v1.0 | M782 Firefox own-profile 采集（第 8 app 试点 stage 1）**`782-capture-ok`（canonical attempt3，degraded scope：about:addons 未采到，§5 三次停采）**：40 唯一屏（train27/eval13 无交集）；15 Settings 分类点击；23 Alt 屏全部含 7 菜单栏标签精确 rect；V_ff=12 独立词表（7 菜单+5 可见 chrome 控件）每标签 ≥20 clean rows（菜单各23、chrome各40）；本地搜索 tracking/privacy/cleared；菜单打开 5 屏仅 Esc 不点命令；隐私遮罩 40/40（每屏 bottom 40px 外黑）；cleanup/guard0/nonown0/errors[]（9 own pids killed/temp removed/no visible Firefox）；attempt1 partial 118.7s 地址栏导航无效自检保留；attempt2 partial 104.5s 缺 addons 保留；3 采集会话共 334.1s；0 训练/0 live；边界：Firefox in-domain 非 held-out、degraded scope 无 addons、动态 chrome 保留、M758/M768/M765/M767/M771/M773/M776/M779/M780/v3.4/10¹⁰ 离线边界不变；无通用 GUI/1/100 主张；下一步 M783 训练+离线评估（仅 40 屏；1 GPU run） |
