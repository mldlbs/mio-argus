# M761 预注册（Notepad++ 第 7 个开源应用定向采集 + 独立 NPP 英文词表 manifest；collection-only，0 训练/0 live）

> 日期：2026-12-30（M760 规划后，状态 next_action = M761；运行开始 19:38:52 距 last_run 2026-12-30T19:12:35 = 26m17s ≥20min；桌面探测 OK（2560×1440）；按 `M760_PREREG.md` §2 M761 路线先写本预注册再采集）
> 背景：M758 为 6 应用/23 目标旧中文 vocab80 in-domain 套件新最佳完整结果（23/23 目标、strict/op/restored 69/69、guard0/nonown0、infer median2.29s、1479.2s；7 冻结 checkpoint 并集1,381,520≤10⁸）；M760 调研选定第 7 个开源应用 **Notepad++**（独立 NPP 英文词表/专家 checkpoint 路线，不改旧 vocab80/旧 7 checkpoint/M758 路线）。M696 4 屏 NPP 有 80 规范标签、干净 UIA 矩形；M706/M710/M711/M713 已证 NPP Replace All 可逆文件闭环 3/3（当时 M220 UIA ranker）；旧 vocab80 不匹配英文 NPP 标签。M761 做定向新数据采集，不训练/不 live。

## 1. 要产出的命名文件/目录
- `results/paper/M761_PREREG.md`（本预注册）
- `experiments/computer_use/m761_npp_capture.py`（collection-only 采集脚本：仅 own NPP 进程 + own temp text 文件；不训练/不 live）
- `artifacts/computer_use/m5v/noncanvas_m672/m761_npp_capture/`（新截图 PNG；gitignored artifacts；仅 own 最大化 NPP + own temp 文档内容，无用户数据/隐私）
- `results/computer_use/m761_npp_dataset.json`（screens + UIA GT annotations + stats + cleanup/guard/verdict）
- `results/computer_use/m761_npp_vocab.json`（独立 NPP 英文词表 manifest：V_NPP 建议 80/≤120，含 key labels 与全部标签计数；不改旧 vocab80）
- `results/computer_use/M761_RESULTS.md`（结果与判定）
- 更新：`GOAL_MILESTONES.md`（v3.178）、`M5_REAL_GUI_REPORT.md`（v3.205）、`M486_CLAIM_GAP_ANALYSIS.md`、`AUTONOMY_STATE.json`（v1021；预算 collect_sessions_today 1→2；train 不变 1 run/4.42min）

## 2. 采集协议（安全、collection-only，0 训练/0 live）
- **桌面探测**：先 `pyautogui.screenshot()`；失败 → 写 `status=desktop_unavailable, verdict=partial`，不启动应用，退出。
- **已有用户进程保护**：启动前用 psutil 检查是否存在任何 `notepad++` 进程；若有则记录并 abort（不 kill/不触碰用户 NPP 窗口/文件）。
- **仅 own 进程/临时文件**：`C:\Users\gf191\AppData\Local\Programs\oss_gui\Notepad++\notepad++.exe`（`M.APPS["notepadpp"]`）+ `-multiInst -nosession` + own `m761_scratch/` 下 4 个自建 ASCII 临时文本（`m761_doc01.txt`..`m761_doc04.txt`，内容仅 `M761_OLD M761_OLD` 重复/编号行/长段落等不同长度与行数，无用户/隐私数据）；每次启动只操作 own proc pid 窗口；结束 `M.kill_tree(proc.pid)` + 删除 own temp 文件；不触碰 explorer/GIMP/QGIS/已有 NPP/用户文件/凭据/系统设置。
- **窗口准备**：`M.wait_hwnd(proc.pid, class_filter={"Notepad++"}, timeout=20)`；`ShowWindow(SW_MAXIMIZE)`；`ensure_fg_retry(h, tries=3, 0.5s)`（M703.ensure_fg）；仅当 `GetForegroundWindow()==h`（或 own 对话框）时截图/操作；若前景非 own → 跳过该状态/记录，不发送键盘/点击。
- **每 doc（4 docs）采集状态（目标状态集，全部 own 窗口）**：
  1. `main`：own NPP 最大化主窗初始状态（4 个不同文档内容/行数）；
  2. 菜单打开状态 `menu_File`/`menu_Edit`/`menu_Search`/`menu_View`/`menu_Settings`/`menu_Tools`：用 UIA 在 own 主窗找到对应 MenuItem 矩形并点击中心（仅打开菜单，不点菜单内命令），等待 0.9s 截图+UIA 标注；随后 `Esc` 关闭并等待 0.4s；菜单 rect 必须在屏幕内/窗口内；不执行任何菜单项动作；
  3. `replace_dialog`：own 主窗前景下 `Ctrl+H`，等待 0.9s，找到 own 新对话框（标题含 替换/Replace）并一并 UIA 标注（Find what:/Replace with:/Find Next/Replace/Replace All/Close 等），截图；关闭用 Esc/Cancel/Close（UIA 候选 `["取消","Cancel","关闭","Close"]`），**绝对不点击 Replace/Replace All/Find Next/OK/Yes**，不修改文件内容；
  4. `find_dialog`：`Ctrl+F`，等待 0.8s，截图+UIA（own 对话框/主窗），Esc/Close 关闭；不输入文本/不执行查找；
  5. `preferences_dialog`：UIA 点击 `Settings` 菜单→ UIA 找 `Preferences...`/`Preferences` MenuItem 点击（仅打开），等待 1.2s，找到 own Preferences/首选项对话框并标注；截图；用 Cancel/Close/Esc 关闭（不点 OK/Apply/Save，不改设置）。
- **UIA GT 标注**：`M247.capture_uia(M.wrap(hwnd))` 读取 own 窗口候选（仅作 GT/manifest 与安全状态准备，不作策略决策；策略不参与采集）；过滤/去重同 M696/M755（text 非空、enabled、有效 rect 在 2560×1440 内、去重）；保存 raw `text` + `M687.norm_label(text)` 作为 `label`；app='notepadpp'；state 名称唯一。
- **护栏/清理**：采集前后可见顶层窗口快照；非自己新窗只记录不主动关闭（若出现安全窗标题仅记录/必要时 WM_CLOSE？采集不预期；优先 abort）；own 进程 `kill_tree`（alive 检查）；temp 文本删除；确认无可见 own NPP 残留；guard_violations=0、nonown_new_windows=[]、cleanup_ok=true；explorer/GIMP/QGIS 未触碰。
- **词表 manifest**：统计所有标注规范标签计数；建议 `V_NPP=80`（≤120）词表：优先纳入 key labels `File`,`Edit`,`Search`,`View`,`Settings`,`Tools`,`Replace All`,`Replace`,`Find Next`,`Close`,`Find what:`,`Replace with:`,`Preferences`,`Window`,`Macro`,`Run`,`Plugins`,`Encoding`,`Language`（存在者），再按频次补足到 80；同时保存全部标签计数；独立于旧 vocab80，M762 使用该 manifest 训练 NPP checkpoint，不修改旧 checkpoint/M758 路线。

## 3. 判据
- **761-capture-ok**：
  1. 桌面探测通过；0 训练/0 live；仅 own NPP 进程/temp 文件，清理完成；非自己新窗 0 / guard_violations=0；已有用户 NPP 进程 0；
  2. 有效新截图 **≥24 张不同（sha256 唯一）2560×1440 屏**（目标 30–40 状态，覆盖 main/6 menus/replace/find/preferences）；
  3. 总 UIA GT 标注 **≥300 行**；去重 NPP 规范标签 **≥20 个**，且含关键标签 `File`/`Edit`/`Search`/`View`/`Settings`/`Replace All`（以及 `Find Next`/`Replace`/`Close`/`Find what:`/`Replace with:` 等）；
  4. 独立词表 manifest V_NPP=80（≤120）保存且包含上述 key labels；截图全部存 `artifacts/computer_use/m5v/noncanvas_m672/m761_npp_capture/`；JSON 含 meta/stats/screens/verdict/cleanup/guard；`python experiments/paper/check_status_numbers.py` 通过；仅 add 命名文件 commit/push unpushed0。
- **partial/fail**：桌面不可用/已有用户 NPP/唯一屏<24/标注<300/标签<20/缺关键标签/guard或 own 清理失败/任何训练 live/旧结果修改/过度声明 → 记录 partial/fail，不进入 M762 训练；可后续重试/按 §5 换路；不得用未达标数据宣称 NPP 已可用或通用 GUI 已解。
- **本轮不做**：不训练 M762 checkpoint、不 live、不测试策略、不点击 Replace All/OK/Apply/保存；不改旧结果 JSON/MD；不触碰 GIMP/QGIS/explorer/用户文档/凭据/系统设置；10¹⁰ 本地不可用/离线未测 boundary 不变。

## 4. 下一步（M762，下一轮；不在此轮执行）
- M762（先写 M762_PREREG.md；0 采集/0 live；1 GPU train ≤90min）：用 M761 NPP screens（+可选既有 M696 NPP 4 屏，M762 明确 split，eval 图不入训练）+ M761 独立 V_NPP 词表训练 `GuiGroundV5(V_NPP)` NPP 专家 checkpoint（预计 197k–210k ≤10⁸；35ep/batch32/lr1e-3/seed0/pos20/max1400；M698 配方）；离线全屏滑窗评估 NPP 留出屏/目标 top1≥80%（草案；M762_PREREG 细化）；旧 M758 7 checkpoint 路线不改；不达记负结果/换路。
- 若 M762 offline 通过 → M763 NPP 5 可逆菜单 live（File/Edit/Search/View/Settings ×3=15 trials；判据草案 ≥4/5 目标、strict≥13/15、restored≥14/15、guard0/nonown_other0）→ M764 7 应用 28 目标合并；可选 M765 Replace All 磁盘 verifier。预算：M761 1 采集（今日 collect 1→2，cap unlimited），0 训练/0 live；desktop=True。
