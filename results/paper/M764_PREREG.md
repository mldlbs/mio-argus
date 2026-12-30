# M764 预注册（Notepad++ 第二轮 fresh 采集 + M765 recipe v2 训练/评估方案；M764 collection-only 0 训练/0 live；M765 新训练日 1 GPU train≤90min 0 采集/0 live）

> 日期：2026-12-30（M763 离线诊断后，状态 next_action = M764；M763 运行开始 20:38:54 距 last_run 20:21:09=17m45s<20min → 防抖动窗口仅 docs/offline；M763 已写本预注册，0 训练/0 采集/0 live）
> 背景：M762 NPP 专家 partial（key menu 52/78=66.67% <80%；Replace All 2/2=100%；File 3/13、Search 6/13、View 7/13 弱；Edit/Settings/Tools 强）；M763 诊断：File→Tools 混淆 6/10 失败、View→File 3、Search 落弹窗命令/空白 7；menu_File/Search/View 50%、replace_dialog 41.7% vs main 83.3%/menu_Tools 100%；doc04 vs train 图像 diff0.0685 排除布局漂移；File x=0 强制 flush-left；V_NPP=80/79 标签多任务 + 35ep BCE 0.0254 平台；Replace/Close/Find 多 GT rect 歧义；Replace All 单 rect 2/2 成功。M764 先采 fresh 第二轮 NPP 屏作为严格新 eval/扩展训练数据；M765 用 recipe v2（V_task=12、清理 GT、edge padding、70ep、rare oversample、44 屏训练）训练评估；今日 §7.1 训练 3 runs 上限已达，**M764 不训练**，M765 必须在新训练日/预算重置后执行。

## 1. 要产出的命名文件
- M764：`results/paper/M764_PREREG.md`（本预注册）、`experiments/computer_use/m764_npp_capture_round2.py`、`artifacts/computer_use/m5v/noncanvas_m672/m764_npp_capture/`（目标 40 PNG）、`results/computer_use/m764_npp_dataset.json`、`results/computer_use/M764_RESULTS.md`；更新 GOAL v3.181、report v3.208、M486、AUTONOMY_STATE v1024（M764 后；今日 train 仍 3/10.46min，collect 3→4，0 train/0 live）。
- M765（后续新训练日）：`results/paper/M765_PREREG.md`、`experiments/computer_use/m765_npp_expert_v2.py`、checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`、`results/computer_use/m765_npp_crop_v2.json` / `M765_RESULTS.md`；更新 GOAL v3.182、report v3.209、M486、state v1025（预算新训练日重置后 1 GPU train 预计 3–6min；0 采集/0 live）。

## 2. M764：Notepad++ 第二轮 fresh 采集（collection-only；0 训练/0 live；needs_desktop=true；先确认本预注册已存在）
- 仅 own Notepad++（`oss_gui\Notepad++\notepad++.exe -multiInst -nosession`）+ 4 个**新自建 ASCII 临时文本** `m764_doc05.txt`..`m764_doc08.txt`（不同内容/长度/行数，无用户/隐私数据；放在 `artifacts/computer_use/m5v/noncanvas_m672/m764_scratch/`）；启动前无已有用户 NPP 进程，否则 abort；桌面探测必须 OK。
- 同 M761 安全协议：4 docs×10 states（main / menu_File / menu_Edit / menu_Search / menu_View / menu_Settings / menu_Tools / replace_dialog Ctrl+H / find_dialog Ctrl+F / preferences_dialog Settings→Preferences...）；UIA 仅 GT/manifest/状态准备；不点 Replace/Replace All/Find Next/OK/Apply/Save；不保存设置/不修改文件；只 Esc/Cancel/Close 关闭对话框；own `kill_tree` + temp 清理；非自己新窗 guard；无可见 NPP/无 NPP 进程残留；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置。
- 若 M761 的 Ctrl+H 在菜单 focus 后不打开 Replace 对话框，沿用 M761 修复：安全 `focus_editor`（own editor client 单次点击仅移动 caret，不输入文本）+ UIA 打开 Search 菜单→点击 `Replace...` 菜单项（仅打开对话框）；采集后必须 4/4 replace_dialog 含 Replace All。
- 目标/判据 `764-capture-ok`：唯一 2560×1440 屏 **≥40**（4 docs×10 states；目标 40/40 sha 唯一）；UIA GT 标注 **≥1900**（预期约 1932，每 doc 约 483）；去重规范标签 **≥100**（预期约 186）；必需关键标签含 `File/Edit/Search/View/Settings/Tools/Replace All` 及 `Find Next/Replace/Close/Find what:/Replace with:`；Replace All GT rect [1419,660,137,23] 在 4/4 replace_dialog；保存数据集 `m764_npp_dataset.json`（含每屏 annotations raw text+norm label、client_rect、stats、cleanup、guard、verdict）；与 `m761_npp_vocab.json` V_NPP=80 兼容统计（key labels present；无需重写旧 manifest；可在 M764 JSON 记录 matched labels/counts）；own 清理/guard0；`check_status_numbers` + 命名 commit/push；0 训练/0 live/桌面清理；不宣称策略可用。
- **partial/fail**：桌面不可用/已有用户 NPP/唯一屏<40/标注<1900/关键标签缺失/Replace All 未 4/4/guard 或清理失败/任何训练 live → record partial，**M765 fallback 原 split**（见 §3）；不重复采集盲目多次（保留首轮修复经验）。

## 3. M765：recipe v2 离线训练+评估（新训练日/预算重置后；1 GPU train ≤90min；0 采集/0 live；先写/确认 M765_PREREG）
- **数据 split**：
  - 若 `M764_PREREG` capture 达 `764-capture-ok`：**训练集 = M761 全部 40 屏 + M696 NPP 4 屏 = 44 屏**（M696 4 屏现在入训练，仅用于增加外观变化；不再作 eval）；12 task 标签实际匹配 **352 行**（M761 40 屏=324 + M696=28；断言）；**eval-only = M764 40 新屏**（fresh 新文档/新内容，未入训练；assert 路径无交集）；预期 key-menu 实例 6 labels×40 屏=**240**（每屏菜单栏均有 6 标签；实际以数据统计为准），`Replace All` **4 屏**（每 doc replace_dialog 1 个；含 4 唯一 Replace All rect 实例）。
  - **Fallback（M764 partial/桌面不可用）**：沿用 M762 split：train M761 docs1–3 30 屏、task 匹配 243 行；eval-only M761 doc04 10 屏 + M696 NPP 4 屏 =14 屏（key-menu 78 实例、Replace All 2 屏）；同一 recipe v2 判据。
- **V_task=12 精简任务词表**（独立于 V_NPP=80；只含任务标签）：`File`、`Edit`、`Search`、`View`、`Settings`、`Tools`、`Replace All`、`Find Next`、`Replace`、`Close`、`Find what:`、`Replace with:`；`GuiGroundV5(V=12)` = **188,588 params ≤10⁸**（按 M687 同 arch；断言）。
- **清理 GT 规则（train/eval 一致）**：
  - key menu 6 标签：仅菜单栏 rect（File[0,23,33,19]/Edit[33,23,36,19]/Search[69,23,53,19]/View[122,23,41,19]/Settings[302,23,60,19]/Tools[362,23,46,19]；每屏每标签 1 rect）。
  - replace 标签只在 `replace_dialog` 屏、仅对话框任务主 rect：`Replace All` [1419,660,137,23]、`Find Next` [1419,602,137,23]、`Replace` 按钮 [1419,631,137,23]（排除菜单 [72,221]/工具栏 [325,43]/tab [1016,571]）、`Close` 按钮 [1419,729,137,23]（排除菜单/工具栏/Preferences/Find Close）、`Find what:` 字段 union bbox≈[1086,602,229,21]（ComboBox+Edit 合并单 box）、`Replace with:` 字段 union bbox≈[1086,631,255,21]；去除多 rect 同名歧义；eval 使用同一主 rect/union GT。
- **边缘 padding 采样**：对 x=0（File）等贴边 GT box 使用扩边 crop（x0<0 时对图像边缘 replicate padding 512×288 crop 后归一化；或等价对称 pad），使 box 不再总在 crop 左边缘；其余除 crop aug/scale jitter 同 M687；记录 `edge_pad_count`。
- **配方 v2**：EPOCHS=**70**（2× M762 35；预计训练 3–6min ≤90min），BATCH=32，Adam LR=1e-3，SEED=0，POS_W=20，MAX_TRAIN_ANN_PER_EP=1400，M687 mild aug（aug_batch），BCEWithLogits；每 epoch 使用全部 train task 标注并**对稀有标签过采样至每标签每 epoch ≥15 行**（如 Replace All 由 5/3 行提升到 15 行；其余按需重复，总 crops ≤1400）；记录 loss_history/train_seconds/函数；0 采集/0 live/desktop untouched；1 GPU train run；开跑前 `nightly_audit.py --fast` crop_fit/label_health PASS；**必须确认今日预算允许（budget date 变化/新训练日 train_runs_today=0；若仍 2026-12-30 train_runs=3 则禁止训练，只做 prep/等待新训练日）**。
- **离线评估**：M749/M736/M754 精确 full-screen sliding raw_max stride128×96 cell4px 512×288；NPP mask [2,0,2558,1390]（含原生菜单栏）；对 eval 实例（6 key menu × all eval screens where present；replace labels on replace_dialog screens）计算 masked top1/rank/margin/top-k；报告每 label hits/n/rate/failures/混淆（pred 落在何 GT）；主判据 `765-ok`：
  1. train_seconds≤5400；params=188,588≤10⁸；0 采集/0 live/desktop untouched；audit PASS；JSON/MD/check/push；
  2. **key menu overall top1 ≥80.0%**（M764 新屏 240 实例；fallback 78 实例）；
  3. **Replace All top1 ≥2/3**（M764 新屏 4 屏需 ≥3/4；fallback 2 屏需 2/2）；
  4. 每 key menu label 报告 hits/n（诊断目标 ≥70%）；其他 replace 标签报告诊断（不强制）。
- **partial/negative**：训练失败/>90min/或 key menu<80%/或 Replace All<2/3 → 记 partial，**不进入 live**；按 §5 换路/降级（若再次失败：扩大 NPP 屏/增强 UI 外观变化/更宽模型/更多 epoch 等新预注册，不盲目重复同配方）；旧 M758 路线/主结果不变；10¹⁰ 离线 boundary 不变；不宣称 NPP 可用或通用 GUI 已解。
- 若 **765-ok**：下一 M766 预注册 Notepad++ screenshot-only guarded live 套件（5 可逆菜单 File/Edit/Search/View/Settings ×3=15 trials；NPP mask 含菜单栏、仅 own NPP、client-area 点击安全 guard、Esc 恢复；判据草案 ≥4/5 目标≥2/3、strict≥13/15、restored≥14/15、guard0、nonown_other0；0 训练/0 采集），之后 M767 7 应用 28 目标合并。

## 4. 边界
- M764 仅采集（0 训练/0 live）；M765 仅离线训练/评估（0 采集/0 live/桌面无关；新训练日）；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置；不修改旧结果 JSON/旧 checkpoint/vocab80；不删除用户数据。
- NPP 仍为第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明）；M758（6 应用 23 目标）主结果/路线不变；10¹⁰ 本地不可用/离线未测 boundary 不变；广义 H' 未证明。
- 预算：M763 今日 train_runs=3（10.46min，cap600；§7.1 ≥3 次上限已达）；M764 采集 1 会话（预计 collect 3→4，cap unlimited；0 训练/0 live；needs_desktop=true）；M765 新训练日 1 GPU run 预计 3–6min（0 采集/0 live）。
