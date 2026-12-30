# M761 结果：Notepad++ 第 7 个开源应用定向采集 + 独立 NPP 英文词表 manifest **761-capture-ok（collection-only，0 训练/0 live；40 唯一 2560×1440 新截图、1932 条 UIA GT 标注、186 个去重规范标签、全部 19 个关键标签含 File/Edit/Search/View/Settings/Replace All；独立 V_NPP=80 词表 manifest；own 4 pids + 4 临时文本清理/guard0；160.6s≈2.7min）**——首轮尝试 partial（缺 Replace All，Ctrl+H 在菜单焦点后未打开对话框）→ 安全 focus editor + Search 菜单 fallback 修复后重跑通过；不改旧 vocab80/旧 7 checkpoint/M758 路线；M758 主结果不变；下一步 M762 离线训练 NPP 专家 checkpoint（0 采集/0 live；先写 M762_PREREG）

> 日期：2026-12-30（M760 规划后，状态 next_action = M761；运行开始 19:38:52 距 last_run 2026-12-30T19:12:35 = 26m17s ≥20min；桌面探测 OK；按 `M761_PREREG.md` 先预注册再采集）
> 成本：**0 训练 / 0 live**；采集 2 次调用（首轮 partial 147.6s + 修复重跑完整 160.6s，合计 308.2s≈5.1min；今日 2026-12-30 collect_sessions_today 1→3，collect_cap unlimited；train 保持 1 run/4.42min）；仅 own NPP/temp text；桌面无残留；未触碰 explorer/GIMP/QGIS/已有用户 NPP/用户文件/凭据/系统设置。
> 证据：`experiments/computer_use/m761_npp_capture.py` → `results/computer_use/m761_npp_dataset.json` + `results/computer_use/m761_npp_vocab.json`；截图目录 `artifacts/computer_use/m5v/noncanvas_m672/m761_npp_capture/`（40 PNG，gitignored artifacts）；预注册 `results/paper/M761_PREREG.md`。

## 1. 采集协议与安全执行
- 桌面探测：2560×1440 OK；启动前 psutil 检查无已有用户 Notepad++ 进程（existing_user_notepadpp_present_before=false）。
- 仅 own `C:\Users\gf191\AppData\Local\Programs\oss_gui\Notepad++\notepad++.exe` + `-multiInst -nosession` + `m761_scratch/` 下 4 个自建 ASCII 临时文本（`m761_doc01.txt`..`m761_doc04.txt`；内容仅 `M761_OLD M761_OLD`/编号行/长段落等不同内容与行数，无用户/隐私数据）；每次启动 `SW_MAXIMIZE` + `ensure_fg_retry(h,3,0.5)`；仅 own 窗口前景时截图/操作；不触碰其他窗口。
- 每 doc（4 docs）10 个状态 = **40 状态**：`main`（4 个文档）、`menu_File`/`menu_Edit`/`menu_Search`/`menu_View`/`menu_Settings`/`menu_Tools`（UIA 仅用于找 own 菜单栏 MenuItem 矩形点击打开菜单，截图后 Esc 关闭，**不点菜单内命令**）、`replace_dialog`（Ctrl+H；捕获 own 主窗+对话框，**不点 Replace/Replace All/Find Next/OK**，Esc/Cancel/Close 关闭）、`find_dialog`（Ctrl+F；不输入/不执行查找，Esc/Close 关闭）、`preferences_dialog`（UIA 点 Settings→Preferences... 打开；截图后 Cancel/Close/Esc 关闭，**不点 OK/Apply/Save、不修改设置**）。
- UIA GT：`M247.capture_uia` 读 own 窗口候选（仅 GT/manifest/安全状态准备，不作策略决策）；过滤/去重同 M696/M755；保存 raw `text` + `M687.norm_label` `label`；app='notepadpp'。
- **首轮 partial 与修复（诚实记录）**：首轮 `m761_npp_capture.py` 40 唯一屏/1783 标注/182 标签但 `required_key_labels_missing=['Replace All']`（Ctrl+H 在菜单 focus 后未打开 Replace 对话框，replace_dialog 只截到主窗 24 控件）→ verdict partial；未训练/未 live；随后在脚本加安全 `focus_editor(h)`（own editor client 内单次点击仅移动 caret，不输入文本）并在 Ctrl+H 无对话框时 fallback UIA 打开 Search 菜单→点击 `Replace...\tCtrl+H` 菜单项（仅打开对话框，不执行 Replace）；重跑后 4/4 replace_dialog 均含 `Find what:`/`Replace with:`/`Find Next`/`Replace`/`Replace All`/`Close`（55 控件/50 标签）；最终数据覆盖成功。首轮未使用数据已覆盖，无旧结果修改。
- **清理/护栏（最终运行）**：own 4 pids（4708/32780/33760/15848）全部 `kill_tree`，alive=[]；4 temp text 全删（m761_scratch 空）；采集前后可见顶窗快照 own_new=[]、nonown_new=[]、guard_violations=0、cleanup_ok=true；errors=[]、skipped=[]；无可见 Notepad++ 窗口/无 NPP 进程残留；无设置保存/无文件修改/无危险菜单命令/无 Replace All 点击；explorer/GIMP/QGIS 未触碰。

## 2. 结果统计（`m761_npp_dataset.json` / `m761_npp_vocab.json`）
| 指标 | 最终结果 | 预注册判据 |
|---|---:|---|
| 有效截图 | **40**（4 docs ×10 states：main×4、6 menus×4、replace×4、find×4、preferences×4） | — |
| 唯一 sha256 截图 | **40 / 40** | ≥24 |
| 总 UIA GT 标注 | **1932**（每 doc 483：49+42+51+43+51+29+28+55+51+84；4 docs 合计 1932） | ≥300 |
| 去重规范标签 | **186** | ≥20 |
| 关键标签（19 个请求） | **19/19 全部存在**：`File`、`Edit`、`Search`、`View`、`Settings`、`Tools`、`Replace All`、`Replace`、`Find Next`、`Close`、`Find what:`、`Replace with:`、`Preferences`、`Window`、`Macro`、`Run`、`Plugins`、`Encoding`、`Language` | 含 required |
| 必需标签 | `File/Edit/Search/View/Settings/Replace All` 全部存在（required_missing=[]） | 必需 |
| 屏幕尺寸 | 全部 2560×1440 | 2560×1440 |
| `Replace All` GT 矩形 | `[1419,660,137,23]`（4/4 replace_dialog；`Find Next`[1419,602,137,23]、`Replace`[1419,631,137,23]、`Close`[1419,729,137,23]；`Find what:`/`Replace with:` 字段存在） | — |
| 菜单栏 GT 矩形（main） | `File`[0,23,33,19]、`Edit`[33,23,36,19]、`Search`[69,23,53,19]、`View`[122,23,41,19]、`Settings`[302,23,60,19]、`Tools`[362,23,46,19] | — |
| 独立词表 manifest | **V_NPP=80**（`m761_npp_vocab.json`）：19 个关键标签优先 + 频次补足至 80；全部 186 标签计数保存；旧 vocab80 未改 | 保存 |
| 清理/护栏 | own 4 pids 全结束、4 temp txt 删、own/nonown 新窗 0、guard0、cleanup_ok=true、errors/skipped []；无可见 NPP 残留；existing user NPP false | 必需 |
| 耗时 | 最终运行 160.6s≈2.7min（首轮 partial 147.6s，总 308.2s） | — |

- **判定**：`761-capture-ok` 全部判据满足（唯一屏 40≥24；标注 1932≥300；规范标签 186≥20；必需标签全在；独立 V_NPP=80 manifest 保存；全 2560×1440；cleanup_ok；guard 0；check_status_numbers + 命名 commit/push 待收口）。
- 与 M760 预期一致：旧 vocab80 与 NPP 英文标签不匹配（M696 仅 5 条 `打开` 匹配）→ 独立 NPP 英文词表/head checkpoint 路线成立；NPP 为第 7 个开源应用（in-domain 新 app，**不是 held-out 泛化证明**）。M758 主结果不变；10¹⁰ 本地不可用/离线未测 boundary 不变；不宣称截图-only 通用 GUI 已解或 NPP 策略已可用（M761 只是数据采集）。

## 3. 下一步（M762：离线训练 NPP 专家 checkpoint + 离线评估；0 采集/0 live；先写 `M762_PREREG.md`）
- **M762 方案（不在此轮执行；0 采集/0 live/desktop-free；1 GPU train ≤90min）**：
  - 词表：使用 `m761_npp_vocab.json` 的独立 **V_NPP=80**（旧 vocab80/旧 7 checkpoint/M758 路线完全不改）。
  - 数据 split（M762_PREREG 明确并 assert 无泄漏）：M761 40 屏中取 **docs 1–3 = 30 屏训练**；**doc04 10 屏作为 held-out eval**；另可加既有 M696 NPP 4 屏（old captures）作为第二组 held-out eval（**不入训练**，仅评估；若 M762_PREREG 决定不用 M696 train）；eval 截图绝不入训练/不复制进训练集；训练只读 M761 docs 1–3 screenshots/annotations，标签只保留 V_NPP 内（M761 训练屏预计 ~3×10 状态×~30 匹配? 需实际统计；MVP 可训练所有 V_NPP 匹配标注，max1400/epoch）。
  - 模型/配方：`M687.GuiGroundV5(V=80)` = **197,360 params ≤10⁸**（与 M687/M698 同 arch，仅 vocab 换成 NPP V_NPP）；M698 配方：35 epochs、batch32、Adam lr1e-3、seed0、POS_W20、MAX_TRAIN_ANN_PER_EP=1400、M687 mild aug、BCEWithLogits；1 GPU run 预计 ~4–6min；0 采集/0 live/桌面无关。
  - 输出：`artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m762_npp_v1.pt`；`results/computer_use/m762_npp_crop_v1.json` / `M762_RESULTS.md`（先写 `M762_PREREG.md`）。
  - 离线评估（M749/M736 精确全屏滑窗 raw_max stride128×96 cell4px 512×288 + client mask，target NPP V_NPP 标签）：在 M761 doc04 10 屏 + M696 NPP 4 屏（eval-only）上报告 key menu labels（File/Edit/Search/View/Settings/Tools）及 Replace dialog labels（Replace All/Find Next/Replace/Close/Find what:/Replace with:）的 GT top1/rank/margin/top20；目标（M762_PREREG 细化）：key menu labels top1 ≥80% 留出屏/目标，Replace All ≥2/3 held-out replace 屏；不达记录负结果/换路；旧 M758 路线不改、M758 主结果不变。
  - 若 M762 offline 通过 → M763 NPP screenshot-only guarded live（5 可逆菜单 File/Edit/Search/View/Settings ×3=15 trials；判据草案 ≥4/5 目标、strict≥13/15、restored≥14/15、guard0、nonown_other0；0 训练/0 采集）；M764 若通过 7 应用 28 目标合并；M765 可选 NPP Replace All 磁盘语义 verifier。
- 预算：M761 采集 2 次调用（state collect_sessions_today 1→3；cap unlimited），0 训练/0 live；M762 0 采集/0 live，1 GPU train；今日 train 1 run/4.42min（M762 后 2 runs）。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M761 Notepad++ 第 7 开源 app 定向采集+独立 NPP 词表 **761-capture-ok（collection-only 0 训练/0 live；160.6s 最终运行；首轮 partial 147.6s 缺 Replace All→focus editor+Search 菜单 fallback 修复重跑）**：4 own NPP docs×10 states=**40 唯一 2560×1440 屏、1932 条 UIA GT 标注、186 去重规范标签、19/19 关键标签含 File/Edit/Search/View/Settings/Replace All**（Replace All rect[1419,660,137,23] 4/4）；独立 **V_NPP=80** manifest `m761_npp_vocab.json`（旧 vocab80/旧 7 checkpoint/M758 路线未改）；own 4 pids 全杀、4 temp txt 删、own/nonown 新窗0、guard0、cleanup_ok、errors/skipped []；无可见 NPP/无 NPP 进程残留；无设置保存/无 Replace All 点击；M758 主结果不变；10¹⁰ 离线 boundary 不变；下一步 M762 预注册离线训练 NPP 专家 checkpoint（0 采集/0 live；1 GPU train ≤90min）+ 离线评估（doc04 10屏+M696 NPP 4屏 held-out；目标 key menu top1≥80% 等） |
