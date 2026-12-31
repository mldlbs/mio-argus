# M784 预注册（M783 partial 后的下一 goal-level lever：选定 Firefox recipe v2—定向 Alt 菜单栏采集 round2（M785）→ 数据/采样/增强修正训练+同 eval 离线评估（M786）→ 条件 live（M787）；候选 b NPP 5-step 回退；M784 本步 docs/offline 0 训练/0 采集/0 live）

> 日期：2026-12-31（M783 partial 后，状态 next_action=M784；运行开始 10:09:40 距 last_run 2026-12-31T09:44:43 = 24m57s ≥20min；本步 **docs/offline only**：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果/checkpoint/vocab80/M758/M767/M768/M771/M773/M776/M779/M780/M782/M783/v3.4）
> 背景：M783 Firefox recipe v1 离线训练门通过（train 146.2s、params 188,588、audit PASS、0 采集/0 live）但菜单 7 标签 fresh eval **49/84=58.33% <80%（≥68/84）**：Edit 0/12（全部预测固定背景 [2238,1314]）、Bookmarks 1/12（全部预测 [90,14] 落 View GT [66,0,39,20]）、File/Help/View 10/12、History/Tools 9/12；chrome 诊断 38/65（Extensions/Open a new tab/Reload 强，Search and manage tabs 1/13、Sidebars 0/13）。失败归因：每菜单标签仅 11 train rows（M782 canonical 40 屏中仅 23 Alt 屏，分层 split 后 train 11 Alt）、edge_pad_fraction 0.9203（菜单栏 y=0 顶边被 replicate padding 大量采样产生垂直条纹伪影/位置捷径）、训练 loss 低但泛化不足。按 §5 第 1 次训练失败：不盲重复原配方、不进入 M784 live；本预注册选择基于失败归因的**修正配方 v2 + 定向补采**，恢复第 8 开源 app 路线（仍 in-domain 定向专家路线，非 held-out 泛化证明）。

## 1. 候选只读评估（docs/offline；0 桌面/0 采集/0 训练/0 live）
- **候选 (a)（选定）：Firefox recipe v2 = M785 定向 Alt 菜单栏采集 round2 + M786 修正数据/采样/增强训练+同 eval 评估 + 条件 M787 live**
  - 理由：M783 失败集中在菜单栏 7 标签（Edit/Bookmarks 系统性错误）且 M782 仅 11 菜单 train rows/label + 0.9203 edge padding；定向补采可把菜单栏训练行从 11/标签提升到 ≥40/标签并增加外观/分类页面多样性；采样修正（**取消负坐标 replicate padding，改为 clamp 到图像内、允许 GT box flush crop 边缘**）直接消除 0.9203 边缘伪影；固定 M782 eval 13 屏（12 Alt+1 非 Alt，菜单 84 实例/chrome 65）作同 eval 对比，recipe v2 必须 ≥68/84（80%）才算有效；成本 1 采集会话（~2–4min）+ 1 GPU run（~5–6min ≤90min），安全协议沿用已验 own temp profile/黑遮罩/仅 own 进程清理；非盲重复（数据+采样+增强+评估对比均有变化）。
  - 诚实边界：Firefox 仍 in-domain（第 8 app 定向专家路线）；即使 786-ok 也不证明 held-out 泛化/通用 GUI；不替代 10¹⁰ parity（本地无权重/离线未测）；不宣称 1/100 live 延迟。
- **候选 (b) NPP 5-step 可逆菜单序列（冻结 M765 v2；0 训练/0 采集）**：低风险可立即执行（File→Edit→Search→View→Settings 3 trials×5=15 steps，纯 screenshot-only），但重复已验证 NPP 菜单（M767 15/15、M776 9/9、M779 9/9，in-domain 第 7 应用），对第 8 app/跨应用泛化无新增；保留为 **M785/M786 任一 gate 失败时的 fallback**（另行预注册）。
- **候选 (c) 其他 lever**（e.g., 其他第 8 应用/语义反馈/10¹⁰ 对照）**不选**：其他第 8 应用已按 M775 复核（恢复/数据风险更高）；10¹⁰ 本地无权重离线不可测；Firefox 失败已有明确可修复归因，优先修复而非换路。

## 2. M785 定向 Alt 菜单栏采集 round2 预注册（`785-capture-ok`；needs_desktop=true；1 采集会话；0 训练/0 live）
### 2.1 命名产物
- `experiments/computer_use/m785_firefox_menu_capture.py`（先 py_compile；仅采集时运行；内置桌面探测 2560×1440）
- `results/computer_use/m785_firefox_menu_capture.json`、`results/computer_use/M785_RESULTS.md`；新截图 `artifacts/computer_use/m5v/noncanvas_ground/m785_firefox_screens/`；复用 `results/computer_use/m782_firefox_vocab.json` V_ff=12（不新增词表，不改旧 vocab80/旧 checkpoint/M758）
- 更新 GOAL v3.207、report v3.234、M486、state v1051（collect_sessions_today 3→4；0 训练/0 live）
### 2.2 安全/会话协议
- 记录 base 用户 Firefox pids 绝不 kill；仅 own temp profile `m785_ff_*` + `firefox.exe -profile <temp> -no-remote about:preferences`；own 主窗最大化/前台；所有保存截图只含 own Firefox 窗口 rect（窗口 rect 外置黑；记录 outside_black_verified=true）；仅本地 about:preferences；不登录/不下载/不改系统设置；不触碰 GIMP/QGIS/explorer/用户文件/凭据；启动前若桌面探测失败或处理失败退出 partial。
- 导航：复用已验证的 **UIA 点击 Settings 侧栏 15 分类**（不靠 Ctrl+L/不靠不在 UIA 的链接）+ 本地 Settings 搜索框（UIA Edit rect [316,149,604,32]）输入 12 个通用本地查询词后清空（tracking/privacy/sync/home/search/general/language/browser/security/cookies/theme/update；仅本地过滤，不保存设置）+ 打开 File/Edit/View/History/Bookmarks/Tools/Help 7 个菜单后 Esc（仅打开菜单，不点命令）。**所有新屏均按 Alt 显示菜单栏后捕获（Alt 菜单栏 7 标签 rect 必须在 UIA 中精确匹配）**；每组状态去重（sha256 重复跳过）；记录 alt 屏/menu-open 屏/分类/查询/notes；每状态 UIA 标注。
- **判据 `785-capture-ok`**：桌面探测 2560×1440 OK；base 用户 Firefox 未 kill、仅 own delta pids kill/temp 删除/无可见 own Firefox；**唯一 Alt 菜单屏 ≥30**（全部 alt_visible=true；7 菜单栏标签 File/Edit/View/History/Bookmarks/Tools/Help 每屏精确 rect [0,0,32,20]/[32,0,34,20]/[66,0,39,20]/[105,0,54,20]/[159,0,76,20]/[235,0,41,20]/[276,0,39,20] 命中；≥30/30 全含）；**≥5 个 menu-open 屏**（打开后 Esc，无命令点击）；隐私黑遮罩 100% verified；V_ff=12 中 5 chrome 控件每标签 ≥30 clean rows（unique rect per screen）；cleanup_ok=true、guard_violations=0、nonown_new_windows=[]、errors=[]；JSON/MD/check_status_numbers/命名 commit+push；0 训练/0 live。
- **M785 halt**：任一判据失败（桌面不可用/base 处理失败/<30 唯一 Alt 屏/7 标签 rect 不匹配/隐私/cleanup/guard）→ `785-partial`，**不进入 M786 训练/live**；记录 partial、保留旧结果、回退候选 (b) NPP 5-step（另行预注册）；不盲重复同配置。
- 预算：1 采集会话（own temp Firefox，预计 ~2–4min）；0 训练/0 live；今日 2026-12-31 collect 3→4（cap unlimited）、train 2/4.39min、live 8 不变。

## 3. M786 Firefox recipe v2 训练+离线评估预注册（`786-ok`；0 采集/0 live/桌面无关；1 GPU train run）
### 3.1 命名产物
- `experiments/computer_use/m786_firefox_expert_v2.py`（先 py_compile + `--dry-check`；训练前必须 `nightly_audit.py --fast` exit 0 且 crop_fit/label_health PASS；内置预算闸门 weekday 600min/nonweekday 3 runs）
- checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m786_firefox_v2.pt`；`results/computer_use/m786_firefox_crop_v2.json`、`results/computer_use/M786_RESULTS.md`；更新 GOAL v3.208、report v3.235、M486、state v1052（train +1 预计 5–6min；0 采集/0 live）
### 3.2 数据 split / 模型 / 修正配方 v2
- 必须 gate：M782 verdict=`782-capture-ok`（canonical 40 屏）且 M785 verdict=`785-capture-ok`（≥30 Alt 屏）；仅用 M782 canonical 40 屏 + M785 新屏；不使用 attempt1/2 partial 屏；V_ff=12 词表不变；旧 vocab80/旧 checkpoint/M758 未改。
- **固定 eval（与 M783 完全同集，便于公平对比）**：M782 eval 13 屏（12 Alt+1 非 Alt）/149 pairs（菜单 7×12=84 实例、chrome 13×5=65）；**train = M782 train 27 屏（11 Alt+16 非 Alt）+ M785 全部唯一 Alt 屏（≥30）**；断言 M785 屏全部进 train、不进入 eval；train/eval 截图路径/sha 无交集；预计 train 菜单每标签 ≥41 rows、chrome 每标签 ≥57 rows（M785 屏同时含 chrome 控件；若 M785 唯一屏数 N785：菜单行=11+N785，chrome 行=27+N785；脚本按实际断言并记录精确计数，不硬编码固定屏幕数）。
- 模型 `GuiGroundV5(12)`=**188,588 params ≤10⁸**；配方 v2（基于 M783 失败归因的修正，非盲重复）：
  1. **采样修正**：crop 窗口完全 clamp 在图像内（x0,y0≥0 且 x0+rw≤W0,y0+rh≤H0；**不允许负坐标 replicate padding**），GT box 可 flush crop 边缘（margin≥0 但 box 完整在 crop 内；File/Edit 等 y=0 菜单标签不再强制顶边外扩 padding）；记录 edge_pad_count=0、boxes_ok、skipped=0；
  2. **类别平衡**：每菜单标签每 epoch ≥30（rare-label oversample），每 epoch crops ≤800（断言；预计 7×(11+N785)+5×(27+N785)=12×N785+212? 注：menu 11+N785、chrome 27+N785；总 rows/epoch = 7×(11+N785)+5×(27+N785) = 12×N785 + 212；若 N785≥30 则 ≥572；≤800 断言）；MAX_TRAIN_ANN_PER_EP=800；
  3. **增强 v2**：保留 M687.aug_batch（mild bright/contrast/noise/blur）+ 放大 scale jitter 至 0.85–1.15（v1 0.9–1.1）；不改变评估协议；
  4. EPOCHS=60（v1 70；数据更多、平衡更好，控制训练 ~5–6min ≤90min 且 ≤5400s；单 GPU 实测预计 ~4–7min）、BATCH=32、Adam LR=1e-3、SEED=0、POS_W=20、BCEWithLogits；Firefox mask [0,0,2560,1400]；训练前 audit PASS；记录 loss/edge_pad=0/秒数。
- 离线评估协议：同 M783（M749/M736/M754 sliding raw_max stride128×96 cell4px 512×288，mask [0,0,2560,1400]；菜单标签仅 Alt 屏 exact rect；chrome unique rect；失败混淆记录）。
- **判据 `786-ok`（全部通过）**：执行门 M782/M785 ok、脚本 py_compile+`--dry-check` 通过、audit PASS、预算允许；training_ok（train_seconds≤5400、params==188,588≤10⁸、0 采集/0 live/desktop untouched）；split 断言（train=27+N785 屏、eval 固定 13 屏/84 菜单+65 chrome、路径/sha 无交集、M785 屏不入 eval、edge_pad_count=0、skipped=0、boxes_ok、每 epoch crops≤800 且菜单每标签≥30）；**菜单 7 标签 fresh eval 整体 top1 ≥80.0% 即 ≥68/84**（同 M783 eval 集，v1=49/84→需 ≥68/84 提升）；chrome 5 标签诊断报告不强制；报告各标签 hits/n/混淆/失败 pred；JSON/MD/check_status_numbers/命名 commit+push。
- **M786 partial/negative**（任一判据失败：训练超时/audit fail/edge_pad 非 0 断言 fail/菜单 top1<80%）→ `786-partial`，**不进入 live**；按 §5（第 2 次训练失败）记录失败组件、**不盲重复同配置**；回退候选 (b) NPP 5-step（另行预注册）或换路/降级；旧结果/边界不变。
- 预算：1 GPU train run 预计 ~4–7min ≤90min；今日 2026-12-31 train 2→3、train_minutes_today 4.39→+实际（cap600）、collect 4、live 8；0 采集/0 live/桌面无关。

## 4. M787 条件 live 预注册（仅当 `786-ok`；另行细化，先列框架）
- 仅当 M786 `786-ok` 后执行；own Firefox temp profile per trial；沿用 M781_PREREG §4 框架（Part1 纯 screenshot-only 3-step 可逆 Alt menu 序列 File→View→Tools，Part2 preferences 搜索恢复若可用）；M786 v2 checkpoint 单模型 188,588 params；判据 ≥2/3 trials 组合成功/9 步聚合/cleanup/guard0/nonown0/errors[]/0 训练/0 采集；若 786-partial 则 M787 不执行、直接走候选 (b) fallback/§5。

## 5. 边界与纪律
- M784 本步 docs/offline only：0 训练/0 采集/0 live/桌面未触碰；未修改旧结果/checkpoint/vocab80/M758/M767/M768/M771/M773/M776/M779/M780/M782/M783/v3.4；不触碰 GIMP/QGIS/explorer/用户文件/凭据/系统设置。
- Firefox 仍为 **in-domain 定向专家路线（非 held-out 泛化证明）**；degraded scope 无 about:addons 屏（M785 仅 Settings 分类/本地搜索/菜单，不修复 addons）；即使 786-ok 仅离线同 eval 结果，不宣称 live/通用 GUI；动态 chrome/UIA 残差/视觉恢复边界保留。
- 10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；不宣称 1/100 live 延迟；未对 Qwen 重跑对照（8B≠10¹⁰）。
- 预算：今日 2026-12-31 train_runs_today=2、train_minutes_today=4.39（cap600）、collect_sessions_today=3（cap unlimited）、live_sessions_today=8 不变（M784 0/0/0）；M785 记 collect +1；M786 记 train +1；每步先检查 §7.1 防抖动与预算闸门。
- 下一步 M785：写 `experiments/computer_use/m785_firefox_menu_capture.py`（py_compile + 桌面探测 2560×1440 + base 用户 Firefox pids）→ 按 §2 执行 1 次 own-profile 定向 Alt 菜单栏采集（needs_desktop=true；0 训练/0 live）；判定 `785-capture-ok` 或 partial；保存 JSON/MD、更新 GOAL v3.207/report v3.234/M486/state v1051（collect 3→4）、check_status_numbers、命名 commit/push、observer ingest。
