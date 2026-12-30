# M764 结果：Notepad++ 第二轮 fresh 采集（docs 5–8，recipe v2 fresh eval/训练扩展）**764-capture-ok（collection-only，0 训练/0 live；40 唯一 2560×1440 新截图、1907 条 UIA GT 标注、186 去重规范标签、19/19 关键标签、12/12 必需标签、Replace All rect [1419,660,137,23] 4/4；own 4 pids/4 temp 清理/guard0；161.9s≈2.7min）**——与 `m761_npp_vocab.json` V_NPP=80 兼容 76/80（缺失 4 个为 M761 旧文档文件名标签 `m761_doc01..04.txt`，非任务标签；V_task=12 全部存在）；不训练（今日 §7.1 train_runs=3 上限已达）；M758 主结果/路线不变；下一步 M765 先写预注册+recipe v2 脚本（docs/offline prep，0 训练/0 采集/0 live），新训练日/预算重置后 M766 执行训练评估

> 日期：2026-12-30（M763 诊断+预注册后，状态 next_action = M764；运行开始 21:08:55 距 last_run 20:43:28 = 25m27s ≥20min；桌面探测 OK 2560×1440；按 `M764_PREREG.md` §2 执行；本轮 collection-only，无训练/无 live）
> 成本：**0 训练 / 0 live**；采集 1 次会话 161.9s≈2.7min；今日 2026-12-30 collect_sessions_today 3→4（collect_cap unlimited）、train 保持 3 runs/10.46min（cap600；§7.1 当日 ≥3 次训练上限已达，今日不再训练）；仅 own NPP/temp text；无 NPP 进程/窗口/设置/文件残留；未触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置。
> 证据：`experiments/computer_use/m764_npp_capture_round2.py` → `results/computer_use/m764_npp_dataset.json`；截图 `artifacts/computer_use/m5v/noncanvas_m672/m764_npp_capture/`（40 PNG，gitignored artifacts）；预注册 `results/paper/M764_PREREG.md`（M763 已写）。

## 1. 采集协议与安全执行
- 桌面探测 OK；启动前无已有用户 Notepad++ 进程（existing_user_notepadpp_present_before=false）。
- 仅 own `oss_gui\Notepad++\notepad++.exe -multiInst -nosession` + 4 个新自建 ASCII 临时文档 `m764_doc05.txt`..`m764_doc08.txt`（不同内容/行数：`M764_OLD` 短行/18 行狐狸句/32 行 lorem paragraph/4 行旧串；无用户/隐私数据；保存在 `m764_scratch/`）；每次启动 `SW_MAXIMIZE` + `ensure_fg_retry(h,3,0.5)`；仅 own 窗口前景时截图/操作。
- 4 docs × 10 states = **40 状态**：`main`、`menu_File/Edit/Search/View/Settings/Tools`（UIA 仅找 own 菜单栏 MenuItem 矩形点击打开菜单，Esc 关闭，不点菜单内命令）、`replace_dialog`（安全 `focus_editor` + Ctrl+H；必要时 UIA 打开 Search 菜单→点击 `Replace...` fallback；捕获 own 主窗+对话框；**绝不点 Replace/Replace All/Find Next/OK**，仅 Esc/Cancel/Close 关闭）、`find_dialog`（Ctrl+F，不输入/不执行查找）、`preferences_dialog`（Settings→Preferences... 打开，Cancel/Close/Esc 关闭，不点 OK/Apply/Save、不保存设置）；UIA 仅 GT/安全状态准备，不作策略决策。
- 清理/护栏：own 4 launched_pids（35368/40184/10152/4140）全部 `kill_tree`，alive=[]；4 temp txt 全删（m764_scratch 空）；采集前后可见顶窗快照 own_new=[]、nonown_new=[]、guard_violations=0、cleanup_ok=true；errors=[]、skipped=[]；无可见 Notepad++ 窗口/无 NPP 进程残留；无设置保存/无文件修改/无危险菜单操作/无 Replace All 点击；explorer/GIMP/QGIS/已有用户 NPP/用户文件未触碰；仅 own 最大化 NPP + own temp text（无全桌面隐私采集）。

## 2. 结果统计（`m764_npp_dataset.json`）
| 指标 | 结果 | 预注册判据 |
|---|---:|---|
| 有效截图 | **40**（4 docs ×10 states：main×4、6 menus×4、replace×4、find×4、preferences×4） | — |
| 唯一 sha256 截图 | **40 / 40** | ≥40 |
| 总 UIA GT 标注 | **1907**（每 doc 10 状态；doc05/06/08 main 49 控件，doc07 main 24 控件，其余状态同 M761；errors/skipped []） | ≥1900 |
| 去重规范标签 | **186** | ≥100 |
| 关键标签（19 个） | **19/19 全部存在**（File/Edit/Search/View/Settings/Tools/Replace All/Replace/Find Next/Close/Find what:/Replace with:/Preferences/Window/Macro/Run/Plugins/Encoding/Language） | 必需 |
| 必需标签（12 个） | **12/12 全部存在**：File/Edit/Search/View/Settings/Tools/Replace All/Find Next/Replace/Close/Find what:/Replace with:（required_missing=[]） | 必需 |
| `Replace All` GT rect | **4/4 replace_dialog 均含 [1419,660,137,23]** | 4/4 |
| 屏幕尺寸 | 全部 2560×1440（all_screens_2560x1440=true） | 2560×1440 |
| V_NPP=80 兼容 | **76/80** 存在于本批标注；缺失 4 个为 M761 旧文档文件名标签 `m761_doc01.txt`..`m761_doc04.txt`（非任务标签，不参与 M765 V_task=12）；所有 19 关键/12 必需标签均存在；旧 vocab80/manifest 未改 | 兼容记录 |
| 清理/护栏 | own 4 pids 全结束、4 temp txt 删、own/nonown 新窗 0、guard0、cleanup_ok=true、errors/skipped []；无可见 NPP/NPP 进程 | 必需 |
| 耗时 | 161.9s≈2.70min | — |

- **判定**：`764-capture-ok` 全部判据满足（40 唯一屏≥40；1907 标注≥1900；186 标签≥100；必需 12/12；Replace All 4/4 rect；2560×1440；cleanup_ok；guard0；check_status_numbers + 命名 commit/push 待收口）。
- **用途/边界**：M764 40 新屏作为 M765 recipe v2 的 fresh eval-only 集（新文档/新内容，不入训练）；若 M765 使用 M761 40 屏 + M696 NPP 4 屏训练（44 屏/352 task 标注），M764 40 屏 = 240 key-menu 实例（6×40）+ 4 Replace All 屏作为 held-out；不宣称 NPP 策略可用/通用 GUI 已解；NPP 仍为 in-domain 新 app；M758 主结果/路线不变；10¹⁰ 本地不可用/离线未测 boundary 不变；0 训练/0 live。

## 3. 下一步（M765：先写预注册 + recipe v2 脚本（docs/offline prep；0 训练/0 采集/0 live）；新训练日/预算重置后由 M766 执行训练）
- **M765（下一轮可能仍在 2026-12-30；§7.1 今日 train_runs=3 上限已达 → 本轮只做 docs/offline prep，不训练）**：写 `results/paper/M765_PREREG.md` + `experiments/computer_use/m765_npp_expert_v2.py`（实现 `M764_PREREG.md` §3 recipe v2）：V_task=12 精简词表、`GuiGroundV5(V=12)` **188,588 params≤10⁸**；清理 GT（key menu 菜单栏单 rect；replace 仅 replace_dialog 任务主 rect：Replace All [1419,660,137,23]、Find Next [1419,602,137,23]、Replace 按钮 [1419,631,137,23]、Close 按钮 [1419,729,137,23]；Find what:/Replace with: ComboBox+Edit union 单 box；排除菜单/工具栏/tab 同名 rect）；File x=0 等贴边 box edge padding；70 epochs + rare-label oversample≥15/epoch（总 crops≤1400）+ mild aug/BCE；数据 split（若 M764 capture 已 OK）：训练 M761 40 屏 + M696 NPP 4 屏 = **44 屏/352 task 行**，eval-only fresh M764 40 屏（key menu 240 实例 + Replace All 4 屏）；脚本离线 dry-check split/params/实例数并 assert eval 截图不在训练集（**不执行训练**）；py_compile；commit M765_PREREG+script+state。
- **M766（新训练日/预算日期变化或 train_runs_today 重置后，先确认预算允许再执行；1 GPU train≤90min；0 采集/0 live/desktop-free）**：执行 M765 recipe v2 训练+离线评估（loss/train_seconds/params/逐 label/混淆）；判据 `766-ok`：train_seconds≤5400、params=188,588≤10⁸、0 采集/0 live/桌面未触碰、audit gate PASS、key menu overall held-out top1≥80.0%（M764 fresh 240 实例；fallback 78 实例）且 Replace All≥2/3（M764 4 屏需≥3/4；fallback 2 屏需 2/2）；每 key label/所有 replace 标签报告；不达 partial/negative 不 live、按 §5 换路/降级；旧 M758 路线/主结果不变；10¹⁰ 离线 boundary 不变；若通过→M767 NPP 5 可逆菜单 live（File/Edit/Search/View/Settings ×3=15 trials；先写 M767_PREREG；0 训练/0 采集）→ M768 7 应用 28 目标合并。
- 预算：M764 采集 1 会话（今日 collect 3→4；cap unlimited），0 训练/0 live；M765 0/0/0；M766 新训练日 1 GPU run 预计 ~3–6min。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M764 Notepad++ 第二轮 fresh 采集 **764-capture-ok（collection-only 0 训练/0 live；161.9s）**：4 新自建 docs 5–8 ×10 states=**40 唯一 2560×1440 新截图、1907 UIA GT 标注、186 标签、19/19 关键标签、12/12 必需标签含 Replace All/Find Next/Replace/Close/Find what:/Replace with:；Replace All rect [1419,660,137,23] 4/4**；与 m761 V_NPP=80 兼容 76/80（缺 4 个为 M761 旧文档文件名，非任务标签）；own 4 pids 全杀、4 temp txt 删、own/nonown 新窗0、guard0、cleanup_ok、errors/skipped []；无可见 NPP/无 NPP 进程残留；无设置保存/无 Replace All 点击；M758 主结果/路线不变；10¹⁰ 离线 boundary 不变；预算今日 collect 3→4、train 3/10.46min（§7.1 上限已达不训练）；下一步 M765 写 M765_PREREG+recipe v2 脚本（docs/offline prep 0训练/0采集/0live）→新训练日 M766 执行训练评估 |
