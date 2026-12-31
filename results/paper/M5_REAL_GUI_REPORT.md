# M5 真实 GUI 证据报告（环境反馈策略 / 多步闭环 / 可逆状态 / 跨应用 / 成本）— 2026-12-17

> 用途：收口 M218–M329 的真实 GUI（QGIS + Notepad）主张、证据、数字、判据与**明确边界**；0 新采集 / 0 训练（仅文档）。
> 重要区分：**M4 的 5/5 记分板**（合成 Tk，见 `M4_ACHIEVED_1216.md`、`GOAL_MILESTONES.md`）已完成且口径不变；本报告是随后 M5 真实 GUI 线的可追溯证据表，不替换/不改写 M0–M4 定义。

---

## 1. Claim 总表（带证据路径与判据）

> **2026-12-23 诚实口径摘要（必须与全文一起引用；基于 M454–M520 收口；2026-12-24 M541 纠偏：见 §6.3，M5-V 仅 per-app 专用证据，非任意界面/非 H 达成）**
> - **实际策略**：127,009 参数（**~10⁵，不是 10⁸**；为 8B 的 1/62,988），四非地图类别各自的 single-head 像素策略（392×248 观测 + 数值 target）+ 外部校验反馈（SVG / SLA XML / .blend headless / XCF headless）；**不宣称 10⁸ 级或 10¹⁰ 级**。
> - **Live 成功**：v1 检查点合计 **120/120** strong（150 步）；best 配方检查点（M454–M458）**40/40** strong（61 步，每类 1×10 任务）；单策略联合 x+z **20/20** strong（22 步）；旋转非对称 v2 **9/10** strong（21 步，残余 gap）；**best 检查点 live 扩样（M498）新增 80 任务 78/80**（Inkscape/Blender/GIMP 各 20/20、Scribus 18/20；2 失败经 M502 诊断 x>203 域外外推）→ **右侧修复闭环 M505 采集 15 任务 → M506 组合训练（280.87s）→ M507 同 20 任务 live 20/20（30 步、254.5s）** → 合并 best-checkpoint live **120/120**（四类各 30/30；总步数 167）。
> - **离线折间范围**（折0 task%5==0 与独立折2 task%5==2）：Inkscape x MAE **0.53–1.92**、Scribus **0.09–0.30**、Blender **0.0003–0.0005**、GIMP **0.07–0.24**；折0 偏乐观；单 seed/小样本方差见各节。
> - **成本必须分开（M460 vs M492）**：模型**仅前向** GPU batch1 **0.379–0.485 ms**，相对 8B slow-arm 19,089 ms 约 **39,334–50,314×**；**端到端 live 任务** **12.92–41.85 s/task**（前向仅占 0.0017–0.0051%），相对 8B 12.5 s/task 为 **1.03–3.35×**——**端到端同量级，不是 1/100**；端到端瓶颈为应用启动/等待/校验/清理。
> - **同任务大 VLM 基线（M488/M490/M500）**：本地 Qwen3-VL-8B-Instruct 4-bit 零样本在 16 对 M5-V 留出对 dose exact **1/16（0.0625）**、hit±1 2/16（0.125）、MAE 13.0 键；每类 2 worked examples few-shot 未改善（exact 0.0625、MAE 14.56 键）；显式像素→单位线性标定 prompt 仍 exact 0.0625、hit±1 3/16（0.1875）、MAE 12.375 键（仅略降）；**边界**：零/few-shot 未给显式像素→原生单位标定、8B 级（4-bit）非 10¹⁰、16 对小样本、单模型单 prompt——**不是 10¹⁰ 能力上限**。
> - **其他边界**：单一 move-to-target 模板（外加 z / 联合 x+z / 旋转任务族）；旋转 5° 网格 45 任务 null（M483）；无跨类别零样本迁移（M517 量化：跨类 12 对 mean exact 0.1958/MAE 11.804，0 对 ≥0.5；同类 sanity 0.9062/0.156）；KiCad 仅 probe/calib 未建数据/策略/live（M5-17）；FreeCAD 探针 blocker（M5-18）；QGIS 跨 extent 冻结；live 样本已扩至 120 best live（**120/120**，Scribus 2 失败经右侧修复后 30/30）但仍为 seed 生成单模板小样本；不主张端到端 1/100。


| 编号 | 主张（带条件） | 关键数字 | 证据 |
|---|---|---|---|
| **M5-1** | 真实 QGIS 具名可访问候选排序：7,745 参数环境反馈 ranker 在全新 fanout_v2 175 行（14 图）上泛化 | **171/175 = 97.71%** top1；lexical2 96.57%、exact-label 97.71%；唯一标签子集（167 行）167/167=100%；4 错全为重名 UIA 按钮（Refresh/Collapse All/关闭/悬浮） | `M218_RESULTS.md`、`m218_fanout_ranker.json`、`M222_RESULTS.md`、`fanout_v2/20261217_004010` |
| **M5-2** | 同 175 行有效 1536×864 图，Qwen3-VL-8B 4-bit 零样本（仅截图+指令）同集对照 | **51/175 = 29.14%**（parse_errors 31；中位延迟 2,557.5 ms；9.34 min/175）；环境反馈 97.71% 高 +68.57pt | `M223_RESULTS.md`、`m223_fanout_v2_8b.json`；M221 黑图 46 行作废见 `M221_RESULTS.md` |
| **M5-3** | Live QGIS 单步环境反馈闭环（真实 UIA/桥候选池） | 精确菜单 12/13=92.3% strong（选择 13/13；Web 验证失败）；名称词保持改写对话框 **10/10**（精确与改写均 10/10） | `M219_RESULTS.md`、`M220_RESULTS.md` |
| **M5-4** | Live QGIS 多步闭环 strong（安全菜单→对话框→取消，均在窗口/环境反馈验证与恢复下） | 两步 **14/14** strong（M229 7/7 + M231 7/7；M224 5/7 lazy-dialog 问题修复）；本地化 3 步 **14/15** strong（M234 5/5、M235 5/6、M236 4/4）；4 步 **5/5** strong（M237）；6 步 **5/5 + 6/6 = 11/11** strong（M238/M239） | `M229_RESULTS.md`、`M231_RESULTS.md`、`M234`–`M239` 各自 `*_RESULTS.md` 与 JSON |
| **M5-5** | QGIS 可逆**状态改变**（真正 checkable toggle；fresh QGIS 复测与两步顺序序列） | `Temporal Controller` **5/5**（M244；False→True→False，pixel after≈7.496 / restore≈0.001）；3 动作（Show Map Tips / Show Unplaced Labels / Filter Browser）×2 = **6/6**（M245）；4 步双 toggle 序列 **5/6** strong（M246；restore 6/6）；**M287 fresh QGIS（pid10408，base_pool238/dd0）复测 3 动作 ×2 = 6/6 strong**：Show Map Tips `True→False→True` x2、Show Unplaced Labels 与 Filter Browser `False→True→False` x2；state_changed 6/6、restored 6/6、ping 6/6、top1 精确 6/6、0 错误点击；rect `[1189,49,32,31]` / `[835,88,32,31]` / `[54,146,24,23]`；pd_after/restore 与 symdiff 记录（个别像素残余 0.0444/0.0901 已记，以 bridge checked 为主验证）；**M289 fresh QGIS 两步动作顺序序列 `[A,A,B,B]` 3 pairs×2 = 6/6 strong**：24/24 步 checked 轨迹全命中、restored 6/6、recovery 0、final symdiff 全 0、final pd 0–0.0547、trial_seconds 8.22–8.34（3 对：MapTips→Unplaced / Unplaced→Filter / MapTips→Filter）；**M291 3× 重复（3 pairs×6 = 18 trials/72 步）18/18 strong**：72/72 步 checked 轨迹命中、restored 18/18、recovery 0、final symdiff 全 0、final pd 0.0003–0.0556（max 0.0556）、trial_seconds 7.72–7.86（中位 7.77），每 seq 6/6；**M293 三动作正/反向序列（正向/反向各3 =6 trials/36 步）fail 4/6**：反向 3/3（6/6 步），正向 1/3（trial2/3 Step1 Show Map Tips top1 精确/安全/clicked 但 1.0s 后 checked 仍 True 未翻转→1/6 步中止）；restored 6/6、recovery 0、final symdiff {0,1}、final pd 0.0004–0.1769；**三动作序列不成立（不宣称）**；**M295 同 M289 两步序列改为事件轮询 checked（100ms cap2s 替代固定 1.0s sleep）6/6 strong**：24/24 步 checked 预期、restored 6/6、recovery 0、final symdiff 0、final pd 0.0001–0.0063、trial_seconds 中位 **4.29s**（范围 4.17–4.33；M289 8.22–8.34s，约 -48%）、step_wait 中位 54.47ms（41.17–93.41）；**M297 事件轮询 3× 重复（3 pairs×6 = 18 trials/72 步）18/18 strong**：72/72 步 checked 命中、restored 18/18、recovery 0、final symdiff 全 0、final pd 0.0003–0.0543（max 0.0543）、trial_seconds 中位 **3.85s**（3.70–4.12）、step_wait 中位 61.11ms（37.70–90.61）；**M299 Temporal Controller 事件轮询两步序列 2 pairs×3=6/6 strong**（Temporal→MapTips 3/3、Temporal→Unplaced 3/3；24/24 步 checked 含 Temporal 面板 False→True→False；restored 6/6、recovery 0、trial_seconds 中位 3.94s [3.79–3.95]、step_wait 60.18ms、final pd 0.0014–0.0908、symdiff {0,1}）；**M301 3× 重复（2 pairs×6=12 trials/48 步）12/12 strong**：48/48 步 checked、Temporal 面板开关/恢复、restored 12/12、recovery 0、trial_seconds 中位 3.92s（3.83–3.97）、step_wait 61.81ms（36.80–104.98）、final pd 0.0005–0.0906、symdiff {0,1}；**M303 三动作正/反向序列改事件轮询 checked 6/6 strong**：2 seq×3=6 trials/36 步，正向/反向各 3/3；36/36 步 checked 命中、restored 6/6、recovery 0、trial_seconds 中位 6.03s（5.87–6.07）、step_wait 60.73ms（42.63–96.68）、final pd 0.0016–0.0437、symdiff {0,1}；对比 M293 固定 1.0s 等待 fail 4/6（事件轮询解决时序）；**M305 3× 重复（2 seq×6=12 trials/72 步）12/12 strong**：72/72 步 checked、restored 12/12、recovery 0、trial_seconds 中位 5.66s（5.60–5.77）、step_wait 62.26ms（39.56–92.80）、final pd 0.0001–0.0428、symdiff {0,1}；**M307 Temporal Controller 三动作正/反向事件轮询序列 4/4 strong**（正向 `[T,T,M,M,U,U]`、反向 `[U,U,M,M,T,T]` 各 2/2；24/24 步 checked、restored 4/4、recovery 0、trial_seconds 中位 5.17s [5.13–5.20]、step_wait 59.49ms、final symdiff 0、final pd 0.0005–0.1764）；**M309 3× 重复（2 seq×6=12 trials/72 步）12/12 strong**：72/72 步 checked、restored 12/12、recovery 0、trial_seconds 中位 5.16s（5.09–5.25）、step_wait 58.45ms（39.22–91.26）、final symdiff 全 0；final pd 多数 0.0005–0.1769，trial9 13.097 经 **M311 诊断**为 Temporal 面板关闭动画过渡帧（+0.05/0.2s pd≈0.17 → +0.5s 起 0.0015–0.0051；checked/sym 2/2 恢复；不主张瞬时像素严格归零）；**M313 最终截图前 0.7s settle 复跑（4 trials/24 步）预案判定 partial**：4/4 步骤成功（24/24 checked、restored 4/4、recovery 0、final symdiff 全 0），但 final pd 0.0058/0.2831/0.0016/0.1696（2/4 >0.05，max 0.2831）——0.7s 消除 13 级动画残差，但多切换序列后小残差仍存；**M315 2.0s settle 复跑仍 partial**（4/4 步骤/restored、final symdiff 0、final pd 0.0538/0.1582/0.0081/0.0004，2/4 >0.05、max 0.1582）→ settle 延长路线连续 2 次 partial 按 §5 停止并记 blocker，放弃像素严格归零主张（checked-state 恢复仍主验证）；**M317 只读残差定位诊断**：dispersed（mean_abs 0.0529、1693 像素 >10 / 1691 >25、bbox 705×1347、质心 (1301,700)、动作控件矩形内加权差 0%、checked/symdiff 恢复） | `M244_RESULTS.md`、`M245_RESULTS.md`、`M246_RESULTS.md`、`M287_RESULTS.md`、`M289_RESULTS.md`、`M291_RESULTS.md`、`M293_RESULTS.md`、`M295_RESULTS.md`、`M297_RESULTS.md`、`M299_RESULTS.md`、`M301_RESULTS.md`、`M303_RESULTS.md`、`M305_RESULTS.md`、`M307_RESULTS.md`、`M309_RESULTS.md`、`M311_RESULTS.md`、`M313_RESULTS.md`、`M315_RESULTS.md`、`M317_RESULTS.md`、`m317_localize_pixel_residual.json`、`M243_RESULTS.md`（非 checkable 失败记录） |
| **M5-6** | 跨应用（未训练过的 Notepad 中文 UI）环境反馈菜单打开 | M247 选择/打开 6/6 但像素恢复 5/6 严格 fail；**M248 fresh-process 隔离 6/6 strong**（`文件`/`编辑`/`查看` 精确中文可访问名；MenuItem 4→17/19/8；清理 6/6，无输入/保存） | `M247_RESULTS.md`、`M248_RESULTS.md`、JSON |
| **M5-7** | 真实 GUI 活跃单步延迟/成本（不含固定等待/点击） | M240 旧观测 2,021.9 ms（观测占 2,020.6；评分 1.04–8.44 ms）→ M241 优化观测 262.73 ms strong（候选集与旧池 Jaccard 1.0，Project top1 一致）→ M242 接入 3 步闭环 5/5 strong，15 步活跃中位 **245.25 ms**（观测 244.2 + 评分 1.68）；比值 **10.43×** vs 8B screenshot-only（**未达 1/100**）、**342.3×** vs 8B+candidate 教师（达 1/100） | `M240_RESULTS.md`、`M241_RESULTS.md`、`M242_RESULTS.md`、JSON |
| **M5-8** | 跨应用 Notepad 顺序/动作：fresh-process 3 菜单顺序打开/Esc/UIA 恢复；以及 `文件→新建标签*` 菜单项状态改变（TabItem 增加） | **M250**：2 序列×3 菜单=**6/6 menu steps strong**（MenuItem 4→17/19/8→4；Esc 1 次/步；清理 2/2 remaining=[]）；**M251**：3/3 strong（`文件` 4→17；唯一 `新建标签页` 菜单项选中点击；TabItem 1→2/2→3/3→4；清理 3/3）；边界：现代 Notepad 跨进程恢复上次会话标签，baseline 1/2/3 而非全新，增量每 trial 成立 | `M250_RESULTS.md`、`M251_RESULTS.md`、JSON |
| **M5-9** | 跨应用 Notepad **可逆**新建→关闭标签（**负结果/边界**） | **M253 0/3 fail**：4 步（`文件`→`新建标签页` Tab+1→重开 `文件`→`关闭选项卡`）所有 top1/安全闸/点击均正确，但点击后 1.0s UIA TabItem 未减少（仍=base+1）；Notepad 跨进程会话标签累积 **4→5→6→7**；清理 3/3 remaining=[]；无输入/保存；已记 blocker 并停止同配置；跨应用可逆状态不成立（可逆性仍以 QGIS M244–M246 为准） | `M253_RESULTS.md`、`M253_PREREG.md`、`m253_notepad_close_tab.json` |
| **M5-10** | 跨应用 Notepad **菜单→主窗内嵌页面设置对话框→Esc 恢复**（无状态改变） | M255 0/3（检测口径错+Esc wiring，仪器问题）；**M256 诊断**：`页面设置` 是主窗内嵌模态（主窗 UIA 新增 36 控件含 `页面设置` `[136,130,550,358]` `#32770`、`确定` `[510,444,75,23]`、`取消` `[591,444,75,23]`，无新顶层窗；Esc 1 次 UIA 0 diff、pd_restore 0.0042）；**M257 修正后 3/3 strong**：`文件` 菜单打开 3/3、`页面设置` top1/点击 3/3、UIA 对话框 +36 3/3、Esc 1 次 UIA 0 增/0 删且 pd_restore 0.0010–0.0019、清理 3/3 remaining=[]；**M319 复测 3/3 strong**：3 个全新进程 UIA 对话框 +36 3/3、Esc 1 次、UIA 0/0、pd_restore 0.0011–0.0029、清理 3/3 remaining=[]、0 错误点击、trial_seconds 中位 8.04s；**M321 泛化 `编辑→转到` 3 trials partial**：3/3 对话框出现（UIA +12 含 `转到`/`行号`/`取消`，pd2≈23.65 遮罩）、**Esc ≤2 次 0/3 恢复**（UIA 12/0、pd≈23.65）、安全 `取消` 按钮 3/3 top1 恢复（UIA 0/0、pd_cancel 0.0001–0.0014）、清理 3/3 → **Esc 恢复不普适，取消按钮兜底可恢复** | `M255_RESULTS.md`、`M256_RESULTS.md`、`M257_RESULTS.md`、`M319_RESULTS.md`、`M321_RESULTS.md`、JSON |
| **M5-11** | 真实 QGIS 观测降本：M259 bridge+UIA → M261 去 bridge → M263 step3 Button-only（4/5 仪器误判）→ M264 单次 25.25ms（101.29×）→ M266 重复 26.91ms（95.04× partial）→ **M268 step1 缓存 28.15ms（90.85× partial）** | **M259** 90.99ms；**M261** 30.26ms；**M263** 22.56ms 但 4/5 fail（helper 误判）；**M264** 修正 dialog_h 关闭判据：5/5 strong、活跃中位 25.25ms（obs 24.23+score 0.94；**101.29×** vs screenshot-only 单次边缘过 1/100）、3,324.9× vs teacher；**M266 3× 重复（15 episodes/45 步）**：15/15 成功/恢复、覆盖 45/45、0 fallback/helper，中位 **26.91ms**（obs 26.09+score 1.13；per-repeat 26.76/27.42/29.53）→ **95.04× partial**；**M268 再重复 + step1 静态菜单栏候选缓存（14 项，构建 17.05ms/摊销 0.38ms/步）**：15/15 成功/恢复、覆盖 45/45、0 fallback/helper；step1 活跃中位 **0.95ms**，但 step2 31.91/step3 31.61ms 主导，45 步中位 **28.15ms**（per-repeat 24.82/19.92/29.66）→ **90.85× partial**、2,982.3× vs teacher；**系列结论：1/100 活跃步未稳定复现（约 90–101×；M264 101.29× 为单次边缘），可靠成立为 15/15 闭环与近 1/100**；仅活跃步口径（不含固定等待/点击/参考/清理/缓存构建；task_seconds ~10.2–10.4s 含 2.5s settle），单软件/精确可访问名/输入不对称 caveat 仍在；**M323 checkable 三动作序列（3 trials/18 步）**：活跃步中位 **258.26ms**（obs 249.52 + score 7.50）= **9.90×** vs screenshot-only → **fail**；全量 UIA 池 capture_uia（238 控件）~250ms 瓶颈；**1/100 仅限 M259–M268 特定观测优化配置，不能外推一般 checkable 状态序列**；**M325 只读诊断**（10 reps）：`capture_uia` 耗时 **spread**，Button 44.77ms（28.29%，64/71 控件）、TreeItem 30.66（19.38%，49）、CheckBox 22.65（14.11%，27）、MenuItem 14.36、ListItem 12.38、Edit 10.96、TabItem 7.65、RadioButton 7.43、ComboBox 7.36、ToolButton 0.01；Top2 47.67%（<50%），Top3 61.78%；分项和 159.06ms、整池中位 **172.44ms**（vs M323 序列内 249.52ms，差约 77ms 未定位，不主张优化）；无单一类型瓶颈；**M327 类型受限观测（仅 Button+CheckBox）**：18/18 步、restored 3/3、0 错误点击；活跃步中位 **85.89ms**（obs 81.72 + score 4.42；min 78.63 / max 106.78；候选 91–93）= **29.78×** vs screenshot-only → 预注册 **strong（<100ms）**；vs M323 258.26ms 约 **−67%**（3.0× 提速），但 **仍未达 80–100× / 1/100**（UIA 枚举 ~82ms 剩余瓶颈）；**M329 受限池 API 拆分（只读 10 reps）**：**enumeration-dominant** —— 枚举（两 `descendants`）**55.31ms**（55.67%）、`window_text` 26.03（26.19%）、`rectangle` 10.34（10.41%）、`is_enabled` 7.58（7.63%）、`dedupe` 0.10；分项和 99.36ms；池 Button 71+CheckBox 30 → 过滤空文本 10 → 保留 **91**、enabled 71、dup 0；跳过 `is_enabled` 仅省 ~7.6%，即使全省略逐控件读取仍约 55.3ms（>2× 25.575ms）；参照整受限捕获 108.81ms vs M327 obs 81.72ms（差未定位） | `M259`/`M261`/`M263`/`M264`/`M266`/`M268`/`M323_RESULTS.md`/`M325_RESULTS.md`/`M327_RESULTS.md`/`M329_RESULTS.md`、`m268_cached_menubar_loop.json`、`m323_active_step_cost_checkable_sequence.json`、`m325_capture_uia_per_type_timing.json`、`m327_restricted_ui_capture_checkable_sequence.json`、`m329_restricted_pool_api_timing.json` |
| **M5-12** | **新任务泛化**（非原 5 任务）：M264 协议观测泛化到新安全 QGIS 对话框任务 + 本地化关闭按钮发现 | **M270 5 新任务 fail 1/5**：step1/2 **5/5**、恢复 5/5、0 错误点击；step3 仅 Embed Layers 有 `取消`→成功；Snapping/Keyboard/History 对话框只有 `关闭`（无 `取消`，安全闸拒绝）、Plugins 弹出外部 `Fetching repositories` 瞬态空按钮池；诊断中位 26.02ms 不作成功主张。**M271 修正 4 新任务**（去掉 Plugins；step3 从 Button-only 池发现 enabled `{取消,关闭}` 优先取消并用实际文本指令）：**4/4 strong**（Snapping/Keyboard/History 用 `关闭`，Embed 用 `取消`）；恢复 4/4、覆盖 12/12、0 fallback/helper；12 步活跃中位 **25.31ms**（obs 24.36+score 0.92；按步骤 23.77/32.57/25.20）= **101.05×** vs screenshot-only（单次 4-task 边缘，余量 0.265ms）、3,317.0× vs teacher；**单次 n=4 边缘结果，不推翻系列“1/100 未稳定复现”结论** | `M270_RESULTS.md`、`M271_RESULTS.md`、`m271_localized_close_4tasks.json` |
| **M5-13** | **事件驱动等待**（100ms 轮询替代固定 2.5s settle + 1.0s close）端到端任务墙钟降本 | **M273 5/5 strong**：同 M264 5 任务；step2 点击菜单项后每 100ms 轮询 `visible_windows` 直到新窗（cap 4s，记录 settle_wait）；step3 点击 `取消` 后每 100ms 轮询直到真实 `dialog_h` 消失（cap 2s，记录 close_wait）；**`task_seconds` 中位 7.32s**（均值 7.13；p25–p75 6.81–7.36；min–max 6.70–7.46；每任务 7.46/7.36/6.70/7.32/6.81）vs M264 ~10.1–10.4s；settle_wait 中位 0.61s（3×0.61、2×0.0）、close_wait 全 0.0s；恢复 5/5、覆盖 15/15、0 fallback/helper/still；活跃步 26.78ms（obs 25.15+score 1.14；按步骤 21.37/35.25/30.65）=95.5× vs screenshot-only **仅诊断**；`task_seconds` 仍含 0.75s 菜单等待/参考观测/cleanup，**非端到端实时性主张** | `M273_RESULTS.md`、`M273_PREREG.md`、`m273_event_wait_loop.json` |
| **M5-14** | **事件等待 + 本地化关闭发现**组合泛化到 **4 新任务**（M275）+ **3× 重复**（M277）+ **统一 9 任务**（M279） | **M275 单次 4/4 strong**：新任务 Snapping/Keyboard/History/Embed；step3 发现 `{取消,关闭}`（3 个 `关闭`、Embed `取消`）；step2/3 100ms 事件轮询；`task_seconds` 中位 6.70s（min–max 6.65–6.95）vs M271 10.12–10.23s；诊断活跃 19.87ms。**M277 3× 重复（12 episodes/36 步）strong**：12/12 成功/恢复、覆盖 36/36、0 fallback/helper/still；36 次 `task_seconds` 中位 **6.68s**（6.61–6.87；逐 repeat 6.71/6.66/6.67s）；settle/close 0.0s；诊断活跃 22.27ms。**M279 统一协议 9 任务（原 5 + 新 4）单次 strong**：**9/9 成功/恢复、覆盖 27/27、0 fallback/helper/still**；关闭按钮 6×`取消`（原 5 + Embed）+ 3×`关闭`（Snapping/Keyboard/History）；`task_seconds` 中位 **7.12s**（均值 7.31；p25–p75 7.05–7.73；min–max 6.95–7.90；每任务 7.73/7.80/7.07/7.90/7.12/6.95/7.15/7.04/7.05）；settle_wait 中位 0.0s（max 0.82s）/close_wait 0.0s；诊断活跃 30.74ms（obs 29.70+score 1.13；按步骤 28.88/40.42/24.85）=83.20× vs screenshot-only、2,731.1× vs teacher（**仅诊断**）；单软件/限 `{取消,关闭}`/排除 Plugins 瞬态；task_seconds 仍含 0.75s 菜单等待/参考/cleanup，**非端到端实时性** | `M275`/`M277`/`M279_RESULTS.md`、`m279_unified_9tasks.json` |
| **M5-15** | **动作中断/恢复试点（负/停路线边界）**：策略打开安全对话框后外部注入 1 次 Esc，不点关闭 | **M281 fail/aborted n=3**：trial1/2 Esc 102.66/102.79ms 恢复，trial3 Interface Customization 4s 无新窗 + dd_end=1→restored False 中止；2/3、覆盖 6/6。**M283 5 稳定任务 fail 3/5**：trial1–3 Esc 101.70/101.46/101.84ms 恢复；trial4/5 Raster Calculator/Snapping Options 4s 无新窗（未触发 Esc；restored 5/5、覆盖 10/10）；QGIS 最大化 base_pool290/dd1。**M285 fresh QGIS 第 3 次 fail 3/5（停止路线）**：重启自有 QGIS（新 pid 10408，base_pool **238/dd 0**）；trial1–3 Esc **102.34/103.51/103.52ms** 恢复（中位 103.51ms）；trial4/5 visible 4s + UIA 顶层窗 fallback 均无新窗（4.06s），restored 5/5、覆盖 10/10、0 fallback/错误点击/helper/still；**连续 3 次失败（M281/M283/M285）→按 §5 停止中断路线并记 blocker**；不宣称中断恢复 strong/5-of-5 | `M281`/`M283`/`M285_RESULTS.md`、`m285_fresh_qgis_interruption.json` |
| **M5-16** | **M5-V 四非地图类别像素策略 live（Inkscape 矢量 / Scribus DTP / Blender 3D / GIMP 3 光栅编辑）**：各自 30 tasks 数据 + **127,009 参数（~10⁵，不是 10⁸；相对 8B 参数比 1/62,988）** single-head 像素策略（392×248 观测 + 数值 target）+ 外部校验反馈（SVG / SLA XML / .blend headless / XCF headless） | **v1 检查点合计 120/120 live strong（150 步）**：Inkscape 显式全屏 v7 30/30（M397 17 步 + M398 16 步 + M399 near 10 步）；Scribus v1 30/30（M406 14 + M407 10 + M408 12 步）；Blender v1 30/30（M413 12 + M414 11 + M415 11 步）；GIMP v1 30/30（M422 17 + M423 15 + M424 5 步）。**best 配方检查点（M437–M460 训练冲刺后）live 合计 40/40 strong（61 步）**：GIMP M454 10/10（17 步，0 误差）、Scribus M455 10/10（14 步，0 误差）、Blender M457 重试 10/10（12 步，0 误差；M456 首次 9/10 task2 选区点击交互 fail 已记录并修复）、Inkscape M458 10/10（18 步，0–2.0 误差）；每类 1×10 任务 live。**live 扩样（M498，2026-12-23）**：四类各新增 20 新 seed 任务（排除既有 collection/live 对），合计 **78/80（97.5%；Scribus 18/20、Inkscape/Blender/GIMP 各 20/20；119 步；36.8 分钟；0 训练/0 采集）**；合并 best live **118/120（98.33%）**（Inkscape 30/30、Scribus 28/30、Blender 30/30、GIMP 30/30）；Scribus 2 失败（task13 209→221 err64、task18 212→234 err98；8 步上限）经 M502 诊断：分布内 46 步 exact 1.0、近右 6/6、past-target 20/20 符号正确，失败更像 x>203（训练 x_max≈203）域外外推而非分布内右边界偏差（诚实边界/假设）。**右侧修复闭环（M502→M505→M506→M507）**：M505 采集右侧 15 任务（22 步，x_before 178–230 含 15 步 >203）；M506 原 30+右侧 15 任务组合训练（1714 对，280.87s；旧模型右侧 x>203 x_MAE 6.601/exact 0.267 → 新模型 exact 1.0/x_MAE 0.022；原留出 exact 1.0/x_MAE 0.111）；**M507 同 M498 seed31 20 任务 live 20/20 strong（30 步、254.5s；task13/18 均 0 误差修复）**；合并 best live **120/120**（四类各 30/30）。**跨类零样本探针（M517，只读离线）**：12 跨类对 mean exact 0.1958/MAE 11.804、无对 ≥0.5，同类 sanity 0.9062/0.156——无跨类别零样本迁移。**离线折间范围（折0 task%5==0 与独立折2 task%5==2，M459 纠偏后口径）**：Inkscape x MAE **0.53–1.92**（折0 1.9165/exact 0.6977/near 0.625；折2 0.5337/0.8862/0.8571；多 seed 均值 2.33–2.69 方差大）；Scribus **0.09–0.30**（折0 bs64 0.0931、bs32 0.1117 exact/near 1.0；折2 0.3043/0.7939/0.6769；折0 偏乐观）；Blender **0.0003–0.0005**（折0/折2 均 exact/near 1.0，最稳）；GIMP **0.07–0.24**（折0 0.1260/0.9427/0.9014、seed2 0.0714 完美；折2 0.2409/0.8726/0.7887；折0 偏乐观）。**最终本地推理成本（M460，4 类别含 GIMP，仅模型前向）**：GPU batch1 median **0.379–0.485 ms**、CPU **0.842–1.102 ms**（batch8/sample GPU ~0.10ms）；vs 8B slow-arm 19,089 ms 约 **39,334–50,314×（GPU）/ 17,328–22,684×（CPU）**；参数比 1/62,988；不含截图/键鼠/校验/应用开销；旧 M416 三类别成本（GPU 0.39–0.49ms）同量级 | `M395`–`M461_RESULTS.md`、`m396`–`m460` JSON、`sprint2_inkscape_fullscreen_v5/`、`sprint3_scribus_v1/`、`sprint3_blender_v1/`、`sprint3_gimp_v1/`、`sprint_m437_ablation/`、`m453_training_sprint_summary.json` |
| **M5-17** | **M5-V 第五候选 KiCad 10 pcbnew EDA 链路 probe-ok + 任务族标定 calib-ok（尚未建数据/策略/live）**：headless pcbnew Python 生成 `.kicad_pcb`（footprint `Probe:ProbeFP` + 20×10mm SMD pad @ (60,60)mm）；GUI 处理 `KiCad 配置` 向导、红 pad area 2,941、点击 pad 弹出选择菜单选 footprint 行、`M` 像素移动 + Ctrl+S → footprint `(at x y)` 文本外部校验 | **probe-ok（M428）**：`M` 移动 +80px → `(at 60 60)`→`(at 81 60)` Δ +21.0mm；**calib-ok（M429）**：Δpx 20/40/80 → dx **+5.0/+10.5/+21.0mm**（≈0.2625 mm/px）；选择校验 +40px→−40px 回 **60.0mm**；红 pad 过滤（area 1,500–30,000、aspect 1.2–3.0）+ Esc/Home 稳定；无残留；QGIS canonical 精确核验 | **边界**：KiCad 动作为**连续像素移动**（`M` + 鼠标位移 ~0.2625 mm/px），非离散方向键；**尚未建立 KiCad 数据集/策略/live**，不宣称第五类别 live；0 训练/0 采集 | `M428_RESULTS.md`、`M429_RESULTS.md`、`m428_kicad_fifth_category_probe.json`、`m429_kicad_calibration_selection_dose.json`、`kicad_scratch/` |
| **M5-18** | **M5-V 可选第六候选 FreeCAD 26.3 链路探针 partial/blocker（未建数据/策略/live）**：headless `freecadcmd` Python 生成 `.FCStd`（Part::Box `ProbeBox` 10×10×10 @ Base (0,0,0)；zip Document.xml `Placement Px=0.0`）；GUI `freecad.exe` 主窗 `FreeCAD 26.3.0` 渲染 std 40.21/2337 色、首启对话框 Esc 安全关闭 | **partial/blocker（M433）**：点击 3D 视图中心 + `Right`×5 + Ctrl+S → Document.xml `Placement Px` **0.0→0.0**；鼠标拖拽 +60px + Ctrl+S → **0.0→0.0**；sha 不变（`1199354ea84aace3`）→ 未改变文档；无简单像素移动链路（FreeCAD 3D 视图无方向键/拖拽对象移动）；无残留；QGIS canonical 精确核验 | **边界**：未建立 FreeCAD 数据集/策略/live，不宣称第六类别；不强行扩展；0 训练/0 采集 | `M433_RESULTS.md`、`m433_freecad_sixth_category_probe.json`、`freecad_scratch/` |

---

## 2. 语义/开放自然语言边界（明确失败线，不能宣称已解）

| 实验 | 做法 | 结果 | 结论/证据 |
|---|---|---|---|
| M225 | 10 条低词面重叠 hard paraphrase live（同 10 安全控件） | **0/10**；top1 全 `Browser`，安全闸拦截无点击；lexical2 1/10 | 词面特征 54 维小策略不会语义改写；`M225_RESULTS.md` |
| M226 | 8B 教师 + 191 候选列表，10 hard +10 exact | hard **6/10 = 60% partial**；exact 9/10；0 parse errors；中位 83,953 ms；20.4 min | 教师有部分语义但慢/不稳；`M226_RESULTS.md` |
| M227 | 8B 只看标签+截图生成 55 条改写 → 7,745 参数 ranker 蒸馏 | fresh hard10 **0/10 fail**（dev M225 1/10；exact 选择 10/10；restore 30/30） | 改写多保留标题技术词，未解决；`M227_RESULTS.md` |
| M228 | 冻结完整 GPT2（124M）last-layer mean-pool cosine / wte / hybrid | fresh hard **0/10**（exact 也 0/10）；wte exact 6/10；hybrid fresh 1/10 | GPT2 路线无信号；`M228_RESULTS.md` |

- M220 的“改写 10/10”仅证明**名称词保持**的模板归一化（lexical2 也 10/10），不能写成自然语言语义泛化。
- 以上 4 条语义尝试后已按 §5 转向 grounded accessible-name 任务 + 多步/状态/成本；不重复同配置。

---

## 3. 关键口径/仪器更正（必须一起引用）

- **M217/M221 图像数据**：M217 fanout `menubar.png`/`main.png` 全黑；M221 8B 30 min 仅 46/175（0 hit、42 parse errors）**作废**，不是 8B 能力证据；`fanout_v2` M222 修复为 14/14 有效图、175 行同集、1536×864 副本、路径交集 0；M213/M214/M215/M216 旧 fresh55 与 Florence 路线已关闭（M216 0/55），不再调参。
- **M224 vs M229**：M224 两步 5/7 是 1.1s 等待过短，两个失败项 enabled=True 在 2.5s 后打开（lazy dialog）；M229 2.5s 等待后 7/7 strong。
- **M230 vs M231**：M230 新任务 4/7 是 step1 被非 menubar 候选（Mesh 面板 y=395；Processing Toolbox offscreen x=4524）挤占；M231 加 menubar 区域过滤后 7/7 strong。
- **M233 vs M234/M236**：Qt 对话框标准按钮本地化为中文（`取消`/`关闭` 等）；英文 `Cancel` 无候选；且主窗与对话框有同名 `关闭` → M236 用 Step2 对话框 hwnd 作用域；`Show Spatial Bookmarks` 是 checkable=False（M243 失败）。
- **M238/M239**：脚本 `performed` 字段与文件对话框瞬态 helper hwnd bug 已修，结果以最终干净运行为准（JSON/`M238_RESULTS.md`、`M239_RESULTS.md` 已注）。
- **M247 vs M248**：Notepad 跨 trial 像素恢复漂移导致严格 fail；M248 每 trial 新进程 + 仅终止新 pid 后 6/6 strong、cleanup 6/6。
- **M250/M251 Notepad 跨进程会话**：现代 Notepad 会恢复上次会话标签，M251 三个 trial 的 TabItem 基线为 1/2/3（各 trial 相对基线 1→2、2→3、3→4 增量验证成功）；未输入/保存任何文件、仅终止新 pid；不声称 fresh process 为全新空白会话。
- **M253 Notepad 关闭标签负结果**：`关闭选项卡` 菜单项 top1/安全闸/点击 3/3 正确且 enabled=True，但 TabItem 不减少（0/3）；三个 trial 基线 4/5/6（新建后 5/6/7），说明会话标签继续累积；清理 3/3、无输入/保存；不重复同配置；不得把 M251 新建标签外推为跨应用可逆状态。
- **M255→M256→M257 Notepad 对话框仪器更正**：M255 用“同新 pid 额外顶层窗口”检测 `页面设置` 得 0/3，且 `dialog_appeared=False` 时未发 Esc（wiring bug），pd2 0.0045/1.6472/1.6486；M256 blocking-instrument 查明 `页面设置` 是**主窗内嵌 Win32 `#32770` 模态面板**（无新顶层窗；UIA 新增 36 控件含 `确定`/`取消`；Esc 1 次后 UIA 0 diff、pd 0.0042）；M257 改为主窗全量 UIA 差异检测 + 无条件 Esc，3/3 strong（Esc 1 次恢复 UIA 0/0、pd_restore 0.0010–0.0019）；**M319 复测**（3 个全新 Notepad 进程 pid 30312/28516/15508，均终止且 remaining=[]）：pd1 0.3427–0.3438、pd2 1.7416–1.7420、UIA 对话框 +36、Esc 1 次、UIA 0/0、pd_restore 0.0011–0.0029、cleanup 3/3、0 错误点击、trial_seconds 中位 8.04s → 3/3 strong，跨进程复现 M257；仍仅打开/取消安全对话框、无状态改变。**M321 泛化边界**：`编辑→转到` 导航对话框 3/3 出现（主窗 UIA +12 含 `转到`/`行号`/`取消`；弹窗遮罩 pd2≈23.65）、Esc ≤2 次 0/3 恢复（UIA 12/0、pd≈23.65）、安全 `取消` 按钮 top1 3/3 恢复（UIA 0/0、pd 0.0001–0.0014）、cleanup 3/3、0 错误点击 → **Esc 关闭对话框不普适**（只适用于 M257 `页面设置` 类模态），安全 `取消` 按钮可兜底；同样未改变任何应用状态。
- **M259 观测口径**：step1/2 主观测只用 bridge structure + UIA `MenuItem`；参考 targeted 6 类观测仅用于覆盖校验且不计 active（10/10 top1 一致、10/10 目标覆盖）；bridge structure 中位 62.91ms 为当时瓶颈，UIA MenuItem 27.0ms；比值为同截图/教师参照的活跃步（不含固定等待/点击/参考/清理）。
- **M261 观测口径**：step1/2 主观测去掉 bridge structure，仅 `qg.descendants(control_type="MenuItem")`（UIA 中位 25.52ms）；候选池 step1 14、step2 20–33；参考 targeted+bridge 观测不计 active，覆盖 10/10 top1 一致/10/10 目标存在；step3 仍为 M36 对话框窗口作用域（中位 52.94ms，剩余主要成本）。
- **M263→M264 step3 Button-only 与关闭判据**：M263 step3 改为 `win32gui.GetWindowText(dialog_h)` + `M36.wrap_hwnd(dialog_h)` + `descendants(control_type="Button")`（候选 5–40），活跃中位 22.56ms，但 task5 Raster 的 `new_wins` 同时含空标题 `FlutterMultiWindow` helper 与真实 `Raster Calculator` 对话框；旧判据要求 all new_wins 消失，被 helper 误判 False 而触发 fallback（4/5 fail）。M264 判据改为 `dialog_closed = (真实 dialog_h not in wins_after3)`；helper 单列 `helper_new_windows` 并在 cleanup 关闭；本轮 5/5 helper 为空、`still_before/after_cleanup` 5/5 空、真实 dialog_h closed 5/5；即 M263 helper 为瞬态。
- **M264 成本口径边界**：15 步活跃中位 25.25ms = obs+score（不含 2.5s 对话框 settle、0.75/1.0s 等待、参考观测与 cleanup）；`task_seconds` ~10.1s/任务仅作透明记录，**不是端到端实时性主张**；ratio vs screenshot-only 101.29× 仅比阈值低 0.325ms（25.575ms），n=5/task 小样本；输入不对称 caveat 仍在（环境反馈候选 vs 8B screenshot-only）。
- **M266 重复验证**：M264 协议 5 tasks ×3 repeats=15 episodes/45 steps（单次 M220 重训 31.9s）得到 15/15 完整成功、恢复 15/15、0 fallback、helper 0、still_before/after 0、覆盖 45/45；45 步活跃中位 **26.91ms**（obs 26.09+score 1.13；per-repeat 26.76/27.42/29.53ms 均 >25.575ms；按步骤 23.20/33.86/23.65ms），比值 **95.04×** vs screenshot-only、3,119.8× vs teacher；task_seconds 中位 10.38s；按预注册 **partial**（15/15 成功但中位未 ≤25.575ms），M264 的 101.29× 仅为单次边缘结果，未稳定复现 1/100。
- **M268 时序缓存重复**：run 开始一次 live UIA MenuItem 得缓存菜单栏 **14 项**（系统/Project/.../Help），缓存耗时 **17.05ms**（摊销 0.38ms/步），15 episodes step1 复用缓存（obs=0，仅评分）；15/15 成功/恢复、覆盖 45/45、0 fallback/helper；step1 活跃中位 **0.95ms**（15/15 选择/菜单打开正确），但 step2 31.91ms/step3 31.61ms 主导，45 步活跃中位 **28.15ms**（per-repeat 24.82/19.92/29.66ms）= **90.85×** vs screenshot-only、2,982.3× vs teacher；按预注册 **partial**；说明仅压缩 step1 不能稳定把总中位压到 1/100 阈值下，step2/3 的 run-to-run 波动主导。
- **M323 checkable 序列活跃步成本（负结果）**：fresh QGIS pid 10408，正向 Temporal 三动作事件轮询序列 `[T,T,M,M,U,U]` ×3 trials=18 步；18/18 步成功、restored 3/3、0 错误点击；活跃步（`capture_uia` + `score_click_action`，不含 poll/点击/截图/settle）中位 **258.26ms**（均值 270.89；min 229.13 / max 325.45）= obs 249.52ms（96.6%）+ score 7.50ms（3%）；比值 2,557.5/258.26 = **9.90×** vs 8B screenshot-only → 预注册 **fail**（<80×）；瓶颈为全量 UIA 池 238 控件观测 ~250ms；trial_seconds 4.38–4.52s（含轮询等）；**1/100 活跃步结论仅限 M259–M268 特定观测优化配置，不能外推到一般 checkable 动作序列**；先前 M264 单次 101.29× 边缘结果不构成泛化。
- **M325 `capture_uia` 分类型耗时诊断（只读）**：fresh QGIS pid 10408，10 次重复×10 个 UIA control_type（无点击/输入/训练）；分项中位：Button **44.77ms**（28.29%，64/71 控件）、TreeItem **30.66**（19.38%，49）、CheckBox **22.65**（14.11%，27）、MenuItem 14.36（9.08%）、ListItem 12.38、Edit 10.96、TabItem 7.65、RadioButton 7.43、ComboBox 7.36、ToolButton 0.01；Top2（Button+TreeItem）47.67% <50%，Top3 61.78%；分项中位和 **159.06ms**、整 `capture_uia` 中位 **172.44ms**（diff ~13ms 为 dedupe/封装；保留 171 控件）→ 判定 **spread**；与 M323 序列内 obs 249.52ms 相比低约 77ms（独立诊断 vs 会话内，原因未定位；仍远高于 25.575ms 1/100 阈值）；无单一类型主导，简单过滤单一类型不能降一个量级。
- **M327 类型受限 UIA 观测（Button+CheckBox）于 checkable 三动作序列**：fresh QGIS pid 10408，正向 `[T,T,M,M,U,U]` ×3 trials=18 步；仅遍历 Button+CheckBox（同过滤/dedupe）；18/18 步 checked 命中、restored 3/3、0 错误点击、候选 91–93；active_ms 中位 **85.89ms**（均值 89.26；min 78.63 / max 106.78）= obs 中位 81.72ms（73.91–102.31）+ score 中位 4.42ms（3.73–5.30）；trial_seconds 3.28–3.35s；比值 2,557.5/85.89 = **29.78×** vs screenshot-only → 预注册 **strong**（<100ms），vs M323 全池 258.26ms 约 **−67%**（3.0×）；但仍远未达 80–100×/1/100（剩余瓶颈为约 90 个 Button/CheckBox 控件 UIA 枚举 ~82ms）；仅 3 checkable actions/正向序列，其他任务需 MenuItem/TreeItem 等未测。
- **M329 受限 Button+CheckBox 池 API 拆分诊断（只读）**：fresh QGIS pid 10408，10 重复；分项中位：`descendants(Button+CheckBox)` 枚举 **55.31ms**（分项和占比 **55.67%**）、`window_text` **26.03ms**（26.19%）、`rectangle` **10.34ms**（10.41%）、`is_enabled` **7.58ms**（7.63%）、`cb.dedupe` **0.10ms**（0.10%）；分项和 99.36ms；参照整受限捕获中位 **108.81ms**（诊断脚本二次枚举/开销；vs M327 obs 81.72ms 差未定位，不替换 M327 数字）；池构成（每重复一致）：Button 71 + CheckBox 30 → 过滤空文本 10 → 保留 **91**、dedupe 91、enabled 71、small 0、dup 0 → 判定 **enumeration-dominant**；跳过 `is_enabled` 理论仅省 ~7.58ms（~7.6%），即使省略全部逐控件属性读取，枚举剩余 ~55.3ms 仍 >2× 1/100 阈值（25.575ms）。
- **M270→M271 泛化/按钮词表**：M270 在 5 个新任务上 step1/2 5/5、恢复 5/5、0 错误点击，但 step3 仅 1/5：Snapping Options（池 `[关闭, All Layers(disabled), Vertex(disabled)]`）、Keyboard Shortcuts（`[关闭, ..., Save…]`）、History（`[关闭, 帮助, Clear, Save As…]`）均无 `取消` 而只有本地化 `关闭`；Plugins 打开 `Fetching repositories` 瞬态进度窗（Button-only 池空，wrap 147.5ms），fallback 关闭其余窗；M270 诊断中位 26.02ms 不作成功主张。M271 在 4 个稳定新任务（去 Plugins）step3 从 Button-only 池发现 enabled `{取消,关闭}`（优先取消）并用实际文本生成指令：Snapping/Keyboard/History 选择 `关闭`、Embed 选择 `取消`，4/4 strong、恢复 4/4、覆盖 12/12、0 fallback/helper；12 步活跃中位 25.31ms（obs 24.36+score 0.92；按步骤 23.77/32.57/25.20）= 101.05× vs screenshot-only 单次边缘（余量 0.265ms）、3,317.0× vs teacher；task_seconds 10.12–10.23s；说明 step1/2 观测泛化成立，step3 需本地化关闭词表发现（{取消,关闭}）；Plugins/Fetching repositories 因外部网络瞬态排除。
- **M273 事件驱动等待口径**：固定 2.5s settle + 1.0s close 替换为 100ms 轮询（cap 4s/2s 未触达）；task_seconds 中位 7.32s（min 6.70 / max 7.46；每任务 7.46/7.36/6.70/7.32/6.81），settle_wait 0.61s（3×0.61、2×0.0）、close_wait 0.0s；task_seconds 为完整任务墙钟（含 0.75s 菜单等待、参考观测、esc_fast cleanup、固定与轮询等待），active_ms 26.78ms 仅诊断；不宣称端到端实时/Skydive 式连续视频，也不把 task_seconds 与 active_ms 混用。
- **M275 组合泛化口径**：4 新任务（同 M271）+ 本地化关闭发现 `{取消,关闭}` + M273 事件轮询：4/4 strong、覆盖 12/12、0 fallback/helper；task_seconds 中位 6.70s（6.65–6.95）vs M271 10.12–10.23s；settle_wait 0.0s（max 0.2s）、close_wait 0.0s；诊断活跃 19.87ms（128.71×）仅诊断（非判定、非稳定 1/100 主张）；单次 n=4/12 步，未优化菜单 0.75s/参考/cleanup。
- **M277 M275 协议 3× 重复**：12/12 成功/恢复、覆盖 36/36、0 fallback/helper/still；task_seconds 中位 6.68s（6.61–6.87；逐 repeat 6.71/6.66/6.67）稳定复现约 -34% 墙钟；settle_wait 0.0s（max 0.2s）/close_wait 0.0s；诊断活跃 22.27ms（obs 21.07+score 1.00；按步骤 20.24/37.42/18.87）=114.84× vs screenshot-only/3,769.8× vs teacher 仅诊断；未优化菜单 0.75s/参考/cleanup，非端到端实时性。
- **M279 统一 9 任务口径**：同 M277 handler 用于 9 任务（原 5 + 新 4）单次：9/9 strong、覆盖 27/27、0 fallback/helper/still；task_seconds 中位 7.12s（6.95–7.90；每任务 7.73/7.80/7.07/7.90/7.12/6.95/7.15/7.04/7.05）；settle_wait 0.0s（max 0.82s）、close_wait 0.0s；关闭按钮 6×`取消` + 3×`关闭`；诊断活跃 30.74ms（obs 29.70+score 1.13；83.20×）仅诊断；task_seconds 含 0.75s 菜单等待/参考/cleanup，非端到端实时性。
- **M281 中断试点口径/失败点**：策略打开安全菜单→对话框后不点击关闭，注入 1 次外部 Esc；成功完成的 trial1/2（Project Properties、Custom Projections）Esc 后 dialog_h 102.66/102.79ms（中位 102.72ms）消失、restored=True、0 fallback/helper/still/错误点击；trial3 Interface Customization 策略 Step1/2 精确选择/点击后 4s 内无新窗（settle cap 4.08s）、未触发 Esc、`dd_end=1>base 0` → restored=False → 按 stop rule 中止，n=3 完整中断 2/3（非 5/5）；覆盖 6/6；不得把中断恢复写成 strong/5-of-5。
- **M283 中断重试口径/失败点**：5 稳定任务（Properties/Custom Projections/Options/Raster Calculator/Snapping Options；排除 Interface Customization）；trial1–3 Esc 恢复 101.70/101.46/101.84ms（中位 101.70ms）restored；trial4/5 策略精确点击后 4s 内无新窗（4.05/4.04s，未触发 Esc；restored True）；整体 fail 3/5、restored 5/5、覆盖 10/10、0 fallback/错误点击/helper/still；本轮 QGIS 主窗最大化 `[0,23,2560,1369]`、base_pool 290/dd 1（环境差异），未重复同配置；下一步 M285 重启 QGIS/修正检测后复测，第 3 次失败则按 §5 停该路线。
- **M285 fresh QGIS 第 3 次中断口径/失败点**：终止自有 Untitled Project QGIS pid 30708，按原 startup/seed 配置重启 → 新 pid **10408**、ping 8.1s、**base_pool 238/dd 0**（清除最大化 290/1）；5 稳定任务同协议 + visible 100ms cap4s + UIA 顶层窗 fallback：trial1–3 visible 检出（0.51/0.91/0.82s），Esc 恢复 102.34/103.51/103.52ms（中位 103.51ms），restored；trial4 Raster Calculator / trial5 Snapping Options 精确点击后 visible 与 UIA 均 4.06s 无窗（未触发 Esc），restored True；整体 fail 3/5、restored 5/5、覆盖 10/10、0 fallback/错误点击/helper/still；连续 3 次失败（M281/M283/M285）→按 §5 **停止中断路线**并记 blocker（fresh QGIS 未解决连续第 4/5 任务无窗，原因未定位）。
- **M287 fresh QGIS checkable 复测口径**：fresh QGIS pid 10408/base_pool238/dd0；M244 UIA-only 池 + M220 策略 + bridge checked 验证；`Show Map Tips` 基线 True→False→True（2/2）、`Show Unplaced Labels`/`Filter Browser` False→True→False（各 2/2）；state_changed 6/6、restored 6/6、top1 精确 6/6、0 错误点击；pd_after/restore 与 symdiff 已记录（个别像素残余 0.0444/0.0901 存在，以 checked 为状态主验证，不主张像素严格归零）。
- **M289 fresh QGIS 两步顺序序列口径**：3 pairs `[A,A,B,B]` ×2=6 trials；每 trial 4 步 checked 逐 step 验证（MapTips True→False→True、Unplaced/Filter False→True→False 再逆）；24/24 步成功、restored 6/6、recovery 0、final symdiff 全 0、final pd 0–0.0547（trial1 0.0547）、trial_seconds 8.22–8.34s（含固定 1.0s waits）；仅 3 actions/3 pairs，非任意状态序列；以 bridge checked 为主验证，不主张像素严格归零。
- **M291 顺序序列 3× 重复口径**：3 pairs ×6=18 trials/72 步，单次 M220 重训（28.8s）；72/72 步 checked 轨迹命中、restored 18/18、recovery 0、final symdiff 全 0、final pd 0.0003–0.0556（max trial1 0.0556）、trial_seconds 7.72–7.86s（中位 7.77s）；按 seq 6/6 each；仍仅 3 actions/3 pairs、固定 1.0s waits；不主张像素严格归零。
- **M293 三动作序列失败口径**：2 sequences（正向 MapTips→Unplaced→Filter、反向 Filter→Unplaced→MapTips）×3=6 trials/36 步；反向 3/3（每 trial 6/6 步）、正向 1/3（trial2/3 Step1 MapTips top1/safe/clicked 后 1.0s checked 仍 True，预期 False→在 1/6 步 break）；restored 6/6、recovery 0、ping 6/6、final symdiff {0,1}、final pd 0.0030/0.1769/0.1682/0.0404/0.0418/0.0004、trial_seconds 11.52/3.54/3.52/11.56/11.38/11.14s；fail 4/6，**三动作序列不成立**；M289/M291 两动作 strong 仍成立。
- **M295 事件轮询状态序列口径**：同 M289 3 pairs×2=6 trials；每步点击后 100ms 轮询 `checked_of` cap2s 替代固定 1.0s；24/24 步 checked 预期、restored 6/6、recovery 0、final symdiff 0、final pd 0.0001–0.0063、trial_seconds 4.17–4.33s（中位 4.29 vs M289 8.22–8.34，约 -48%）；step_wait_ms 中位 54.47（min 41.17 max 93.41，未触 cap）；仍含截图/UIA/esc/focus 等成本，非端到端实时性。
- **M297 事件轮询 3× 重复口径**：3 pairs×6=18 trials/72 步；72/72 步 checked 命中、restored 18/18、recovery 0、final symdiff 全 0、final pd 0.0003–0.0543（trial1 0.0543，其余 <0.007）、trial_seconds 3.70–4.12s（中位 3.85）、step_wait 72 步中位 61.11ms（37.70–90.61）；按 seq 6/6 each；仍含截图/UIA/esc/focus 成本，非端到端实时性。
- **M299 Temporal Controller 序列口径**：2 pairs×3=6 trials/24 步（Temporal→MapTips、Temporal→Unplaced）；Temporal checked False→True→False（面板开/关）、MapTips True→False→True、Unplaced False→True→False；24/24 步命中、restored 6/6、recovery 0、trial_seconds 3.79–3.95s（中位 3.94）、step_wait 中位 60.18ms、final pd 0.0014–0.0908、symdiff {0,1}；以 checked 主验证、不主张像素严格归零。
- **M301 Temporal Controller 3× 重复口径**：2 pairs×6=12 trials/48 步；48/48 步 checked 命中、restored 12/12、recovery 0、trial_seconds 3.83–3.97s（中位 3.92）、step_wait 48 步中位 61.81ms（36.80–104.98）、final pd 0.0005–0.0906（trial1/7 0.0906/0.0441）、symdiff {0,1}；仍含截图/UIA/esc/focus 成本，非端到端实时性。
- **M303 三动作事件轮询口径**：2 seq×3=6 trials/36 步（正向 MapTips→Unplaced→Filter、反向 Filter→Unplaced→MapTips）；每步 100ms checked 轮询 cap2s；36/36 步命中、restored 6/6、recovery 0、trial_seconds 5.87–6.07s（中位 6.03）、step_wait 36 步中位 60.73ms（42.63–96.68）、final pd 0.0016–0.0437、symdiff {0,1}；M293 固定 1.0s 版本 fail 4/6 保留为历史负结果；事件轮询后三动作正向/反向均 3/3；仍仅 3 actions/2 序，非任意长序列。
- **M305 三动作事件轮询 3× 重复口径**：2 seq×6=12 trials/72 步；72/72 步 checked 命中、restored 12/12、recovery 0、trial_seconds 5.60–5.77s（中位 5.66）、step_wait 72 步中位 62.26ms（39.56–92.80）、final pd 0.0001–0.0428（trial7 0.0428，其余 <0.004）、symdiff {0,1}；按 seq 6/6 each；仍含截图/UIA/esc/focus 成本，非端到端实时性。
- **M307 Temporal 三动作序列口径**：2 seq×2=4 trials/24 步（正向 T→M→U、反向 U→M→T）；Temporal 面板 False→True→False、MapTips True→False→True、Unplaced False→True→False；24/24 步 checked 命中、restored 4/4、recovery 0、trial_seconds 5.13–5.20s（中位 5.17）、step_wait 24 步中位 59.49ms（42.68–89.01）、final symdiff 0、final pd 0.0005–0.1764（trial3/4 0.1697/0.1764，checked 仍恢复）；单次 4 trials。
- **M309 Temporal 三动作事件轮询 3× 重复口径**：2 seq×6=12 trials/72 步；72/72 步 checked 命中、restored 12/12、recovery 0、trial_seconds 5.09–5.25s（中位 5.16）、step_wait 72 步中位 58.45ms（39.22–91.26）、final symdiff 全 0；final pd 多数 0.0005–0.1769，**trial9 final pd 13.097（step5 开面板 13.606、step6 关闭后 17.7226；checked 已 False、symdiff 0）——M311 诊断确认是 Temporal 面板关闭动画/重绘过渡帧（见下条）**，不主张瞬时像素严格恢复。
- **M311 Temporal 关闭动画诊断（blocking-instrument）**：fresh QGIS pid 10408，2 次开/关周期；open checked True wait 81.47/61.85ms pd_open 13.57；close checked False wait 49.39/47.32ms；pd vs baseline +0.05s 0.1728/0.1702、+0.2s 0.1715/0.1694、**+0.5s 0.0037/0.0015**、+1.0s 0.0046/0.0017、+2.0s 0.0051/0.0018；final checked 回基线、symdiff 0（2/2）；判定 **animation-timing**（2/2）：checked 立即恢复，像素约 0.5s 重绘后回落，M309 trial9 为关闭动画过渡帧而非持续布局残余。
- **M313 0.7s settle 序列口径**：M307 协议 + 最后一步后 0.7s 再截 final 图；4 trials/24 步；4/4 步骤成功（24/24 checked、restored 4/4、recovery 0）、final symdiff 全 0；final pd 0.0058/0.2831/0.0016/0.1696（2/4 >0.05，max 0.2831）→ 预注册 **partial**；trial_seconds 中位 7.28s（6.78–8.85，含 0.7s settle）、step_wait 中位 63.12ms（43.23–89.06）；0.7s 消除 13 级大残差，但小残差（0.17–0.28）仍在，不主张像素严格恢复。
- **M315 2.0s settle 序列口径**：同 M313 协议仅 settle 0.7s→2.0s；4 trials/24 步；4/4 步骤成功（24/24 checked、restored 4/4、recovery 0）、final symdiff 全 0；final pd 0.0538/0.1582/0.0081/0.0004（2/4 >0.05，max 0.1582）→ 预注册 **partial**；trial_seconds 中位 7.79s（7.69–7.89）、step_wait 中位 66.26ms（41.31–89.55）；延长至 2.0s 仍未全回落 ≤0.05 → **settle 延长路线（M313 0.7s + M315 2.0s 连续 2 次 partial）按 §5 停止**，不重复同像素判据第三配置；小残差来源未定位（疑 overlay/工具栏渲染缓存），状态恢复仍以 checked/symdiff 验证。
- **M317 残差定位口径（blocking-instrument 只读诊断）**：单次正向 `[T,T,M,M,U,U]` 0.7s settle 后 final vs baseline 逐像素 max-channel 差；6/6 步 checked、restored True、symdiff 0；`mean_abs` **0.0529**、max 202；`d>5/10/25` 像素 2290/1693/1691（约 0.046% 屏幕）；d>10 bbox x835–1540、y88–1435（705×1347，面积 25.76%，内为稀疏高对比像素）；加权质心 (1301.0, 699.7)；top 行 728–735、列 1308–1346；**三动作 UIA 矩形内加权差占比 0.0** → 判定 **dispersed**；残差位于画布/停靠面板区域而非动作控件，疑似重绘/停靠边框/覆盖层但未定位到具体控件，不主张原因。

---

## 4. 明确不主张（Claim 边界）

1. **不主张**“纯视觉 10⁸ 小模型超过 8B/10¹⁰”：本文实际像素策略仅 **127,009 参数（~10⁵，不是 10⁸；相对 8B 参数比 1/62,988）**；M5-1/M5-2 中环境反馈使用 UIA/菜单候选文本+类型+矩形，8B 是 screenshot-only 1536×864；输入不对称，且 8B 31/175 parse errors；只能表述“127k 小策略 + 环境候选反馈 vs 10¹⁰ 通用 screenshot-only 模型”，**不混用 10⁸ 措辞**。
2. **不主张**自然语言语义改写/跨语言翻译已解：M225–M228 失败；M247/M248 的中文 `文件/编辑/查看` 是精确可访问名匹配，不是英文→中文语义翻译。
3. **不主张**无条件或端到端成本 1/100，也不主张已稳定达到 1/100：真实 GUI **活跃步口径**（obs+score，不含固定等待/点击/参考/清理/缓存构建）M264 单次 25.25ms = **101.29×** vs 8B screenshot-only 2,557.5ms（仅比阈值 25.575ms 低 0.325ms，边缘）；**M266 重复 26.91ms = 95.04×（partial）**、**M268 缓存 step1 仍 28.15ms = 90.85×（partial）**，**1/100 未稳定复现**；稳定成立的是 15/15 闭环与约 **90–101×** vs screenshot-only；**M323 一般 checkable 三动作序列活跃步 258.26ms = 9.90×（fail；全量 UIA 池观测 ~250ms 瓶颈）→ 90–101× 与 1/100 仅限 M259–M268 特定观测优化配置，不能外推到一般 checkable 状态序列**；**M325 分类型耗时 spread（Button 28.3%/TreeItem 19.4%/CheckBox 14.1%，Top2 47.7%；独立整池 172.44ms vs M323 序列内 249.52ms，差未定位；无单一类型主导）**；**M327 类型受限观测（仅 Button+CheckBox）checkable 序列 active 中位 85.89ms（obs 81.72 + score 4.42）= 29.78× vs screenshot-only（预注册 strong <100ms；vs M323 −67%），仍远未达 80–100×/1/100**；**M329 受限池 API 拆分 enumeration-dominant（枚举 55.31ms/55.67%、window_text 26.03、rectangle 10.34、is_enabled 7.58、dedupe 0.10；分项和 99.36ms；池 71 Button+30 CheckBox → 91 保留/71 enabled；跳过 is_enabled 仅省 ~7.6%；参照 108.81ms vs M327 obs 81.72ms 差未定位）**；相对 8B+candidate 教师 83,953ms 的 **2,982–3,325×** 已达标；单任务 `task_seconds` ~10.2–10.4s 含 2.5s settle 等固定等待，**不是端到端实时性主张**；输入不对称 caveat 仍在（环境反馈候选+几何 vs 8B screenshot-only 1536×864）；M4 合成 Tk ~1/112 独立口径，不得混用。
4. **不主张**跨软件通用 GUI：仅 QGIS（主）+ Notepad 菜单打开/顺序打开/`新建标签页` 菜单项/`页面设置` 对话框打开-Esc 取消（fresh-process、中文精确标签）；未做文件写/复杂状态/长任务跨应用；**不主张** Notepad 新建标签动作可逆（M253 关闭标签恢复 0/3 fail，会话标签反而累积）；M257（及 M319 复测）仅打开/取消安全对话框，**未改变任何应用状态**，不构成可逆状态改变；M321 `编辑→转到` 仅打开→取消，不执行转到/不输入/不改文档，且 Esc 恢复不普适（0/3）需安全 `取消` 按钮兜底（3/3）；**QGIS 新任务泛化有限**：M270 固定 `取消` 模板仅 1/5、M271/M275/M277 在 4 个稳定新任务用本地化 `{取消,关闭}` 发现后 4/4/4/4/12-12 strong（M279 统一原 5+新 4 共 9 任务 9/9 strong）；Plugins/Fetching repositories 因外部网络瞬态排除；不主张泛化到任意对话框/任意按钮词表或任意任务数。
5. **不主张** M220 的改写 10/10 是语义泛化（名称词保持，lexical2 也 10/10）；**不主张** M218 97.71% 外推到未见指令类型（fresh55 0/10、M216 0/55 已示边界）。
6. 所有 live 结果 n 小（4–175），单机/单屏/环境为 QGIS 3.44.15（QGIS 重启后 pid 30708）+ Notepad；恢复/验证依赖 UIA/bridge/像素；活跃步/端到端墙钟口径分离；未声明的统计泛化不成立。
7. **不主张**端到端实时性：M273 事件轮询把同 5 任务 `task_seconds` 从 ~10.1–10.4s 降到 7.32s；M275/M277 在 4 新任务组合本地化关闭发现 + 事件轮询到 **6.68s（3× 重复 12/12 稳定复现）**；M279 统一 9 任务为 **7.12s（9/9 strong）**；但 task_seconds 仍含 0.75s 菜单展开等待、参考观测、esc_fast cleanup 等，且只测有限安全任务；不等于 Skydive 式连续视频实时控制，不把 task_seconds 与 active_ms 混用；M275/M277/M279 诊断活跃 19.87/22.27/30.74ms 不构成稳定 1/100 主张（系列 M264–M268 仍为活跃步未稳定复现）。
8. **不主张**动作中断/恢复已成立：M281 2/3（中止）、M283 3/5、M285 fresh QGIS 3/5（连续第 4/5 任务 4s 无窗，即使 visible+UIA 双检测；restored 5/5、覆盖 10/10；Esc 在检出的前 3 个对话框上 ~102-103ms 恢复）；**连续 3 次失败→按 §5 停止中断路线并记 blocker**；只测单次 Esc、不测点击中途竞态/多指令/键盘输入；中断恢复仍为未闭合/已停路线。
9. **状态可逆验证边界（M287/M289/M291/M293/M295/M297/M299/M301/M303/M305/M307/M309/M311/M313/M315/M317）**：fresh QGIS 4 checkable actions（MapTips/Unplaced/Filter/Temporal）、两步顺序序列、3× 重复、事件轮询版与 Temporal Controller 组合（6/6、3× 重复 12/12）均以 bridge `checked` 状态为主判据；三动作正/反向序列固定 1.0s 版 M293 fail 4/6，事件轮询版 M303 6/6、M305 3× 重复 12/12 与 M307/M309 Temporal 三动作 4/4、3× 重复 12/12 strong；不主张任意更长状态序列；个别像素残差（M303 0.0016–0.0437；M305 0.0001–0.0428；M307 0.0005–0.1764；M309 多数 0.0005–0.1769、trial9 13.097 经 **M311 诊断**为关闭动画过渡帧；**M313 0.7s settle partial（max 0.2831）与 M315 2.0s settle partial（max 0.1582）均 2/4 >0.05 → settle 延长路线 stopped/blocker，pixel-exact restoration 主张放弃；M317 定位为 dispersed（mean_abs 0.0529、1693 px >10、动作控件矩形内 0%），位于画布/面板区域、具体来源未定位**；M293 0.0004–0.1769、symdiff {0,1}）存在，不主张瞬时、0.7s、2.0s 后或序列后像素严格归零；仅 4 actions 的有限序列/pair、单软件/精确可访问名；trial_seconds 仍含截图/UIA/esc/focus/settle 等成本，非端到端实时性；fresh QGIS 仅清会话/窗口状态（pid 10408，base_pool 238/dd0）。
10. **M5-V 四类别边界**：Inkscape/Scribus/Blender/GIMP 四类别各 30/30 live strong 仅限各自单一对象水平 x 位置任务族（Inkscape 对象 x 2.0 SVG units/key 容差 ±2.0；Scribus 红矩形 x 1.0 pt/key 容差 ±1.0；Blender 品红立方体 x 1.0 单位/数字 容差 ±0.25；GIMP 红层 x 1.0 px/key 容差 ±1.0，near 任务 Δ=1 在容差内 0 步成功），10 新任务 seed 各 3 次；M416 成本数字仅模型前向（GPU 0.39–0.49 ms / CPU 0.83–1.06 ms，三类别测量；GIMP 同为 127,009 参数结构未单独测），不含截图/预处理/键鼠动作/外部校验/应用启动保存（实际 live 任务含应用与校验开销：Inkscape ~10–17s/task、Scribus ~10–12s/task、Blender ~33–36s/task、GIMP ~29–40s/task）；8B 基线 19,089 ms 为既有 M135 不同任务/观测配置，仅作量级对照；不宣称任意任务/任意应用/端到端 1/100 成本；四类别策略均 127,009 参数但分别训练（非单策略跨类别迁移）；GIMP 留出 2/10 截图弱（near_exact 0）。 **M460 最终成本（4 类别含 GIMP，仅模型前向）**：GPU batch1 0.379–0.485 ms / CPU 0.842–1.102 ms，vs 8B slow-arm 19,089 ms 约 39,334–50,314× GPU / 17,328–22,684× CPU，参数比 1/62,988；**best 检查点 live**：4 类别各 1×10 任务合计 40/40 strong（61 步；M454/455/457/458；M456 首次 fail 因选区点击已记录）；**离线折间范围**（M459 纠偏）：Inkscape 0.53–1.92、Scribus 0.09–0.30、Blender 0.0003–0.0005、GIMP 0.07–0.24；折0 对 Scribus/GIMP 偏乐观、CUDA 重训非确定性可见（GIMP 同 seed0 0.1254 vs 0.1791），不引用单 seed 极值作可复现保证；M437–M452 折0 离线超参消融已停止，不再新增。
11. **M5-V 跨类别边界（M426）**：四个 127k 像素策略（Inkscape v7 / Scribus v1 / Blender v1 / GIMP v1）分别训练、**类别专用**；跨类别零样本探针（每 policy × 每 target 类别 8 张真实 392×248 PNG）：within 归一化 x MAE 0.0001 / dose exact 1.0 vs cross 归一化 x MAE **1.6155**（0.141–7.019）/ dose exact **0.1458**（hit±1 同低；Blender 目标跨类别全部 0.0）→ **无零样本跨类别迁移**；within 基线使用同类别训练截图（8 张，非留出）仅作对照；跨类别退化幅度极大，结论不依赖 within 是否为留出；不主张单策略跨类别通用/跨类别共享像素表示。

---

## 5. 复现入口（按线）

- 数据：`artifacts/computer_use_inloop/fanout_v2/20261217_004010/`（`demo.json`、`shots/`、`shots_1536/`、`v2_manifest.json`）；旧 fanout `artifacts/computer_use_inloop/fanout/20261216_214101/`（仅文本/几何可用，黑图不可视觉评测）。
- 8B/教师：`experiments/computer_use/m223_fanout_v2_8b.py`（8B 同集 1536）、`m226_8b_semantic_teacher.py` + `m226_teacher_server.py`（hard 教师）。
- 策略：`m220_paraphrase_policy.py`（M220 配方/训练）、`m241_optimize_observer.py`（优化观测）、`m236_dialog_scoped_close.py`（对话框窗口作用域 UIA 帮助）、`m242_fast_live_loop.py`（优化观测 3 步闭环）、`m259_menuitem_only_loop.py`（MenuItem-only UIA+bridge 观测闭环）、`m261_bridgefree_loop.py`（无 bridge UIA MenuItem 观测闭环）、`m263_dialog_buttononly_loop.py`/`m264_buttononly_fixed_closure.py`（step3 Button-only 观测与修正 dialog_h 关闭判据）、`m266_replication_loop.py`（M264 协议 3× 重复）、`m268_cached_menubar_loop.py`（step1 菜单栏候选缓存重复）、`m270_generalize_new_tasks.py`/`m271_localized_close_4tasks.py`（新任务泛化与本地化关闭按钮发现）、`m273_event_wait_loop.py`/`m275_event_wait_localized_close_4tasks.py`/`m277_replicate_m275_12episodes.py`/`m279_unified_9tasks.py`（事件驱动等待、组合泛化、3× 重复与统一 9 任务）、`m281_interruption_recovery.py`/`m283_interruption_retry_5stable.py`/`m285_fresh_qgis_interruption.py`（中断试点/重试/fresh QGIS 第 3 次与双检测）、`m244_checkable_temporal_toggle.py`/`m245_checkable_actions.py`/`m246_checkable_sequences.py`/`m287_checkable_toggles_fresh.py`/`m289_two_action_sequences_fresh.py`/`m291_replicate_sequences_18trials.py`/`m293_three_action_sequences_fresh.py`/`m295_event_polled_sequences.py`/`m297_replicate_event_polled_18trials.py`/`m299_temporal_controller_sequences.py`/`m301_replicate_temporal_sequences_12trials.py`/`m303_three_action_sequences_event_polled.py`/`m305_replicate_three_action_12trials.py`/`m307_temporal_three_action_sequences.py`/`m309_replicate_temporal_three_action_12trials.py`/`m311_diagnose_temporal_panel_close.py`/`m313_settle_before_final_temporal_sequences.py`/`m315_settle_2s_before_final_temporal_sequences.py`/`m317_localize_pixel_residual.py`/`m323_active_step_cost_checkable_sequence.py`/`m325_capture_uia_per_type_timing.py`/`m327_restricted_ui_capture_checkable_sequence.py`/`m329_restricted_pool_api_timing.py`（checkable 状态、fresh QGIS 复测、两步/三动作序列事件轮询与 3× 重复、Temporal Controller 组合/三动作/3× 重复、面板关闭像素残差诊断、0.7s/2.0s settle 验证、残差区域定位、checkable 序列活跃步成本、capture_uia 分类型耗时诊断、类型受限观测、受限池 API 拆分诊断）、`m247_notepad_pilot.py`/`m248_notepad_fresh_process.py`/`m250_notepad_menu_sequence.py`/`m251_notepad_new_tab.py`/`m253_notepad_close_tab.py`/`m255_notepad_dialog.py`/`m256_notepad_dialog_probe.py`/`m257_notepad_dialog_restore.py`/`m319_replicate_notepad_dialog_restore.py`/`m321_notepad_edit_goto_dialog_cancel.py`（跨应用 Notepad、M257 复测与 `编辑→转到` 取消兜底/Esc 不普适边界）。
- 结果/判据：M217–M329 各 `results/paper/MXXX_PREREG.md` 与 `results/computer_use/MXXX_RESULTS.md`；机器可读 JSON 同目录 `mXXX_*.json`；状态源 `results/paper/AUTONOMY_STATE.json`。

---

## 6. 当前主要 blockers / 下一步候选

- **语义自然语言（M225–M228）**：当前 7,745 参数词面/角色/几何 features + 教师改写/GPT2 编码器均未解低词面重叠 hard paraphrase；如需继续需更强语义编码/更大教师数据或任务重定义（当前按 §5 已暂停该配置重复）。
- **成本 1/100 vs screenshot-only（活跃步口径）**：M259 90.99ms（28.11×）→ M261 30.26ms（84.52×）→ M264 单次 25.25ms（101.29×，边缘）→ M266 重复 26.91ms（95.04×，partial）→ M268 step1 缓存后 28.15ms（90.85×，partial；step1 0.95ms 但 step2/3 主导）→ M271 4 新任务本地化关闭发现后单次 25.31ms（101.05×，边缘）；**系列结论：1/100 活跃步未稳定复现，可靠成立约 90–101× vs 8B screenshot-only 与 2,982–3,317× vs candidate teacher；不再微调同配置**；**M323 一般 checkable 三动作序列活跃步 258.26ms（obs 249.52 + score 7.50）= 9.90× vs screenshot-only → fail（UIA 全池观测 ~250ms 瓶颈）；90–101×/1/100 仅限 M259–M268 特定观测优化配置，不能外推一般 checkable 序列**；活跃步不含固定等待/点击/参考/清理/缓存构建（task_seconds ~10.2–10.4s 含 settle），输入不对称 caveat 仍在；M325 分类型诊断 spread（Button 28.3%/TreeItem 19.4%/CheckBox 14.1%，Top2 47.7%，独立整池 172.44ms vs M323 249.52ms）；**M327 类型受限观测（Button+CheckBox）checkable 三动作序列 18/18 步、restored 3/3；active 中位 85.89ms（obs 81.72 + score 4.42）= 29.78× vs screenshot-only（预注册 strong <100ms；vs M323 −67%），仍远未达 80–100×/1/100**；下一步候选 M329 只读诊断受限池（91–93 控件）构成与各 UIA API 调用耗时（window_text/rectangle/is_enabled/descendants），探索剩余 ~82ms 瓶颈来源（不改实现，0 训练/0 采集）；**M329 已证实 enumeration-dominant（枚举 55.31ms/55.67%、逐控件 API 44.33%、dedupe 0.1%；池 91 保留/71 enabled；跳过 is_enabled 仅省 ~7.6%）**；下一步候选 M331 测试 trial 内受限控件池缓存（baseline 后捕获一次，6 步复用、checked 仍用 bridge 轮询；报告缓存构建/摊销后活跃步），检验能否在 18/18 步/restored 3/3 下达到 ≥100×（摊销 active <25.575ms），0 训练/0 采集。
- **端到端墙钟（M273/M275/M277/M279）**：事件轮询替代固定等待把同 5 任务 `task_seconds` 中位从 ~10.1–10.4s 降到 **7.32s**（M273，5/5 strong）；4 新任务组合本地化关闭发现 + 事件轮询 M275 6.70s、**M277 3× 重复 12/12 strong、36/36 覆盖、0 fallback/helper、task_seconds 中位 6.68s（逐 repeat 6.71/6.66/6.67）稳定复现 ~-34%**；**M279 统一 9 任务（原 5 + 新 4）9/9 strong、覆盖 27/27、0 fallback/helper、task_seconds 中位 7.12s（6.95–7.90）、关闭按钮 6×取消 + 3×关闭**；剩余固定成本含菜单展开 0.75s、参考观测、esc_fast cleanup；下一步候选 M281 动作中断/恢复试点（对话框打开后注入 Esc 中断并验证恢复）；不宣称端到端实时性。
- **新任务泛化（M270/M271）**：M270 固定 `取消` 模板在 5 个新任务 fail 1/5（3 对话框仅 `关闭`、Plugins 弹出外部 `Fetching repositories` 瞬态）；M271 在 4 个稳定新任务加入本地化关闭发现 `{取消,关闭}`（优先取消）后 4/4 strong、覆盖 12/12、0 fallback/helper；M279 统一 9 任务（原 5 + 新 4）9/9 strong、覆盖 27/27；限 `{取消,关闭}` 且排除 Plugins 瞬态，不主张任意按钮词表/任意任务。
- **动作中断/恢复（M281/M283/M285，已停路线）**：M281 fail/aborted（n=3）trial1/2 Esc ~102.7ms 恢复、trial3 no window 4.08s+dd_end=1 中止；M283 fail 3/5（trial1–3 Esc ~101.7ms、trial4/5 no window 4s）；M285 fresh QGIS pid 10408/base_pool 238/dd0 + visible+UIA 双检测仍 fail 3/5（trial1–3 Esc 102.34/103.51/103.52ms；trial4/5 双检测 4.06s 无窗；restored 5/5、覆盖 10/10、0 fallback/错误点击）；连续 3 次失败→按 §5 停止中断路线并记 blocker；中断恢复未成立（非 5/5），不再重复中断配置；下一步候选 M287 在 fresh QGIS 上复测 M245 三个 checkable actions（Temporal Controller/Show Map Tips/Show Unplaced Labels ×2 =6）状态翻转/恢复；不重训 Florence。
- **可逆状态控制（M244–M246/M287/M289/M291/M293/M295/M297/M299/M301/M303/M305/M307/M309/M311/M313/M315/M317）**：fresh QGIS pid10408/base_pool238/dd0 上 3 checkable actions ×2 复测 6/6 strong（M287）；两步顺序序列 6/6（M289）、3× 重复 18/18 strong（M291）；事件轮询版 M295 6/6、M297 3× 重复 18/18 strong（trial_seconds 中位 3.85s、step_wait 61.11ms）；Temporal Controller 组合 M299 6/6、M301 3× 重复 12/12 strong（trial_seconds 3.92s）；三动作固定 M293 fail 4/6 → 事件轮询 M303 6/6 → M305 3× 重复 12/12 strong（trial_seconds 5.66s、step_wait 62.26ms）；M307 Temporal 三动作 4/4 strong（trial_seconds 5.17s）→ M309 3× 重复 12/12 strong（72/72 步、restored 12/12、trial_seconds 中位 5.16s、step_wait 58.45ms、final symdiff 全 0）；M311 只读诊断 Temporal 关闭像素残差 animation-timing（+0.05/0.2s ≈0.17 → +0.5s 起 0.0015–0.0051，checked/sym 2/2 恢复）；M313 0.7s settle partial（final pd 0.0058/0.2831/0.0016/0.1696，2/4 >0.05）→ M315 2.0s settle 仍 partial（0.0538/0.1582/0.0081/0.0004，2/4 >0.05）→ settle 延长路线 stopped/blocker（连续 2 partial，§5），像素严格恢复主张放弃，checked-state 恢复 4/4 保留；**M317 只读定位诊断：dispersed（mean_abs 0.0529、1693 px >10、1691 >25、bbox 705×1347、质心 (1301,700)、动作控件矩形内 0%、restored/symdiff 0）——残差在画布/面板区域而非动作控件，具体来源未定位**；下一步候选 M319 Notepad 跨应用 M257 进程内对话框+Esc 复测（3 trials，验证 cross-app 稳定性；0 训练/0 采集待 M318 后）；不重训 Florence。
- **跨应用/状态验证稳健性**：M248 Notepad 单菜单 6/6、M250 顺序 6 菜单 6/6、M251 新建标签页 3/3 strong 已完成；M253 关闭选项卡恢复 0/3 fail（会话标签累积 4→7，已停该配置）；M257 文件→页面设置主窗内嵌对话框→Esc 恢复 3/3 strong（仅打开/取消、无状态改变）→ **M319 新进程复测 3/3 strong（UIA +36、Esc 1、UIA 0/0、pd_restore 0.0011–0.0029、cleanup 3/3、trial_seconds 中位 8.04s）**；**M321 编辑→转到 对话框 3 trials partial：3/3 出现（UIA +12、pd2≈23.65），Esc ≤2 次 0/3 恢复，安全 `取消` 按钮 3/3 恢复（UIA 0/0、pd 0.0001–0.0014），cleanup 3/3 → Esc 恢复不普适、取消兜底有效**；不再重复 Notepad close-tab 配置；不再重训 Florence。

## 6.2 M5-V 训练冲刺与纠偏验证综合（M437–M460，2026-12-22；含证据范围与诚实边界）

> 口径：以下均为离线固定折/独立折结果 + live 校验 + 模型前向成本；**实际策略参数量为 127,009（~10⁵），不是 10⁸**；任务族为单一“水平 x 移动到目标”模板，不主张广泛桌面任务。

### 6.2.1 训练冲刺规模（2026-12-22）
- M437–M452：16 个消融实验 × 8 次训练 = **128 次训练**（single vs dual、多 seed、orig-only/expanded/near-only/old-only/dense、epochs 200/400/800、lr 1e-4/3e-4/1e-3、batch 16/32/64、AdamW wd 0/0.01/0.1、最佳配方多 seed/batch/epochs）；M459 独立折 4 次；当日合计 **116 次训练、187.9 GPU 分钟、0 采集**；`sprint_m437_ablation/` 检查点 132 个（128 冲刺 + 4 独立折）。
- 汇总：`results/computer_use/m453_training_sprint_summary.json`、`M453_RESULTS.md`。

### 6.2.2 推荐配方与折间范围（单一折0 极值不单独引用）
| 类别 | 推荐配方（seed0，400 ep，bs32，dense+AdamW wd0.1） | 折0（task%5==0）x MAE | 折2（task%5==2，独立折重训）x MAE | 报告用折间范围 | 其他 best 检查点备注 |
|---|---|---:|---:|---|---|
| Inkscape v7 | dense + wd0.1 + lr 3e-4 + bs32 | 1.9165（exact 0.6977, near 0.625） | 0.5337（exact 0.8862, near 0.8571） | **0.53–1.92**（多 seed 均值 2.33–2.69，方差大） | M451 bs32 1.9165；M449 lr3e-4 1.9956 |
| Scribus v1 | dense + wd0.1 + lr 3e-4（bs64 最佳 0.0931；bs32 0.1117） | 0.1117（exact 1.0, near 1.0；bs64 0.0931） | 0.3043（exact 0.7939, near 0.6769） | **0.09–0.30** | 多 seed 0.142±0.031（折0） |
| Blender v1 | dense + wd0.1 + lr 3e-4 | 0.0004（exact/near 1.0；M447 0.0003） | 0.0005（exact/near 1.0） | **0.0003–0.0005** | 跨折最稳；多 seed 0.0005±0.0002 |
| GIMP v1 | dense + wd0.1 + lr 1e-3 | 0.1260（exact 0.9427, near 0.9014；M450 seed2 0.0714 完美） | 0.2409（exact 0.8726, near 0.7887） | **0.07–0.24** | 多 seed 0.1163±0.0363（折0） |

- 结论：推荐配方跨折不崩（4/4 可用，hit±1 基本 1.0），但 **折0 对 Scribus/GIMP 偏乐观**（折2 更差），Inkscape 折0 反而偏难（折2 更好）；报告一律给折间范围，不以折0 极值作卖点。
- 独立折证据：`results/computer_use/m459_independent_fold_validation.json`、`M459_RESULTS.md`。

### 6.2.3 Best 检查点 live 验证（4 类别 × 10 任务 = 40/40 strong，0 训练/0 采集）
| 类别 | 实验 | 检查点 | live 结果 | 步数 | 备注 |
|---|---|---|---|---:|---|
| GIMP v1 | M454 | gimp_v1_dense_wd01_bestlr_s2_m450.pt | **10/10 strong** | 17 | 0 误差；restored_ok；QGIS 恢复 |
| Scribus v1 | M455 | scribus_v1_dense_wd01_bestlr_bs64_m451.pt | **10/10 strong** | 14 | 0 误差；restored_ok |
| Blender v1 | M457（重试） | blender_v1_dense_wd01_m447.pt | **10/10 strong** | 12 | M456 首次 fail（9/10，task2 选区点击交互失败）→ 修复选区（Esc/重检/hover/0.6s/≤5 次）后 10/10；0 误差 |
| Inkscape v7 | M458 | inkscape_v7_dense_wd01_bestlr_bs32_m451.pt | **10/10 strong** | 18 | 5×0 误差 + 5×2.0（TOL=2.0 内） |

- 合计 **40/40 strong、61 步**；旧 v1 检查点既有 120/120 strong（150 步，M397–M424）。M456 的 fail 如实记录为选区交互问题，不粉饰；M457 为第 1 次重试。
- 证据：`m454_gimp_best_live_eval.json`、`m455_scribus_best_live_eval.json`、`m456_blender_best_live_eval.json`、`m457_blender_best_live_retry.json`、`m458_inkscape_best_live_eval.json` 及各自 `M45x_RESULTS.md`。

### 6.2.4 最终推荐检查点本地推理成本（M460，模型前向 only，blocking-instrument）
| 类别（检查点） | GPU batch1 median / p95 ms | CPU batch1 median ms | batch8/sample GPU ms | vs 8B slow-arm 19,089ms（GPU / CPU） |
|---|---|---:|---:|---|
| Inkscape（M451 bs32） | 0.3794 / 0.7810 | 0.8415 | 0.1024 | 50,314× / 22,684× |
| Scribus（M451 bs64） | 0.4715 / 0.6308 | 0.8498 | 0.1024 | 40,486× / 22,463× |
| Blender（M447） | 0.4853 / 0.9675 | 1.1016 | 0.1037 | 39,334× / 17,328× |
| GIMP（M450 s2） | 0.4636 / 0.5368 | 0.8725 | 0.0990 | 41,176× / 21,879× |

- 参数比 127,009 vs 8e9 = **1/62,988**；与 M416 旧检查点同量级（GPU 0.39–0.49ms）；**仅模型前向**（不含截图/键盘/验证/应用开销），不宣称端到端 1/100。
- 证据：`results/computer_use/m460_final_inference_cost.json`、`M460_RESULTS.md`。

### 6.2.5 本次明确边界（必须随证据一起引用）
1. **任务族单一**：四类别均为单一对象水平 x 移动模板；不主张广泛“可判定桌面任务”；任务类型多样性仍弱。
2. **折间/seed 方差**：Inkscape x MAE 折间 0.53–1.92、多 seed 均值 2.33–2.69；CUDA 重训非确定性可见（GIMP 同 seed0 0.1254 vs 0.1791）；不引用单 seed 完美值（如 GIMP 0.0714/1.0/1.0）作为可复现保证。
3. **参数口径**：实际策略 **127,009 参数（~10⁵）**，不是“10⁸ 参数”；相对 8B 参数比 1/62,988，勿混用 10⁸ 措辞。
4. **成本口径**：M460 为模型前向 only；不含系统/应用交互开销，不宣称端到端 1/100 或实时性。
5. **跨类别零样本**：仍不成立（M426 边界第 11 条）；KiCad（M5-17）/FreeCAD（M5-18）仍为候选/阻塞；QGIS 跨 extent 泛化仍冻结。
6. **live 样本**：best 检查点 live 为每类别 1×10 任务（seed4252/17/13/21），非 3×10；旧 v1 检查点为 3×10×4=120 任务 strong。
7. **纠偏事实**：M437–M452 离线超参消融已在固定折0 上进行多轮搜索，后续通过 M459 独立折验证暴露乐观偏差并改用折间范围；不再增加离线超参消融。

### 6.2.6 第二任务模板与多模板单策略（M463–M468，2026-12-22；回应“任务族单一”纠偏）

| 步骤 | 实验 | 关键结果 | 判定 |
|---|---|---|---|
| 链路探针 | M463 | Blender 竖直 z 轴：`G Z 2 Enter`+Ctrl+S → headless `location.z` 0→**2.0**；`G Z −2` → 回 **0.0**；x 不变；无残留；QGIS canonical；墙钟 28s | **probe-ok** |
| 数据集 v1 | M464 | z 模板 30 任务 seed24（ProbeCube (0,0,start_z)、ortho_scale 16.0、target_z=start±k）；**30/30 有效、31 步/31 张唯一 392×248 PNG、dz 全部精确**、无残留、QGIS 恢复；1 次采集/0 训练（墙钟 949s） | **collected-ok** |
| z 策略 v1 训练 | M465 | 127,009 参数 single-head，dense 307 训练对 / expanded 64 留出对（task%5==0）；**x MAE 0.0004、dose exact 1.0、hit±1 1.0、near 1.0、no_op 1.0/1.0**；GPU 40.1s（0.7 分钟）；0 采集 | **465-ok** |
| z 策略 live | M466 | 10 新 z 任务 seed25 → **10/10 strong、11 步、0 误差**；resets/selection 10/10、restored_ok、QGIS canonical；0 训练/0 采集（墙钟 328.3s） | **466-ok** |
| x+z 联合单策略离线 | M467 | **同一 127,009 参数策略**合并训练 Blender x（M411：369 训练/68 留出）+ z（M464：307/64）= 676 对；**x 留出 0.0018、z 留出 0.0061，exact/hit±1/near_target_exact/no_op 全 1.0**；GPU 88.1s（1.47 分钟）；对照单独策略 x 0.0003 / z 0.0004（连续误差略升但远在 ±0.25 容差内） | **467-ok** |
| x+z 联合策略 live | M468 | 同一联合检查点 live：x 10 新任务（seed26，12 步）+ z 10 新任务（seed26，10 步）→ **20/20 strong、22 步、0 误差**；resets/selection 20/20、restored_ok、QGIS canonical；0 训练/0 采集（墙钟 653.7s） | **468-ok** |

- **结论**：同款 127,009 参数像素策略范式可学习并 live 迁移到**第二任务模板**（竖直 z），且**单个策略可同时覆盖两个任务模板**（离线与 live 均 20/20）；这是对“任务族/模板单一”纠偏的实质回应。
- **边界（必须一起引用）**：
  1. 两模板同属 **Blender**（同一品红 ProbeCube 控制链路；仅轴向 x/z 与正交视野尺度 4.0/16.0 不同），**不主张跨应用多模板通用**；
  2. live 每模板 10 任务（seed25/26），小样本、单次；z 留出仅 64 对/6 任务；
  3. 联合单策略连续 x MAE 略高于单独策略（0.0018/0.0061 vs 0.0003/0.0004），但 exact/near/no_op 均为 1.0；
  4. 仍需更多任务类型（如非移动类、编辑类）与更多应用才能支撑更广的“任务类型多样性”主张。

### 6.2.7 第三任务类型（旋转，非平移）与部分可学边界（M471–M474，2026-12-22/23）

| 步骤 | 实验 | 关键结果 | 判定 |
|---|---|---|---|
| 链路探针 | M471 | Blender 旋转：`R Z 30 Enter`+Ctrl+S → headless `rotation_euler.z` 0→**0.5236 rad**（+30°）；`R Z −30` → 回 **0.0**；无残留；QGIS canonical；墙钟 28.5s | **probe-ok** |
| 数据集 v1 | M472 | 旋转模板 30 任务 seed27（品红 ProbeCube @ (0,0,0)，ortho_scale 8.0，15° 网格，start_deg∈[−120,120]，target_deg∈[−150,150]，`R Z <deg> Enter`）；**attempt1 fail**（生成脚本缺初始 `rotation_euler.z` → 仅 2/30 有效）→ 修复后 **attempt2 collected-ok**：30/30 有效、30 步/30 张唯一 392×248 PNG、deg 全部精确（±0.05°）、无残留、QGIS 恢复；1 次采集/0 训练（墙钟 955.8s） | **collected-ok** |
| 旋转策略 v1 训练 | M473 | 127,009 参数 single-head，dense 345 训练对 / expanded 80 留出对（task%5==0）；**x MAE 15.641°（≈1 键）、dose exact 0.5125、hit±1 0.8375、near 0.6333、no_op 0.5/0.5**；训练 loss 400 ep 仍 ~7.06（x/z 模板 ~2e-5）；GPU 44.9s（0.75 分钟）；0 采集 | **473-ok（仅部分 learnable）** |
| 旋转策略 live | M474 | 10 新旋转任务 seed28 → **7/10 成功（半键 7.5° 与严格 1.0° 口径均为 7，成功任务全 0 误差）、18 步、restored_ok、QGIS canonical**；失败：task2 策略零动作停住（err 45°）、task3 8 步未收敛（err 45°）、task10 错向 15°；0 训练/0 采集（墙钟 385.8s） | **474-ok（实际 partial）** |

- **结论**：任务类型可分两类——**平移模板（x 水平、z 竖直）完全可学且 live 20/20 strong（单策略多模板）**；**旋转（非平移变换）仅部分可学（live 7/10 partial）**。这为“任务族多样性”提供了诚实的正反两面。
- **边界与假设（必须一起引用）**：
  1. 品红立方体绕 z 旋转具有 **90° 对称性**（角度模 90° 视觉近似等价），绝对角度从单张截图**部分不可观测**——这是 M473 loss 不收敛 / M474 7/10 的最可能原因（假设，尚未用非对称物体证伪）；
  2. 旋转数据仅 30 任务/30 步（345 训练对）且网格 15° 较粗；
  3. 旋转 live 容差采用半键 7.5°，严格 1.0° 口径结果相同（均 7/10），未放宽口径掩盖失败；
  4. 后续可选 v2：使用**非对称物体/加标记**打破对称性，或更细角度网格（需新采集/预注册，不在本步）；
  5. 三任务类型验证仍均在 Blender 内，不主张跨应用任务类型通用。

### 6.2.8 旋转 v2 非对称物体（打破 90° 对称）与 live 改善（M477–M480，2026-12-23）

| 步骤 | 实验 | 关键结果 | 判定 |
|---|---|---|---|
| 对称性破缺探针 | M477 | 非对称物体：品红 ProbeCube + 双蓝子标记 A(0.9,−0.9,0.9)/B(0.9,0.9,−0.9)；`R Z 30` → `rotation_euler.z` **0.5236** 且 A/B 世界坐标精确符合 cos/sin（A (1.2294,−0.3294,0.9)、B (0.3294,1.2294,−0.9)）→ `R Z −30` 回原；无残留、QGIS 恢复；attempt1 因重点击选中子标记 partial→attempt2 修复；墙钟 24.7s | **probe-ok** |
| 数据集 v1 | M478 | 30 任务 seed29（排除 M472 配对），15° 网格；子标记 `hide_select=True` 后**选区 30/30 一次通过**；30/30 有效、30 步/30 张唯一 PNG、deg 全精确、QGIS 恢复；1 次采集/0 训练（墙钟 958.9s） | **collected-ok** |
| 非对称策略 v1 训练 | M479 | 127,009 参数 single-head，同 M473 配方；dense 364 训练对 / expanded 82 留出对（task%5==0）；**训练 loss 0.00003 收敛**（M473 原立方体 7.06 未收敛）；留出 **x MAE 11.4045°、exact 0.6951、hit±1 0.8659、near 0.6667、no_op 0.667/0.667**（全面优于 M473：15.641/0.5125/0.8375/0.6333/0.5）；GPU 47.55s；0 采集 | **479-ok** |
| 非对称策略 live | M480 | 10 新任务 seed30 → **9/10 strong（半键=严格口径均 9，成功任务全 0 误差）、21 步、restored_ok、QGIS canonical**；仅 task10（−45→−135）8 步未收敛（final 75°，err 150°）；0 训练/0 采集（墙钟 417.1s） | **480-ok（strong）** |

- **结论**：打破品红立方体 90° 旋转对称（加双蓝子标记）后：①训练 loss 从 7.06 → 0.00003（可拟合了，对称不可观测假设得到优化层面支持）；②离线留出全部指标改善（x MAE −4.24°、exact +0.183）；③**live 从原立方体 7/10 partial 提升到 9/10 strong**。旋转（非平移）任务从“部分可学边界”改善为“接近解决但仍有剩余差距”。
- **边界（必须一起引用）**：
  1. 仍有 **1/10 live 失败**（task10 8 步未收敛 err 150°，可能 180° 翻转/未见角差模式）；
  2. 离线 exact 0.6951 / x MAE 11.40°（≈0.76 键）未达平移模板完美——瓶颈转为**小数据**（30 训练任务/30 张截图、15° 网格）；更细网格/更多采集或数据增强可进一步验证；
  3. 子标记 `hide_select=True` 是必要工程处理（否则点击选中子对象）；
  4. 三个任务类型（x/z 平移、z 旋转）均在 Blender 内，不主张跨应用任务类型通用；
  5. 结论仅限本策略/本检查点/单次 10 任务 live。


#### 6.2.8.1 追加：5° 网格 + 45 任务（M482–M483）——零结果，小数据/网格假设未证实

| 步骤 | 实验 | 关键结果 | 判定 |
|---|---|---|---|
| 5° 网格数据集 v2 | M482 | 非对称旋转 5° 网格、45 任务 seed31（排除 M472/M478 配对）；**45/45 有效、45 步/45 张唯一 392×248 PNG、deg 全精确、hide_select 45/45 一次选中、QGIS 恢复**；1 次采集/0 训练（墙钟 1382.6s） | **collected-ok** |
| 5° 网格策略 v1 | M483 | 127,009 参数 single-head，同 M479 配方；dense 606 训练对 / expanded 134 留出对（task%5==0，任务 5..45 step5）；留出 **x MAE 15.7532°、exact 0.6866、hit±1 0.6866（±1 键=±5°，比 15° 网格 ±15° 更严，不可直接比较）、near 0.6667、no_op 0.857/0.667**；训练 loss 0.00031；GPU 78.5s；0 采集 | **483-ok（未改善）** |

- **对照 M479（15° 网格、30 任务）**：x MAE 11.4045° → 15.7532°（变差）、exact 0.6951 → 0.6866（基本持平）、near 0.6667 持平、no_op precision 升 0.667→0.857 / recall 持平 0.667。
- **结论**：**更细 5° 网格 + 45 任务未改善离线指标**；因此 M479/M480 的剩余差距（离线 exact ~0.70、live 9/10）**不只是小数据/网格粗糙**——小数据/网格假设未证实；剩余差距可能来自像素策略对非对称物体朝向的视觉泛化上限、任务级联误差或配方/容量限制。继续加数据需先提出更强假设，否则投入产出低。

### 6.2.9 同任务大 VLM 零样本基线（M488，2026-12-23）

> 口径：blocking-instrument 离线零样本基线（0 训练/0 采集）；本地 `Qwen/Qwen3-VL-8B-Instruct` 4-bit（nf4 bitsandbytes，系统 Python transformers 5.15.1；audit_env 4.51.3 无 Qwen3VL 类故改用系统 Python）。

| 类别 | n | 有效 | dose exact | hit±1 | MAE（键） | 127k 像素策略离线参考（同模板） |
|---|---:|---:|---:|---:|---:|---|
| Inkscape v7 | 4 | 4 | 0.0000 | 0.0000 | 18.50 | 折0 1.9165 SVG/exact 0.6977/near 0.625 |
| Scribus v1 | 4 | 4 | 0.2500 | 0.2500 | 15.50 | 折0 0.0931/exact 1.0/near 1.0 |
| Blender v1 | 4 | 4 | 0.0000 | 0.2500 | 3.75 | 折0 0.0003/exact 1.0/near 1.0 |
| GIMP v1 | 4 | 4 | 0.0000 | 0.0000 | 14.25 | 折0 0.0714–0.1260/exact 0.94–1.0/near 0.90–1.0 |
| **合计** | **16** | **16** | **0.0625 (1/16)** | **0.1250 (2/16)** | **13.00** | — |

- **输入/协议**：M5-V 四类别各 4 个固定留出（task%5==0）配对（PNG + target 原生单位 + step/键/±max_keys 信息）；prompt 描述应用/目标/步长并零样本要求输出整数 dose；解析整数（16/16 有效，无 invalid）；总耗时 37.2s（加载 19.1s、单对 0.39–1.66s、显存 alloc 6.4GB）。
- **结果**：零样本 Qwen3-VL-8B 仅 1/16 exact、2/16 hit±1、MAE 13.0 键（常输出 ±max_keys 端点如 −15），与 127k 专用像素策略（exact 0.70–1.0、near 0.63–1.0）差距巨大；补上 M486 P0 第一步（同任务 8B 级大 VLM 基线）。
- **边界（必须一起引用）**：
  1. **零样本且未给像素→原生单位标定**（127k 策略从数据中学习该映射）；截图 392×248 无坐标刻度——不能外推为“大模型能力上限”；
  2. **8B 级（4-bit）非 10¹⁰ 级**；未测 10¹⁰ 级模型；
  3. 16 对小样本、单模型、单 prompt、无 few-shot 示例；
  4. 环境注记：audit_env transformers 4.51.3 不支持 Qwen3VL，实际使用系统 Python（transformers 5.15.1/torch 2.11.0+cu128/bitsandbytes 0.50.2）。
- 证据：`results/computer_use/m488_vlm_same_task_baseline.json`、`M488_RESULTS.md`。
- **M490 few-shot 对照（2026-12-23 追加）**：同 16 对 M5-V 留出对，每类别附 2 个 worked examples（非留出截图 + current x/target/step/正确 dose 与公式）：
  - 总体：dose exact **0.0625（1/16）**、hit±1 **0.125（2/16）**、MAE **14.5625 键**（零样本 M488 为 13.0 → **未改善，略升**）；
  - 分类 MAE：Inkscape 20.0、Scribus 15.5（exact 0.25）、Blender 6.25、GIMP 16.5；模型仍大量输出 −15/max_keys 端点；
  - 结论：**差距不是简单缺示例/提示**；但本 few-shot 仍未给显式像素→单位标定公式（示例需模型自行从截图推断映射），且仍为 8B 级非 10¹⁰、16 对小样本；总耗时 43.2s（加载 16.8s）。
  - 证据：`results/computer_use/m490_vlm_calibrated_baseline.json`、`M490_RESULTS.md`。
- **M500 显式标定对照（2026-12-23 追加）**：同 16 对 M5-V 留出对，prompt 加入每类别显式线性标定公式 `x ≈ a*p + b`（p 为截图中对象中心像素列 0..391；a,b 由**非留出训练任务** PNG 颜色检测中心 p 与原生 x 拟合，不泄漏留出任务）：
  - 标定拟合：Inkscape a 1.8161 / b −200.7201 / R² 0.9955 / MAE 2.476 单位（37 行）；Scribus a 3.5060 / b −207.4148 / R² 0.9998 / MAE 0.659（36 行）；Blender a 0.1315 / b −19.5150 / R² 0.9736 / MAE 0.467（26 行）；GIMP a 4.7501 / b −777.3766 / R² 0.9998 / MAE 0.507（36 行）；
  - 结果：总体 dose exact **0.0625（1/16，未改善）**、hit±1 **0.1875（3/16）**、MAE **12.375 键**（零样本 M488 13.0、few-shot M490 14.56 → 仅 MAE 略降）；分类 MAE Inkscape 17.75 / Scribus 13.0 / Blender 4.5 / GIMP 14.25（GIMP 1 对 exact）；
  - 模型仍大量输出类端点/固定值（−15/−12/−10），未能稳定利用标定公式自行读取像素位置；**结论：差距不是简单缺示例或缺标定公式**；总耗时 40.8s（加载 19.3s）；
  - 边界：8B 级（4-bit）非 10¹⁰、16 对小样本、单 prompt、未权重微调；标定为类别级粗线性（颜色检测噪声）。
  - 证据：`results/computer_use/m500_vlm_explicit_calibration.json`、`M500_RESULTS.md`。

### 6.2.10 端到端 live 任务成本（M492，2026-12-23；与 M460 前向成本分开引用）

> 口径：端到端秒数来自既有 best 检查点 live eval 整轮 `meta.seconds / n`（含生成/启动/focus/截图/前向/按键/Ctrl+S 等待/headless 校验/清理；**0 新 live、0 采集**）；前向中位来自 M460（仅模型前向）；8B 基线为既有不同任务/配置量级对照（M5_LATENCY 12.5 s/task；M135 slow-arm 19,089 ms/call）。

| 类别 | best 检查点 live | n | 步数 | 端到端总秒 | **每任务秒** | 每步秒 | 前向 GPU 中位 ms | 前向/任务估算 ms | 前向占端到端 | vs 12.5s/task | vs 19.089s/call | v1 每任务秒 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Inkscape v7 | M458 | 10 | 18 | 182.5 | **18.25** | 10.14 | 0.3794 | 0.683 | 0.0037% | 1.46× | 0.96× | 17.19 / 17.37 / 13.72 |
| Scribus v1 | M455 | 10 | 14 | 129.2 | **12.92** | 9.23 | 0.4715 | 0.660 | 0.0051% | 1.03× | 0.68× | 11.97 / 10.08 / 10.91 |
| Blender v1 | M457（M456 fail 42.39s/task） | 10 | 12 | 342.3 | **34.23** | 28.53 | 0.4853 | 0.582 | 0.0017% | 2.74× | 1.79× | 35.63 / 35.13 |
| GIMP v1 | M454 | 10 | 17 | 418.5 | **41.85** | 24.62 | 0.4636 | 0.788 | 0.0019% | 3.35× | 2.19× | 41.09 / 39.92 / 28.97 |

- **结论（口径必须分开）**：
  1. **模型前向**：GPU batch1 0.38–0.49ms，相对 8B slow-arm 19,089ms 快 **39,334–50,314×**（M460）；
  2. **端到端 live 任务**：**12.92–41.85s/task**，前向每任务仅 0.58–0.79ms（**0.0017–0.0051%**）；相对 8B 12.5s/task 为 **1.03–3.35×**、相对 19.089s/call 为 **0.68–2.19×**——**端到端与 8B 同量级，不是 1/100**；
  3. 端到端成本由应用启动/加载、focus、Ctrl+S 等待、截图、headless 校验与清理主导；若要端到端降本，需优化这些环节（如事件驱动等待/避免重复启动），不是压缩模型；
  4. 对外/论文口径：只主张**模型前向 4–5 万倍**；**不主张端到端 1/100**。
- 边界：整轮脚本墙钟均值（含脚本/生成开销，非纯人工时间；无逐任务开始/结束细分）；8B 为不同任务/配置量级对照。
- 证据：`results/computer_use/m492_end_to_end_cost.json`、`M492_RESULTS.md`。

### 6.2.11 best 检查点 live 扩样（M498，2026-12-23；0 训练/0 采集）

> 口径：用 M454/M455/M457/M458 原协议/检查点，每类用新 seed 生成 **20 个未见任务**（并排除既有 collection manifest 与既往 live JSON 的 (start,target) 对）；live 仅验证、不保存数据（0 采集/0 训练）；总 2205.8s（36.8 分钟，≤45 分钟 stop_rule）。

| 类别 | best 检查点 | seed | n | 成功 | 步数 | 墙钟 s | 每任务 s | 残留 pid |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Scribus v1 | M451 bs64（M455 同款） | 31 | 20 | **18** | 43 | 324.2 | 16.21 | [] |
| Inkscape v7 | M451 bs32（M458 同款） | 4272 | 20 | **20** | 29 | 367.5 | 18.38 | [] |
| Blender v1 | M447（M457 同款） | 37 | 20 | **20** | 21 | 709.1 | 35.46 | [] |
| GIMP v1 | M450 s2（M454 同款） | 41 | 20 | **20** | 26 | 805.0 | 40.25 | [] |
| **合计新增** | — | — | **80** | **78 (97.5%)** | **119** | **2205.8** | 27.57 | 全部 [] |

- **合并 best-checkpoint live 样本**：此前 40/40（每类 1×10，M454–M458）+ 本轮新增 78/80 = **118/120（98.33%）**：Inkscape **30/30**、Scribus **28/30**、Blender **30/30**、GIMP **30/30**；总步数 180。
- **Scribus 失败明细（诚实记录）**：task13（start 209→target 221）第 1 步到 223（err 2.0，TOL=1.0 未达标），之后策略连续预测向右 9/11/10/10/9/7/6 键，8 步上限到 285（err 64）；task18（start 212→target 234）第 1–8 步均预测 +15 键，8 步上限到 332（err 98）。两次失败均为**靠右边界目标（≥221）且策略在已越过目标后仍预测正 dose** 的情形——真实失败，不掩盖；与 M455（seed13 10/10）相比提示 Scribus 策略右边界/过冲恢复不稳（仅观察，未诊断）。
- 环境核验：四脚本 `restored_ok`/`resets_ok` 全 True、`remaining_pids` 全 []、`qgis_restored` 全 True；运行后只读复核 QGIS canonical（scale 318059.1985124024 / extent 精确）ok、无残留应用进程。
- 证据：`results/computer_use/m498_{scribus,inkscape,blender,gimp}_best_live_expansion.json`、`M498_RESULTS.md`。

### 6.2.12 Scribus 右边界失败离线诊断（M502，2026-12-23；只读离线；0 训练/0 采集）

> 口径：在既有 `artifacts/computer_use/m5v/sprint3_scribus_v1` 全部 46 个 PNG step（均 valid_task）上加载 best 检查点 `scribus_v1_dense_wd01_bestlr_bs64_m451.pt`（127,009 参数）做只读前向（0.9s；不启动应用/不采集/不训练）；近右定义 x_before≥190；past_target 定义 x_before>target_x；合成 target 探针取 target=x_before±2/±6（截断 [12,236]）。

| 子集 | n | x 偏差均值（pt） | x MAE（pt） | dose exact | dose hit±1 | MAE（键） | 方向正确率 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 全部（原 target） | 46 | +0.009 | 0.039 | **1.000** | 1.000 | 0.000 | 1.000 |
| x_before <120 | 22 | −0.000 | 0.021 | 1.000 | 1.000 | 0.000 | 1.000 |
| 120–160 | 6 | +0.063 | 0.077 | 1.000 | 1.000 | 0.000 | 1.000 |
| 160–190 | 12 | −0.016 | 0.047 | 1.000 | 1.000 | 0.000 | 1.000 |
| **≥190 近右** | **6** | +0.039 | 0.053 | **1.000** | 1.000 | 0.000 | 1.000 |
| past_target（x>target） | 20 | — | — | — | — | — | **1.000（全预测左）** |

- **合成 target 探针**（184 条）：全部 sign_acc 1.000、MAE 0.000；近右≥190（24 条）x_MAE 0.050；**target<x_before（应向左）：近右 12/12、其余 80/80 符号正确**。
- **结论**：分布内 collection 数据上 best Scribus 策略近右/past-target 无过冲或符号偏差（全 46 步 exact 1.0）；M498 2 次失败（start 209/212→过冲 223/332）**不能归因于分布内右边界系统偏差**，更合理假设是 **x 超出训练数据覆盖范围（collection x 上限≈203）的域外外推失效**；该假设未直接验证 live 失败截图（live 0 采集未保存截图），不宣称因果。
- 边界：collection PNG 非 live 失败截图；近右子集仅 6 步；探针 ±6 pt；仅提示修复方向（扩展右侧数据/外推样本需先预注册并消耗采集/训练预算）。
- 证据：`results/computer_use/m502_scribus_right_boundary_diagnosis.json`、`M502_RESULTS.md`。

### 6.2.13 Scribus 域外修复闭环（M502→M505→M506→M507，2026-12-23；1 采集 + 1 训练 + live 复测）

> 口径：针对 M498 Scribus 扩样 2/20 失败（task13 209→221、task18 212→234），按 M502 诊断（x>203 域外外推）→ M505 采集右侧数据 → M506 组合训练 127k 策略 → M507 在**完全相同 seed31 20 任务**上 live 复测。

| 步骤 | 动作/结果 | 关键数字 | 证据 |
|---|---|---|---|
| M502 诊断 | 既有 collection 46 步分布内 exact 1.0/x_MAE 0.039；合成探针 184 条全对；失败更像 x>203 外推 | 旧模型在 M505 右侧数据：22 步 x_MAE 4.549/exact 0.500；**x>203 15 步 x_MAE 6.601/exact 0.267/bias −6.601** | `M502_RESULTS.md`、`m502_scribus_right_boundary_diagnosis.json` |
| M505 采集 | seed55 15 新任务（start 190–232），1 采集会话 189.3s，0 训练 | 15/15 有效、22 步/22 唯一 PNG、x_before 178–230（15 步 >203）、dx_bad 0、无残留、QGIS canonical ok | `M505_RESULTS.md`、`m505_scribus_right_collection.json` |
| M506 训练 | 原 30 任务 + 右侧 15 任务合并（1714 训练对），dense 增广、目标边界 [12,236]、AdamW wd0.1 lr3e-4 bs64 400 epochs，1 训练 run 280.87s，0 采集 | **新模型右侧 22 步 exact 1.0/x_MAE 0.021；x>203 15 步 exact 1.0/x_MAE 0.022**；原留出 157 对 exact 1.0/x_MAE 0.111/near 1.0/no-op 1.0 | `M506_RESULTS.md`、`m506_scribus_right_train.json`、`sprint4_scribus_right_v1/policy_scribus_right_v1_m506.pt` |
| M507 live 复测 | 同 M498 seed31 20 任务，仅换 M506 检查点，254.5s，0 训练/0 采集 | **20/20 strong（vs 18/20）**、30 步（vs 43）、每任务 12.7s；task13 209→221 1 步 err0；task18 212→234 2 步 err0；QGIS canonical ok、无残留 | `M507_RESULTS.md`、`m507_scribus_right_live_eval.json` |

- **合并 best-checkpoint live**：**120/120**（Inkscape 30/30、Scribus 30/30、Blender 30/30、GIMP 30/30；总步数 167）；与 v1 120/120（150 步）构成双套 120/120 live 证据。
- **结论**：x>203 域外外推假设被离线对照与 live 修复双向验证（旧/新模型对照 + 同任务 18/20→20/20），Scribus P2 残余失败闭环；**边界**：仅 Scribus 单类别；新策略训练含右侧 15 任务（非新留出）；20 任务仍为 seed 生成小样本；其他边界（单模板/无跨类零样本/旋转残余/跨应用/KiCad/FreeCAD/QGIS）不变。

### 6.2.14 跨类别零样本探针（M517，2026-12-23；只读离线；0 训练/0 采集）

> 口径：4 个 best 检查点（Inkscape m451 bs32、Scribus old m451 bs64、Blender m447、GIMP m450 s2）× 4 类别既有 manifest 的 task%5==0 holdout PNG steps（8/10/6/10 步）；源检查点 `x_norm` 归一化目标输入并缩放输出 `pred_x=out*src_x_norm`；dose 用**目标类别** step/max_keys；只读离线 0.9s，不启动应用/不训练/不采集。

| 源 → 目标 | n | dose exact | hit±1 | MAE（键） | x 偏差均值 |
|---|---:|---:|---:|---:|---:|
| Inkscape → Inkscape（sanity） | 8 | 0.625 | 0.875 | 0.625 | +1.776 |
| Inkscape → Scribus | 10 | 0.300 | 0.300 | 9.80 | −78.82 |
| Inkscape → Blender | 6 | 0.000 | 0.000 | 10.50 | +60.21 |
| Inkscape → GIMP | 10 | 0.300 | 0.300 | 12.00 | −61.20 |
| Scribus → Inkscape | 8 | 0.000 | 0.000 | 20.63 | +299.63 |
| Scribus → Scribus（sanity） | 10 | 1.000 | 1.000 | 0.000 | +0.012 |
| Scribus → Blender | 6 | 0.000 | 0.000 | 10.50 | +100.43 |
| Scribus → GIMP | 10 | 0.300 | 0.300 | 10.70 | −24.74 |
| Blender → Inkscape | 8 | 0.375 | 0.375 | 8.88 | −100.14 |
| Blender → Scribus | 10 | 0.300 | 0.300 | 9.80 | −157.65 |
| Blender → Blender（sanity） | 6 | 1.000 | 1.000 | 0.000 | 0.000 |
| Blender → GIMP | 10 | 0.200 | 0.200 | 16.80 | −116.38 |
| GIMP → Inkscape | 8 | 0.375 | 0.375 | 9.25 | −74.24 |
| GIMP → Scribus | 10 | 0.200 | 0.200 | 12.30 | −78.41 |
| GIMP → Blender | 6 | 0.000 | 0.000 | 10.50 | +55.95 |
| GIMP → GIMP（sanity） | 10 | 1.000 | 1.000 | 0.000 | +0.055 |

- **汇总**：同类 sanity 4 对平均 exact **0.9062**、MAE **0.156**（Scribus/Blender/GIMP 1.0；Inkscape 0.625/8 步）；**跨类 12 对平均 exact 0.1958、hit±1 0.1958、MAE 11.804 键**；**无任何跨类对 ≥0.5**；x 偏差均值 −157 至 +300。
- **结论**：现有 127k 检查点**无跨类别零样本迁移**（定量支持边界）；同类内 sanity 正常。
- **边界**：跨应用单位/坐标体系/截图外观不同（Blender −8..8 与其余 12..236 差异大）；源 x_norm 直接作用于目标数值目标；holdout 步数 6–10 小样本；仅直接零样本，不代表多任务/微调后上限。
- 证据：`results/computer_use/m517_cross_category_zero_shot.json`、`M517_RESULTS.md`。

## 6.3 目标纠偏与重新定位（M541，2026-12-24）

> **必须与全部 M5-V 证据一起引用**（用户 2026-12-24 纠偏）：现有工作三次偏移——M0–M4 合成 Tk；M5-QGIS/Notepad 环境候选 + 专用脚本；M5-V 四应用各自 127,009 参数像素策略 + 每应用外部校验器 + 单模板 move-to-target。

- **旧证据实际支持**：在给定 4 个应用（Inkscape/Scribus/Blender/GIMP）、每应用专用训练、每应用专用外部校验器（SVG/SLA/.blend/.xcf headless）与单模板 move-to-target 下，~10⁵ 参数像素策略可完成 live 任务（v1 120/120；best 120/120；Scribus 域外失败 M502→M507 闭环修复）。这是**per-app 工程可行性/强辅助结果**。
- **旧证据不支持**：**任意界面**（M517 跨类零样本 12 对 mean exact 0.1958、0 对 ≥0.5；同类 sanity 0.9062）；原命题 H 的 10⁷–10⁸ 规模（实际 127,009=~10⁵）；10¹⁰ 同协议对照（本地 8B Qwen3-VL 4-bit 同任务 16 对 exact 0.0625，且输入/协议不同）；语义指令泛化（单模板数值控制）。
- **M5-V 主线冻结**，不再作为“任意界面/替代 10¹⁰/10⁸ 命题”达成证据，不再继续同模板/同应用调优。
- **新主问题 H' 规格（M541）**：10⁷–10⁸ 参数接地策略，**仅截图输入**（通用 OCR/视觉候选可用，禁 UIA/每应用 bridge），**通用反馈**（重截屏差分/可逆性自检，禁每应用 headless 校验器），跨应用混合训练，**leave-one-app-out**（整软件留出）+ 留出版本评测，并与大模型**同输入/同动作空间/同任务集**对比（本地 Qwen3-VL-8B 4-bit；10¹⁰ 不可得则明确“未测”边界）；kill criteria 见 M541_RESULTS。
- 详见 `results/computer_use/M541_RESULTS.md`（只读可行性盘点，0 训练/0 采集/0 推理）。

### 6.3.1 M553 H' Phase-1 正式训练：13.7M 双帧策略欠拟合/留出近基线（负结果）

> 日期：2026-12-24；0 采集、1 训练 run（GPU 64.64s）。

- 模型/数据：`Phase1DualFrameNet` **13,699,585 参数**（10⁷ 级；输入 6×248×392 = 当前截图 + 目标模板截图；输出统一有符号 dose 键）；训练仅用 3 训练应用 129 样本（Inkscape 44/Scribus 45/Blender 40 pre+post 状态；**GIMP 训练零接触**）；seed0/epochs80/batch16/lr3e-4/MSE(dose/15)。
- 训练结果：loss 0.3326(ep1)→0.2084(ep10)→0.0822(ep20)→0.0297(ep40)→**0.0222(ep80，仍下降)**；训练输出幅度仅 ±0.06（≈±1 键），明显欠拟合。
- 留出 GIMP 20 任务离线：dose exact **0.000（0/20）**、hit±1 **0.000**、MAE **10.4 键**（零 dose 平凡基线 MAE 11.4）——弱于随机以上的有效信号；训练应用 sanity 同样弱：Inkscape exact 0.05/hit1 0.15/MAE 2.85；Scribus 0.10/0.25/2.35；Blender 0.10/0.30/2.85。
- 解释/边界：当前**小数据（129 样本）+ 仅 64.6s/80 epochs 训练**配置下不支持 H'；loss 仍在下降、训练应用内也弱 → 主要嫌疑为欠拟合与数据规模，不能外推为 10⁷–10⁸ 级 H' 不可能；GIMP 留出仅评估未调参；单模板 Task A、10¹⁰ 未测、离线单步 dose 非 live 闭环。证据：`M553_RESULTS.md`、`m553_phase1_train.json`。

### 6.3.2 M555 H' Phase-1 延长训练对照（epochs 80→400）：欠拟合部分改善但留出 GIMP 仍弱（仍不支持 H'）

> 日期：2026-12-24；0 采集、1 训练 run（与 M553 唯一变更 epochs 80→400；同架构/数据/seed/优化器/损失）。

| 指标 | M553（80 ep） | **M555（400 ep）** |
|---|---:|---:|
| GPU 训练秒 / 分钟 | 64.64s / 1.08 | **316.75s / 5.28** |
| final loss（MSE(dose/15)） | 0.022222 | **0.005974** |
| 留出 GIMP 20 任务 dose exact | 0.000 (0/20) | **0.100 (2/20)** |
| 留出 GIMP hit±1 | 0.000 (0/20) | **0.250 (5/20)** |
| 留出 GIMP MAE（键） | 10.4（零 dose 基线 11.4） | **6.95（零 dose 基线 11.4）** |
| 训练 Inkscape exact/hit1/MAE | 0.05/0.15/2.85 | **0.45/0.75/0.80** |
| 训练 Scribus exact/hit1/MAE | 0.10/0.25/2.35 | **0.40/0.65/1.10** |
| 训练 Blender exact/hit1/MAE | 0.10/0.30/2.85 | **0.05/0.45/1.70** |

- **结论**：延长训练显著改善训练应用拟合（Inkscape/Scribus exact 0.40–0.45、MAE 0.8–1.1）并略提升留出 GIMP（2/20 exact、MAE 6.95 vs 10.4），但留出仍远弱于训练应用（域间隙/数据规模仅 129 样本/Blender 跨应用外观与单位差异）；按 M555 预注册不再做超参搜索；**当前 13.7M 单架构/小数据配置仍不支持 H' 成立**，不宣称任意界面或 10¹⁰ 已测。
- **剩余**：同协议 Qwen3-VL-8B 4-bit 在 GIMP 留出 20 任务离线对照（M557）；GIMP live 留出闭环；更大训练数据/新任务族/留出版本；10¹⁰ 本地不可得边界。证据：`M555_RESULTS.md`、`m555_phase1_train_400ep.json`。

### 6.3.3 M557 同协议 Qwen3-VL-8B 留出 GIMP 对照与 Phase-1 结案（2026-12-24）

| 方法（GIMP 留出 20 任务，current pre + target_template 双图输入；离线单步 dose） | dose exact | hit±1 | MAE（键） | 备注 |
|---|---:|---:|---:|---|
| M555 小策略（13.7M Phase1DualFrameNet，3 训练应用 129 样本，400 epochs） | 0.100 (2/20) | 0.250 (5/20) | **6.95** | GPU 训练 316.75s；训练应用 exact 0.40–0.45 但 GIMP 留出弱 |
| M557 本地 Qwen3-VL-8B-Instruct 4-bit（同双图输入，单 prompt 零样本） | 0.050 (1/20) | 0.050 (1/20) | **11.7** | 63.0s（加载 19.2s）；16/20 输出 −1；**8B 非 10¹⁰** |
| 零 dose 平凡基线 | — | — | 11.4 | — |

- **Phase-1 结案**：在留出整个应用（GIMP，零训练/规则接触）的同协议 Task A 上，**13.7M 小策略与 8B VLM 都弱**（小策略 exact 2/20、MAE 6.95 略好于 VLM 1/20、11.7，但距可用远）；**仍不支持 H'**（10⁷ 级小策略替代大模型）；本地 10¹⁰ 不可得、未测，不宣称 10¹⁰ 能力上限。当前 129 样本/单模板/单架构设置是主限制，不再在该小数据配置上调参。
- **下一步方向（需新预注册/预算）**：扩大跨应用数据（更多任务/更多应用/留出版本）、多任务族、更强视觉表示/动作空间；GIMP live 留出闭环与同协议大模型对照可作为后续基准组成。证据：`M557_RESULTS.md`、`m557_qwen3vl_gimp_holdout_baseline.json`、`M555_RESULTS.md`。

### 6.3.4 M562 GIMP 留出 live 通用视觉伺服：宽判据 20/20 但审计真值误差中位 5.5 px、严格 ≤1 px 仅 2/20（必须与尺度边界一起引用）

> 日期：2026-12-24；0 训练/0 采集、1 次 live 评测（440.1s = 7.34 分钟；GIMP 留出 20 任务；反馈环仅截图 + 冻结 M550 检测器 + 1 键探测 + 多轮按键；headless XCF read 仅审计）。

- 执行：20/20 任务完成（562-live-ok），remaining_pids []、QGIS canonical ok。
- 按**冻结通用判据** `|c_cur−c_tgt| ≤ 0.004` 归一化宽度：**20/20 success**。
- **但审计 XCF 真值 \|x_final−target\|**：中位 **5.5 px**、均值 4.95 px、范围 **0–8 px**；严格度：0 px 仅 1/20、**≤1 px 仅 2/20**、≤2 px 4/20、≤5 px 10/20、≤8 px 20/20；4 个任务（5/6/15/18）初始即在宽松 tol 内、**零动作**即判成功。
- **tol 不是按键尺度不变的公平成功指标**：`tol=0.004`≈1.57 图像像素，折算键当量 GIMP≈**7.4 键**、Scribus≈5.3、Inkscape≈1.4、Blender≈0.44（各应用 px/key 不同：GIMP 0.211、Scribus 0.296、Inkscape 1.096、Blender 3.537 图像像素/键）。
- **1 键探测噪声大**：GIMP 1 键仅移动 ~0.211 图像像素，质心检测噪声使实测 px/key 在 **0.0085–0.4704**（真值≈0.211），多轮闭环在宽松 tol 下掩盖了误差。
- **结论**：手工通用视觉伺服在宽视觉容差下可把对象带到目标附近（20/20 宽判据），但**不能宣称精确成功**；严格键级（≤1 px）仅 2/20，与 M555 小策略 exact 2/20/hit±1 5/20 相近；若要作为 H' 严格基线，须重新预注册**尺度不变通用成功判据**（如成功要求 `|c_cur−c_tgt| ≤ 0.5 × (probe px_per_key)/392`，等价 ≤0.5 键）与**稳健多键探测**（如按 5 键测位移再回退），且不得用 GIMP 调阈值/检测器（本 M562 未用审计调参，仅报告审计结果）。证据：`M562_RESULTS.md`、`m562_gimp_generic_visual_servoing_live.json`。

### 6.3.5 M565 稳健探测 + 尺度不变判据 live 通用视觉伺服（GIMP 留出 20 任务）：≤1 键 18/20（0.90）、审计误差 ≤1 px、px/key 探测稳定

> 日期：2026-12-24；0 训练/0 采集、1 次 live 评测（542.2s = 9.04 分钟；GIMP 留出 20 任务 fresh XCF；反馈环仅截图 + 冻结 M550 检测器 + 通用 k=5→10 探测 + 多轮按键；headless XCF read 仅审计；GIMP 不调参）。

| 指标 | M562（1 键探测 + 固定 tol=0.004） | **M565（k=5/10 稳健探测 + 尺度不变判据）** |
|---|---:|---:|
| 执行 / n | 20 / 20 | **20 / 20** |
| 主成功判据 | 固定图像 tol=0.004（非尺度不变）→ 20/20 | **≤1.0×px_per_key/392（≤1 键）→ 18/20=0.90** |
| ≤0.5 键成功 | — | **17/20=0.85** |
| 审计 XCF 真值误差 | 中位 5.5 px、max 8 px（≤1 px 仅 2/20） | **中位 1.0 px、max 1.0 px（全部 ≤1 px）** |
| 探测 px/key | 1 键：0.0085–0.4704（真 ~0.211，噪声大） | **k=5：0.198–0.261，中位 0.202（稳定）** |
| 失败项 | 14/20 审计误差 >1 px（宽判据掩盖） | task1/task16 8 轮振荡取整（final_err 0.0012/0.00093 > tol1 0.00051；审计均 1 px） |

- 对照小策略/大模型（同留出 GIMP）：M555 13.7M 双帧策略许可 dose exact 2/20、MAE 6.95；M557 Qwen3-VL-8B 4-bit exact 1/20、MAE 11.7；M565 手工通用视觉伺服 18/20（≤1 键）且审计 ≤1 px。
- **边界（必须一起引用）**：M565 是**手工通用视觉伺服控制器（0 训练，非 10⁷–10⁸ 学习策略）**，不满足 H' 的学习策略形式条件；它证明的是**在通用像素检测 + 通用截图差反馈下 Task A 在留出应用上可高成功率完成**，M553–M555 学习策略弱主要是数据规模/学习表示问题；单模板 Task A/高饱和对象；10¹⁰ 未测；不宣称 H' 成立。证据：`M565_RESULTS.md`、`m565_gimp_robust_visual_servoing_live.json`。

### 6.3.6 M568 H' Phase-2 选项 B（尺度不变像素位移表示）：GIMP 留出视觉 MAE 2.64 px（≈12.55 键）、≤1 键 1/20；未优于 M555，瓶颈指向数据规模（选项 A）

> 日期：2026-12-24；1 次训练（GPU 227.64s = 3.79 分钟）、0 采集、不启动应用；同 129 样本（Inkscape 44/Scribus 45/Blender 40，GIMP 留出 refs 0，硬断言无 gimp）+ 同 13.7M `Phase1DualFrameNet`，**仅改输出表示**：目标 `d_c_norm = c_target − c_current`（冻结 M550 边界忽略通用检测器在 current/target_template 帧计算，无人工标签/oracle），y = d_norm×100 MSE，400ep/Batch16/LR3e-4/seed0；loss 5.980→0.2895。

| 指标 | M555（key-dose 输出） | **M568（像素位移输出）** |
|---|---:|---:|
| GIMP 留出 n | 20 | **20** |
| 视觉位移误差 MAE / max（图像 px） | — | **2.643 / 5.223 px** |
| 视觉误差键当量 MAE（/px_per_key_task） | — | **12.55 键**（zero baseline 13.54 键） |
| 视觉 ≤1 键 成功率 | — | **1/20 = 0.05** |
| key MAE 未 clamp | — | 11.818 键 |
| clamp ±15 key exact / hit±1 / MAE | 0.10 / 0.25 / 6.95 | **0.20 / 0.25 / 7.50** |

- 训练应用（同口径，px_per_key 用 M561 通用值 0.296/1.096/3.537）：Inkscape 视觉 MAE 0.77 px（0.70 键，≤1 键 0.818，clamp key MAE 0.614，exact 0.614）；Blender 1.54 px（0.435 键，≤1 键 0.90，MAE 0.900，exact 0.550）；Scribus 2.72 px（9.18 键，≤1 键 0.00，MAE 7.133，exact 0.111）。
- **诚实结论**：①相同像素位移表示下跨应用视觉误差同量级（0.77–2.72 px vs GIMP 留出 2.64 px），像素空间比 key-dose 更可比；②但**精度远不足**：GIMP 2.64 px≈12.55 键，仅略好于 zero baseline 13.54 键，≤1 键 1/20；clamp ±15 口径 exact 4/20 略高于 M555 2/20，hit±1 相同、MAE 7.50 略差于 6.95——**表示重构单独未改善 GIMP 留出**（预测有偏差：正位移任务多预测为负/接近 0 如 task2/12/16/20）；③与 M565 手工通用视觉伺服 18/20（≤1 键、审计 ≤1 px）差距大，**瓶颈在 129 样本的数据规模/跨应用多样性（选项 A）**；同 129 样本协议下不再做超参搜索；GIMP 留出零训练/零调参；13.7M 学习策略非 10⁸/10¹⁰，不宣称 H' 成立。证据：`M568_RESULTS.md`、`m568_phase2_pixel_shift_policy.json`。

### 6.3.7 M571 Option A 数据规模检验（seed60+seed61 253 样本）：GIMP 留出误差降约 2.2–2.6×，但严格精确率仍低（key MAE 3.15、视觉 MAE 1.03 px≈4.75 键、≤1 键 0.05）

> 日期：2026-12-25；2 次训练（key 442.67s=7.38 min；pix 443.88s=7.40 min；总墙钟 894.0s=14.90 分钟）、0 采集；合并 3 训练应用 seed60+seed61 全部 valid 任务 pre+post：Scribus 86/Inkscape 87/Blender 80 = **253 样本**（GIMP 留出不参与训练，硬断言无 gimp）；同 `Phase1DualFrameNet` 13.7M、seed0/Batch16/LR3e-4/400ep/MSE。

| 指标 | seed60 基线（129 样本） | **M571 合并 253 样本** | 变化 |
|---|---:|---:|---|
| key-dose exact / hit±1 / MAE（clamp ±15） | M555 0.10 / 0.25 / 6.95 | **0.20 / 0.25 / 3.15** | MAE −54.7%（2.2×），exact 2× |
| 像素位移 视觉 MAE px（max） | M568 2.643（5.223） | **1.031（2.421）** | −61.0%（2.56×） |
| 像素位移 键当量 MAE（/M565 px_per_key） | M568 12.549 | **4.754** | −62.1%（2.64×） |
| 像素位移 ≤1 键率 | 0.05 | **0.05** | 不变 |
| 像素位移 key MAE 未 clamp | 11.818 | **5.485** | −53.6% |
| 像素位移 clamp ±15 exact / hit±1 / MAE | 0.20 / 0.25 / 7.50 | **0.15 / 0.20 / 3.80** | MAE −49.3%（1.97×）；exact/hit1 略降（样本小） |

- 训练应用合并口径（253 样本）：key-dose exact/hit±1/MAE — Scribus 0.256/0.872/0.919、Inkscape 0.287/0.977/0.736、Blender 0.788/1.000/0.212；像素位移视觉 MAE px/键当量 MAE/≤1 键 — Scribus 0.398/1.344/0.5465、Inkscape 0.698/0.637/0.7586、Blender 0.506/0.143/0.9875。
- **诚实结论**：①**数据规模有效**：样本 129→253（~2×）使留出 GIMP 的 MAE 降约 2.2–2.6×（两表示一致），训练应用误差亦显著改善；②**但仍远未解决**：严格精确率低（key exact 0.20/hit±1 0.25；像素 ≤1 键 1/20=0.05、clamp exact 0.15/hit±1 0.20），GIMP 视觉 MAE 1.03 px≈4.75 键仍远大于 1 键，与 M565 手工通用伺服 18/20 差距显著；③key-dose 与像素位移在 GIMP 键误差上相近（3.15 vs 3.80 clamp MAE），数据规模是主要因子、表示差异次要；④下一步：继续扩数据（更多 seed，验证趋势）与/或**混合方案**（学习策略预测初始位移 + M565 通用反馈探测/闭环校验）；⑤边界：GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；13.7M 非 10⁸/10¹⁰；10¹⁰ 未测；不宣称 H' 或任意界面已解。证据：`M571_RESULTS.md`、`m571_option_a_retrain_seed61.json`。

### 6.3.8 M574 Option A 趋势检验（387 样本）：像素位移严格 ≤1 键 0.05→0.20（4/20）、视觉 MAE 1.01 px 持平；key-dose GIMP 退化而训练应用近完美 → 过拟合/域差，趋势非单调

> 日期：2026-12-25；2 次训练（key 678.76s=11.31 min；pix 680.89s=11.35 min；总墙钟 1370.3s=22.84 分钟）、0 采集；数据集 seed60+61+62 全部 valid 任务 pre+post：Scribus 132/Inkscape 135/Blender 120 = **387 样本**（GIMP 留出不参与训练，硬断言无 gimp）；同 `Phase1DualFrameNet` 13.7M/seed0/Batch16/LR3e-4/400ep/MSE。

| 指标 | seed60（129） | M571（253） | **M574（387）** | 相对 M571 |
|---|---:|---:|---:|---|
| key-dose exact / hit±1 / MAE（clamp ±15） | 0.10 / 0.25 / 6.95 | 0.20 / 0.25 / 3.15 | **0.00 / 0.00 / 3.85** | 退化（exact/hit 归零） |
| 像素位移 视觉 MAE px（max） | 2.643（5.223） | 1.031（2.421） | **1.015（3.509）** | 持平（max 变差） |
| 像素位移 键当量 MAE | 12.549 | 4.754 | **4.766** | 持平 |
| 像素位移 ≤1 键率 | 0.05 | 0.05 | **0.20（4/20：task7/12/13/20）** | +0.15（4×） |
| 像素位移 key MAE 未 clamp | 11.818 | 5.485 | **5.411** | 略好 |
| 像素位移 clamp ±15 exact / hit±1 / MAE | 0.20 / 0.25 / 7.50 | 0.15 / 0.20 / 3.80 | **0.15 / 0.25 / 3.55** | hit±1 +0.05、MAE −0.25 |

- 训练应用合并口径（387 样本）：key-dose exact/hit±1/MAE — Scribus 0.712/1.000/0.288、Inkscape 0.800/1.000/0.200、Blender 0.742/1.000/0.258（较 M571 显著提升，近完美）；像素位移视觉 MAE px — Scribus 0.587、Inkscape 1.150、Blender 0.302（混合）。
- **诚实结论**：①**趋势非单调**：253→387（+53% 样本）使像素位移 ≤1 键率 1/20→4/20、hit±1 0.25、clamp MAE 3.55 略好，但视觉 MAE 基本持平（1.03→1.01 px，max 2.42→3.51 变差）；②key-dose 训练应用 near-perfect（exact 0.71–0.80、hit±1 1.0、MAE 0.20–0.29）但 GIMP 退化（exact/hit 0、MAE 3.15→3.85，预测系统性收缩）→ **训练应用过拟合 / 外观域差**，单纯扩同模板 seed 不再保证留出提升；③仍远低于 M565 手工通用伺服 18/20（≤1 键、审计 ≤1 px）；④边界：GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；13.7M 非 10⁸/10¹⁰；10¹⁰ 未测；不宣称 H' 或任意界面已解。证据：`M574_RESULTS.md`、`m574_option_a_retrain_seed62.json`。

### 6.3.9 M576 混合方案 live（冻结 M574 像素位移学习先验 + M565 通用反馈闭环）：≤1 键 18/20 同纯通用；轮数 −33% 但总键数 +17%、无净增益

> 日期：2026-12-25；0 训练/0 采集、1 次 live 评测（587.2s = 9.79 分钟；GIMP 留出 20 任务 fresh XCF；加载冻结 M574 像素位移权重 13.7M 预测初始位移 + M565 k=5/10 探测/尺度不变反馈闭环；反馈环仅截图+冻结 M550 检测器；headless XCF read 仅审计；GIMP 不调参）。

| 指标 | 纯通用视觉伺服 M565 | **混合 M576（学习先验+反馈）** |
|---|---:|---:|
| n / 执行 | 20 / 20 | **20 / 20**（1 行 task1 初始检测错误） |
| ≤1 键成功（尺度不变） | 18/20 = 0.90 | **18/20 = 0.90**（可执行 19 任务中 18/19） |
| ≤0.5 键成功 | 17/20 = 0.85 | **16/20 = 0.80** |
| 审计 XCF 误差 | 中位 1.0 / max 1.0 px（20/20 ≤1 px） | **中位 1.0 / max 1.0 px（可得 19/19 ≤1 px）** |
| 学习初始键 | — | 中位 **2**、绝对值合计 166（±15 clamp） |
| 反馈轮数合计 | 42 | **28（−33%）** |
| 总按键数合计 | 308 | **360（+16.9%）** |
| 耗时 | 542.2s | **587.2s** |

- 异常：task1 `detector_undecidable_initial`（未动作；M565 task1 亦 8 轮振荡失败）；task16 8 轮振荡 final_err 0.00106 > tol1 0.000515（M565 亦失败）。环境：remaining_pids []、QGIS canonical ok。
- **诚实结论**：①混合未提高严格成功率（≤1 键 18/20 同纯通用；≤0.5 键略低）；学习先验只减少轮数（42→28）却增加总按键（308→360，+17%）、更慢（587.2 vs 542.2s），无净收益；②M574 学习策略单独离线 ≤1 键 4/20（0.20）精度不足是原因；③**通用反馈闭环是成功主因**；混合非纯学习策略，不替代 H'；④下一步停止同模板 seed 扩量，转向**空间坐标感知架构**（当前 13.7M 网络全局平均池化丢空间坐标）或**跨应用外观多样性采集**；GIMP 留出零训练/零调参；13.7M 非 10⁸/10¹⁰；10¹⁰ 未测；不宣称 H' 或任意界面已解。证据：`M576_RESULTS.md`、`m576_gimp_hybrid_policy_feedback_live.json`。

### 6.3.10 M578 空间坐标架构 `Phase1SpatialNet`（33.9M 孪生共享主干+展平坐标头）：训练塌缩负结果——sigmoid 饱和至 0（logits −37~−146）、帧特征余弦 0.993–0.997

> 日期：2026-12-25；1 次训练（1376.24s=22.94 分钟）、0 采集；架构 `Phase1SpatialNet` 33,948,481 参数（10⁷–10⁸ 内）：current/target 两帧 `3×248×392` 共享卷积主干至 `768×8×13`（**无全局平均池化**）→ 每帧 flatten 79,872 → FC256 → FC1 → sigmoid 得归一化 x，输出 `(x_tgt−x_cur)×100`；387 样本同协议 400ep。

| 指标 | M574（原 13.7M 全局池化像素位移） | **M578（33.9M 空间坐标）** | zero 基线 |
|---|---:|---:|---:|
| 视觉位移 MAE / max（px） | 1.015 / 3.509 | **2.849 / 5.243** | — |
| 视觉误差键当量 MAE | 4.766 | **13.544** | 13.544 |
| ≤1 键率 | 0.20（4/20） | **0.00（0/20）** | 0 |
| clamp ±15 exact / hit±1 / MAE | 0.15 / 0.25 / 3.55 | **0.00 / 0.00 / 11.40** | — / — / 11.4 |

- 训练曲线：ep1 loss 15.272 → ep20 5.957 → ep40/…/400 恒 **5.95745**（380 epoch 停滞）；训练应用亦差（视觉 MAE 2.11/8.23/6.38 px）。
- M579 只读诊断（checkpoint 前向 10 训练 + 10 GIMP，0 训练/0 采集）：pre-sigmoid logits 训练均值 −70.47/−70.00（范围 −145.8~−37.9）、GIMP −37.38/−37.39；**sigmoid x_cur=x_tgt=0.0 精确**、差值 0；展平特征范数 ~74–84 未归一化；帧特征余弦 **0.993–0.997**（背景主导、两帧差异小）。根因：大范数展平特征 + FC 产生大幅负 logits → **sigmoid 饱和下溢**；输出 0 时 MSE=目标方差 5.95745（与停滞 loss 一致）→ 梯度消失。共享头无法区分两帧位置。
- **结论**：坐标感知空间架构此版本训练塌缩、为负结果，不支持 H' 架构改进；当前 13.7M 池化架构（M574，1.01 px）仍为最佳学习策略；15M/33.9M 均非 10⁸/10¹⁰；10¹⁰ 未测；不宣称 H' 或任意界面已解。修复条件：线性输出/特征归一化 + 输入通道显式区分两帧（M580）。证据：`M578_RESULTS.md`、`M579_RESULTS.md`、`m579_spatial_collapse_diagnosis.json`。

### 6.3.11 M580 修正空间架构 V2（34.1M，6ch+LayerNorm+线性输出）：训练正常但 GIMP 域外过拟合严重；H' Phase-2 学习策略当前配置总结（负结果）

> 日期：2026-12-25；1 次训练（734.66s=12.24 分钟）、0 采集；`Phase1SpatialNetV2` 34,109,953 参数：6 通道联合输入（区分 current/template）+ 卷积主干至 768×8×13（无全局平均池化）+ flatten→LayerNorm(79,872)→FC256→FC1 线性输出（无 sigmoid）预测 `d_norm×100`；387 样本同协议 400ep（loss 13.09→ep20 0.431→ep60 0.099→ep400 0.125，无饱和塌缩）。

| 指标（GIMP 留出 20 任务） | M574 13.7M 池化（最佳学习） | M578 33.9M siamese（塌缩） | **M580 34.1M V2（域外过拟合）** | zero 基线 |
|---|---:|---:|---:|---:|
| 视觉位移 MAE / max（px） | **1.015 / 3.509** | 2.849 / 5.243 | **11.066 / 16.026** | — |
| 视觉误差键当量 MAE | **4.766** | 13.544 | **53.186** | 13.544 |
| ≤1 键率 | **0.20（4/20）** | 0.00 | **0.00** | 0 |
| key MAE 未 clamp | **5.411** | 13.000 | **52.456** | — |
| clamp ±15 exact / hit±1 / MAE | 0.15 / 0.25 / **3.55** | 0.00 / 0.00 / 11.40 | 0.15 / 0.20 / **13.90** | —/—/11.4 |

- M580 训练应用良好（视觉 MAE Scribus 0.993/Inkscape 0.578/Blender 1.378 px、≤1 键 0.197/0.807/0.900），但 GIMP 输入被映射到近乎恒定输出 `d_pred≈−0.029`（≈−56 键，与目标方向/大小无关；GIMP 真值 |d| max 0.0134），→ 严重域外过拟合；clamp exact 0.15/hit1 0.20 为负任务截断巧合命中，非定位能力。
- **H' Phase-2 学习策略当前配置总账（GIMP 留出）**：
  - 数据规模 A：129 样本（M555 key exact 0.10/MAE 6.95；M568 视觉 2.64 px/12.55 键）→253 样本（M571 key MAE 3.15/exact 0.20；视觉 1.03 px/4.75 键/≤1 键 0.05）→387 样本（M574 视觉 1.01 px/4.77 键/≤1 键 0.20，key exact 0.0/MAE 3.85）；**收益递减且非单调**；
  - 表示 B：像素位移 vs key-dose 在 GIMP 键误差相近（~3–5 键）；非瓶颈；
  - 架构：M578 塌缩、M580 域外过拟合；**当前从零训练小 CNN + 3 应用合成同外观数据无法泛化到 GIMP**；
  - 手工通用反馈 C：M565 纯通用 18/20（≤1 键、审计 ≤1 px）——非学习策略；混合 M576 无净增益；
  - VLM 基线 D：本地 Qwen3-VL-8B 4-bit 1/20；10¹⁰ 未测 E。
- **结论**：当前条件下 H' 学习策略**不被支持**（最佳学习 M574 ≤1 键 4/20=0.20、视觉 1.015 px，远低于 M565 18/20；key-dose 最佳 M571 MAE 3.15/exact 0.20）；瓶颈指向**预训练视觉表征缺失**（从零训练小 CNN）与/或**跨应用外观多样性不足**（对象颜色/尺寸/背景/布局单一，非仅换 seed）；需要新预注册的新路线（预训练骨干或外观多样性采集）再检验；GIMP 留出零训练/零调参；13.7M–34.1M 非 10⁸/10¹⁰；10¹⁰ 未测；不宣称 H' 或任意界面已解。证据：`M580_RESULTS.md`、`m580_phase1_spatial_v2_policy.json`。

### 6.3.12 M585 颜色多样性试点重训（436 样本含 5 色 Inkscape 49）：训练应用学会颜色无关（0.40–0.81 px），但 GIMP 留出显著退化（3.18 px/14.72 键/≤1 键 0/20）——负结果

> 日期：2026-12-25；1 次训练（764.6s=12.74 分钟）、0 采集；在同 M574 13.7M 全局池化像素位移策略上，训练数据加入 M584 的 Inkscape 5 色 seed63 49 样本（436 = Scribus 132/Inkscape 184/Blender 120；GIMP 留出不参与训练，硬断言无 gimp）；同协议 400ep。

| 指标（GIMP 留出 20 任务） | M574（387 样本） | **M585（436 样本含 5 色）** | zero 基线 |
|---|---:|---:|---:|
| 视觉位移 MAE / max（px） | **1.015 / 3.509** | **3.183 / 8.212** | — |
| 视觉误差键当量 MAE | **4.766** | **14.723** | 13.544 |
| ≤1 键率 | **0.20（4/20）** | **0.00（0/20）** | 0 |
| key MAE 未 clamp | **5.411** | **14.959** | — |
| clamp ±15 exact / hit±1 / MAE | 0.15 / **0.25** / **3.55** | 0.15 / 0.15 / **10.35** | —/—/11.4 |

- 训练应用（436 样本）：Scribus 0.557 px/1.881 键/≤1 键 0.235；Inkscape 0.507/0.463/0.875（旧红 3 seed 0.504/0.460/0.874；颜色多样性 seed63 0.517/0.472/0.878）；Blender 0.378/0.107/1.000；颜色多样性 seed63 按 5 色训练误差：红 0.400 px/0.365 键/≤1 键 0.90；蓝 0.807/0.736/0.727；绿 0.453/0.414/0.875；橙 0.475/0.433/0.90；紫 0.408/0.372/1.00。
- **诚实结论**：①模型**学会颜色无关定位**（5 色训练误差同量级、全部训练应用 0.38–0.56 px），但 GIMP 留出**显著退化**（视觉 1.02→3.18 px、键 4.77→14.72、≤1 键 4/20→0/20、clamp MAE 3.55→10.35），预测出现系统性正偏/均值偏移；②单应用/单 seed（仅 49 样本）颜色多样性试点**不足且扰动 OOD 回归**，GIMP 域差不是仅对象颜色覆盖（红色在训练色板中）；③**M574（387 样本 1.015 px/4.766 键/≤1 键 0.20/clamp 3.55）仍为最佳学习策略**，仍远低于 M565 手工通用反馈 18/20；④进一步学习路线需三应用全量颜色/尺寸/背景多样性 + 稳定训练/正则，或预训练骨干（需下载/超参边界）；否则记录当前 H' 负边界；GIMP 留出零训练/零调参；13.7M 非 10⁸/10¹⁰；10¹⁰ 未测；不宣称 H' 或任意界面已解。证据：`M585_RESULTS.md`、`m585_color_diverse_retrain_pixel_policy.json`。

### 6.3.13 M590 Blender 颜色多样性 live 采集失败（0/20 selection_failed）与路线 B 暂停/边界；M591 健康检查 591-health-ok

> 日期：2026-12-25；M590 为 1 次 live 采集尝试（1721.0s = 28.68 分钟）、0 训练；新目录 `blender_v1_colordiverse_seed63`，既有数据/GIMP 留出未动。

- **M590 结果（590-fail）**：seed63 20 任务×5 色，**0/20 valid**；20/20 `selection_failed`（`move_delta_retry` 5+5 次后 blend x 未变，如 task1 start 1.0→x_plus1 1.0/x_back 1.0、task2 −2.0→−2.0/−2.0）；仅 20 张 target_template PNG（n_pngs 20/unique 20，n_steps 0）；remaining_pids []、QGIS canonical ok。
- 只读诊断：target_template（392×248）上 render 色块可被色相无关检测器捕获（单连通域缩放面积：红 2096/蓝 837/绿 529/橙 1221/紫 1312，bbox x=105,y=57,w=154,h=167）；但选择阶段全窗口截图 `detect_saturated/wait_saturated`（HSV S>70&V>70, area≥3000 全分辨率）可能捕获 Blender UI 饱和小元素（缩放后 <500、全分辨率仍 >3000）或点击聚焦问题，导致点击中心非 cube、G X 1 不生效；原品红专用检测避开 UI。未在 M590 调参。
- **路线 B（外观多样性）状态**：可用颜色多样性数据 = Inkscape seed63 **49** 样本 + Scribus seed63 **44** 样本（Blender 0；基础 387 → 480 为不完整三应用试点）。M585（仅 Inkscape 49 样本加入）已显示训练应用/5 色学会颜色无关但 GIMP 留出退化（3.183 px/14.723 键/≤1 键 0/20/clamp MAE 10.35 vs M574 1.015 px/4.766/0.20/3.55）；M590 Blender 采集再失败。**路线 B 暂停**（不再重复同配置）；**H' Phase-2 当前负边界**：最佳学习 M574 1.015 px/4.766 键/≤1 键 0.20/clamp MAE 3.55，远低于 M565 手工通用反馈 18/20（非学习）；GIMP 留出零训练/零调参；13.7M 非 10⁸/10¹⁰；10¹⁰ 未测。
- **剩余条件（需新预注册）**：①Blocking-instrument：Blender 检测器视图裁剪（中央视口）诊断 + 小规模 2 任务试采，验证修复后再决定是否全量；②联网下载预训练视觉骨干或放宽 >10⁸ 参数边界（不重用 Florence）。
- **M591 健康检查（591-health-ok）**：QGIS canonical ok、无残留应用进程、git unpushed 0、预算/状态一致（train 7 次/85.36 分钟 cap 600；collect 9 cap null）、关键证据文件 **367/367**；证据：`M591_RESULTS.md`、`m591_health_check.json`。

### 6.3.14 M592 Blender 视口裁剪诊断失败（0/2 selection_failed）、路线 B 关闭与 H' Phase-2 负边界最终总结

> 日期：2026-12-25；M592 2 任务诊断（189.5s=3.16 分钟、0 训练）；新目录 `blender_v1_colordiverse_seed63_diag2`；不改既有数据/GIMP 留出。

**M592 诊断结果（592-diag-ok 执行完成，但失败）**：seed63 task1（红 #d33a3a start1→5）与 task2（蓝 #3366cc start−2→−6），将 `detect_saturated/wait_saturated` 限制在窗口中央裁剪 x/y 15–85% 并记录 top 组件：**0/2 valid**，均 `selection_failed`（G X 1/−1 后 blend x 未变：task1 1.0→1.0/1.0；task2 −2.0→−2.0/−2.0）；仅 2 张 target_template PNG（全分辨率饱和面积红 37,539 / 蓝 13,717）；diag_log（26 条）显示裁剪后仍检出超大饱和连通域（task1 初始 area **419,382** bbox 892×735 center(1115.6,553.5)；后续稳定 area **24,812** bbox 1072×735 center(782.2,521.7)），点击中心与 cube 不匹配 → 不是单纯工具栏 UI 干扰，需重设计 Blender 材质/背景/点击拾取映射；按预注册失败分支 **关闭 Blender 路线 B**（不再重复）。

**路线 B（外观多样性）最终状态**：可用颜色多样性数据 = Inkscape seed63 **49** 样本 + Scribus seed63 **44** 样本（Blender 0）；M585 仅加入 Inkscape 49 样本已使 GIMP 留出退化（3.183 px/14.723 键/≤1 键 0/20/clamp MAE 10.35 vs M574 1.015/4.766/0.20/3.55）；**路线 B 关闭/暂停**。

**H' Phase-2 综合总表（GIMP 留出 20 任务，评估-only 不调参）**：

| 编号 | 控制器/方法 | 训练样本 | GIMP 留出关键结果 | 备注 |
|---|---|---:|---|---|
| M555 | key-dose 13.7M（seed60） | 129 | exact 0.10 / hit±1 0.25 / MAE 6.95 键 | 基线学习 |
| M568 | 像素位移 d_c_norm 13.7M（seed60） | 129 | 视觉 2.643 px / 12.549 键 / ≤1 键 0.05 / clamp MAE 7.50 | 表示换为像素 |
| M571 | key-dose + 像素位移（seed60+61） | 253 | key 0.20/0.25/3.15；像素 1.031 px/4.754 键/≤1 键 0.05/clamp MAE 3.80 | 数据×2 误差降 2.2–2.6× |
| **M574** | **像素位移 13.7M（seed60+61+62）** | **387** | **视觉 1.015 px / 4.766 键 / ≤1 键 4/20=0.20 / clamp exact 0.15/hit1 0.25/MAE 3.55** | **最佳学习**（key-dose 退化 exact 0/hit1 0/MAE 3.85） |
| M576 | 混合：M574 先验 + M565 通用反馈（live） | 387 | ≤1 键 18/20（同 M565），≤0.5 键 16/20；轮数 28 vs 42 但总键 360 vs 308 | 无净增益，通用反馈主因 |
| M578 | Phase1SpatialNet 33.9M 孪生共享+展平 sigmoid | 387 | 视觉 2.849 px / 13.544 键 / ≤1 键 0；sigmoid 饱和 logits −37~−146 | 训练塌缩 |
| M580 | Phase1SpatialNetV2 34.1M 6ch+LayerNorm+线性 | 387 | 视觉 11.066 px / 53.186 键 / ≤1 键 0 | 域外过拟合（预测≈−0.029 恒定） |
| M585 | 像素位移 + Inkscape 5 色 49 样本 | 436 | 视觉 3.183 px / 14.723 键 / ≤1 键 0 / clamp MAE 10.35 | 颜色无关可学但 GIMP 退化 |
| M557 | 本地 Qwen3-VL-8B 4-bit 同协议 | 0（基线） | exact 1/20=0.05 / MAE 11.7 | 8B 非 10¹⁰ |
| **M565** | **手工通用视觉伺服（冻结 M550 + k=5/10 探测 + 尺度不变判据，live）** | **0** | **≤1 键 18/20=0.90、审计误差中位/max 1 px、px/key 0.198–0.261** | **非学习策略**；仅作上界/对照 |

- **结论**：在当前离线可用条件（3 应用合成同外观数据 + 从零训练 10⁷–10⁸ 小 CNN；预训练骨干离线不可用）下，**H' 学习策略在留出 GIMP 上不被支持**：最佳学习 M574 视觉 1.015 px/4.766 键/≤1 键 0.20/clamp MAE 3.55，仍远低于 M565 手工通用反馈 18/20（非学习）；数据规模（129→253→387）收益递减/非单调；表示差异次要；空间架构失败；外观多样性单应用试点负结果且 Blender 路线失败关闭；本地 8B VLM 1/20；10¹⁰ 未测。**未来条件（需新预注册/预算/授权）**：①联网获取 10⁷–10⁸ 预训练视觉骨干（或放宽 >10⁸ 边界，不重用 Florence）；②新任务族/新数据来源或真实多应用外观多样性重设计；③更强架构+正则/稳定训练（需三应用完整多样性与防过拟合设计）。GIMP 留出继续零训练/零调参；13.7M–34.1M 均非 10⁸/10¹⁰；不宣称 H' 或任意界面已解。证据：`M592_RESULTS.md`、`m592_blender_color_pilot_diag.json`、`M583_RESULTS.md`–`M593_RESULTS.md`。

### 6.3.15 M609–M610 翻转等变增强 + 3-seed 集成 + 翻转 TTA：GIMP 留出视觉 0.556 px/键 2.686/≤1 键 0.40（首次学习策略明显正进展，仍低于 M565 0.90）

> 日期：2026-12-25；M609 2 次新训练（seed1 18.36 min、seed2 17.01 min；总计 35.37 分钟）、0 采集；M610 只读消融 1.20s。387 样本同 M574；3 个 13.7M `Phase1DualFrameNet` 像素位移模型（总 41.1M，10⁷–10⁸ 内）：成员0 = M574 seed0；seed1/2 新训时加**在线水平翻转等变增强**（p=0.5，current+target 同步翻转且位移标签取负）；eval-only 不调参；TTA = 0.5*(f(x)−f(flip(x)))。

| 变体（GIMP 留出 20 任务） | 成员/前向 | 视觉 MAE/max px | 键当量 MAE | ≤1 键率 | key MAE 未 clamp | clamp 精确/hit±1/MAE |
|---|---:|---:|---:|---:|---:|---:|
| sparse seed0 M574 plain | 1/1 | 1.015/3.509 | 4.766 | 0.20 | 5.411 | 0.15/0.25/3.55 |
| seed0 + 翻转 TTA | 1/2 | 0.815/2.418 | 3.929 | 0.20 | 4.068 | 0.20/0.40/2.70 |
| seed1（翻转增强）plain | 1/1 | 6.450/9.289 | 30.892 | 0.00 | 30.162 | 0.15/0.20/13.90 |
| seed1 TTA | 1/2 | 1.071/2.090 | 5.073 | 0.05 | 4.468 | 0.20/0.20/2.85 |
| seed2（翻转增强）plain | 1/1 | 3.518/6.157 | 16.228 | 0.00 | 16.208 | 0.30/0.40/4.70 |
| seed2 TTA | 1/2 | 1.922/3.819 | 9.024 | 0.05 | 9.569 | 0.40/0.50/2.60 |
| pair seed0+seed1 TTA | 2/4 | 0.749/2.240 | 3.570 | 0.15 | 3.073 | 0.30/0.50/1.65 |
| pair seed1+seed2 TTA | 2/4 | 0.572/1.239 | 2.705 | 0.20 | 2.888 | 0.40/0.60/1.70 |
| **3-seed 集成 plain** | 3/3 | 2.953/4.033 | 13.924 | 0.00 | 13.194 | 0.15/0.20/6.60 |
| **3-seed 集成 + 翻转 TTA（M609 主配置）** | 3/6 | **0.556/1.365** | **2.686** | **0.40（8/20）** | **2.966** | **0.40/0.55/1.90** |
| 对照：M565 手工通用伺服（非学习 live） | 0 | — | — | 0.90（18/20，审计 ≤1px） | — | — |

- M610 复现：triple_tta 视觉 0.5563 与 M609 一致；TTA 彻底消除翻转增强种子的系统偏差（seed1 6.45→1.07 px、seed2 3.52→1.92 px），集成进一步降误差；pair 1+2 TTA 用 2 模型（27.4M、4 前向）达 0.572 px/clamp hit1 0.60/MAE 1.70，是低成本强候选（≤1 键 0.20 低于 triple 0.40）。
- **结论**：**首次学习策略明显正进展**——GIMP 留出视觉误差 −45%（1.015→0.556 px）、键当量 −44%（4.766→2.686）、≤1 键翻倍（4/20→8/20=0.40）、clamp hit±1 0.25→0.55、clamp MAE 3.55→1.90；但**仍低于 M565 手工 0.90**、10¹⁰ 未测、13.7M×3=41.1M 仍 10⁷–10⁸；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。下一步：live GIMP 留出 20 任务评估 M609 triple TTA 纯前馈学习策略（通用 k=5/10 探测 px/key + 一次性按键 + 尺度不变 ≤1 键判据/审计；0 训练/0 采集）。证据：`M609_RESULTS.md`、`M610_RESULTS.md`、`m610_seedwise_tta_ablation.json`。

### 6.3.16 M611 triple-TTA 学习策略 GIMP live 纯前馈评估：≤1 键 5/20=0.25、审计中位 3 px；live-vs-offline 差异分析（M612）

> 日期：2026-12-25；M611 1 次 live（455.8s=7.60 分钟、0 训练/0 采集；GIMP 留出 20 任务 fresh XCF；0 错误）；M612 只读统计（0 训练/0 采集、无模型推理）。控制器 = M609 3×13.7M=41.1M 集成（M574 seed0 + m609 flip 增强 seed1/2）+ 翻转 TTA，每任务通用 k=5/10 探测 px_per_key 后**一次性**按 clamp(±30) 键（纯前馈无多轮反馈修正；headless XCF read 仅结束审计；GIMP 不调参）。

| 指标 | **M611 live triple-TTA（纯前馈）** | 离线 M609/M610（同权重） | M576 混合（M574 先验+反馈） | M565 手工通用反馈（非学习） |
|---|---:|---:|---:|---:|
| 执行 / n | 20 / 20 | 20 | 20 | 20 |
| 尺度不变 ≤1 键成功率 | **0.25（5/20：3/5/10/14/17）** | 0.40（8/20：2/5/7/10/12/14/17/20） | 0.90（18/20） | **0.90（18/20）** |
| ≤0.5 键率 | 0.20（4/20） | — | 0.80（16/20） | 0.85（17/20） |
| 审计 XCF 误差 | 中位 **3.0 px**、max 6.0 px、≤1 px 5/20 | 视觉 0.556 px（≈2.75 原生 px） | 中位/max 1 px、≤1 px 19/19 | 中位/max 1 px、≤1 px 20/20 |
| px_per_key / 总键 / 耗时 | 0.198–0.261（中位 0.202）/ 297 / 455.8s | — | 0.198–0.261 / 360 / 587.2s | 0.198–0.261 / 308 / 542.2s |

- M612 差异分析（逐任务 20）：live `d_pred` 与「离线 `d_pred` + probe 5 键状态偏移」高度一致（残差中位 **0.148 px**/0.68 键、max 0.472 px）；live 审计误差 = live 整数总键误差（相关 1.0；中位 3.0 键 vs 离线实值 pred_keys 误差中位 2.238 键），与离线键误差相关 0.8809；仅离线 ≤1 键任务 {2,7,12,20}、仅 live {3}（task7 审计 1 px 但检测器边界误差 0.00063 > tol1 0.000524）。
- **结论**：①首个端到端 live 学习策略纯前馈评估：5/20=0.25、审计中位 3 px，低于离线 0.40 与 M565 0.90，但优于早期极弱基线并在无反馈修正下达到 5/20；②差异主因是**整数取整/一次性开环执行**（3.0 vs 2.24 键）与判据尺度差异，非探针状态错乱；③仍需后验修正（通用反馈闭环）或更高精度定位才能达到高 ≤1 键成功率；④边界：41.1M 10⁷–10⁸ 内；GIMP 留出零训练/零调参；10¹⁰ 未测；不宣称 H' 或任意界面已解。证据：`M611_RESULTS.md`、`M612_RESULTS.md`、`m612_live_vs_offline_gap_analysis.json`。

### 6.3.17 M613 混合 live（M609 triple-TTA 学习先验 + M565 通用反馈闭环）：≤1 键 18/20=0.90 同纯通用；总键 +20%、无净增益

> 日期：2026-12-25；0 训练/0 采集、1 次 live（570.1s=9.50 分钟；GIMP 留出 20 任务 fresh XCF；M609 triple-TTA 初始动作 clamp ±15 → M565 通用反馈闭环 ≤8 轮；反馈仅截图+冻结 M550 检测器；headless XCF read 仅审计；GIMP 不调参）。

| 指标 | 纯通用 M565 | M576（M574 先验+反馈） | **M613（M609 triple-TTA 先验+反馈）** | M611 纯学习前馈 |
|---|---:|---:|---:|---:|
| ≤1 键成功 | 18/20=0.90 | 18/20=0.90 | **18/20=0.90** | 5/20=0.25 |
| ≤0.5 键成功 | 17/20=0.85 | 16/20=0.80 | **17/20=0.85** | 4/20=0.20 |
| 审计 XCF 误差 | 中位/max 1/1 px；≤1 px 20/20 | 中位/max 1/1 px；≤1 px 19/19 | **中位 0 / max 3 px；≤1 px 19/20** | 中位 3 / max 6 px；≤1 px 5/20 |
| 学习初始键 | — | 中位 2 / 合 166 | 中位 1 / 合 182 | 预测 297 总键 |
| 反馈轮数合计 | 42 | 28 | **32** | 0（开环） |
| 总按键数合计 | 308 | 360 | **371（+20%）** | 297 |
| 耗时 | 542.2s | 587.2s | **570.1s** | 455.8s |

- 失败 task2（8 轮振荡审计 3 px）、task16（8 轮振荡审计 1 px）；无残留、QGIS canonical ok。
- **结论**：更强的 M609 学习先验在通用反馈闭环中**未提高成功率**（≤1 键同 M565 0.90；≤0.5 键同 M565 0.85），仅减少轮数（42→32）却增加总按键（308→371，+20%）与耗时；通用反馈闭环是成功主因（M611 纯学习前馈仅 0.25）；混合非纯学习策略；H' 学习策略目标仍未达成；41.1M 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。证据：`M613_RESULTS.md`、`m613_gimp_learned_prior_generic_feedback_live.json`。

### 6.3.18 M615 路线 A 扩等变集成（5×13.7M=68.5M 集成 + 翻转 TTA）：连续误差降约 30%、≤1 键阈值 0.40→0.35 未突破；seed 方差大

> 日期：2026-12-26；2 次新训练（seed3 688.52s=11.48 min；seed4 690.33s=11.51 min；总计 22.99 分钟）、0 采集；同 387 样本/M609 协议（在线水平翻转等变增强 p=0.5、标签取负；GIMP 留出零训练硬断言无 gimp）；seed3/4 loss 最终 0.0572/0.0717；5 模型参数 68,497,925（10⁷–10⁸ 内）；eval-only 不调参；TTA=0.5*(f(x)−f(flip(x)))。

| 变体（GIMP 留出 20 任务） | 成员/前向 | 视觉 MAE/max px | 键当量 MAE | ≤1 键率 | key MAE 未 clamp | clamp 精确/hit±1/MAE |
|---|---:|---:|---:|---:|---:|---:|
| seed3 plain | 1/1 | 1.208/2.145 | 5.737 | 0.00 | 6.467 | 0.20/0.25/3.40 |
| **seed3 TTA** | 1/2 | **0.243/0.630** | **1.179** | **0.50（10/20）** | 1.939 | 0.50/**0.80**/**0.70** |
| seed4 plain | 1/1 | 1.045/2.274 | 5.059 | 0.15 | 4.415 | 0.10/0.30/2.75 |
| seed4 TTA | 1/2 | 0.999/2.591 | 4.766 | 0.10 | 4.192 | 0.10/0.20/2.55 |
| triple 012 TTA（M609） | 3/6 | 0.556/1.365 | 2.686 | 0.40（8/20） | 2.966 | 0.40/0.55/1.90 |
| quad 0123 TTA | 4/8 | 0.417/1.035 | 2.011 | 0.45（9/20） | 2.381 | 0.40/0.60/1.55 |
| quad 0124 TTA | 4/8 | 0.481/1.550 | 2.354 | 0.25 | 2.413 | 0.25/0.60/1.65 |
| **quad 1234 TTA** | 4/8 | **0.294/0.836** | **1.445** | 0.40（8/20） | **1.587** | 0.45/**0.70**/**0.95** |
| **five 01234 TTA（主配置）** | 5/10 | **0.388/1.153** | **1.894** | **0.35（7/20）** | 2.020 | 0.25/**0.70**/**1.35** |
| 对照：M565 手工通用（非学习 live） | 0 | — | — | 0.90（18/20） | — | — |

- 训练应用（five TTA）：Scribus 0.179 px/0.606 键/≤1 键 0.780/clamp MAE 0.189；Inkscape 0.411/0.375/0.956/0.385；Blender 0.932/0.263/0.917/0.583。
- **结论**：①路线 A 扩等变集成使连续误差指标继续改善约 30%（视觉 0.556→0.388 px、键当量 2.686→1.894、clamp hit±1 0.55→0.70、clamp MAE 1.90→1.35、未 clamp 2.966→2.020），但主配置 ≤1 键阈值 0.40→0.35 略降（8→7 任务）；②**seed 方差大**：seed3 TTA 单模型异常强（0.243 px/≤1 键 0.50/clamp MAE 0.70），seed4 较弱（0.999 px）；这些是 GIMP 评估后观察，**不能用于 GIMP 选模型/调参**，主配置保持预注册 five 01234 TTA；③仍远低于 M565 手工通用反馈 18/20=0.90；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。证据：`M615_RESULTS.md`、`m615_five_seed_flip_ensemble_policy.json`。

### 6.3.19 M617 five-seed 翻转等变集成 live 纯前馈：≤1 键 6/20=0.30（M611 5/20）、审计中位 2 px（M611 3 px）、总键 275（M611 297）；仍低于手工 M565 0.90

> 日期：2026-12-26；0 训练/0 采集、1 次 live（452.1s=7.54 分钟；GIMP 留出 20 任务 fresh XCF；预注册主配置 M615 five 01234 TTA，5×13.7M=68.5M；通用 k=5/10 探测 px_per_key 后一次性按预测键（纯前馈，无多轮反馈）；headless XCF read 仅审计；GIMP 不调参）。

| 指标 | **M617 live five-seed TTA** | M611 live triple TTA | 离线 five（M615） | 手工 M565（非学习 live） |
|---|---:|---:|---:|---:|
| 执行 / n | 20 / 20（0 错误） | 20 / 20 | 20 | 20 / 20 |
| 尺度不变 ≤1 键成功 | **6/20 = 0.30**（2/3/5/10/14/20） | 5/20 = 0.25（3/5/10/14/17） | 7/20 = 0.35 | 18/20 = 0.90 |
| ≤0.5 键成功 | **5/20 = 0.25** | 4/20 = 0.20 | — | 17/20 = 0.85 |
| 审计 XCF 误差 | 中位 **2.0 / max 4.0 px**；≤1 px 6/20 | 中位 3.0 / max 6.0 px；≤1 px 5/20 | 视觉 0.388 px | 中位/max 1/1 px；≤1 px 20/20 |
| 总按键数合计 / 耗时 | **275 / 452.1s** | 297 / 455.8s | — | 308 / 542.2s |

- 路线 A 总账：三 seed（M609：离线 0.556 px/≤1 键 0.40；live 5/20/审计中位 3 px/297 键）→ 五 seed（M615/M617：离线 0.388 px/≤1 键 0.35；live 6/20/审计中位 2 px/275 键）——连续误差降约 30%，live 小幅一致改善，但阈值成功率仍低；开环 1–3 键取整/边界是由于无后验修正。
- **结论**：five-seed 集成+TTA 纯前馈 live 6/20=0.30，仍远低于 M565 手工通用反馈 18/20=0.90；混合（M613 18/20）无净增益；H' 学习策略目标未达成；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参。下一步 M619：纯学习两轮迭代闭环（第一轮学习动作后重截图，再由同一 five TTA 学习策略预测残差并执行第二轮；不使用手工通用反馈规则/无 headless oracle；验证是否用学习自身修正取整/边界残差提升 live 成功率）。证据：`M617_RESULTS.md`、`m617_gimp_five_seed_ensemble_live.json`。

### 6.3.20 M619 five-seed TTA 纯学习两轮迭代闭环 live：≤1 键 8/20=0.40（M617 6/20）、≤0.5 键 8/20、审计中位 2 px/max 3 px；仍低于手工 M565 18/20

> 日期：2026-12-26；0 训练/0 采集、1 次 live（467.5s=7.79 分钟；GIMP 留出 20 任务 fresh XCF；Pass1 five-seed TTA 预测 clamp ±30 按键→重截图；若未达 ≤1 键，Pass2 同一学习策略由新截图预测残差 clamp ±15；最多 2 轮学习动作，无手工通用反馈 round 规则/无 headless oracle；headless XCF read 仅审计；GIMP 不调参）。

| 指标 | **M619 两轮纯学习闭环** | M617 单轮纯前馈 | 离线 five（M615） | M613 混合（M609 先验+反馈） | 手工 M565（非学习） |
|---|---:|---:|---:|---:|---:|
| 执行 / n | 20 / 20（0 错误） | 20 / 20 | 20 | 20 / 20 | 20 / 20 |
| 尺度不变 ≤1 键成功 | **8/20 = 0.40**（1/2/3/5/10/14/18/20） | 6/20 = 0.30 | 7/20 = 0.35 | 18/20 = 0.90 | 18/20 = 0.90 |
| ≤0.5 键成功 | **8/20 = 0.40** | 5/20 = 0.25 | — | 17/20 = 0.85 | 17/20 = 0.85 |
| 审计 XCF 误差 | 中位 **2.0 / max 3.0 px**；≤1 px 8/20 | 中位 2.0 / max 4.0 px；≤1 px 6/20 | 视觉 0.388 px | 中位 0 / max 3 px；≤1 px 19/20 | 中位/max 1/1 px；≤1 px 20/20 |
| 总按键数 / 耗时 | **282 / 467.5s** | 275 / 452.1s | — | 371 / 570.1s | 308 / 542.2s |
| Pass2 使用 / 探测 | 13/20，passes_total 31 | 0（开环） | — | 通用反馈 32 轮 | 通用反馈 42 轮 |

- 机制：task1 由 Pass2 修正成功（Pass1 −11 键 err 0.00133 → Pass2 +2 键 err 0.0，审计 0 px）；task18 探测 5 键后已在 tol 内（passes=[]，审计 1 px）；失败任务 Pass2 多为预测 0 键或 ±1–2 键未达 tol，最终审计 2–3 px。
- **结论**：纯学习两轮迭代闭环相对单轮明显改善（≤1 键 6→**8/20**、≤0.5 键 5→**8/20**、审计 max 4→3 px、≤1 px 6→8），超过离线 five 7/20；但**仍远低于 M565 手工通用反馈 18/20=0.90 与 M613 混合 18/20**；总键 +2.5%、耗时 +3.4%；H' 学习策略目标未达成；68.5M 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参。证据：`M619_RESULTS.md`、`m619_gimp_five_seed_iterative_learned_live.json`。

### 6.3.21 M621 6-seed 翻转等变集成（6×13.7M=82.2M）：连续误差继续小降（0.355 px/键 1.715/clamp MAE 1.10）但 ≤1 键 0.30 仍低；seed 方差主导阈值；post-hoc 不可选模型

> 日期：2026-12-26；1 次新训练（seed5 688.09s=11.47 分钟）、0 采集；同 387 样本/M609/M615 协议（在线翻转等变增强 p=0.5/标签取负；GIMP 留出零训练硬断言无 gimp）；seed5 loss 最终 0.0603；6 模型参数 82,197,510（10⁷–10⁸ 内断言）；eval-only 不调参。

| 变体（GIMP 留出 20 任务） | 成员/前向 | 视觉 MAE/max px | 键当量 MAE | ≤1 键率 | key MAE 未 clamp | clamp 精确/hit±1/MAE |
|---|---:|---:|---:|---:|---:|---:|
| seed5 plain | 1/1 | 0.705/1.907 | 3.219 | 0.15 | 3.435 | 0.25/0.40/2.30 |
| seed5 TTA | 1/2 | 0.485/1.059 | 2.263 | 0.35 | 1.733 | 0.50/0.65/1.10 |
| five 01234 TTA（复现） | 5/10 | 0.388/1.153 | 1.894 | 0.35 | 2.020 | 0.25/0.70/1.35 |
| **five 12345 TTA（post-hoc）** | 5/10 | **0.280/0.843** | **1.358** | **0.50（10/20）** | **1.357** | 0.50/**0.80**/**0.70** |
| **six 012345 TTA（主配置）** | 6/12 | **0.355/1.105** | **1.715** | **0.30（6/20）** | 1.756 | 0.40/0.65/**1.10** |
| quad 1234 TTA | 4/8 | 0.294/0.836 | 1.445 | 0.40 | 1.587 | 0.45/0.70/0.95 |
| quad 2345 TTA | 4/8 | 0.295/0.790 | 1.426 | 0.45 | 1.785 | 0.55/0.70/0.90 |
| quad 0125 TTA | 4/8 | 0.418/1.119 | 2.038 | 0.30 | 2.238 | 0.35/0.65/1.45 |
| 对照：M565 手工通用（非学习 live） | 0 | — | — | 0.90（18/20） | — | — |

- **路线 A 汇总**：三 seed（M609/M610：离线 0.556 px/≤1 键 0.40；live 单轮 5/20）→ 五 seed（M615/M617：离线 0.388 px/≤1 键 0.35；live 单轮 6/20；两轮迭代 M619 live 8/20）→ 六 seed（M621：主配置 six 0.355 px/≤1 键 0.30）。连续视觉误差随成员数下降（0.556→0.388→0.355 px），但 ≤1 键阈值未改善（0.40→0.35→0.30）；原因：seed 方差大（post-hoc five 12345 TTA 0.280 px/≤1 键 0.50/clamp MAE 0.70 为最佳，但系 GIMP 评估后观察，**不能用于选模型/调参**）；主配置保持预注册 six 012345。
- **结论**：仍远低于 M565 手工通用反馈 18/20=0.90（非学习）与 M613 混合 18/20；H' 学习策略目标未达成；82.2M 在 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。证据：`M621_RESULTS.md`、`m621_six_seed_flip_ensemble_policy.json`。

### 6.3.22 GIMP seed61 全新独立留出：M623 采集 20/20 valid + M624 冻结评估 five_12345 TTA 复现最佳（0.263 px/≤1 键 0.50/clamp MAE 0.50）；six 主配置 0.365 px/0.35；triple 0.614 px/0.10；仍低于 M565 18/20

> 日期：2026-12-26；0 训练、1 次采集（M623 1073.7s=17.9 分钟）、0 额外训练；GIMP seed61 评估专用留出（eval-only，绝不进入训练/调参；seed60 数据未改动）；离线评估 1.9s GPU。为消除 M621 在 seed60 上 post-hoc 选模型/winner's-curse 争议。

M623 采集摘要（`m623_gimp_seed61_eval_collection.json`）：20/20 任务 valid、26 步、106 png/86 unique（20 intentional identity dup、0 accidental dup、0 bad png、frame_types_ok）、冻结 M550 检测器 tol 0.004 20/20 匹配（中心差 0.0）、noop 差 0.0/changed 0.092/undo 0.029、wrong-appearance FP 48/380=0.1263（仅评估统计）、无残留、QGIS canonical ok。

| 配置（GIMP seed61，n=20） | 成员 | 视觉 MAE/max px | 键当量 MAE | ≤1 键率 | key MAE 未 clamp | clamp 精确/hit±1/MAE | seed60 对照（视觉/≤1 键/MAE） |
|---|---:|---:|---:|---:|---:|---:|---:|
| triple_012 TTA | 3 | 0.614/1.370 | 2.898 | 0.10（11,18） | 2.902 | 0.40/0.65/1.45 | 0.556 / 0.40 / 1.90 |
| five_01234 TTA | 5 | 0.425/1.213 | 1.983 | 0.25（2,5,8,18,20） | 1.987 | 0.40/0.75/1.00 | 0.388 / 0.35 / 1.35 |
| **five_12345 TTA** | 5 | **0.263/0.873** | **1.224** | **0.50（10/20）** | **1.228** | 0.65/**0.85**/**0.50** | 0.280 / 0.50 / 0.70 |
| six_012345 TTA（预注册主配置） | 6 | 0.365/1.158 | 1.695 | 0.35（2,5,6,8,14,18,20） | 1.698 | 0.55/0.80/0.70 | 0.355 / 0.30 / 1.10 |
| quad_1234 TTA | 4 | 0.316/0.870 | 1.487 | 0.30（1,2,5,8,14,18） | 1.488 | 0.55/0.85/0.65 | 0.294 / 0.40 / 0.95 |
| quad_2345 TTA | 4 | 0.329/0.645 | 1.564 | 0.40（1,2,5,9,11,13,18,19） | 1.476 | 0.50/0.80/0.85 | 0.295 / 0.45 / 0.90 |
| seed5 TTA | 1 | 0.417/1.131 | 1.899 | 0.30（4,5,6,10,18,20） | 2.087 | 0.45/0.65/0.90 | 0.485 / 0.35 / 1.10 |
| 对照：M565 手工通用（非学习 live） | 0 | — | — | 0.90（18/20） | — | — | — |

- **结论**：① five_12345 TTA 在独立 seed61 留出上复现最佳（0.263 px/1.224 键/≤1 键 0.50/clamp hit1 0.85/MAE 0.50，与 seed60 后验 0.280/0.50/0.70 一致），说明其优势不是 seed60 偶然；但其组合系 seed60 评估后观察得出，平行报告、不宣称替换预注册主配置、不在 seed61 调参/选模型；② 预注册 six_012345 相对 five_01234 在 seed61 提升（0.425→0.365 px、≤1 键 0.25→0.35、clamp MAE 1.00→0.70）但不及 five_12345；③ triple 明显更弱（0.614 px/≤1 键 0.10）；④ 连续误差随更强 seed 组合下降、阈值同步提升；seed0（非翻转增强）似为弱成员，仅评估后观察；⑤ 仍远低于 M565 手工通用反馈 live 18/20=0.90 与 M613 混合 18/20；82.2M 在 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 零训练/零调参。下一步 M626：five_12345 TTA 两轮纯学习迭代闭环 live（复用 M619 协议）。证据：`M623_RESULTS.md`、`M624_RESULTS.md`、`m623_gimp_seed61_eval_collection.json`、`m624_gimp_seed61_eval_frozen_configs.json`。

### 6.3.23 M626 five_12345 TTA 纯学习两轮迭代闭环 live：首个纯学习控制器 ≤1 键 12/20=0.60（M619 8/20）、审计中位 1 px/max 2 px、≤1 px 13/20；仍低于手工 M565 18/20

> 日期：2026-12-26；0 训练/0 采集、1 次 live（470.5s=7.84 分钟；GIMP 留出 20 任务 fresh XCF；冻结 five_12345 翻转等变集成+TTA，seeds1–5，5×13.7M=68.5M <1e8；协议完全同 M619：Pass1 clamp ±30 按键→重截图；未达 ≤1 键则 Pass2 同一策略由新截图预测残差 clamp ±15；最多 2 轮学习动作，无手工反馈 round 规则/无 headless oracle；headless XCF read 仅审计；GIMP 不调参）。

| 指标 | **M626 five_12345 两轮** | M619 five_01234 两轮 | M617 单轮（five_01234） | 离线 seed61 five_12345 | M565 手工（非学习 live） |
|---|---:|---:|---:|---:|---:|
| 执行 / n | 20 / 20（0 错误） | 20 / 20 | 20 / 20 | 20 | 20 / 20 |
| 尺度不变 ≤1 键成功 | **12/20 = 0.60**（1,2,3,5,6,10,11,12,14,17,18,20） | 8/20=0.40（1,2,3,5,10,14,18,20） | 6/20=0.30 | 0.50（离线） | 18/20=0.90 |
| ≤0.5 键成功 | **11/20 = 0.55** | 8/20=0.40 | 5/20=0.25 | — | 17/20=0.85 |
| 审计 XCF 误差 | 中位 **1.0 / max 2.0 px**；≤1 px **13/20** | 中位 2.0/max 3.0 px；≤1 px 8/20 | 中位 2/max 4 px；≤1 px 6/20 | 视觉 0.263 px | 中位/max 1/1 px；≤1 px 20/20 |
| 总按键数 / 耗时 | **275 / 470.5s** | 282 / 467.5s | 275 / 452.1s | — | 308 / 542.2s |
| Pass2 使用 / passes_total | 13/20，31 | 13/20，31 | 0 | — | — |

- 逐任务：M619 成功 8 任务全部保持成功并新增 task 6/11/12/17（4 个转成功、无丢失）；失败 8 任务为 4/7/8/9/13/15/16/19，审计误差均 1–2 px（约 1–2 键），Pass2 预测 0 键 5 个（4/7/8/15/19）、−1/−2 键 3 个（9/13/16）。
- **结论**：five_12345 TTA 两轮纯学习闭环相对 M619 明显提升（≤1 键 8→**12/20**、≤0.5 键 8→11、审计中位 2→**1 px**、max 3→2 px、≤1 px 8→13、总键 282→275、耗时持平），与 seed61 离线 five_12345 优势一致；学习控制器首次 live 达 0.60，但仍低于 M565 手工 18/20=0.90 与 M613 混合 18/20；剩余失败均为 1–2 键边界残差；H' 学习策略目标未完全达成；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。注：`summary.verdict` 模板误留 `619-live-ok` 已更正 `626-live-ok`（指标未改，`meta.verdict_note` 记录）。证据：`M626_RESULTS.md`、`m626_gimp_five12345_iterative_learned_live.json`。下一步 M628：纯学习三轮迭代闭环 live（Pass3 clamp ±5 键）检验边界残差收敛。

### 6.3.24 M628 five_12345 TTA 纯学习三轮迭代闭环 live：≤1 键 12/20=0.60 与两轮持平、无增益；Pass3 残差预测饱和于 0，两轮为冻结策略最优停止

> 日期：2026-12-26；0 训练/0 采集、1 次 live（474.7s=7.91 分钟；GIMP 留出 20 任务 fresh XCF；协议同 M626 但最多 3 轮学习动作：Pass1 clamp ±30 / Pass2 ±15 / Pass3 ±5，每轮同一冻结 five_12345 TTA 由当前截图+target_template 预测→按键→Ctrl+S→截图；无手工反馈 round 规则/无 headless oracle；headless XCF read 仅审计；GIMP 不调参）。

| 指标 | **M628 三轮** | M626 两轮 | M565 手工（非学习 live） |
|---|---:|---:|---:|
| 执行 / n | 20 / 20（0 错误） | 20 / 20 | 20 / 20 |
| 尺度不变 ≤1 键成功 | **12/20 = 0.60**（1,2,3,5,6,10,11,12,14,17,18,20） | 12/20 = 0.60 | 18/20=0.90 |
| ≤0.5 键成功 | 11/20 = 0.55 | 11/20 = 0.55 | 17/20=0.85 |
| 审计 XCF 误差 | 中位 **1.0 / max 2.0 px**；≤1 px **12/20** | 中位 1.0/max 2.0 px；≤1 px 13/20 | 中位/max 1/1 px；≤1 px 20/20 |
| 总按键数 / 耗时 | **276 / 474.7s** | 275 / 470.5s | 308 / 542.2s |
| Pass2 / Pass3 使用 / passes_total | 13/20、**8/20**、39 | 13/20、0、31 | — |

- 逐任务：成功集合与 M626 完全一致（12 个，无新增无丢失）；Pass3 仅用于 8 个仍失败任务（4/7/8/9/13/15/16/19）：6 个预测 0 键、task13 −1→0 未达 tol、task16 Pass3 +1 键使审计 1→2 px 变差（总键 21→22），无任何任务因 Pass3 转成功。
- **结论**：five_12345 的残差预测在 1–2 键边界处饱和于 0 键，第三轮无增益且略劣化（≤1 px 13→12、多 1 键）；**对当前冻结策略两轮为最优停止**；仍低于 M565 手工 18/20=0.90 与 M613 混合 18/20；H' 学习策略目标未完全达成；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。证据：`M628_RESULTS.md`、`m628_gimp_five12345_three_pass_live.json`。下一步 M630：seed61 任务规格独立 live 复现两轮闭环。

### 6.3.25 M630 独立 seed61 任务规格 fresh XCF：five_12345 TTA 两轮纯学习闭环 live 11/20=0.55（M626 seed60 规格 12/20=0.60；两套独立任务集合计 23/40=0.575）；仍低于 M565 18/20

> 日期：2026-12-26；0 训练/0 采集、1 次 live（449.5s=7.49 分钟；独立 GIMP seed61 任务规格 fresh XCF 20 任务，eval-only 不调参；协议同 M626：冻结 five_12345 TTA（seeds1–5，5×13.7M=68.5M <1e8）+ 冻结 M550 检测器 + 通用 k=5/10 探测 px_per_key；Pass1 clamp ±30→Ctrl+S→截图；未达 ≤1 键则 Pass2 同一策略残差预测 clamp ±15→Ctrl+S→截图；最多 2 轮学习动作，无手工反馈规则/无 headless oracle；headless XCF read 仅审计）。

| 指标 | **M630 seed61 任务规格** | M626 seed60 任务规格 | M565 手工（非学习 live） |
|---|---:|---:|---:|
| 执行 / n | 20 / 20（1 任务检测不可判 task1） | 20 / 20 | 20 / 20 |
| 尺度不变 ≤1 键成功 | **11/20 = 0.55**（5,6,7,10,11,13,14,15,18,19,20；排除不可判 task1 为 11/19=0.579） | 12/20 = 0.60 | 18/20=0.90 |
| ≤0.5 键成功 | 10/20 = 0.50 | 11/20 = 0.55 | 17/20=0.85 |
| 审计 XCF 误差 | 中位 **1.0 / max 3.0 px**；≤1 px **13/20** | 中位 1.0/max 2.0 px；≤1 px 13/20 | 中位/max 1/1 px；≤1 px 20/20 |
| 总按键数 / 耗时 | **280 / 449.5s** | 275 / 470.5s | 308 / 542.2s |
| Pass2 使用 / passes_total | 9/20，27 | 13/20，31 | — |

- 逐任务：失败 9 个含 task1（初始截图 M550 检测器不可判 `detector_undecidable_initial`，0 键，未审计）；其余 8 个为 2/3/4/8/9/12/16/17，审计误差 1–3 px（1–3 键）。
- **结论**：live 泛化在独立 seed61 任务规格上成立（0.55，两套独立任务集合计 23/40=0.575），审计中位同为 1 px、≤1 px 同为 13/20，max 略差 3 vs 2 px，耗时略短、总键略多；失败机制一致（残差预测 1–3 键边界饱和于 0/±1 键），另有 1 个任务检测不可判（live 检测边界）；仍低于 M565 手工 18/20=0.90 与 M613 混合 18/20；H' 学习策略目标未完全达成；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。证据：`M630_RESULTS.md`、`m630_gimp_seed61_tasks_two_pass_live.json`。下一步 M632：GIMP seed62 评估专用留出采集。

### 6.3.26 M634 第三套独立 seed62 任务规格 fresh XCF：five_12345 TTA 两轮纯学习闭环 live 14/20=0.70；三套独立任务规格合计 37/60=0.617

> 日期：2026-12-26；0 训练/0 采集、1 次 live（470.0s=7.83 分钟；第三套独立 GIMP seed62 任务规格 fresh XCF 20 任务，eval-only 不调参；协议同 M630：冻结 five_12345 TTA（seeds1–5，5×13.7M=68.5M <1e8）+ 冻结 M550 检测器 + 通用 k=5/10 探测 px_per_key；Pass1 clamp ±30→Ctrl+S→截图；未达 ≤1 键则 Pass2 同一策略残差预测 clamp ±15→Ctrl+S→截图；最多 2 轮学习动作，无手工反馈规则/无 headless oracle；headless XCF read 仅审计）。

| 指标 | **M634 seed62 任务规格** | M630 seed61 任务规格 | M626 seed60 任务规格 | 三套合计（60 任务） | M565 手工（非学习 live） |
|---|---:|---:|---:|---:|---:|
| 执行 / n | 20 / 20（0 错误） | 20 / 20（1 检测不可判） | 20 / 20 | 60 | 20 / 20 |
| 尺度不变 ≤1 键成功 | **14/20 = 0.70**（2,4,5,7,8,9,10,11,12,16,17,18,19,20） | 11/20 = 0.55（排除不可判 11/19=0.579） | 12/20 = 0.60 | **37/60 = 0.617**（排除不可判 37/59=0.627） | 18/20=0.90 |
| ≤0.5 键成功 | 9/20 = 0.45 | 10/20 = 0.50 | 11/20 = 0.55 | 30/60 = 0.50 | 17/20=0.85 |
| 审计 XCF 误差 | 中位 **1.0 / max 2.0 px**；≤1 px 12/20 | 中位 1.0/max 3.0 px；≤1 px 13/20 | 中位 1.0/max 2.0 px；≤1 px 13/20 | — | 中位/max 1/1 px；≤1 px 20/20 |
| 总按键数 / 耗时 | **307 / 470.0s** | 280 / 449.5s | 275 / 470.5s | 862 | 308 / 542.2s |
| Pass2 使用 / passes_total | 8/20，27 | 9/20，27 | 13/20，31 | 30/60 | — |

- 逐任务：失败 6 个为 1/3/6/13/14/15，审计均 2 px（约 1–2 键）；Pass2 用于 8 个（1,2,3,6,12,13,14,15），task2/12 由 Pass2 达 tol（审计 0/2 px），其余 Pass2 预测 0 或 ±1–2 键。
- **结论**：三套独立 live 任务规格（seed60/61/62）均达 0.55–0.70，合计 **37/60=0.617**（排除检测不可判 37/59=0.627；≤0.5 键 30/60=0.50），审计中位三套均 1 px、max 2–3 px；five_12345 两轮纯学习闭环 live 能力跨任务规格稳定成立；失败机制一致（1–2 键边界饱和）；仍低于 M565 手工 18/20=0.90 与 M613 混合 18/20（差 4/20）；H' 学习策略目标未完全达成；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。证据：`M634_RESULTS.md`、`m634_gimp_seed62_tasks_two_pass_live.json`。下一步 M636：推理时平移等变 TTA 离线研究。

### 6.3.27 M636 推理时平移等变 TTA 离线研究：shift5 三套一致改善连续/clamp 指标（five_12345 视觉 0.280→0.250 / 0.263→0.257 / 0.374→0.332）但 ≤1 键不一致，未达 live 门槛，记录混合结果并停止

> 日期：2026-12-26；0 训练/0 采集、离线 GPU 32.6s；6 checkpoint（seed0..5）× seed60/61/62 三套 GIMP 离线集（各 20 任务，eval-only 不调参）；同步小整数平移 TTA（两输入图像同移，replicate pad+crop，max_shift=2，归一化位移标签不变）+ 翻转 TTA；shift0 基线/ shift5 (0,0)+±1 轴向 / shift9 +±2 轴向 / shift13 +±1 对角；不调参不选模型。

| 配置（five_12345，n=20/套） | 视觉 MAE px（seed60/61/62） | ≤1 键率（60/61/62） | clamp hit±1（60/61/62） | clamp MAE（60/61/62） |
|---|---:|---:|---:|---:|
| shift0（基线翻转 TTA） | 0.280 / 0.263 / 0.374 | 0.50 / 0.50 / 0.30 | 0.80 / 0.85 / 0.75 | 0.70 / 0.50 / 0.80 |
| **shift5** | **0.250 / 0.257 / 0.332** | 0.50 / 0.40 / 0.35（不一致） | **0.85 / 0.90 / 0.80** | **0.65 / 0.45 / 0.65** |
| shift9 | 0.270 / 0.283 / 0.361 | 0.50 / 0.35 / 0.30 | 0.65 / 0.80 / 0.85 | 0.95 / 0.70 / 0.60 |
| shift13 | 0.235 / 0.266 / 0.325 | 0.55 / 0.40 / 0.40 | 0.75 / 0.85 / 0.90 | 0.85 / 0.50 / 0.50 |

- six_012345 shift5 同样连续改善（视觉 0.355→0.341 / 0.365→0.337 / 0.482→0.442；clamp MAE 1.10→0.90 / 0.70→0.55 / 1.05→0.85）但 ≤1 键不一致（0.30→0.40 / 0.35→0.50 / 0.30→0.30）。
- **结论**：shift5 对连续误差与 clamp 指标在三套离线集一致小幅改善，但 ≤1 键率在 seed61 由 0.50 降至 0.40（不一致）；按预注册 live 门槛（视觉与 ≤1 键均不劣化且一致改善）**未达门槛**，记录混合结果并停止该方向（不再平移 TTA 调参/扩 shift 集）；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。证据：`M636_RESULTS.md`、`m636_translation_tta_study.json`。下一步 M638：离线聚合方式研究（mean vs median vs trimmed mean）。

### 6.3.28 M638 离线聚合方式研究（负结果）：mean 三套全面优于 median / trimmed-mean（five_12345 视觉 0.280→median 0.486 / trimmed 0.440 等）；按预注册停止聚合方向

> 日期：2026-12-26；0 训练/0 采集、离线 GPU 5.4s；6 checkpoint（seed0..5）× seed60/61/62 三套 GIMP 离线集（各 20 任务，eval-only 不调参）；每成员翻转 TTA 预测，聚合 mean（基线）/ median / trimmed_mean（去最高最低后均中间成员）。

| 聚合（five_12345，n=20/套） | 视觉 MAE px（seed60/61/62） | ≤1 键率（60/61/62） | clamp hit±1（60/61/62） | clamp MAE（60/61/62） |
|---|---:|---:|---:|---:|
| **mean（基线）** | **0.280 / 0.263 / 0.374** | **0.50 / 0.50 / 0.30** | 0.80 / 0.85 / 0.75 | **0.70 / 0.50 / 0.80** |
| median | 0.486 / 0.404 / 0.541 | 0.30 / 0.30 / 0.05 | 0.65 / 0.70 / 0.65 | 0.95 / 0.85 / 0.90 |
| trimmed_mean | 0.440 / 0.350 / 0.521 | 0.35 / 0.35 / 0.10 | 0.75 / 0.85 / 0.75 | 0.85 / 0.60 / 0.90 |

- 其余集成同向：six_012345 mean 0.355/0.365/0.482 px，trimmed 0.429/0.387/0.641，median 0.459/0.432/0.709；five_01234/triple 亦 mean 全面最佳。
- **结论**：mean 聚合在三套离线集全面优于 median 与 trimmed_mean（视觉 MAE 差 +0.08~+0.21 px、≤1 键普遍下降）；成员预测误差接近独立贡献，中位数/截尾丢弃平均的方差削减收益；按预注册 live 门槛（median/trimmed 三套视觉与 ≤1 键一致改善）**未达 → 记录负结果并停止聚合方向**（不再加权/调参搜索）；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。证据：`M638_RESULTS.md`、`m638_aggregation_study.json`。下一步 M640：残差偏差阻塞性诊断。

### 6.3.29 M640 阻塞性仪器残差偏差诊断：five_12345 系统性幅度收缩 9%（幅度比 0.910/三套 0.905/0.899/0.922，斜率 0.964）；大位移 >12 键更难（0.372 px/≤1 键 0.364 vs 6–12 键 0.225/0.519）

> 日期：2026-12-26；0 训练/0 采集、离线 GPU 6.5s；标注 blocking-instrument；6 checkpoint（seed0..5）× seed60/61/62 三套离线集（各 20 任务，n=60，eval-only 不调参）；每任务翻转 TTA 预测；统计 signed error、幅度比 |d_pred|/|d_true|（|d_true|>0.01）、signed ratio、corr/slope、边界区 |err_keys|≤3、按 |true_keys| 分层。

| five_12345（翻转 TTA） | 全 60 | seed60 | seed61 | seed62 |
|---|---:|---:|---:|---:|
| 视觉 MAE px / 键当量 | 0.306 / 1.427 | 0.280 / 1.358 | 0.263 / 1.224 | 0.374 / 1.699 |
| ≤1 键率 | 0.433 | 0.50 | 0.50 | 0.30 |
| signed error mean / median | +0.000107 / +0.000024 | +0.000049 / −0.000133 | −0.000075 / −0.000003 | +0.000346 / +0.000280 |
| **幅度比 mean（中位）** | **0.910（0.911）** | 0.905 | 0.899 | 0.922 |
| corr / 斜率 | 0.998 / 0.964 | 0.999 / 1.203 | 0.999 / 1.088 | 0.997 / 1.090 |

- 边界区（|err_keys|≤3，n=54）：幅度比 mean 0.938 / 中位 0.920；视觉 0.252 px；≤1 键 0.482。
- 按 |true_keys| 分层（无 ≤5 键任务）：6–12 键（n=27）视觉 0.225 px / 键 1.078 / ≤1 键 0.519；>12 键（n=33）视觉 **0.372 px** / 键 **1.712** / ≤1 键 **0.364** / 幅度比 0.910。
- 其他集成：six_012345 幅度比 mean 0.875（中位 0.890）、斜率 0.926、≤1 键 0.317；single seed5 幅度比 0.838、斜率 0.887、≤1 键 0.25（成员均收缩，集成平均缓解但未消除）。
- **结论**：five_12345 存在系统性幅度收缩（欠预测）约 9%，signed error 均值≈0 说明是幅度而非方向偏差；这直接解释 live 中 Pass2 残差预测偏小、1–2 键边界取整饱和于 0 键的现象（9% 收缩在 6–12 键位移约 0.5–1.1 键系统偏差，大位移更大）；误差集中在大位移任务；候选训练目标（加权/Huber 损失、大位移样本侧重、去偏）仅记录未实施/未在 GIMP 调参；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。证据：`M640_RESULTS.md`、`m640_residual_bias_diagnostic.json`。下一步 M642：次日训练额度准备（加权损失 seed6 脚本/预注册，不训练）。

### 6.3.30 M644 训练域幅度诊断 + 仅训练样本增益校正（负结果停止）：训练域幅度比 1.023/g_ls 0.977 无收缩；GIMP 0.910 收缩为域偏移；增益 0.977 应用后变差

> 日期：2026-12-26；0 训练/0 采集、离线 GPU 68.3s；blocking-instrument；387 训练样本（scribus 132/inkscape 135/blender 120；硬断言无 gimp；|d_true|>0.01 子集 n=158）与 seed60/61/62 三套 GIMP 离线集（各 20 任务）；M643 训练闸门被阻塞（blocked_by_budget 3/3，未训练）。

| five_12345 | 训练域（387 样本） | GIMP seed60 | GIMP seed61 | GIMP seed62 | GIMP 三套整体（M640） |
|---|---:|---:|---:|---:|---:|
| 幅度比 mean（中位） | **1.0228（1.0197）** | 0.905（seed60） | 0.899 | 0.922 | **0.910（0.911）** |
| 斜率 / corr | 1.0294 / 0.9997 | 1.203 / 0.999 | 1.088 / 0.999 | 1.090 / 0.997 | 0.964 / 0.998 |
| 仅训练样本 g_ls / g_amp | **0.9770 / 0.9782** | — | — | — | — |

- 训练域分 app 幅度比：blender 0.997、inkscape 1.038、scribus 1.029；six_012345 训练域幅度比 0.964（中位 0.9997）、斜率 0.968、g_ls 1.033；single seed5 幅度比 0.918、斜率 0.954、g_ls 1.052。
- 仅训练样本估计增益应用 GIMP（基线 → g_ls 0.977 / g_amp 0.9782）：

| GIMP 离线集 | 视觉 MAE px | ≤1 键率 | clamp MAE |
|---|---:|---:|---:|
| seed60 | 0.280 → **0.306 / 0.304** | 0.50 → 0.40 / 0.40 | 0.70 → 0.80 / 0.80 |
| seed61 | 0.263 → **0.279 / 0.278** | 0.50 → 0.55 / 0.55 | 0.50 → 0.45 / 0.45 |
| seed62 | 0.374 → **0.415 / 0.412** | 0.30 → 0.30 / 0.30 | 0.80 → 0.85 / 0.85 |

- **结论**：训练域无收缩（1.023）证明 GIMP 的 9% 收缩是**跨域泛化/分布偏移**而非标签/全局缩放；仅训练样本估计的增益（0.977，方向相反）应用到 GIMP 三套不一致且 seed60/62 明显变差 → 按预注册**停止零训练增益校正方向**（不用 GIMP 估计增益/不调参）；M643 加权损失 seed6 训练仍为待执行（预注册 M642/M643 + 脚本/闸门就绪；今日 3/3 满，跨日额度重置后执行；若仍无改善则记录边界等待预训练骨干/新任务族）；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。证据：`M644_RESULTS.md`、`m644_training_shrinkage_diagnostic.json`。下一步 M643 加权损失训练（预算重置后）。

### 6.3.31 M646–M648 seed63 训练域三 app 扩增采集：Scribus 20/20 + Inkscape 20/20 + Blender 19/20 = 59 有效任务（约 +100–120 样本）；GIMP 留出未动

> 日期：2026-12-26；0 训练、3 次采集（cap null 不限；采集总 5）；训练域数据扩增（seed63: Scribus v1/Inkscape v7/Blender v1），GIMP 留出集未触碰；M643 加权损失 seed6 训练因今日非工作日 3/3 预算阻塞排队。

| App（seed63，20 tasks） | valid | 步骤 | 帧/unique | 重复 | 检测器 | 耗时 | verdict |
|---|---:|---:|---:|---|---:|---:|---|
| Scribus v1（M646） | **20/20** | 27 | 107 / 87 | 20 intentional noop=post；0 accidental；0 bad | tol 0.002：20/20 | 366.2s | collected-ok |
| Inkscape v7（M647） | **20/20** | 29 | 109 / 89 | 20 intentional noop=post；0 accidental；0 bad | tol 0.002：18/20=0.90 | 484.0s | collected-ok |
| Blender v1（M648） | **19/20** | 20 | 99 / 75 | 20 noop=post + 4 pre==undo 身份帧；0 bad | tol 0.004：17/19=0.8947；中心差 max 0.585 异常 | 947.2s | **partial** |

- M648 partial 原因：task11 `target_template` 失败 `magenta_not_detected`（frame_types_ok false），其余 19 任务 reset/selection/success/tpl 全过；4 个 pre==undo 身份帧（task 4/9/11/14）为预期身份帧（脚本模板未计入 intentional）；0 bad png；无残留、QGIS canonical ok。
- 汇总：seed63 三 app 有效任务 **59/60**（约 +100–120 训练样本），训练集将从 387 扩至约 500（待 M650 构建核对）；GIMP 留出集零训练/零调参；68.5M 既有集成不变；不宣称 H' 或任意界面已解。证据：`M646_RESULTS.md`、`M647_RESULTS.md`、`M648_RESULTS.md` 及对应 collection JSON。下一步 M650：扩增数据集构建核对。

### 6.3.32 M643–M653 三次训练改造尝试汇总（全部负结果关闭）：加权损失 seed6、加权扩增 seed7、无加权扩增 seed8 均未超过 five_12345 基线；保持 five_12345 为最佳冻结集成

> 日期：2026-12-27；跨日预算重置后执行 3 次训练（Sunday 非工作日 3/3、共 47.48 分钟；0 采集）；三套 GIMP 离线留出（seed60/61/62，各 20 任务，eval-only 不调参）；对照基线 five_12345 TTA（视觉 0.280/0.263/0.374 px、≤1 键 0.50/0.50/0.30、clamp MAE 0.70/0.50/0.80）。

| 尝试（M 编号，数据，损失） | 新 seed 单模型 TTA 视觉 px（60/61/62） | 含新 seed 集成最佳变体 | 相对基线结论 |
|---|---|---|---|
| M643：387 样本，`|y|` 加权 MSE seed6（16.1min） | **1.124 / 1.164 / 1.441**；≤1 键 0.05/0.05/0.05；clamp MAE 3.30/3.85/3.80 | five_12346 0.350/0.357/0.526（≤1 键 0.55/0.35/0.25；clamp MAE 0.95/0.70/1.15） | 连续误差全面更差；仅 seed60 ≤1 键 +0.05 但 clamp MAE 变差 → 负结果 |
| M652：扩增 521 样本，`|y|` 加权 MSE seed7（16.0min） | **0.742 / 0.702 / 1.043**；≤1 键 0.25/0.15/0.05；clamp MAE 2.10/2.10/2.80 | five_23457 0.374/0.333/0.470；six_123457 0.347/0.313/0.477（≤1 键 0.20–0.40） | 比 M643 略好但仍远差于基线；集成连续误差变差 → 负结果 |
| M653：扩增 521 样本，无加权标准 MSE seed8（15.3min） | **3.968 / 3.767 / 3.705**；≤1 键 0.05/0.05/0.00；clamp MAE 10.55/10.10/6.55 | five_23458 0.644/0.623/0.488；six_123458 0.609/0.614/0.428（≤1 键 0.05–0.40） | seed8 崩溃式变差（seed60 mean d_pred −0.0064 vs d_true −0.0006；末段 loss 0.019–0.051 震荡）→ 负结果 |

- **结论**：三条训练改造路线（加权损失×2、扩增数据×2）全部负结果并关闭；保持 **five_12345** 为最佳冻结集成（live 三套独立任务规格 12/20、11/20、14/20 = **37/60=0.617**；离线视觉 0.263–0.374 px、平均 ≤1 键 0.433、clamp MAE 0.50–0.80）；推理时路线（平移 TTA M636、鲁棒聚合 M638、训练域增益校正 M644）亦全部关闭；仍低于 M565 手工通用反馈 18/20=0.90（live 差 4/20）；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。证据：`M643_RESULTS.md`、`M652_RESULTS.md`、`M653_RESULTS.md` 及对应 eval JSON。

### 6.3.33 H' 边界决策摘要与待命：最佳冻结学习策略 five_12345 live 37/60=0.617；训练/推理改造路线全关闭；剩余选项需新授权或新任务族/预训练骨干

> 日期：2026-12-27；只读文档（0 训练/0 采集/0 推理）。

**当前最佳冻结学习策略（H' 学习策略证据）**
- **five_12345 翻转等变集成 + 翻转 TTA**（seeds1–5，5×13.7M=68.5M，在 10⁷–10⁸ 内；GIMP 留出零训练/零调参）。
- 纯学习两轮迭代闭环 live（GIMP，三套独立任务规格，各 20 任务，fresh XCF；Pass1 clamp ±30→重截图；未达 ≤1 键则同一策略残差预测 Pass2 clamp ±15；无手工反馈规则/无 headless oracle）：
  - seed60 规格：12/20=0.60（审计中位 1 px/max 2 px；275 键；470.5s）；
  - seed61 规格：11/20=0.55（排除检测不可判 task1 为 11/19=0.579；280 键；449.5s）；
  - seed62 规格：14/20=0.70（307 键；470.0s）；
  - **合计 37/60=0.617**（排除检测不可判 37/59=0.627）；≤0.5 键 30/60=0.50；审计中位三套均 1 px、max 2–3 px。
- 离线三套留出（seed60/61/62）：视觉 MaE 0.280/0.263/0.374 px、≤1 键 0.50/0.50/0.30（平均 0.433）、clamp MAE 0.70/0.50/0.80；两轮为最优停止（M628 第三轮无增益）。
- 对照：M565 手工通用反馈（非学习）live 18/20=0.90；M613 混合 18/20；本学习策略仍差 4/20 live；不宣称任意界面或 10⁸ 端到端通用已解（10⁷–10⁸ 内仅 68.5M 小模型在 GIMP 留出上的最好结果）；10¹⁰ 未测；"1/100"等未达成。

**已关闭路线（均有预注册与诚实结果）**
- 训练改造：M643 `|y|` 加权 MSE seed6（旧 387；TTA 1.12–1.44 px，集成变差）；M652 加权扩展 seed7（521 样本；0.70–1.04 px，集成变差）；M653 无加权扩展 seed8（521 样本；3.70–3.97 px 崩溃，集成变差）→ 全部关闭，保持 five_12345。
- 推理时改造：M636 平移 TTA（连续/clamp 改善但 ≤1 键不一致，未达 live 门槛）；M638 鲁棒聚合 median/trimmed（全面劣于 mean）；M644 训练域增益校正（训练域无收缩，增益应用到 GIMP 变差）→ 全部关闭。
- 数据/路线：Route B 外观多样性（早期 Inkscape/Scribus/Blender 采集失败/暂停）；Florence 先验线已关闭。

**剩余选项（需用户授权或新设计）**
1. 预训练骨干：本地缓存仅 Florence-2-base 0.23B、Qwen3-VL-8B 8B（均超 10⁸ 或先验线已关闭）；需下载新权重（网络/授权）且可能突破 10⁷–10⁸ 边界；
2. 新任务族/外观多样性重构（重新设计跨域采集/训练协议，GIMP 仍留出）；
3. 如实记录当前边界（five_12345 live 0.617 vs M565 0.90，learned-only 范式在 68.5M/单模板 Task A/高饱和对象下的负边界），停止未授权探索性空转。

### 6.3.34 M660 传统 template match 视觉 + 在线 LS 系统辨识闭环：GIMP live 19/20=0.95（超 M565 18/20 与学习 0.617）；合成真实视觉闭环 base 47–51%/holdout 34–44%

> 日期：2026-12-27；0 训练/0 采集；GIMP 留出 live eval-only（fresh XCF 20 任务；不调参）；合成闭环 38s、GIMP live 484.8s（8.08 分钟）。M659 紧凑网络验收失败后按用户修改计划转向传统视觉+系统辨识（M660）。

| 配置（合成 150 ep/配置） | 固定探测成功率 | LS 在线成功率 | gain 误差中位 fixed/LS |
|---|---:|---:|---:|
| base template_match | 0.473 | 0.493 | 0.197 / 0.047 |
| base phase_correlation | 0.253 | 0.293 | 0.909 / 0.818 |
| base centroid_M550 | 0.473 | 0.507 | 0.133 / 0.045 |
| holdout template_match | 0.347 | 0.387 | 0.193 / 0.269 |
| holdout phase_correlation | 0.213 | 0.187 | 0.722 / 0.848 |
| holdout centroid_M550 | 0.440 | 0.400 | 0.122 / 0.201 |

| GIMP live（20 任务，eval-only） | **M660 template_match+LS** | M565 手工（固定探测+M550） | five_12345 学习两轮 |
|---|---:|---:|---:|
| ≤1 键成功 | **19/20 = 0.95** | 18/20 = 0.90 | 37/60 = 0.617（三套） |
| ≤0.5 键成功 | **19/20 = 0.95** | 17/20 = 0.85 | 30/60 = 0.50 |
| 审计 XCF 误差 | 中位 **1.0 / max 7.0 px**；≤1 px 18/20 | 中位/max 1/1 px；≤1 px 20/20 | 中位 1 / max 2–3 px |
| 总按键 / 耗时 | 304 / 484.8s | 308 / 542.2s | 862 / 1389.5s（三套） |
| 环境 | remaining_pids []、QGIS canonical ok | 无残留/QGIS ok | 无残留/QGIS ok |

- 逐任务：19 成功任务 d_final=0（≤0.5 键全部通过，审计 0–2 px）；唯一失败 task14：探测 d0=−3px 正常（g 初 0.2），第 1 轮视觉测量离群 d_after=147 px → g 估计跳至 11.96，第 2 轮按键触发 `red_not_detected` 动作错误，审计 7 px。
- template_match 在 GIMP 高饱和目标上匹配分 0.97–0.999（远高于回退阈值 0.15），k=5 探测即得 g≈0.200–0.277 px/键；LS 在线更新 1–2 轮内视觉残差归零；合成真实视觉闭环成功率低（0.19–0.51）因合成 1 键容差 0.1–0.6px 严于 GIMP 且遮挡/干扰+机制留出；LS 降 gain 误差但不必然提成功率。
- **结论**：传统视觉定位 + 探测增益辨识 + 闭环在 GIMP live 达 **19/20=0.95**，超过 M565 与学习 five_12345（非学习基线）；说明视觉定位可分离、端到端学习回归非必要；学习策略的最佳记录仍是 five_12345 live 37/60=0.617；下一步学习应聚焦“探测策略/机制自适应 + 冻结 template match 视觉”（M662）。0 训练/0 采集；GIMP 留出零训练/零调参；不宣称 H' 已解。证据：`M660_RESULTS.md`、`m660_synth_closed_loop.json`、`m660_gimp_template_online_live.json`。

### 6.3.35 M662 小模型学习型探测/机制自适应策略（合成验收失败，不跑 GIMP live，停止该路线）：base learned 69.2% vs fixed/LS 100%；holdout learned 59.2% vs fixed 59.4%/LS 48.2%

> 日期：2026-12-27；0 采集、0 H' 正式训练（tiny MLP <3k 参数，4000 合成 M658 动力学 episodes 训练 48.4s）；M661 计划；M662 预注册判据：合成 holdout 成功率 ≥max(fixed,LS)+0.02 或等成功率且总键均值 ≤min−1。

| 配置（synthetic，n=1000 配对 episodes） | 固定探测成功率 | LS 在线成功率 | 学习型探测成功率 | 学习型总键均值 | 学习型 gain 误差中位 |
|---|---:|---:|---:|---:|---:|
| base（线性） | 1.000 | 1.000 | **0.692** | 29.11 | 0.0099 |
| holdout（机制留出） | 0.594 | 0.482 | **0.592** | 32.70（fixed 35.01、LS 34.11） | 0.5259 |

- 实现：7 维特征（d0_px、δ1(k=5)、δ2(k=10)、d_after、零响应标志×2、δ2/(2δ1)）；MLP 7→32→32→4（<3k 参数）输出 log 增益修正（tanh ±0.7）+ delay/nonlin/boundary 辅助 logits；训练 loss 0.317→0.044（200ep，Adam 1e-3）。
- **验收与结论**：holdout 学习型 0.592 < fixed 0.594 < max+0.02=0.614 → 未通过；base 学习型反而从 100% 降到 69.2%（修正噪声）；holdout 总键 32.7 略少但 gain 误差中位 0.526 差 → **学习没有提供超越简单固定探测的机制自适应价值**；按预注册**不跑 GIMP live**，学习型探测路线停止（不调参/不加网络/不做 RL/蒸馏）；保留 M660 非学习 template_match+LS live **19/20=0.95** 为最好结果；学习策略最佳仍 five_12345 live 37/60=0.617；0 采集；GIMP 留出零训练/零调参；不宣称 H' 已解。证据：`M662_RESULTS.md`、`m662_learned_probe_policy.json`。

### 6.3.36 M664 Florence DaViT 视觉塔微调验收失败 + H' 全部学习路线关闭最终边界：非学习 M660 19/20=0.95 最佳；学习 five_12345 37/60=0.617；10¹⁰ 未测

> 日期：2026-12-27；0 采集；用户授权放开执行 M664（1 次训练 18.23 分钟；总墙钟 20.8 分钟）；GIMP 留出仅离线评估不调参。

| 数据集（n） | 视觉 MAE px | 视觉 max px | ≤1 键率 | clamp MAE |
|---|---:|---:|---:|---:|
| synthetic base 2000 | 10.176 | 32.413 | 0.00 | 13.82 |
| synthetic holdout 600 | 88.457 | 301.918 | 0.00 | 14.43 |
| GIMP seed60（20） | 2.849 | 5.243 | 0.00 | 11.40 |
| GIMP seed61（20） | 3.070 | 5.483 | 0.00 | 12.70 |
| GIMP seed62（20） | 3.468 | 5.325 | 0.00 | 13.00 |

- M664：Florence-2-base DaViT 视觉塔 90.4M 全解冻 + 池化差分流头（总参数 93.5M <10⁸）；输入 256×192；2521 对（合成 base 2000 + 训练域 521，无 GIMP）；Batch8、lr1e-5、6ep；MSE px 59.97→59.80 几乎不降（≈预测 0 常量方差）；flip TTA 评估如上；验收阈值（holdout ≤0.25px、GIMP ≤0.15px/≤1 键 ≥0.70）全面未过 → **停止预训练微调路线**（全局 token 池化丢亚像素几何、lr/轮次/数据规模不足；不后验调参）。
- **全部学习路线关闭汇总**：端到端 five_12345 两轮 live 37/60=0.617（离线 0.263–0.374 px/平均 ≤1 键 0.433）为学习最佳；M643/M652 加权损失负、M653 扩增无加权崩溃、M636 平移 TTA 混合、M638 鲁棒聚合负、M644 训练域增益校正负、M657 Florence 冻结特征负、M659 合成紧凑可微对准网络验收失败、M662 学习型探测 MLP 验收失败、M664 Florence 视觉塔微调验收失败。
- **非学习新上界**：M660 template_match 视觉（匹配分 0.97–0.999）+ k=5/10 探测 + LS 在线系统辨识闭环 GIMP live **19/20=0.95**（≤0.5 键 19/20、审计中位 1/max 7 px、总键 304、484.8s；task14 视觉离群+`red_not_detected`）——超过 M565 手工 18/20=0.90 与所有学习策略。
- **最终诚实边界**：在 10⁸ 内、离线、GIMP 留出零训练/零调参条件下，学习策略最佳 five_12345 live 0.617 未达 M565 0.90 与非学习 M660 0.95；开放 GUI 打平 10¹⁰ 未验证（无 10¹⁰ 权重、10¹⁰ 未测）；剩余方向：Qwen3-VL-8B-Instruct 4-bit 教师/蒸馏（未测此任务）、新任务族/外观多样性重构、或如实记录边界；待命（不再自动启动未授权训练/采集/推理）。证据：`M664_RESULTS.md`、`m664_florence_finetune_align.json`、`M660_RESULTS.md`、`M660_RESULTS.md`。

### 6.3.37 C1 跨规格巩固（M669+M670）：10⁸ 学习视觉 + 通用在线 LS 反馈 60 任务 live 59/60=0.983 ≤1 键、独立审计 ≤1px 58/60=0.967

> 日期：2026-12-28；0 训练/0 采集/0 调参；GIMP 留出仅评估；模型 five_12345 flip-TTA（seed1–5，5×13,699,585=68,497,925 <10⁸；仅非 GIMP 训练域 Inkscape/Scribus/Blender 数据训练），控制器为 M660 通用在线 LS 系统辨识闭环（探测 k=5/10、LS 增益、最多 3 轮、clamp ±30，冻结无调参）。

| 规格集（n） | ≤1 键 | ≤0.5 键 | 审计 median / max px | 审计 ≤1px | 总键 |
|---|---:|---:|---:|---:|---:|
| M669 seed60（20） | 20/20 = 1.00 | 14/20 = 0.70 | 1.0 / 1.0 | 20/20 | 272 |
| M670 seed61（20） | 20/20 = 1.00 | 11/20 = 0.55 | 1.0 / 2.0 | 19/20 | 308 |
| M670 seed62（20） | 19/20 = 0.95 | 13/20 = 0.65 | 0.0 / 19.0 | 19/20 | 411 |
| **合计（60）** | **59/60 = 0.9833** | **38/60 = 0.6333** | **0.0 / 19.0** | **58/60 = 0.9667** | **991** |

- 总计 1499.5s（两轮 live），无残留进程，QGIS canonical ok；审计误差 0 像素 33/60。
- **对照**：M565 手工 18/20=0.90（单套）；M660 非学习 template_match+LS 19/20=0.95（seed60）；five_12345 纯学习两轮（无在线 ID 反馈）37/60=0.617；本系统 10⁸ 学习视觉 + 通用反馈 **59/60=0.983**（三套独立规格）。
- **失败模式（2/60）**：seed62 task11 移动后学习视觉预测读数卡滞（d_after 恒 2.1）→ LS 增益坍缩（0.0256→0.0040）→ 累计 77 键过冲，最终预测 d=-3.4341 失败、独立审计 19.0px；seed61 task18 自测 |d_final|=0.2083≤g_hat=0.21482 计成功但独立审计 2.0px（略超 1px）。未后验调参/未挑任务。
- **Claim / evidence 矩阵**：①参数量 68,497,925 <10⁸ ✓；②输入仅截图（current screenshot + target_template RGB，392×248）✓；③通用环境反馈（方向键 + 截图 + 探测/LS 在线增益辨识，无 app 特定规则）✓；④跨应用混合训练（非 GIMP 训练域采集）✓；⑤leave-one-app-out GIMP 留出、eval-only、零训练/零调参 ✓；⑥离线本地权重/无网络 ✓；⑦vs M565 0.90：0.983 > 0.90 ✓。
- **诚实边界**：(a) 学习成分为视觉预测器；闭环控制器是解析在线 LS（非学习），10⁸ 计数仅为学习视觉参数；(b) GIMP 为唯一留出 app，任务族为同族水平位移任务；(c) **10¹⁰ 通用模型对比未做**——本地无 10¹⁰ 权重、离线网络不可用（仅缓存 Qwen3-VL-8B 与 Florence-2-base，两教师探针均非有效/未用于本结果）；(d) “成本 1/100”无 10¹⁰ 同协议实测对照，不宣称；(e) 不宣称开放 GUI 打平 10¹⁰ 或 H' 全部已解。C1（可测试的 10⁸ 学习策略+反馈目标）达成并跨规格巩固；10¹⁰ 对比为不可测阻塞。证据：`M669_RESULTS.md`、`M670_RESULTS.md`、`m669_learned_vision_m660_online_live.json`、`m670_cross_spec_live.json`。

## 7. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | 首版：收口 M218–M248（M5-1 至 M5-7 与语义边界/仪器更正） |
| 2026-12-17 | v1.1 | M252 更新：加入 M250（Notepad 3 菜单顺序 6/6 strong）与 M251（Notepad 新建标签页 3/3 strong + 跨进程会话恢复边界）；更新复现/边界索引至 M251 |
| 2026-12-17 | v1.2 | M254 更新：加入 M253 Notepad `关闭选项卡` 0/3 fail 负结果/会话标签累积边界（M5-9）；更新 claim 边界/复现/索引至 M253 |
| 2026-12-17 | v1.3 | M258 更新：加入 M255（0/3 检测/wiring 问题）、M256（blocking-instrument 页面设置为内嵌模态）、M257（修正后 3/3 strong）证据链（M5-10）；更新仪器更正/边界/复现/索引至 M257 |
| 2026-12-17 | v1.4 | M260 更新：加入 M259（MenuItem-only UIA+bridge 观测：5/5 strong、活跃中位 90.99ms、28.11× vs screenshot-only 未达 1/100、922.7× vs candidate teacher、覆盖 10/10、bridge 62.9ms 瓶颈）M5-11；更新成本边界/复现/索引至 M259 |
| 2026-12-17 | v1.5 | M262 更新：M5-11 更新为 M261（无 bridge UIA MenuItem 观测：5/5 strong、活跃中位 30.26ms、84.52× vs screenshot-only 仍未达 1/100、2,774.4× vs candidate teacher、覆盖 10/10、剩余 step3 52.94ms）；更新成本边界/复现/索引至 M261 |
| 2026-12-17 | v1.6 | M265 更新：加入 M263（step3 Button-only 4/5 fail/helper 误判，22.56ms/113.4×）与 M264（修正 dialog_h 关闭判据后 5/5 strong、活跃中位 25.25ms、101.29× vs screenshot-only 首次达 1/100 活跃步阈值、3,324.9× vs teacher、覆盖 15/15、helper 本轮空）；更新成本口径边界/小样本 caveat/复现/索引至 M264 |
| 2026-12-18 | v1.7 | M267 更新：加入 M266（M264 协议 3× 重复 15/15 成功/恢复、覆盖 45/45、0 fallback/helper；45 步中位 26.91ms=95.04× vs screenshot-only，per-repeat 26.76/27.42/29.53ms，按预注册 partial，未稳定复现 1/100）；更新 M5-11/成本边界（M264 101.29× 单次边缘，M266 复现未稳过；近 1/100）/复现/索引至 M266 |
| 2026-12-18 | v1.8 | M269 更新：加入 M268（step1 菜单栏缓存 14 项 17.05ms、step1 active 0.95ms；15/15 成功/覆盖 45/45；总体 45 步中位 28.15ms=90.85× partial；per-repeat 24.82/19.92/29.66；step2/3 31.91/31.61 主导）；更新系列结论（1/100 未稳定复现，约 90–101×）、成本边界/复现/索引至 M268 |
| 2026-12-18 | v1.9 | M272 更新：加入 M270（5 新任务 fail 1/5：3 对话框仅 `关闭`、Plugins 瞬态 Fetching repositories；step1/2 5/5、恢复 5/5）与 M271（4 新任务 + 本地化 `{取消,关闭}` 发现后 4/4 strong、覆盖 12/12、活跃中位 25.31ms=101.05× 单次边缘、3,317× vs teacher）M5-12；更新泛化边界/复现/索引至 M271 |
| 2026-12-18 | v1.10 | M274 更新：加入 M273（事件驱动等待：5/5 strong、task_seconds 中位 7.32s vs 10.1–10.4s、settle_wait 0.61s、close_wait 0.0s、覆盖 15/15、活跃 26.78ms 诊断、剩余固定等待/非实时边界）M5-13；更新复现/索引至 M273 |
| 2026-12-18 | v1.11 | M276 更新：加入 M275（4 新任务 + 本地化关闭发现 + 事件轮询组合：4/4 strong、task_seconds 中位 6.70s vs M271 10.12–10.23s、settle 0.0s/close 0.0s、覆盖 12/12、0 fallback/helper、活跃 19.87ms 仅诊断）M5-14；更新口径/边界/复现/索引至 M275 |
| 2026-12-18 | v1.12 | M278 更新：加入 M277（M275 协议 3× 重复 12/12 strong、覆盖 36/36、0 fallback/helper、task_seconds 中位 6.68s、逐 repeat 6.71/6.66/6.67、settle/close 0.0s、诊断活跃 22.27ms）；更新 M5-14/端到端稳定复现/边界/复现/索引至 M277 |
| 2026-12-18 | v1.13 | M280 更新：M5-14 加入 M279 统一 9 任务（原 5 + 新 4）9/9 strong、覆盖 27/27、0 fallback/helper、task_seconds 中位 7.12s（6.95–7.90）、settle/close 0.0s、关闭按钮 6×取消 + 3×关闭、诊断活跃 30.74ms；更新边界/复现/索引至 M279 |
| 2026-12-18 | v1.14 | M282 更新：加入 M281 动作中断/恢复试点（负/未完成边界：2/3 Esc ~102.7ms 恢复，trial3 无新窗 4.08s+dd_end=1→中止，不作 5/5/strong 主张）M5-15；更新口径/边界 item 8/复现/索引至 M281 |
| 2026-12-18 | v1.15 | M284 更新：加入 M283 5 稳定任务中断重试（fail 3/5：trial1–3 Esc 101.7ms 恢复，trial4/5 4s 无新窗，restored 5/5、覆盖 10/10；QGIS 最大化 base_pool290/dd1 环境差异），更新 M5-15/item8/复现/索引至 M283 |
| 2026-12-18 | v1.16 | M286 更新：加入 M285 fresh QGIS（pid10408/base_pool238/dd0）+ 双检测第 3 次中断 fail 3/5（trial1–3 Esc 102.34/103.51/103.52ms 恢复；trial4/5 visible+UIA 4.06s 无窗；restored 5/5、覆盖 10/10）；连续 3 次失败→按 §5 停止中断路线并记 blocker；更新 M5-15/item8/复现/索引至 M285 |
| 2026-12-18 | v1.17 | M288 更新：加入 M287 fresh QGIS checkable 复测（3 actions ×2=6/6 strong；Map Tips True→False→True、Unplaced/Filter False→True→False；restored 6/6、top1 精确、0 错误点击；像素残余 caveat），更新 M5-5/口径/边界 item9/复现/索引至 M287 |
| 2026-12-18 | v1.18 | M290 更新：加入 M289 fresh QGIS 两步动作顺序序列 `[A,A,B,B]` 3 pairs×2=6/6 strong（24/24 步 checked、restored 6/6、recovery 0、final symdiff 0、final pd 0–0.0547、trial_seconds 8.22–8.34）；更新 M5-5/口径/边界 item9/复现/索引至 M289 |
| 2026-12-18 | v1.19 | M292 更新：加入 M291 3× 重复（3 pairs×6=18 trials/72 步）18/18 strong（72/72 步 checked、restored 18/18、recovery 0、final symdiff 0、final pd 0.0003–0.0556、trial_seconds 7.72–7.86）；更新 M5-5/口径/边界 item9/复现/索引至 M291 |
| 2026-12-18 | v1.20 | M294 更新：加入 M293 三动作正/反向序列 fail 4/6（反向 3/3、正向 1/3；trial2/3 MapTips clicked 但 checked 未翻转；restored 6/6、final pd 0.0004–0.1769、final symdiff 0/1）负结果/边界；更新 M5-5/口径/边界 item9/复现/索引至 M293 |
| 2026-12-18 | v1.21 | M296 更新：加入 M295 事件轮询 checked 两步序列 6/6 strong（24/24 步、restored 6/6、recovery 0、final symdiff 0、final pd 0.0001–0.0063；trial_seconds 中位 4.29s vs M289 8.22–8.34s、step wait 中位 54.47ms）；更新 M5-5/口径/边界 item9/复现/索引至 M295 |
| 2026-12-18 | v1.22 | M298 更新：加入 M297 事件轮询两步序列 3× 重复 18/18 strong（72/72 步 checked、restored 18/18、recovery 0、final symdiff 0、final pd 0.0003–0.0543；trial_seconds 中位 3.85s [3.70–4.12]、step wait 中位 61.11ms）；更新 M5-5/口径/边界 item9/复现/索引至 M297 |
| 2026-12-18 | v1.23 | M300 更新：加入 M299 Temporal Controller 事件轮询两步序列 6/6 strong（2 pairs×3：Temporal→MapTips/Temporal→Unplaced；24/24 步 checked、restored 6/6、recovery 0、trial_seconds 中位 3.94s、step_wait 60.18ms、final pd 0.0014–0.0908、symdiff 0/1）；更新 M5-5/口径/边界 item9/复现/索引至 M299 |
| 2026-12-18 | v1.24 | M302 更新：加入 M301 Temporal Controller 事件轮询两步序列 3× 重复 12/12 strong（48/48 步 checked、restored 12/12、recovery 0、trial_seconds 中位 3.92s [3.83–3.97]、step_wait 61.81ms、final pd 0.0005–0.0906、symdiff 0/1）；更新 M5-5/口径/边界 item9/复现/索引至 M301 |
| 2026-12-18 | v1.25 | M304 更新：加入 M303 三动作正/反向序列改事件轮询 checked 后 6/6 strong（36/36 步、restored 6/6、recovery 0、trial_seconds 中位 6.03s、step_wait 60.73ms、final pd 0.0016–0.0437、symdiff 0/1；对比 M293 fail 4/6）；更新 M5-5/口径/边界 item9/复现/索引至 M303 |
| 2026-12-18 | v1.26 | M306 更新：加入 M305 三动作事件轮询序列 3× 重复 12/12 strong（72/72 步、restored 12/12、recovery 0、trial_seconds 中位 5.66s、step_wait 62.26ms、final pd 0.0001–0.0428、symdiff 0/1）；更新 M5-5/口径/边界 item9/复现/索引至 M305 |
| 2026-12-18 | v1.27 | M308 更新：加入 M307 Temporal Controller 三动作正/反向事件轮询序列 4/4 strong（24/24 步、restored 4/4、recovery 0、trial_seconds 中位 5.17s、step_wait 59.49ms、final symdiff 0、final pd 0.0005–0.1764）；更新 M5-5/口径/边界 item9/复现/索引至 M307 |
| 2026-12-18 | v1.28 | M310 更新：加入 M309 Temporal 三动作事件轮询 3× 重复 12/12 strong（72/72 步、restored 12/12、recovery 0、trial_seconds 中位 5.16s、step_wait 58.45ms、final symdiff 全 0；trial9 final pd 13.097 动画/像素残余边界）；更新 M5-5/口径/边界 item9/复现/索引至 M309 |
| 2026-12-18 | v1.29 | M312 更新：加入 M311 只读诊断（Temporal 关闭像素残差 animation-timing 2/2：+0.05/0.2s pd≈0.17 → +0.5s 起 0.0015–0.0051；open pd 13.57；checked/sym 恢复），修订 M309 trial9 13.097 caveat 为关闭动画过渡帧；更新 M5-5/口径/边界 item9/复现/索引至 M311 |
| 2026-12-19 | v1.30 | M314 更新：加入 M313 0.7s settle 序列 partial（4/4 步/restored、recovery 0、final symdiff 全 0；final pd 0.0058/0.2831/0.0016/0.1696，2/4 >0.05；trial_seconds 中位 7.28s、step_wait 63.12ms；0.7s 消除 13 级动画残差但小残差仍存）；修订 M311/M309 像素 caveat 适用范围；更新 M5-5/口径/边界 item9/复现/索引至 M313 |
| 2026-12-19 | v1.31 | M316 更新：加入 M315 2.0s settle 序列 partial（4/4 步/restored、final symdiff 0；final pd 0.0538/0.1582/0.0081/0.0004，2/4 >0.05、max 0.1582；trial_seconds 中位 7.79s、step_wait 66.26ms）；记录 settle 延长路线连续 2 次 partial 按 §5 停止/blocker，放弃像素严格归零主张；更新 M5-5/口径/边界 item9/复现/索引至 M315 |
| 2026-12-19 | v1.32 | M318 更新：加入 M317 残差定位诊断 dispersed（mean_abs 0.0529、1693 px >10 / 1691 >25、bbox 705×1347、质心 (1301,700)、动作矩形内 0%、restored/symdiff 0）；记录残差位于画布/面板区域、来源未定位；更新 M5-5/口径/边界 item9/复现/索引至 M317 |
| 2026-12-19 | v1.33 | M320 更新：加入 M319 Notepad fresh-process 菜单→页面设置→Esc 复测 3/3 strong（UIA +36、Esc 1、UIA 0/0、pd_restore 0.0011–0.0029、cleanup 3/3、trial_seconds 中位 8.04s；复现 M257）；更新 M5-10/边界/复现/索引至 M319 |
| 2026-12-19 | v1.34 | M322 更新：加入 M321 Notepad `编辑→转到` 对话框部分成功（3/3 出现 UIA +12、Esc 0/3 恢复 UIA 12/0 pd≈23.65、安全取消按钮 3/3 恢复 UIA 0/0 pd 0.0001–0.0014、cleanup 3/3；Esc 恢复不普适）；更新 M5-10/边界/复现/索引至 M321 |
| 2026-12-19 | v1.35 | M324 更新：加入 M323 checkable 三动作序列活跃步成本负结果（18/18 步、restored 3/3；活跃中位 258.26ms = obs 249.52 + score 7.50 = 9.90× vs screenshot-only → fail；UIA 全池观测 ~250ms 瓶颈）；收紧成本边界（90–101×/1/100 仅限 M259–M268 特定观测优化配置，不能外推一般 checkable 序列）；更新 M5-11/边界 item3/复现/索引至 M323 |
| 2026-12-19 | v1.36 | M326 更新：加入 M325 `capture_uia` 分类型耗时诊断 spread（Button 44.77ms/28.29%、TreeItem 30.66/19.38%、CheckBox 22.65/14.11%，Top2 47.67%，Top3 61.78%；分项和 159.06ms、整池 172.44ms vs M323 序列内 249.52ms；无单一类型主导）；更新 M5-11/边界 item3/复现/索引至 M325 |
| 2026-12-19 | v1.37 | M328 更新：加入 M327 类型受限 UIA 观测（Button+CheckBox）checkable 三动作序列 strong（18/18 步、restored 3/3；active 中位 85.89ms = obs 81.72 + score 4.42；29.78× vs screenshot-only 仍未达 80–100×/1/100；vs M323 258.26ms 约 −67%）；更新 M5-11/边界 item3/复现/索引至 M327 |
| 2026-12-19 | v1.38 | M330 更新：加入 M329 受限池 API 拆分诊断 enumeration-dominant（枚举 55.31ms/55.67%、window_text 26.03、rectangle 10.34、is_enabled 7.58、dedupe 0.10；分项和 99.36ms；池 71 Button+30 CheckBox → 91 保留/71 enabled；跳过 is_enabled 仅省 ~7.6%；参照 108.81ms vs M327 obs 81.72ms 差未定位）；更新 M5-11/边界 item3/复现/索引至 M329 |
| 2026-12-21 | v1.49 | §6.1 M5-V2 追加 M400 第二非地图类别 Scribus DTP 链路探针 probe-ok（UIA 按钮 rect 点击关闭 `警告` 模态；主窗渲染 std 32.09/1505 色；SLA 23 页/22 对象可解析；无残留；QGIS canonical；像素动作→SLA 未确认，下一步 M401 置前重测）；0 训练/0 采集 |
| 2026-12-21 | v1.50 | §6.1 M5-V2 追加 M401 Scribus 像素动作→SLA 外部校验 link-ok（三模态 `警告`确定/`替换字体`确认(O)/字体提示确定；白页 bbox 653×981 aspect 0.666；点击页 0 对象中心+Right×5+Ctrl+S → SLA XPOS 589.6008→594.6008 +5.0 pt = 1.0 pt/键；sha 变化；无残留；QGIS canonical）；0 训练/0 采集 |
| 2026-12-21 | v1.51 | §6.1 M5-V2 追加 M402 Scribus 任务族标定 calib-ok（d∈{1,3,6,10} 全部精确 dx==d×1.0 pt；d=1 选中校验 Right1 +1.0→Left1 回起点；白页 bbox 653×981 加载 0.14–0.16s；无残留；QGIS canonical）；0 训练/0 采集 |
| 2026-12-21 | v1.52 | §6.1 M5-V2 追加 M403 Scribus 最小单红矩形任务文档+端到端像素链路 probe-ok（headless Scribus Scripter 生成 1 页 1 红矩形 SLA；无模态加载 0.14s；红域 area 48,060；点击红域中心+Right×5+Ctrl+S → SLA 页内 x 60→65 +5.0 pt；无残留；QGIS canonical）；0 训练/0 采集 |
| 2026-12-21 | v1.53 | §6.1 M5-V2 追加 M404 Scribus 像素任务 v1 采集 collected-ok 30/30（30 tasks seed12、46 步/46 张 392×248 唯一 PNG、dx 全部精确 == dose×1.0 pt、labels 0、选中 30/30 首次、无残留、QGIS canonical；attempt1 partial 29/30 red_not_detected 修复后重跑）；2 次采集/0 训练 |
| 2026-12-21 | v1.54 | §6.1 M5-V2 追加 M405 Scribus 像素策略 v1 离线训练 learnable（551 训练对/157 留出对/10 截图；x MAE 0.1479 pt、dose exact 1.0、near_target_exact 1.0、no_op 1.0/1.0；GPU 73.23s 计 1.2 分钟；0 采集） |
| 2026-12-21 | v1.55 | §6.1 M5-V2 追加 M406 Scribus 策略 v1 live 像素-only 评测 strong 10/10（10 新任务 seed13；14 步；err 0–1；选中 10/10 首次；无残留；QGIS canonical；attempt1 fail 9/10 修复后重跑）；0 训练/0 采集 |
| 2026-12-21 | v1.56 | §6.1 M5-V2 追加 M407 Scribus 策略 v1 near-target/小偏移 live strong 10/10（seed14，距离 3–8 pt；全部 1 步、总 10 步、err 全 0.0；红域 10/10；选中 10/10 首次；无残留；QGIS canonical）；M406+M407 合计 20/20；0 训练/0 采集 |
| 2026-12-21 | v1.57 | §6.1 M5-V2 追加 M408 Scribus 策略 v1 混合偏移 live 复现 strong 10/10（seed15，距离 2–24 pt；12 步；err 0–1；选中 10/10 首次；无残留；QGIS canonical）；Scribus 三次独立 live 合计 30/30；双非地图类别 live 合计 60/60；0 训练/0 采集 |
| 2026-12-21 | v1.58 | §6.1 M5-V2 追加 M409 第三非地图类别候选 Blender 3D 链路探针 probe-ok（draw.io 未安装转 Blender 5.3；品红 ProbeCube 检测 area 8,888；点击中心+G X 5 Enter+Ctrl+S → headless location.x 0→5.0；无残留；QGIS canonical）；0 训练/0 采集 |
| 2026-12-21 | v1.59 | §6.1 M5-V2 追加 M410 Blender 3D 任务族标定 calib-ok（d∈{1,3,6,10} 全部精确 dx=+1/+3/+6/+10；d=1 选中校验 G X -1 Enter 回 0.0；品红 area 8,888；无残留；QGIS canonical；0 训练/0 采集） |
| 2026-12-21 | v1.60 | §6.1 M5-V2 追加 M411 Blender 3D 像素任务 v1 采集 collected-ok 30/30（30 tasks seed16、32 步/32 张 392×248 唯一 PNG、dx 全部精确 == dose、labels 0、reset/品红/选中 30/30、无残留、QGIS canonical；1 次采集/0 训练） |
| 2026-12-21 | v1.61 | §6.1 M5-V2 追加 M412 Blender 像素策略 v1 离线训练 learnable（298 训练对/68 留出对/6 截图；x MAE 0.0013 单位、dose exact 1.0、near_target_exact 1.0、no_op 1.0/1.0；GPU 39.94s 计 0.7 分钟；0 采集） |
| 2026-12-21 | v1.62 | §6.1 M5-V2 追加 M413 Blender 策略 v1 live 像素-only 评测 strong 10/10（seed17，12 步、err 全 0.0；品红 10/10；选中 10/10；无残留；QGIS canonical）；三非地图类别 live 合计 70/70；0 训练/0 采集 |
| 2026-12-21 | v1.63 | §6.1 M5-V2 追加 M414 Blender 策略 v1 live 复现 strong 10/10（seed18，11 步、err 全 0.0；品红 10/10；选中 10/10；无残留；QGIS canonical）；Blender 两次独立 live 20/20；三非地图类别 live 合计 80/80；0 训练/0 采集 |
| 2026-12-21 | v1.64 | §6.1 M5-V2 追加 M415 Blender 策略 v1 near-target/小偏移 live strong 10/10（seed19，距离 1–5；11 步、err 全 0.0；品红 10/10；选中 10/10；无残留；QGIS canonical）；Blender 三次独立 live 30/30；三非地图类别 live 合计 90/90（113 步）；0 训练/0 采集 |
| 2026-12-21 | v1.65 | §6.1 M5-V2 追加 M416 三类别 127k 像素策略本地推理成本 measurement-ok（GPU batch1 median 0.39–0.49 ms、CPU 0.83–1.06 ms；vs 8B slow-arm 19,089 ms 快 18,000–49,000×；参数量比 1/62,988；仅模型前向条件说明）；0 训练/0 采集 |
| 2026-12-21 | v1.66 | M417 整合收口：新增 M5-16 三非地图类别 live 90/90（113 步）+ M416 推理成本行；§4 边界第 10 条（三类别任务/成本/基线边界）；状态 M5_V_main 更新为 achieved_three_non_map_categories_live_90_of_90_pixel_policies；0 训练/0 采集 |
| 2026-12-21 | v1.67 | §6.1 M5-V2 追加 M418 第四非地图类别候选 GIMP 3 光栅编辑链路探针 probe-ok（headless GIMP Python 生成 XCF；红域 area 21,004；像素点击 Move 工具图标 (32,103)+拖拽+60px+Ctrl+S → offsets x 60→115 Δ+55；无残留；QGIS canonical 精确核验）；0 训练/0 采集 |
| 2026-12-21 | v1.68 | §6.1 M5-V2 追加 M419 GIMP 3 任务族标定 calib-ok（d∈{1,3,6,10} 全部精确 dx=+1/+3/+6/+10 px；d=1 选中校验 Left×1 回 60.0；红域 21,004；无残留；QGIS canonical 精确核验；0 训练/0 采集） |
| 2026-12-21 | v1.69 | §6.1 M5-V2 追加 M420 GIMP 3 像素任务 v1 采集 collected-ok 30/30（30 tasks seed20、46 步/46 张 392×248 唯一 PNG、dx 全部精确 == dose、final err 全 0.0、labels 0、reset/红域/选中 30/30、无残留、QGIS canonical；1 次采集/0 训练） |
| 2026-12-21 | v1.70 | §6.1 M5-V2 追加 M421 GIMP 像素策略 v1 离线训练 learnable（551 训练对/157 留出对/10 截图；x MAE 0.3002 px、dose exact 0.879、near_target_exact 0.8028、no_op 1.0/0.8；8/10 截图全对、2/10 弱；GPU 73.37s 计 1.2 分钟；0 采集） |
| 2026-12-21 | v1.71 | §6.1 M5-V2 追加 M422 GIMP 策略 v1 live 像素-only 评测 strong 10/10（seed21，17 步、err 0–1；红域 10/10；选中 10/10；无残留；QGIS canonical）；四非地图类别 live 合计 100/100；0 训练/0 采集 |
| 2026-12-21 | v1.72 | §6.1 M5-V2 追加 M423 GIMP 策略 v1 live 复现 strong 10/10（seed22，15 步、err 0–1；红域 10/10；选中 10/10；无残留；QGIS canonical）；GIMP 两次独立 live 20/20；四非地图类别 live 合计 110/110（145 步）；0 训练/0 采集 |
| 2026-12-21 | v1.73 | §6.1 M5-V2 追加 M424 GIMP 策略 v1 near-target/小偏移 live strong 10/10（seed23，距离 1–5；5×0 步容差内 + 5×1 步精确；err 0–1；红域 10/10；选中 10/10；无残留；QGIS canonical）；GIMP 三次独立 live 30/30；四非地图类别 live 合计 120/120（150 步）；0 训练/0 采集 |
| 2026-12-21 | v1.74 | M425 整合收口：M5-16 更新为四非地图类别 live 120/120（150 步，含 GIMP 30/30 与 M416 成本说明）；§4 边界第 10 条更新为四类别（容差/GIMP near 0 步/成本仅三类别测量/GIMP 2/10 弱截图）；状态 M5_V_main 更新为 achieved_four_non_map_categories_live_120_of_120_pixel_policies；0 训练/0 采集 |
| 2026-12-21 | v1.75 | §6.1 M5-V2 追加 M426 跨类别零样本泛化探针 measurement-ok（within 归一化 x MAE 0.0001/dose exact 1.0 vs cross 1.6155/0.1458；策略类别专用、无零样本跨类别迁移；0 训练/0 采集） |
| 2026-12-21 | v1.76 | M427 收口：§4 新增第 11 条 M5-V 跨类别边界（M426 4×4 矩阵 within 0.0001/1.0 vs cross 1.6155/0.1458；类别专用、无零样本跨类别迁移；within 训练截图 caveat）；0 训练/0 采集 |
| 2026-12-21 | v1.77 | §6.1 M5-V2 追加 M428 第五非地图类别候选 KiCad 10 pcbnew 链路探针 probe-ok（headless pcbnew Python .kicad_pcb；红 pad area 2,941；选择菜单选 footprint + M 移动 +80px + Ctrl+S → footprint at 60→81mm Δ+21mm；无残留；QGIS canonical 精确核验）；0 训练/0 采集 |
| 2026-12-21 | v1.78 | §6.1 M5-V2 追加 M429 KiCad 10 pcbnew 任务族标定 calib-ok（Δpx 20/40/80 → footprint dx +5.0/+10.5/+21.0mm ≈0.2625 mm/px；选择校验回 60.0mm；红 pad 过滤 + Esc/Home；无残留；QGIS canonical 精确核验；0 训练/0 采集；尚未建数据/策略/live） |
| 2026-12-21 | v1.79 | M430 收口：新增 M5-17 行（KiCad 10 第五候选 probe-ok + calib-ok，Δpx 20/40/80 → dx +5.0/+10.5/+21.0mm ≈0.2625 mm/px，选择校验回 60.0mm；明确连续像素移动非离散键、尚未建数据/策略/live、不宣称第五类别 live）；0 训练/0 采集 |
| 2026-12-21 | v1.80 | §6.1 M5-V2 追加 M433 可选第六候选 FreeCAD 26.3 链路探针 partial/blocker（headless .FCStd 生成成功、GUI 渲染 std 40.21/2337 色、首启对话框 Esc 关闭；点击中心+Right×5+Ctrl+S 与拖拽 +60px+Ctrl+S 均未改变 Document.xml Placement Px 0→0；无残留；QGIS canonical 精确；0 训练/0 采集） |
| 2026-12-21 | v1.81 | M434 收口：新增 M5-18 行（FreeCAD 26.3 第六候选探针 partial/blocker：headless .FCStd + GUI 渲染 std 40.21/2337 色，但点击/方向键/拖拽均未改变 Document.xml Placement Px 0→0；无简单像素移动链路；未建数据/策略/live、不宣称第六类别）；0 训练/0 采集 |
| 2026-12-21 | v1.82 | §6.1 M5-V2 追加 M437 四类别批量训练消融 437-ok（single vs dual × Inkscape/Scribus/Blender/GIMP，8 次训练 GPU 631.51s=10.53 分钟；single 3/4 占优，GIMP dual near 0.8873/no_op 0.9 vs single 0.8451/0.8 但 single x MAE 0.2292/hit1 1.0 更好；0 采集） |
| 2026-12-21 | v1.83 | §6.1 M5-V2 追加 M438 四类别 single-head 多 seed 复现 438-ok（seed1/2 8 次训练 GPU 534.43s=8.91 分钟；Scribus 0.180±0.004 pt exact 0.998±0.003 near 1.0；Blender 0.0008±0.0002 exact 1.0；GIMP 0.2235±0.0289 exact 0.909±0.023 near 0.850±0.040；Inkscape 2.946±0.550 exact 0.700±0.089 near 0.625±0.102；0 采集） |
| 2026-12-22 | v1.84 | §6.1 M5-V2 追加 M439 四类别目标扩展消融 439-ok（expanded orig+old+near vs orig-only，8 次训练 GPU 287.20s=4.79 分钟；expanded 4/4 类别全面占优：x MAE 2.4856 vs 4.273 / 0.1606 vs 0.9012 / 0.0012 vs 0.172 / 0.1534 vs 1.2137；near 全面更高；0 采集） |
| 2026-12-22 | v1.85 | §6.1 M5-V2 追加 M440 四类别轮数消融 440-ok（200 vs 800 epochs，8 次训练 GPU 668.98s=11.15 分钟；400 基线对 Scribus/GIMP 最优，Inkscape 200 epochs 2.3788/0.7132 最优且 42s，Blender 200 已 exact/near 1.0；0 采集） |
| 2026-12-22 | v1.86 | §6.1 M5-V2 追加 M441 四类别学习率消融 441-ok（lr 1e-4 vs 1e-3，8 次训练 GPU 534.87s=8.91 分钟；1e-4 普遍更差，3e-4 对 Inkscape/Scribus 最优，1e-3 在 GIMP exact/near/no_op 提升且 Blender x MAE 0.0；0 采集） |
| 2026-12-22 | v1.87 | §6.1 M5-V2 追加 M442 四类别 batch size 消融 442-ok（batch 16 vs 64，8 次训练 GPU 529.86s=8.83 分钟；batch 16 在 Scribus/Blender/GIMP/Inkscape x MAE 最优；batch 64 更快且 Inkscape/GIMP exact/near 最高；0 采集） |
| 2026-12-22 | v1.88 | §6.1 M5-V2 追加 M443 四类别权重衰减消融 443-ok（AdamW wd 0.01 vs 0.1，8 次训练 GPU 535.48s=8.92 分钟；wd 0.1 在 GIMP/Scribus/Blender 最优，wd 0.01 在 Inkscape 2.3700 最优；0 采集） |
| 2026-12-22 | v1.89 | §6.1 M5-V2 追加 M444 四类别 AdamW wd 0.1 多 seed 复现 444-ok（seed1/2 8 次训练 GPU 534.84s=8.91 分钟；GIMP near 0.9014±0.0/exact 0.9384±0.003、Blender 0.0006±0.0002、Inkscape 2.7907±0.3668、Scribus 0.1922±0.0119；GIMP/Blender 优于 Adam，Scribus 略逊；0 采集） |
| 2026-12-22 | v1.90 | §6.1 M5-V2 追加 M445 四类别目标组成消融 445-ok（near-only vs old-only，8 次训练 GPU 270.12s=4.50 分钟；old-only 4/4 优于 near-only，两者均逊于 expanded；old 偏移是 dose 精度主要驱动；0 采集） |
| 2026-12-22 | v1.91 | §6.1 M5-V2 追加 M446 四类别密集偏移扩展 446-ok（expanded vs dense，8 次训练 GPU 797.03s=13.28 分钟；dense 4/4 优于 expanded，Inkscape x MAE 2.0927 最佳、GIMP 0.1911/0.9363/0.9014；dense 训练约 2× 时间；0 采集） |
| 2026-12-22 | v1.92 | §6.1 M5-V2 追加 M447 四类别 dense+AdamW wd 0.1 vs dense+Adam 447-ok（8 次训练 GPU 1059.95s=17.67 分钟；dense+wd01 GIMP 0.1254/1.0/1.0 完美、Scribus 0.1110/1.0/1.0、Inkscape 2.0318、Blender 0.0003；两收益可叠加；0 采集） |
| 2026-12-22 | v1.93 | §6.1 M5-V2 追加 M448 四类别 dense+AdamW wd 0.1 多 seed 448-ok（seed1/2 8 次训练 GPU 1060.05s=17.67 分钟；Inkscape 2.328±0.409、Scribus 0.142±0.031 exact/near 1.0、Blender 0.0005±0.0002、GIMP 0.201±0.057 near 0.934±0.047；综合最佳配方；0 采集） |
| 2026-12-22 | v1.94 | §6.1 M5-V2 追加 M449 四类别 dense+wd01 lr 消融 449-ok（lr 1e-3 vs 3e-4，8 次训练 GPU 1059.48s=17.66 分钟；3e-4 最优 Inkscape 1.9956/Scribus 0.1098，1e-3 最优 GIMP 0.1172/1.0/1.0 完美；0 采集） |
| 2026-12-22 | v1.95 | §6.1 M5-V2 追加 M450 四类别各自最佳配方多 seed 450-ok（seed1/2 8 次训练 GPU 1060.23s=17.67 分钟；GIMP lr1e-3 0.1163±0.0363 exact 0.981 near 0.967；Scribus/Blender 全 exact/near 1.0；Inkscape 2.689±0.565；0 采集） |
| 2026-12-22 | v1.96 | §6.1 M5-V2 追加 M451 四类别最佳配方 batch 消融 451-ok（batch 64 vs 32，8 次训练 GPU 1013.01s=16.88 分钟；batch 32 最优 Inkscape 1.9165/Blender 0.0004；batch 64 更快且 Scribus 0.0931、GIMP exact/near 1.0；0 采集） |
| 2026-12-22 | v1.97 | §6.1 M5-V2 追加 M452 四类别最佳配方轮数消融 452-ok（200 vs 800 epochs，8 次训练 GPU 1326.06s=22.10 分钟；Scribus 200 最佳 0.0982、Blender 200 已 1.0、Inkscape/GIMP 400 最佳；800 无稳定收益；0 采集） |
| 2026-12-22 | v1.98 | §6.1 M5-V2 追加 M453 训练冲刺汇总与验证 453-ok（M437–M452 16 实验 128 次训练；检查点 128/128 清点一致；每类别推荐配方/检查点：Inkscape M451 bs32 1.9165、Scribus M451 bs64 0.0931、Blender M447 0.0003、GIMP M450 s2 0.0714；0 训练/0 采集） |
| 2026-12-22 | v1.99 | §6.1 M5-V2 追加 M454 GIMP 最佳配方检查点（dense+wd01+lr1e-3 seed2）live 10 任务 454-ok（10/10 strong、17 步、0 误差、restored_ok；0 训练/0 采集） |
| 2026-12-22 | v2.00 | §6.1 M5-V2 追加 M455 Scribus 最佳配方检查点（dense+wd01+lr3e-4 bs64）live 10 任务 455-ok（10/10 strong、14 步、0 误差、restored_ok；0 训练/0 采集） |
| 2026-12-22 | v2.01 | §6.1 M5-V2 追加 M456 Blender 最佳配方检查点（dense+wd01）live 10 任务 fail（预注册）：9/10 成功、策略 9/9 选中任务 0 误差 11 步；task2 选区交互失败 selection 9/10→restored_ok=false；QGIS 恢复/无残留通过；下一步 M457 修复选区点击重试 |
| 2026-12-22 | v2.02 | §6.1 M5-V2 追加 M457 Blender 最佳配方检查点 live 重试 457-ok（选区修复后 10/10 strong、12 步、0 误差、restored_ok；0 训练/0 采集） |
| 2026-12-22 | v2.03 | §6.1 M5-V2 追加 M458 Inkscape 最佳配方检查点 live 10 任务 458-ok（10/10 strong、18 步、0–2.0 误差、restored_ok；四类别 best 检查点 live 均 10/10：GIMP M454、Scribus M455、Blender M457、Inkscape M458；0 训练/0 采集） |
| 2026-12-22 | v2.04 | §6.1 M5-V2 追加 M459 最佳配方独立折验证 459-ok（折2 task%5==2 重训 4 次 GPU 527.81s=8.80 分钟；Blender 稳定、Inkscape 折2 更好，Scribus/GIMP 折2 更差→单一折0 偏乐观，改用折间范围 Inkscape 0.53–1.92/Scribus 0.11–0.30/Blender 0.0004–0.0005/GIMP 0.13–0.24；0 采集） |
| 2026-12-22 | v2.05 | §6.1 M5-V2 追加 M460 最终推荐检查点成本复测 measurement-ok（4 类别含 GIMP；GPU batch1 0.379–0.485ms、CPU 0.842–1.102ms；vs 8B 39,334–50,314× GPU、17,328–22,684× CPU；参数 127,009 = 1/62,988 of 8B；模型前向 only；0 训练/0 采集） |
| 2026-12-22 | v2.06 | M461 纠偏后最终综合：新增 §6.2（M437–M460 训练冲刺 116 次/187.9 GPU 分钟；折间范围 Inkscape 0.53–1.92、Scribus 0.09–0.30、Blender 0.0003–0.0005、GIMP 0.07–0.24；best 检查点 live 40/40 strong 61 步；M460 成本 GPU 0.38–0.49ms/CPU 0.84–1.10ms、参数 127,009=1/62,988；边界：单一任务模板/Inkscape 方差/10⁵ 非 10⁸/前向 only/折0 选择偏差；0 训练/0 采集） |
| 2026-12-22 | v2.07 | M462 纠偏主表口径：M5-16 行合并 v1 120/120（150 步）+ best 检查点 40/40（61 步）+ 折间范围（Inkscape 0.53–1.92/Scribus 0.09–0.30/Blender 0.0003–0.0005/GIMP 0.07–0.24）+ M460 最终成本（GPU 0.379–0.485ms/CPU 0.842–1.102ms、参数 127,009=1/62,988；模型前向 only）；边界第 1 条改为 127,009(~10⁵) 口径，第 10 条补 best live/折间/成本/选择偏差；只读文档；0 训练/0 采集 |
| 2026-12-22 | v2.08 | §6.2 追加 M463 Blender 竖直 z 轴任务模板探针 463-probe-ok（G Z 2 → location.z 0→2.0 → G Z −2 → 0.0，x 不变、无残留、QGIS 恢复；墙钟 28s；0 训练/0 采集）；下一步 M464 z 任务数据集采集 |
| 2026-12-22 | v2.09 | §6.2 追加 M464 Blender z 轴第二任务模板数据集 v1 collected-ok（30/30 任务、31 步/31 唯一 392×248 PNG、dz 全精确、QGIS 恢复；1 次采集/0 训练，墙钟 949s）；下一步 M465 z 策略 v1 训练 |
| 2026-12-22 | v2.10 | §6.2 追加 M465 Blender z 轴第二任务模板策略 v1 465-ok（127,009 参数；307 训练对/64 留出对；x MAE 0.0004、dose exact 1.0、hit1 1.0、near 1.0、no_op 1.0/1.0；GPU 40.1s=0.7 分钟；0 采集）；下一步 M466 z 策略 live 10 任务 |
| 2026-12-22 | v2.11 | §6.2 追加 M466 Blender z 轴第二任务模板策略 v1 live 10 任务 466-ok（10/10 strong、11 步、0 误差、restored_ok；M463→M464→M465→M466 闭环；0 训练/0 采集）；下一步 M467 x+z 联合单策略探针 |
| 2026-12-22 | v2.12 | §6.2 追加 M467 Blender x+z 多模板联合单策略 467-ok（127,009 参数；676 训练对；x 留出 0.0018、z 留出 0.0061，exact/hit1/near/no_op 全 1.0；GPU 88.1s；单策略可覆盖两模板；0 采集） |
| 2026-12-22 | v2.13 | §6.2 追加 M468 联合 x+z 单策略 live 验证 468-ok（同一 127,009 参数策略 20/20 strong：x 10/10 12 步 + z 10/10 10 步，0 误差，restored_ok、QGIS 恢复；墙钟 653.7s；0 训练/0 采集）；下一步 M469 多模板收口 |
| 2026-12-22 | v2.14 | M469 多模板结果收口：新增 §6.2.6（M463 probe-ok → M464 collected-ok 30/30 → M465 z 策略离线 0.0004/exact 1.0 → M466 z live 10/10 strong → M467 x+z 联合单策略离线 x 0.0018/z 0.0061 exact/near/no_op 1.0 → M468 联合策略 live 20/20 strong；边界：同应用 Blender、两模板、每模板 10 任务、小样本、非跨应用；只读文档；0 训练/0 采集） |
| 2026-12-22 | v2.15 | §6.2 追加 M470 只读健康检查 partial（QGIS canonical ok、无残留应用进程、预算一致、M454–M469 证据 47/47；仅 unpushed=1 待重试；0 训练/0 采集）；下一步 M471 Blender 旋转/缩放第三任务类型探针 |
| 2026-12-22 | v2.16 | §6.2 追加 M471 Blender 非平移变换（旋转）第三任务类型探针 471-probe-ok（R Z 30° rotation_euler.z 0→0.5236→0，无残留、QGIS 恢复；墙钟 28.5s；0 训练/0 采集）；下一步 M472 旋转数据集采集 |
| 2026-12-22 | v2.17 | §6.2 追加 M472 Blender 旋转（第三任务类型）数据集 v1 collected-ok（attempt1 初始角度缺失 fail→修复 attempt2 成功：30/30 任务、30 步/30 唯一 PNG、deg 全精确、QGIS canonical；1 次采集/0 训练，墙钟 955.8s）；下一步 M473 旋转策略 v1 训练 |
| 2026-12-22 | v2.18 | §6.2 追加 M473 Blender 旋转（第三任务类型）策略 v1 473-ok（训练完成；127,009 参数；345/80 对；x MAE 15.64°、exact 0.5125、hit±1 0.8375、near 0.6333、no_op 0.5/0.5；仅部分 learnable，疑因立方体 90° 对称不可观测；GPU 44.9s；0 采集）；下一步 M474 旋转 live 10 任务 |
| 2026-12-22 | v2.19 | §6.2 追加 M474 旋转策略 v1 live 10 任务 474-ok（actual partial 7/10，半键=严格 7/10、18 步、restored_ok、QGIS 恢复；失败 1 零动作/1 8 步未收敛/1 错向 15°；第三任务类型仅部分可学/可 live；0 训练/0 采集） |
| 2026-12-23 | v2.20 | M475 第三任务类型收口：新增 §6.2.7（M471 probe-ok → M472 collected-ok 30/30 attempt2 → M473 rot 策略离线 x MAE 15.64°/exact 0.5125/hit±1 0.8375/near 0.6333 仅部分 learnable → M474 live 7/10 partial；边界：立方体 90° 对称不可观测假设、仅 30 任务/30 步、15° 粗网格、半键/严格容差同结果；只读文档；0 训练/0 采集） |
| 2026-12-23 | v2.21 | §6.2 追加 M476 只读健康检查 health-ok（QGIS canonical ok、无残留应用进程、unpushed 0、新日预算一致、证据 64/64；0 训练/0 采集）；下一步 M477 旋转对称性破缺（非对称物体）探针 |
| 2026-12-23 | v2.22 | §6.2 追加 M477 旋转对称性破缺探针 477-probe-ok（非对称 ProbeCube + 双蓝子标记；+30° 状态精确符合 cos/sin 并回原；子标记可被单独点击边界；attempt1 partial→attempt2 修复；墙钟 24.7s；0 训练/0 采集）；下一步 M478 非对称旋转 v2 数据集采集 |
| 2026-12-23 | v2.23 | §6.2 追加 M478 旋转 v2 非对称物体数据集 v1 collected-ok（ProbeCube + 双蓝子标记 hide_select；30/30 任务、30 步/30 唯一 PNG、deg 全精确、QGIS 恢复；1 次采集/0 训练，墙钟 958.9s）；下一步 M479 非对称旋转策略训练 |
| 2026-12-23 | v2.24 | §6.2 追加 M479 旋转 v2 非对称策略 v1 479-ok（训练 loss 0.00003 收敛 vs M473 7.06；x MAE 11.40°、exact 0.6951、hit±1 0.8659、near 0.6667、no_op 0.667/0.667；对称性假设部分支持，剩余瓶颈小数据；GPU 47.55s；0 采集）；下一步 M480 非对称旋转 live 10 任务 |
| 2026-12-23 | v2.25 | §6.2 追加 M480 旋转 v2 非对称策略 live 10 任务 480-ok（verdict strong 9/10，半键=严格 9/10、21 步、成功任务 0 误差、restored_ok、QGIS 恢复；对照 M474 原立方体 7/10 partial；失败 task10 8 步 err 150°；0 训练/0 采集）；下一步 M481 收口 |
| 2026-12-23 | v2.26 | M481 旋转 v2 收口：新增 §6.2.8（M477 probe-ok → M478 collected-ok 30/30 hide_select → M479 非对称策略 loss 0.00003 收敛、x MAE 11.40°、exact 0.6951、hit±1 0.8659、near 0.6667、no_op 0.667 → M480 live 9/10 strong 21 步 vs M474 7/10 partial；边界：1/10 失败、30 截图/15° 网格小数据、Blender 内；只读文档；0 训练/0 采集） |
| 2026-12-23 | v2.27 | §6.2 追加 M482 旋转 v2 非对称 5° 网格数据集 v2 collected-ok（45/45 任务、45 步/45 唯一 PNG、deg 全精确、hide_select 一次选中、QGIS 恢复；1 次采集/0 训练，墙钟 1382.6s）；下一步 M483 5° 网格策略训练 |
| 2026-12-23 | v2.28 | §6.2 追加 M483 旋转 v2 5° 网格策略 v1 483-ok（127,009 参数；606/134 对；x MAE 15.75°、exact 0.6866、near 0.6667、no_op 0.857/0.667；对照 M479 未改善→小数据/网格假设未证实；GPU 78.5s；0 采集）；下一步 M484 收口 |
| 2026-12-23 | v2.29 | M484 旋转 5° 网格零结果收口：§6.2.8.1 追加 M482 collected-ok（45/45 任务、45 步/45 唯一 PNG）与 M483 5° 网格策略未改善（x MAE 15.7532°、exact 0.6866、near 0.6667、no_op 0.857/0.667；对照 M479 15° 11.4045/0.6951/0.6667；hit±1 口径 ±5° vs ±15° 不可直接比较）→ 小数据/网格假设未证实，剩余差距可能为视觉泛化/容量/配方；只读文档；0 训练/0 采集 |
| 2026-12-23 | v2.30 | §6.2 追加 M485 最终只读健康检查 health-ok（QGIS canonical ok、无残留应用进程、unpushed 0、预算一致、证据 89/89；0 训练/0 采集）；下一步 M486 主命题证据对照复核 |
| 2026-12-23 | v2.31 | M486 主命题缺口分析 486-ok（M486_CLAIM_GAP_ANALYSIS.md：已达成 vs 缺口；P0 同任务大模型基线、P1 端到端成本、P2 泛化扩样、P3 论文口径收口；只读；0 训练/0 采集） |
| 2026-12-23 | v2.32 | §6.2 追加 M487 同任务大 VLM 基线可行性检查 487-feasibility-ok（Qwen3-VL-8B-Instruct 4-bit 17.55GB 缓存、RTX 3060 空闲 11.79GB、依赖可用；feasible；只读；0 训练/0 采集）；下一步 M488 16 对零样本基线 |
| 2026-12-23 | v2.33 | §6.2 追加 M488 同任务大 VLM 零样本基线 488-measurement-ok（Qwen3-VL-8B-Instruct 4-bit，16 对 M5-V 留出对；dose exact 0.0625、hit±1 0.125、MAE 13.0 键；Inkscape 18.5/Scribus 15.5/Blender 3.75/GIMP 14.25；零样本无标定/8B 非 10¹⁰ 边界；总 37.2s；0 训练/0 采集） |
| 2026-12-23 | v2.34 | M489 同任务 VLM 基线收口：新增 §6.2.9（M488 Qwen3-VL-8B 4-bit 零样本 16 对 M5-V 留出对：dose exact 0.0625、hit±1 0.125、MAE 13.0 键；Inkscape 18.5/Scribus 15.5/Blender 3.75/GIMP 14.25；对照 127k 策略 0.70–1.0 exact 差距巨大；边界：零样本无标定、8B 非 10¹⁰、16 对、audit_env 4.51.3 不支持 Qwen3VL 改用系统 Python 5.15.1；只读文档；0 训练/0 采集） |
| 2026-12-23 | v2.35 | §6.2.9 追加 M490 同任务 VLM few-shot 基线 490-measurement-ok（每类 2 worked examples，同 16 对：exact 0.0625、hit±1 0.125、MAE 14.56 键 vs 零样本 M488 13.0，未改善；43.2s；0 训练/0 采集） |
| 2026-12-23 | v2.36 | M491 VLM few-shot 零结果收口：§6.2.9 追加 M490 对照（同 16 对每类 2 worked examples：exact 0.0625、hit±1 0.125、MAE 14.56 键 vs 零样本 13.0 未改善；Inkscape 20.0/Scribus 15.5/Blender 6.25/GIMP 16.5；43.2s；0 训练/0 采集）；M486 §5 更新 |
| 2026-12-23 | v2.37 | §6.2 追加 M492 端到端 live 任务成本拆解 492-measurement-ok（best 检查点每任务 12.92–41.85s；前向仅 0.0017–0.0051%；vs 8B 12.5s/task 1.03–3.35×/19.089s 0.68–2.19×；前向 39k–50k× vs 端到端非 1/100；只读；0 训练/0 采集） |
| 2026-12-23 | v2.38 | M493 P1 端到端成本收口：新增 §6.2.10（M492：best 检查点每任务 18.25/12.92/34.23/41.85s；前向仅 0.0017–0.0051%；vs 8B 12.5s/task 1.03–3.35×/19.089s 0.68–2.19×→端到端非 1/100，前向 39k–50k× 只适用模型前向；只读；0 训练/0 采集） |
| 2026-12-23 | v2.39 | §6.2 追加 M494 最终只读健康检查 health-ok（QGIS canonical ok、无残留应用进程、unpushed 0、预算一致、证据 113/113；0 训练/0 采集）；下一步 M495 P3 诚实口径摘要 |
| 2026-12-23 | v2.40 | M495 P3 诚实口径摘要：§1 顶部新增摘要块（127,009 参数≈10⁵ 非 10⁸；live 120/120+40/40+20/20+9/10；折间范围；前向 39k–50k× vs 端到端 12.92–41.85s 同量级非 1/100；Qwen3-VL-8B 零/few-shot 1/16 exact 边界；任务族/跨应用/KiCad/FreeCAD/QGIS 边界；只读；0 训练/0 采集） |
| 2026-12-23 | v2.41 | §6.2 追加 M496 P3 摘要后只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 118/118；0 训练/0 采集） |
| 2026-12-23 | v2.42 | §6.2 追加 M497 P2 泛化选项只读评审 497-ok（A 扩 live 样本 40→120 推荐、B 新任务类型备选、C 跨类零样本低优先、D 显式标定 VLM 基线次选、E 论文收尾；只读；0 训练/0 采集） |
| 2026-12-23 | v2.43 | §6.2 追加 M498 best 检查点 live 扩样 498-live-expansion-ok（四类各 20 新任务 78/80：Scribus 18/20 含 2 右边界失败、Inkscape/Blender/GIMP 20/20；总 36.8 分钟；合并 best live 118/120；0 训练/0 采集） |
| 2026-12-23 | v2.44 | M499 M498 收口：新增 §6.2.11 live 扩样（四类各 20 新任务 78/80：Scribus 18/20 含 2 右边界失败、Inkscape/Blender/GIMP 20/20；36.8 分钟；合并 best live 118/120；0 训练/0 采集）；§1 摘要/M5-16 行更新；M486 P2 更新 |
| 2026-12-23 | v2.45 | §6.2.9 追加 M500 同任务 VLM 显式标定基线 500-measurement-ok（Qwen3-VL-8B 4-bit 同 16 对 + 每类线性标定公式：exact 0.0625、hit±1 0.1875、MAE 12.375 vs 零样本 13.0/few-shot 14.56；40.8s；0 训练/0 采集） |
| 2026-12-23 | v2.46 | M501 M500 收口：§6.2.9 追加显式标定对照（同 16 对标定公式 a/b/R²/MAE 表 + exact 0.0625、hit±1 0.1875、MAE 12.375 vs 零样本 13.0/few-shot 14.56；差距非缺示例/标定）；§1 VLM 行更新；M486 P0 更新；只读；0 训练/0 采集 |
| 2026-12-23 | v2.47 | §6.2 追加 M502 Scribus 右边界失败离线诊断 502-diagnosis-ok（分布内 46 步 exact 1.0/x_MAE 0.039、近右 6/6、past-target 20/20 符号正确；合成探针 184 条全对；M498 失败更像 x>203 域外外推；0 训练/0 采集） |
| 2026-12-23 | v2.48 | M503 M502 收口：新增 §6.2.12（Scribus 失败离线诊断 502-diagnosis-ok：分布内 46 步 exact 1.0/x_MAE 0.039、近右 6/6、past-target 20/20 符号正确；合成探针 184 条全对；失败更像 x>203 域外外推；只读 0 训练/0 采集）；§1/M5-16/M486 更新 |
| 2026-12-23 | v2.49 | §6.2 追加 M504 Scribus 诊断后只读健康检查（首次 QGIS canonical 漂移→bridge 恢复 canonical 后复检 health-ok；无残留进程、unpushed 0、预算一致、证据 141/141；0 训练/0 采集） |
| 2026-12-23 | v2.50 | §6.2 追加 M505 Scribus 右侧域外修复数据采集 505-collect-ok（seed55 15/15 有效 start 190–232、22 步/22 唯一 PNG、x 178–230 含 15 步 >203、无残留、QGIS canonical ok；189.3s；0 训练/1 采集） |
| 2026-12-23 | v2.51 | §6.2 追加 M506 Scribus 组合数据训练 506-train-ok（旧模型右侧 x>203 x_MAE 6.60/exact 0.267→新模型右侧 22/22 exact 1.0/x_MAE 0.021、原留出 157 对 exact 1.0/x_MAE 0.111；训练 280.87s；0 采集；待 M507 live 复测） |
| 2026-12-23 | v2.52 | §6.2 追加 M507 Scribus 修复 live 复测 507-live-ok（同 M498 seed31 20 任务 20/20 strong 30 步 254.5s；task13 1 步 exact、task18 2 步 exact；合并 best live 120/120；QGIS canonical ok/无残留；0 训练/0 采集） |
| 2026-12-23 | v2.53 | M508 Scribus 修复闭环收口：新增 §6.2.13（M502 诊断→M505 采集 15 任务→M506 组合训练旧右 x>203 exact 0.267→新 exact 1.0→M507 同 20 任务 live 20/20；合并 best live 120/120）；§1 摘要/M5-16/M486 P2 更新；只读；0 训练/0 采集 |
| 2026-12-23 | v2.54 | §6.2 追加 M509 Scribus 修复闭环后只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 155/155；0 训练/0 采集） |
| 2026-12-23 | v2.55 | M510 最终 claim–evidence 缺口对账（M486 §6 表：P0 本地 8B 子线完成/残余 10¹⁰；P1 端到端非 1/100；P2 best live 120/120 含 Scribus 修复/剩余边界；P3 摘要完成；只读；0 训练/0 采集） |
| 2026-12-23 | v2.56 | M511 指针核对：README 综合报告段 + READER_MAP §8 顶部加入 M5 最新诚实口径指针（报告 §1/§6.2.9–§6.2.13、M486 §6、GOAL）；只读/最小文档编辑；0 训练/0 采集 |
| 2026-12-23 | v2.57 | §6.2 追加 M512 指针同步后只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 162/162；0 训练/0 采集） |
| 2026-12-23 | v2.58 | M513 只读复现清单 513-ok（41/41 最终检查点/数据/脚本/证据路径存在；报告/命令样例索引；只读；0 训练/0 采集） |
| 2026-12-23 | v2.59 | §6.2 追加 M514 复现清单后只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 167/167；0 训练/0 采集） |
| 2026-12-23 | v2.60 | M515 报告关键数字 ↔ 结果 JSON 只读审计 515-audit-ok（54/54 一致；无转录不一致；0 训练/0 采集） |
| 2026-12-23 | v2.61 | §6.2 追加 M516 数字审计后只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 173/173；0 训练/0 采集） |
| 2026-12-23 | v2.62 | §6.2 追加 M517 跨类别零样本探针 517-probe-ok（12 跨类对 mean exact 0.1958/MAE 11.804、无对 ≥0.5；同类 sanity 0.9062/0.156；16/16 对完成；只读离线；0 训练/0 采集） |
| 2026-12-23 | v2.63 | M518 M517 收口：新增 §6.2.14 跨类零样本探针（12 跨类对 mean exact 0.1958/MAE 11.804、无对 ≥0.5；同类 sanity 0.9062/0.156；16 对；只读离线；0 训练/0 采集）；§1/M5-16/M486 §6 更新 |
| 2026-12-23 | v2.64 | §6.2 追加 M519 跨类零样本收口后只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 181/181；0 训练/0 采集） |
| 2026-12-23 | v2.65 | §6.2 追加 M520 维护只读健康检查 health-ok（跨日未触发重置；QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 184/184；0 训练/0 采集） |
| 2026-12-23 | v2.66 | M521 最终对账表刷新：M486 §7 状态快照（M520 health-ok 184/184、best live 120/120、P0–P3 状态与剩余边界；M517 量化已在 §6 P2 行）；报告 §1 基准更新 M454–M520；跨日预算重置为 2026-12-24；只读；0 训练/0 采集 |
| 2026-12-24 | v2.67 | §6.2 追加 M522 新一天预算重置后只读健康检查 health-ok（budget ok 2026-12-24/0 counts；QGIS canonical ok、无残留进程、unpushed 0、证据 189/189；0 训练/0 采集） |
| 2026-12-24 | v2.68 | §6.2 追加 M523 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 192/192；0 训练/0 采集） |
| 2026-12-24 | v2.69 | §6.2 追加 M524 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 195/195；0 训练/0 采集） |
| 2026-12-24 | v2.70 | §6.2 追加 M525 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 198/198；0 训练/0 采集） |
| 2026-12-24 | v2.71 | §6.2 追加 M526 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 201/201；0 训练/0 采集） |
| 2026-12-24 | v2.72 | §6.2 追加 M527 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 204/204；0 训练/0 采集） |
| 2026-12-24 | v2.73 | §6.2 追加 M528 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 207/207；0 训练/0 采集） |
| 2026-12-24 | v2.74 | §6.2 追加 M529 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 209/209；0 训练/0 采集） |
| 2026-12-24 | v2.75 | §6.2 追加 M530 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 211/211；0 训练/0 采集） |
| 2026-12-24 | v2.76 | §6.2 追加 M531 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 213/213；0 训练/0 采集） |
| 2026-12-24 | v2.77 | §6.2 追加 M532 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 215/215；0 训练/0 采集） |
| 2026-12-24 | v2.78 | §6.2 追加 M533 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 217/217；0 训练/0 采集） |
| 2026-12-24 | v2.79 | §6.2 追加 M534 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 219/219；0 训练/0 采集） |
| 2026-12-24 | v2.80 | §6.2 追加 M535 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 221/221；0 训练/0 采集） |
| 2026-12-24 | v2.81 | §6.2 追加 M536 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 223/223；0 训练/0 采集） |
| 2026-12-24 | v2.82 | §6.2 追加 M537 例行只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 225/225；0 训练/0 采集） |
| 2026-12-24 | v2.83 | §6.2 追加 M538 例行只读健康检查 partial（git_unpushed=1，github 连接失败 8 次；其余 QGIS canonical ok、无残留、预算一致、证据 227/227；0 训练/0 采集） |
| 2026-12-24 | v2.84 | §6.2 追加 M539 push 重试 + 健康复核 partial（git_unpushed=2，github:443 不可达 5 次；其余 QGIS canonical ok、无残留、预算一致、证据 229/229；0 训练/0 采集） |
| 2026-12-24 | v2.85 | §6.2 追加 M540 push 阻塞解除后只读健康检查 health-ok（unpushed 0，经系统代理推送；QGIS canonical ok、无残留进程、预算一致、证据 231/231；0 训练/0 采集） |
| 2026-12-24 | v2.86 | M541 目标纠偏：新增 §6.3（M5-V 冻结为 per-app 专用证据；原命题 H 未测：~10⁵ 非 10⁷–10⁸、无 10¹⁰ 同协议对照、跨类零样本 0.1958；新基准 H' = leave-one-app-out/纯截图/通用反馈/10⁷–10⁸ vs 同协议 8B+10¹⁰边界）；只读；0 训练/0 采集 |
| 2026-12-24 | v2.87 | §6.3 追加 M542 H' Phase-0 只读诊断 542-ok（通用检测 100%/Spearman 0.9996–1.0；差分 MAD 0.294–4.384；leave-one-app-out 留出 GIMP；Phase-1 预算/模型候选；缺口：无未变化/undo/目标模板帧；0 训练/0 采集/0 推理） |
| 2026-12-24 | v2.88 | §6.3 追加 M543 H' Phase-1 基准/采集协议只读设计 543-ok（视觉目标模板 Task A；统一截图+目标模板输入/统一按键动作；通用对象检测+目标匹配成功判定与校准；leave-one-app-out 留出 GIMP；10⁷–10⁸ 模型候选/同协议 Qwen3-VL-8B+10¹⁰边界；预算/kill criteria；0 训练/0 采集/0 推理） |
| 2026-12-24 | v2.89 | §6.3 追加 M544 H' Phase-1 采集脚本准备 544-prep-ok（编译+dry-run 4 应用各 20 任务 seed60 通过、GIMP holdout 标记；帧 schema + 通用像素 helper；0 训练/0 采集/0 推理/不启动应用） |
| 2026-12-24 | v2.90 | §6.3 追加 M545 H' Phase-1 Scribus Task A 采集 partial（20/20 有效、5 类帧 pre/target_template/post/noop/undo、105 PNG；dup=20 全为有意 noop==final post；通用校准 tol=0.02 FPR 25.3% → tol=0.002 correct 20/20/FPR 1.58%；373.0s；0 训练/1 采集） |
| 2026-12-24 | v2.91 | §6.3 追加 M546 M545 校准接受/helper 修订 546-ok（generic_success 默认 tol 0.002、noop==final post 有意相同说明；编译+dry-run prep_ok；Scribus 20/20 接受；0 训练/0 采集/0 推理/不启动应用） |
| 2026-12-24 | v2.92 | §6.3 追加 M547 H' Phase-1 Inkscape Task A 采集 collected-ok（20/20 有效、5 类帧、104 PNG/84 唯一、dup20 有意 noop==post；tol=0.002 correct 17/20 max diff 0.0036 → tol=0.004 correct 20/20 FPR 2.89%；485.8s；0 训练/1 采集） |
| 2026-12-24 | v2.93 | §6.3 追加 M548 Scribus+Inkscape 跨应用联合校准 548-ok（共享 tol=0.004：Scribus 20/20 FPR 3.68%、Inkscape 20/20 FPR 2.89%、pooled 1.0/3.29%；helper 默认 0.004；编译/dry-run；0 训练/0 采集/0 推理/不启动应用） |
| 2026-12-24 | v2.94 | §6.3 追加 M549 H' Phase-1 Blender Task A 采集 partial（20/20 有效、5 类帧、100 PNG/77 唯一、dup23=20 有意 noop==post + 3 有意 pre==undo；通用检测 19/20（task5 UI 元素竞争）、distinct-target FPR 0.83%；953.3s；0 训练/1 采集） |
| 2026-12-24 | v2.95 | §6.3 追加 M550 H' 三应用通用检测修订校准 550-ok（忽略贴边连通块：Scribus 20/20 FPR 3.17%、Inkscape 20/20 FPR 1.86%、Blender 20/20 FPR 1.67%（task5 修复）；helper 更新+编译/dry-run；0 训练/0 采集/0 推理/不启动应用） |
| 2026-12-24 | v2.96 | §6.3 追加 M551 H' Phase-1 GIMP 留出应用采集 collected-ok（20/20 有效、5 类帧、104 PNG/84 唯一、20 有意 dup、0 意外 dup、无残留、QGIS canonical ok；冻结留出评估 20/20 正确/FPR 5.00%；1146.6s；0 训练/1 采集） |
| 2026-12-24 | v2.97 | §6.3 追加 M552 H' Phase-1 训练脚本准备 552-prep-ok（13,699,585 参数量 10⁷–10⁸ 双帧策略；三训练应用 129 样本；GIMP 引用 0；编译+dry-run；0 训练/0 采集/0 推理/不启动应用） |
| 2026-12-24 | v2.98 | §6.3 追加 M553 H' Phase-1 正式训练 553-train-ok（13.7M 双帧策略 129 样本 GPU 64.64s；loss 0.3326→0.0222 未收敛；GIMP 留出 exact 0/20、MAE 10.4 vs 零 dose 11.4；训练应用 MAE 2.35–2.85；欠拟合负结果；0 采集） |
| 2026-12-24 | v2.99 | M554 M553 负结果收口：§6.3.1 M553 H' 13.7M 双帧训练欠拟合负结果（loss 0.3326→0.0222 未收敛；GIMP 留出 exact 0/20/MAE 10.4 vs 零 dose 11.4；训练应用 MAE 2.35–2.85）；M486 §8 H' 状态；只读；0 训练/0 采集 |
| 2026-12-24 | v3.00 | §6.3 追加 M555 H' Phase-1 延长训练 555-train-ok（epochs 80→400；GPU 316.75s；loss 0.023→0.006；GIMP 留出 exact 2/20/hit1 5/20/MAE 6.95 vs 零 dose 11.4；训练应用 exact 0.40–0.45/MAE 0.8–1.7；数据规模/跨应用限制，仍不支持 H'；0 采集） |
| 2026-12-24 | v3.01 | M556 M555 收口：§6.3.2 M553 vs M555 延长训练对照（400ep GPU 316.75s loss 0.006；GIMP 留出 exact 0.10/hit1 0.25/MAE 6.95 vs 零 dose 11.4；训练应用 exact 0.40–0.45/MAE 0.8–1.1；欠拟合部分改善但留出仍弱/数据规模限制，仍不支持 H'；只读；0 训练/0 采集） |
| 2026-12-24 | v3.02 | §6.3 追加 M557 H' Phase-1 同协议 Qwen3-VL-8B 4-bit GIMP 留出基线 557-measurement-ok（20 任务 current+target 双图输入：exact 1/20=0.05、hit±1 0.05、MAE 11.7 vs 零 dose 11.4；M555 小策略 2/20/6.95 略好但均弱；仍不支持 H'；63.0s；0 训练/0 采集） |
| 2026-12-24 | v3.03 | M558 Phase-1 结案：§6.3.3 M557 同协议 Qwen3-VL-8B 4-bit GIMP 留出对照（exact 0.05/MAE 11.7 vs 零 dose 11.4；M555 小策略 exact 0.10/MAE 6.95 略好但均弱；仍不支持 H'；8B 非 10¹⁰）+ M486 §8 结案/下一步；只读；0 训练/0 采集 |
| 2026-12-24 | v3.04 | §6.3 追加 M559 H' Phase-1 结案后只读健康检查 health-ok（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 282/282；0 训练/0 采集） |
| 2026-12-24 | v3.05 | M560 H' Phase-2 选项只读评审 560-ok（A 扩数据/B 表示重构/C 通用视觉反馈控制器/D GIMP live+同协议 VLM/E 10¹⁰ 边界；推荐先做 C 只读可行性+协议；只读；0 训练/0 采集/0 推理） |
| 2026-12-24 | v3.06 | §6.3 追加 M561 H' 通用视觉反馈控制器离线可行性 561-ok（冻结 M550 检测器 100% 可判；模拟 px/key Scribus 0.296/Inkscape 1.096/Blender 3.537/GIMP 0.211；dose exact 0.95/1.0/1.0/GIMP 留出 1.0；sim_success 0.80–1.00（未过项均 >15 键需多轮）；live 协议/kill criteria；只读 0 训练/0 采集/0 推理） |
| 2026-12-24 | v3.07 | §6.3 追加 M562 GIMP 留出 live 通用视觉伺服 562-live-ok（20/20 执行；冻结 tol=0.004 判据 20/20；审计真值误差中位 5.5 px/0–8 px、严格≤1 px 2/20；4 任务零动作；1 键探测 px/key 噪声大；tol 非尺度不变；440.1s；0 训练/0 采集） |
| 2026-12-24 | v3.08 | M563 M562 收口：§6.3.4 GIMP live 通用视觉伺服（宽判据 tol=0.004 20/20 但审计真值误差中位 5.5 px/0–8 px、严格≤1 px 仅 2/20、4 任务零动作；tol 键当量 GIMP 7.4/Scribus 5.3/Inkscape 1.4/Blender 0.44 非尺度不变；1 键探测 px/key 噪声大；需尺度不变判据+稳健探测；只读；0 训练/0 采集） |
| 2026-12-24 | v3.09 | §6.3 追加 M564 尺度不变通用成功判据 + k=5/10 稳健探测协议设计 564-ok（判据 ≤1.0×px_per_key_norm=≤1 键；M562 回顾严格 ≤1 键 2/20、≤0.5 键 1/20 vs 原 tol 20/20；只读 0 训练/0 采集/0 推理） |
| 2026-12-24 | v3.10 | §6.3 追加 M565 GIMP 留出 live 稳健探测+尺度不变判据通用视觉伺服 565-live-ok（20/20 执行；≤1 键 18/20=0.90、≤0.5 键 17/20=0.85；审计误差中位/max 1 px；px/key 稳健探测 0.198–0.261 中位 0.202；542.2s；0 训练/0 采集） |
| 2026-12-24 | v3.11 | M566 M565 收口：§6.3.5 M562 vs M565 对比（M565 稳健 k=5/10 探测+尺度不变 ≤1 键 live 18/20=0.90、≤0.5 键 17/20=0.85、审计 ≤1 px、px/key 0.198–0.261；对照 M555 2/20、M557 1/20；手工控制器非学习策略边界）；M486 §8 Option C 结论/下一步；只读；0 训练/0 采集 |
| 2026-12-24 | v3.12 | M567 只读健康检查 567-health-ok（QGIS canonical ok、无残留、unpushed 0、预算一致、证据 302/302；0 训练/0 采集） |
| 2026-12-24 | v3.13 | §6.3 追加 M568 H' Option B 像素位移策略 568-ok（同 129 样本/13.7M 架构仅改输出 d_c_norm；GIMP 留出视觉 MAE 2.64 px≈12.55 键、≤1 键 1/20、clamp exact 0.20/hit1 0.25/MAE 7.50 vs M555 0.10/0.25/6.95；未优于 M555；1 训练/3.79min 0 采集） |
| 2026-12-24 | v3.14 | M569 M568 收口：§6.3.6 H' Option B 像素位移策略（同 129 样本/13.7M 架构仅改输出 d_c_norm；GIMP 留出视觉 MAE 2.64 px≈12.55 键、≤1 键 1/20、clamp exact 0.20/hit1 0.25/MAE 7.50 vs M555 0.10/0.25/6.95；未优于 M555，表示重构单独不足，瓶颈指向数据规模选项 A）；M486 §8 更新；只读；0 训练/0 采集 |
| 2026-12-25 | v3.15 | §6.3 追加 M570 Option A seed61 采集 570-partial（Scribus 19/20/Inkscape 20/20/Blender 20/20 共 59/60 valid、新样本 124→合并约 253；M550 检测器 56/59 tol 内；无残留/QGIS ok；1774.6s；0 训练/3 采集） |
| 2026-12-25 | v3.16 | §6.3 追加 M571 Option A 数据规模 571-train-ok（253 样本重训两表示；GIMP 留出 key MAE 3.15 vs 6.95、exact 0.20；像素视觉 MAE 1.03 px vs 2.64、键 4.75 vs 12.55、clamp MAE 3.80 vs 7.50、≤1 键 0.05；误差降 2.2–2.6× 但精确率仍低；2 训练/14.78min 0 采集） |
| 2026-12-25 | v3.17 | M572 M571 收口：§6.3.7 Option A 数据规模检验（253 样本重训两表示；GIMP 留出 key MAE 3.15 vs 6.95、exact 0.20；像素视觉 MAE 1.03 px vs 2.64、键 4.75 vs 12.55、clamp MAE 3.80 vs 7.50、≤1 键 0.05；训练应用 key MAE 0.919/0.736/0.212；数据规模误差降 2.2–2.6× 方向有效但精确率仍低；下一步更多 seed/混合反馈；只读；0 训练/0 采集） |
| 2026-12-25 | v3.18 | §6.3 追加 M573 Option A seed62 采集 573-partial（Scribus 19/20/Inkscape 20/20/Blender 20/20，59/60 valid、新样本 134→合并 387；M550 检测器 59/59；无残留/QGIS ok；1882.7s；0 训练/3 采集） |
| 2026-12-25 | v3.19 | §6.3 追加 M574 Option A 趋势检验 574-train-ok（387 样本；GIMP 像素 ≤1 键 0.05→0.20、视觉 MAE 1.01 px 持平、clamp MAE 3.55；key-dose 退化 exact/hit 0/0 MAE 3.85 而训练应用 exact 0.71–0.80/hit±1 1.0/MAE 0.20–0.29 → 过拟合/域差；趋势不单调；2 训练/22.66min 0 采集） |
| 2026-12-25 | v3.20 | M575 M574 收口：§6.3.8 Option A 趋势检验（387 样本；GIMP 像素 ≤1 键 0.05→0.20、视觉 MAE 1.01 px 持平、clamp MAE 3.55；key-dose 退化 exact/hit 0/0 MAE 3.85 而训练应用 exact 0.71–0.80/hit±1 1.0/MAE 0.20–0.29 → 过拟合/外观域差；趋势非单调；下一步混合学习+通用反馈闭环或外观多样性；只读；0 训练/0 采集） |
| 2026-12-25 | v3.21 | §6.3 追加 M576 混合学习先验+通用反馈 live 576-live-ok（GIMP 20 任务；≤1 键 18/20 同 M565、≤0.5 键 16/20；审计可得 19/19 ≤1 px；初始键中位 2/总 166；轮数 28 vs 42、总键 360 vs 308；task1 初始检测失败/task16 振荡；587.2s；0 训练/0 采集） |
| 2026-12-25 | v3.22 | M577 M576 收口：§6.3.9 混合 live（GIMP 20 任务；≤1 键 18/20=0.90 同 M565、≤0.5 键 16/20；审计 19/19 ≤1 px；初始键中位 2/总 166；轮数 28 vs 42 但总键 360 vs 308、587.2s；学习先验无净增益，通用反馈主因；下一步空间坐标感知架构或外观多样性；只读；0 训练/0 采集） |
| 2026-12-25 | v3.23 | §6.3 追加 M578 Phase1SpatialNet 578-train-ok 但训练塌缩（33.9M；loss 停滞 5.95745；GIMP 视觉 MAE 2.85 px/键 13.54/≤1 键 0；训练应用亦差；1 训练/22.94min 0 采集） |
| 2026-12-25 | v3.24 | M579 M578 收口 + 只读根因诊断：§6.3.10 Phase1SpatialNet 33.9M 训练塌缩负结果（loss ep20 后停滞 5.95745；GIMP 视觉 2.85 px/键 13.54=zero/≤1 键 0/clamp MAE 11.4；sigmoid 饱和 logits −37~−146、x=0、帧余弦 0.993–0.997、特征范数 74–84）；修复条件线性输出+归一化+通道区分；只读；0 训练/0 采集 |
| 2026-12-25 | v3.25 | §6.3 追加 M580 Phase1SpatialNetV2 580-train-ok（34.1M 6ch+LayerNorm+线性输出；loss 13.09→0.125 非塌缩、训练应用 0.58–1.38 px；GIMP 域外过拟合恒定 −0.029→11.07 px/53.19 键/≤1 键 0/clamp MAE 13.9；1 训练/12.24min 0 采集） |
| 2026-12-25 | v3.26 | M581 M580 收口 + H' Phase-2 总账：§6.3.11（M574 1.015px/4.77 键/≤1 键 0.20 最佳；M578 塌缩；M580 34.1M 域外过拟合 11.07px/53.19/0）；当前配置 H' 学习策略不支持，瓶颈预训练/外观多样性；只读；0 训练/0 采集 |
| 2026-12-25 | v3.27 | M582 下一路线只读可行性扫描 582-ok（离线无 10⁷–10⁸ 预训练骨干缓存；仅 Florence-2-base 0.23B/Qwen3-VL-8B 8B；外观多样性红/品红硬编码改动点已列；路线 A 阻塞、路线 B Inkscape 颜色多样性试点；0 训练/0 采集） |
| 2026-12-25 | v3.28 | M583 Inkscape 颜色多样性试点准备 583-prep-ok（5 色板 #d33a3a/#3366cc/#2e8b57/#e07b00/#8e44ad；色相无关检测器 315 帧 vs M550 max diff 0.0；5 色合成通过；seed63 20 任务 dry-run；0 训练/0 采集） |
| 2026-12-25 | v3.29 | §6.3 追加 M584 Inkscape 颜色多样性试点采集 584-collect-ok（seed63 5 色×20 任务；20/20 valid、每色 4、新样本 49→436；M550 检测器 18/20；无残留/QGIS ok；509.8s；0 训练/1 采集） |
| 2026-12-25 | v3.30 | §6.3 追加 M585 颜色多样性 436 样本重训 585-train-ok 负结果（训练应用 0.38–0.56 px、5 色 0.40–0.81 px；GIMP 留出退化 3.18 px/14.72 键/≤1 键 0/clamp MAE 10.35 vs M574 1.015/4.766/0.20/3.55；1 训练/12.74min 0 采集） |
| 2026-12-25 | v3.31 | M586 M585 收口：§6.3.12 颜色多样性 436 样本重训负结果（训练应用 0.38–0.56 px/5 色 0.40–0.81 px 学会颜色无关；GIMP 退化 3.18 px/14.72 键/≤1 键 0/clamp MAE 10.35 vs M574 1.015/4.766/0.20/3.55；M574 仍最佳；下一步三应用全量外观多样性或边界）；只读；0 训练/0 采集 |
| 2026-12-25 | v3.32 | M587 Scribus 颜色多样性试点准备 587-prep-ok（5 色板；色相无关检测器 306 帧 vs M550 max diff 0.0；5 色合成通过；seed63 20 任务 dry-run；0 训练/0 采集） |
| 2026-12-25 | v3.33 | §6.3 追加 M588 Scribus 颜色多样性采集 588-partial（19/20 valid、新样本 44→累计 480、M550 检测器 19/19、无残留/QGIS ok；354.3s；0 训练/1 采集） |
| 2026-12-25 | v3.34 | M589 Blender 颜色多样性试点准备 589-prep-ok（5 色板；色相无关检测器 300 帧 vs M550 max diff 0.0；5 色合成通过；seed63 20 任务色板/linear RGB dry-run 通过；0 训练/0 采集） |
| 2026-12-25 | v3.35 | §6.3 追加 M590 Blender 颜色多样性采集 590-fail（0/20 valid selection_failed，仅 20 target_template PNG，疑似全窗口色相检测 UI 干扰/聚焦问题；无残留/QGIS ok；1721.0s；0 训练/1 采集尝试） |
| 2026-12-25 | v3.36 | M591 M590 收口 + 路线 B 暂停 + 健康检查：§6.3.13（Blender 颜色采集 0/20 selection_failed、仅 20 target_template、疑似全窗口色相检测 UI 干扰/聚焦；Inkscape 49+Scribus 44 可用 Blender 0；路线 B 暂停；H' 当前负边界；健康检查 591-health-ok 证据 367/367）；M486 §8 更新；只读 0 训练/0 采集 |
| 2026-12-25 | v3.37 | §6.3 追加 M592 Blender 视口裁剪诊断 592-diag-ok（2 任务 0/2 valid selection_failed；diag_log 大饱和区域 419k/24.8k；裁剪未修复；关闭 Blender 路线 B；0 训练/189.5s live） |
| 2026-12-25 | v3.38 | M593 M592 收口 + 路线 B 关闭 + H' Phase-2 负边界总表：§6.3.14（M592 0/2 selection_failed、大饱和区域 419k/24.8k、裁剪未修复→Blender 路线 B 关闭；M555–M585/M557/M565 综合表；最佳学习 M574 1.015px/4.766 键/≤1 键 0.20/clamp 3.55 vs 手工 M565 18/20；未来条件）；只读；0 训练/0 采集 |
| 2026-12-25 | v3.39 | M594 Phase-2 关闭后维护只读健康检查 594-health-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 375/375；nightly_audit 0 FAIL、check_status_numbers OK、check_deliverable OK；0 训练/0 采集） |
| 2026-12-25 | v3.40 | M595 维护模式只读周期检查 595-maintenance-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 378/378、check_status_numbers OK；0 训练/0 采集） |
| 2026-12-25 | v3.41 | M596 维护只读周期检查 596-maintenance-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 381/381；0 训练/0 采集） |
| 2026-12-25 | v3.42 | M597 维护只读周期检查 597-maintenance-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 384/384；0 训练/0 采集） |
| 2026-12-25 | v3.43 | M598 维护只读周期检查 598-maintenance-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 387/387；0 训练/0 采集） |
| 2026-12-25 | v3.44 | M599 维护只读周期检查 599-maintenance-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 390/390；0 训练/0 采集） |
| 2026-12-25 | v3.45 | M600 维护只读周期检查 600-maintenance-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 393/393；0 训练/0 采集） |
| 2026-12-25 | v3.46 | M601 维护只读周期检查 601-maintenance-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 396/396；0 训练/0 采集） |
| 2026-12-25 | v3.47 | M602 维护只读周期检查 602-maintenance-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 399/399；0 训练/0 采集） |
| 2026-12-25 | v3.48 | M603 维护只读周期检查 603-maintenance-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 402/402；0 训练/0 采集） |
| 2026-12-25 | v3.49 | M604 维护只读周期检查 604-maintenance-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 405/405；0 训练/0 采集） |
| 2026-12-25 | v3.50 | M605 维护只读周期检查 605-maintenance-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 408/408；0 训练/0 采集） |
| 2026-12-25 | v3.51 | M606 维护只读周期检查 606-maintenance-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 411/411；0 训练/0 采集） |
| 2026-12-25 | v3.52 | M607 维护只读周期检查 607-maintenance-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 414/414；0 训练/0 采集） |
| 2026-12-25 | v3.53 | M608 维护只读周期检查 608-maintenance-ok（QGIS ok、无残留、unpushed 0、预算一致、证据 417/417；0 训练/0 采集） |
| 2026-12-25 | v3.54 | §6.3 追加 M609 翻转等变增强+3-seed 集成+翻转 TTA 609-ok（GIMP 留出视觉 0.556 px/键 2.686/≤1 键 0.40/clamp hit±1 0.55/MAE 1.90 vs M574 1.015/4.766/0.20/0.25/3.55；仍低于手工 M565 18/20；2 训练/35.37min 0 采集） |
| 2026-12-25 | v3.55 | M610 M609 收口 + seed-wise TTA 消融：§6.3.15（3-seed 集成+翻转 TTA GIMP 0.556 px/2.686 键/≤1 键 0.40/clamp hit1 0.55/MAE 1.90 vs M574 1.015/4.766/0.20/0.25/3.55；TTA 关键：seed1 6.45→1.07、seed2 3.52→1.92；pair 1+2 TTA 0.572px/2.705/≤1 键 0.20/hit1 0.60/MAE 1.70；仍低于 M565 0.90；只读消融+文档，0 训练/0 采集） |
| 2026-12-25 | v3.56 | §6.3 追加 M611 triple-TTA 学习策略 GIMP live 纯前馈 611-live-ok（≤1 键 5/20=0.25、≤0.5 键 4/20；审计中位 3.0 px/max 6.0、≤1 px 5/20；离线 8/20=0.40；M565 18/20=0.90；总键 297/455.8s；0 训练/0 采集） |
| 2026-12-25 | v3.57 | M612 M611 收口 + live/offline 差异分析：§6.3.16（M611 live triple-TTA 纯前馈 ≤1 键 5/20=0.25、≤0.5 键 4/20、审计中位 3 px/max 6、≤1 px 5/20、297 键/455.8s vs 离线 8/20=0.40/M565 18/20=0.90；probe 偏移残差 0.148 px；取整/开环为差异主因；M486 §8 更新；只读 0 训练/0 采集） |
| 2026-12-25 | v3.58 | §6.3 追加 M613 混合 live（M609 triple-TTA 先验+M565 反馈）613-live-ok（≤1 键 18/20=0.90 同 M565、≤0.5 键 17/20=0.85；审计中位 0/max 3 px、≤1 px 19/20；初始键中位 1/合 182；轮数 32 vs 42 但总键 371 vs 308、570.1s；0 训练/0 采集） |
| 2026-12-25 | v3.59 | M614 M613 收口 + 学习路线决策：§6.3.17（混合 live：≤1 键 18/20 同 M565、≤0.5 键 17/20、审计 0/max 3 px、≤1 px 19/20；初始键中位 1/合 182；轮数 32 vs 42 但总键 371 vs 308、570.1s；无净增益，反馈闭环主因）+ M486 §8 更新（下一步 A 扩等变集成 5×13.7M=68.5M 仍 10⁷–10⁸；只读 0 训练/0 采集） |
| 2026-12-26 | v3.60 | §6.3 追加 M615 路线 A 5×13.7M 集成 615-ok（five TTA 视觉 0.388 px/键 1.894/≤1 键 0.35/clamp hit1 0.70/MAE 1.35 vs triple 0.556/2.686/0.40/0.55/1.90；seed3 TTA 0.243 px/≤1 键 0.50/MAE 0.70；仍低 M565 18/20；2 训练/22.99min 0 采集） |
| 2026-12-26 | v3.61 | M616 M615 收口：§6.3.18 路线 A 5×13.7M=68.5M 集成（five TTA 视觉 0.388 px/键 1.894/≤1 键 0.35/clamp hit1 0.70/MAE 1.35 vs triple 0.556/2.686/0.40/0.55/1.90；连续误差 −30% 但 ≤1 键未突破；seed 方差大：seed3 TTA 0.243 px/≤1 键 0.50、seed4 0.999；post-hoc 不用于选模型；仍低 M565 0.90；只读 0 训练/0 采集） |
| 2026-12-26 | v3.62 | §6.3 追加 M617 five-seed TTA live 纯前馈 617-live-ok（≤1 键 6/20=0.30、≤0.5 键 5/20；审计中位 2/max 4 px、≤1 px 6/20；总键 275/452.1s；对比 M611 triple 5/20/中位 3 px/297 键/455.8s；离线 five 7/20；M565 18/20；0 训练/0 采集） |
| 2026-12-26 | v3.63 | M618 M617 收口 + 学习路线决策：§6.3.19（five-seed TTA live 6/20=0.30 vs M611 5/20、审计中位 2 vs 3 px、≤1 px 6/20、275 vs 297 键、452.1s；离线 five 7/20；M565 18/20；路线 A 连续误差改善但阈值仍低；M486 §8 下一步 M619 纯学习两轮迭代闭环；只读 0 训练/0 采集） |
| 2026-12-26 | v3.64 | §6.3 追加 M619 five-seed TTA 纯学习两轮迭代闭环 live 619-live-ok（≤1 键 8/20=0.40、≤0.5 键 8/20=0.40、审计中位 2/max 3 px、≤1 px 8/20；pass2 13/20；总键 282/467.5s；vs M617 6/20/5/20/2/4 px/6/20/275 键/452.1s；M565 18/20；0 训练/0 采集） |
| 2026-12-26 | v3.65 | M620 M619 收口 + 学习路线决策：§6.3.20（两轮纯学习闭环 live ≤1 键 8/20=0.40 vs M617 6/20、≤0.5 键 8/20、审计中位 2/max 3 px、≤1 px 8/20、pass2 13/20、282 键/467.5s；离线 five 7/20；M613/M565 18/20；M486 §8 下一步 M621 seed5 扩 6-seed 集成；只读 0 训练/0 采集） |
| 2026-12-26 | v3.66 | §6.3 追加 M621 6-seed 翻转等变集成 621-ok（主配置 six TTA 视觉 0.355 px/键 1.715/≤1 键 0.30/clamp MAE 1.10 vs five 0.388/1.894/0.35/1.35；post-hoc five 12345 0.280 px/≤1 键 0.50/MAE 0.70 不可选模型；82.2M <1e8；仍低 M565 18/20；1 训练/11.47min 0 采集） |
| 2026-12-26 | v3.67 | M622 M621 收口 + 路线 A 结论：§6.3.21（主配置 six 012345 TTA 视觉 0.355 px/键 1.715/≤1 键 0.30/clamp MAE 1.10 vs five 0.388/1.894/0.35/1.35；post-hoc five 12345 0.280 px/≤1 键 0.50/MAE 0.70 不可选模型；路线 A 连续误差 0.556→0.388→0.355 px 但 ≤1 键未改善；82.2M <1e8；仍低 M565 18/20；只读 0 训练/0 采集） |
| 2026-12-26 | v3.68 | M623 GIMP seed61 全新评估留出采集 623-collect-ok（20/20 valid、106 帧/86 unique、0 accidental dup、M550 检测器 20/20 匹配、wrong-appearance FPR 0.1263、无残留/QGIS ok、1073.7s；eval-only 不训练/不调参；0 训练 1 采集） |
| 2026-12-26 | v3.69 | M624 GIMP seed61 独立留出冻结评估 624-ok（five_12345 TTA 0.263 px/1.224 键/≤1 键 0.50/MAE 0.50 复现最佳；six 主配置 0.365/1.695/0.35/0.80/0.70；triple 0.614/0.10/1.45；0 训练/0 采集 1.9s） |
| 2026-12-26 | v3.70 | M625 M623/M624 seed61 独立留出收口 + 路线决策：§6.3.22（采集 20/20 valid；five_12345 TTA 0.263 px/1.224 键/≤1 键 0.50/MAE 0.50 复现最佳；six 主配置 0.365/1.695/0.35/0.80/0.70；triple 0.614/0.10/1.45；仍低 M565 18/20；M486 §8 下一步 M626 five_12345 两轮纯学习 live；只读 0 训练/0 采集） |
| 2026-12-26 | v3.71 | §6.3 追加 M626 five_12345 TTA 纯学习两轮迭代闭环 live 626-live-ok（≤1 键 12/20=0.60、≤0.5 键 11/20=0.55、审计中位 1/max 2 px、≤1 px 13/20、Pass2 13/20、275 键/470.5s；vs M619 8/20/8/20/2/3 px/8/20/282 键/467.5s；离线 seed61 0.50；M565 18/20；0 训练/0 采集） |
| 2026-12-26 | v3.72 | M627 M626 收口 + 路线决策：§6.3.23（M626 five_12345 TTA 两轮纯学习 live ≤1 键 12/20=0.60、≤0.5 键 11/20、审计中位 1/max 2 px、≤1 px 13/20、Pass2 13/20、275 键/470.5s；vs M619 8/20/8/20/2/3 px/8/20/282 键/467.5s；失败均 1–2 键边界；仍低 M565 18/20；M486 §8 下一步 M628 三轮纯学习闭环；只读 0 训练/0 采集） |
| 2026-12-26 | v3.73 | §6.3 追加 M628 five_12345 TTA 纯学习三轮迭代闭环 live 628-live-ok（≤1 键 12/20=0.60 与 M626 持平、≤0.5 键 11/20、审计中位 1/max 2 px、≤1 px 12/20、Pass3 8/20 无增益且 task16 变差、总键 276/474.7s；仍低 M565 18/20；0 训练/0 采集） |
| 2026-12-26 | v3.74 | M629 M628 收口 + 路线决策：§6.3.24（三轮纯学习 live ≤1 键 12/20=0.60 与两轮持平无增益、≤0.5 键 11/20、审计中位 1/max 2 px、≤1 px 12/20、Pass3 8/20 饱和/task16 变差、276 键/474.7s；两轮为冻结策略最优停止；仍低 M565 18/20；M486 §8 下一步 M630 seed61 独立 live 复现；只读 0 训练/0 采集） |
| 2026-12-26 | v3.75 | §6.3 追加 M630 独立 seed61 任务规格 fresh XCF five_12345 两轮纯学习闭环 live 630-live-ok（≤1 键 11/20=0.55、≤0.5 键 10/20、审计中位 1/max 3 px、≤1 px 13/20、Pass2 9/20、280 键/449.5s；1 任务检测不可判 task1；vs M626 12/20/合计 23/40；仍低 M565 18/20；0 训练/0 采集） |
| 2026-12-26 | v3.76 | M631 M630 收口 + 路线决策：§6.3.25（M630 seed61 任务规格 fresh XCF 两轮纯学习 live ≤1 键 11/20=0.55、排除检测不可判 task1 为 11/19=0.579、≤0.5 键 10/20、审计中位 1/max 3 px、≤1 px 13/20、Pass2 9/20、280 键/449.5s；M626 seed60 12/20/合计 23/40=0.575；仍低 M565 18/20；M486 §8 下一步 M632 seed62 评估留出采集；只读 0 训练/0 采集） |
| 2026-12-26 | v3.77 | M632 GIMP seed62 全新评估留出采集 632-collect-ok（20/20 valid、109 帧/89 unique、0 accidental dup、M550 检测器 20/20 匹配、wrong-appearance FPR 0.0763、无残留/QGIS ok、1096.4s；eval-only 不训练/不调参；0 训练 1 采集） |
| 2026-12-26 | v3.78 | M633 GIMP seed62 第三套独立留出冻结评估 633-ok（five_12345 TTA 0.374 px/1.699 键/≤1 键 0.30/hit1 0.75/MAE 0.80 连续最佳；six 0.482/2.194/0.30/1.05；five_01234 0.511/2.331/0.25/1.10；triple 0.637/2.924/0.10/1.35；0 训练/0 采集 1.9s） |
| 2026-12-26 | v3.79 | §6.3 追加 M634 第三套独立 seed62 任务规格 fresh XCF five_12345 两轮纯学习闭环 live 634-live-ok（≤1 键 14/20=0.70、≤0.5 键 9/20=0.45、审计中位 1/max 2 px、≤1 px 12/20、Pass2 8/20、307 键/470.0s；三套独立 live 合计 37/60=0.617；仍低 M565 18/20；0 训练/0 采集） |
| 2026-12-26 | v3.80 | M635 M634 收口 + 路线决策：§6.3.26（M634 seed62 任务规格 live ≤1 键 14/20=0.70、≤0.5 键 9/20、审计中位 1/max 2 px、≤1 px 12/20、Pass2 8/20、307 键/470.0s；三套独立 live 0.60/0.55/0.70=37/60=0.617；失败均 1–2 键边界；仍低 M565 18/20；M486 §8 下一步 M636 推理时平移等变 TTA 离线研究；只读 0 训练/0 采集） |
| 2026-12-26 | v3.81 | M636 推理时平移等变 TTA 离线研究 636-ok（shift5 三套一致改善 five_12345 视觉 0.280→0.250/0.263→0.257/0.374→0.332 与 clamp MAE/hit1，但 ≤1 键不一致 0.50/0.40/0.35 未达 live 门槛 → 记录混合结果停止该方向；0 训练/0 采集 32.6s） |
| 2026-12-26 | v3.82 | M637 M636 收口 + 路线决策：§6.3.27（平移 TTA shift5 三套一致改善 five_12345 视觉 0.280→0.250/0.263→0.257/0.374→0.332 与 clamp MAE 0.70→0.65/0.50→0.45/0.80→0.65、hit1 +0.05，但 ≤1 键不一致 0.50/0.40/0.35，预注册 live 门槛未达 → 混合结果停止；M486 §8 下一步 M638 离线聚合方式研究；只读 0 训练/0 采集） |
| 2026-12-26 | v3.83 | M638 离线聚合方式研究 638-ok（负结果：mean 三套全面优于 median/trimmed，five_12345 视觉 0.280/0.263/0.374 vs 0.486/0.404/0.541 与 0.440/0.350/0.521；≤1 键全面下降；未达 live 门槛停止；0 训练/0 采集 5.4s） |
| 2026-12-26 | v3.84 | M639 M638 收口 + 路线决策：§6.3.28（mean 三套全面优于 median/trimmed：five_12345 视觉 0.280/0.263/0.374 vs 0.486/0.404/0.541 与 0.440/0.350/0.521；≤1 键 0.50/0.50/0.30 vs 0.30/0.30/0.05 与 0.35/0.35/0.10；负结果停止聚合方向；M486 §8 下一步 M640 残差偏差阻塞性诊断；只读 0 训练/0 采集） |
| 2026-12-26 | v3.85 | M640 阻塞性仪器残差偏差诊断 640-ok（five_12345 幅度收缩 9%：幅度比 0.910/三套 0.905/0.899/0.922、斜率 0.964；边界区 0.938；大位移 >12 键更难 0.372 px/≤1 键 0.364 vs 6–12 键 0.225/0.519；six 0.875、seed5 0.838；0 训练/0 采集 6.5s） |
| 2026-12-26 | v3.86 | M641 M640 收口 + 路线决策：§6.3.29（M640 诊断：five_12345 系统性幅度收缩 9% 幅度比 0.910/三套 0.905/0.899/0.922、signed error≈0、斜率 0.964；边界区 0.938；大位移 >12 键更难 0.372 px/≤1 键 0.364 vs 6–12 键 0.225/0.519；six 0.875/seed5 0.838；解释 live Pass2 近零饱和；候选训练目标仅记录；M486 §8 下一步 M642 次日加权损失 seed6 准备不训练；只读 0 训练/0 采集） |
| 2026-12-26 | v3.87 | M642 次日训练准备 642-prep-ok（加权 |y| MSE seed6 预注册 M642/M643 + 脚本 m643_weighted_loss_seed6_train.py；py_compile OK、预算闸门自测 blocked_by_budget 3/3、nightly_audit --fast PASS；0 训练/0 采集） |
| 2026-12-26 | v3.88 | M644 训练域幅度诊断 + 训练样本增益校正 644-ok（负结果：训练域 five_12345 幅度比 1.023/斜率 1.029/g_ls 0.977；GIMP 0.910 为域偏移；训练增益应用 GIMP 三套 0.280→0.306/0.263→0.279/0.374→0.415 变差 → 停止零训练增益校正；M643 闸门 blocked_by_budget 3/3；0 训练/0 采集 68.3s） |
| 2026-12-26 | v3.89 | M645 M644 收口 + 路线决策：§6.3.30（训练域 five_12345 幅度比 1.023/斜率 1.029/g_ls 0.977 无收缩 vs GIMP 0.910 为域偏移；训练增益 0.977 应用 GIMP 0.280→0.306/0.263→0.279/0.374→0.415 变差 → 停止零训练增益校正；M643 加权损失训练排队待跨日；只读 0 训练/0 采集） |
| 2026-12-26 | v3.90 | M646 训练域扩增 Scribus seed63 采集 646-collect-ok（20/20 valid、27 步、107 帧/87 unique（20 intentional identity dup）、检测器 20/20、无残留/QGIS ok、366.2s；0 训练 1 采集；GIMP 留出未动） |
| 2026-12-26 | v3.91 | M647 训练域扩增 Inkscape v7 seed63 采集 647-collect-ok（20/20 valid、29 步、109 帧/89 unique、20 intentional identity dup、检测器 18/20、无残留/QGIS ok、484.0s；0 训练 1 采集；GIMP 留出未动） |
| 2026-12-26 | v3.92 | M648 训练域扩增 Blender v1 seed63 采集 648-partial（19/20 valid，task11 magenta_not_detected；20 步、99 帧/75 unique、0 bad png、检测器 17/19、无残留/QGIS ok、947.2s；seed63 三 app 59 有效任务；0 训练 1 采集） |
| 2026-12-26 | v3.93 | M649 M648 收口 + 扩增数据集核对计划：§6.3.31（seed63 三 app 扩增：Scribus 20/20、Inkscape 20/20、Blender 19/20 partial task11 magenta_not_detected = 59 有效任务约 +100–120 样本；GIMP 留出未动；M486 §8 下一步 M650 扩增数据集构建核对；只读 0 训练/0 采集） |
| 2026-12-26 | v3.94 | M650 扩增训练域数据集构建核对 650-ok（旧 387 + seed63 新 134 = 521 样本 +34.6%；Scribus 47/Inkscape 49/Blender 38；剔除 Blender task11；0 gimp/0 缺失/0 重复；位移分布 325/111/85；0 训练/0 采集 1.44s） |
| 2026-12-26 | v3.95 | M651 扩增数据 seed7 加权损失训练准备 651-prep-ok（M651/M652 预注册 + m652_weighted_loss_seed7_expanded_train.py 就绪（521 样本）；py_compile OK、闸门 blocked_by_budget 3/3、nightly_audit --fast PASS；0 训练/0 采集） |
| 2026-12-27 | v3.96 | M643 |y| 加权损失 seed6 训练+GIMP 三套评估 643-ok（负结果：seed6 TTA 1.124/1.164/1.441 px、≤1 键 0.05、clamp MAE 3.3–3.85；five_12346 0.350/0.357/0.526 vs 基线 0.280/0.263/0.374 变差，six_123456 0.344/0.338/0.515；无一致收益 → 负结果停止；1 训练 16.1min 0 采集；跨日预算 1/3） |
| 2026-12-27 | v3.97 | M652 扩增 521 样本 |y| 加权损失 seed7 训练+三套评估 652-ok（负结果：seed7 TTA 0.742/0.702/1.043 px、≤1 键 0.25/0.15/0.05、clamp MAE 2.1/2.1/2.8；five_23457 0.374/0.333/0.470、six_123457 0.347/0.313/0.477 vs 基线 0.280/0.263/0.374 变差；加权损失路线停止；1 训练 16.0min 0 采集；预算 2/3） |
| 2026-12-27 | v3.98 | M653 扩增 521 样本无加权 MSE seed8 训练+三套评估 653-ok（负结果：seed8 TTA 3.97/3.77/3.70 px、≤1 键 0.05/0.05/0.00、clamp MAE 10.55/10.10/6.55；five_23458 0.644/0.623/0.488、six_123458 0.609/0.614/0.428 vs 基线 0.280/0.263/0.374；扩增/加权训练路线三次负结果停止，保持 five_12345；1 训练 15.3min 0 采集；预算 3/3 满） |
| 2026-12-27 | v3.99 | M654 M643/M652/M653 三次训练尝试收口 + H' 边界台账：§6.3.32（加权 seed6 1.12–1.44 px、加权扩增 seed7 0.70–1.04 px、无加权扩增 seed8 3.70–3.97 px 崩溃；集成均未超 five_12345 基线；三条训练改造路线关闭，保持 five_12345；M486 §8 边界台账与剩余选项；只读 0 训练/0 采集） |
| 2026-12-27 | v3.100 | M655 H' 边界决策摘要与待命：§6.3.33（最佳策略 five_12345 live 37/60=0.617/离线 0.263–0.374 px 平均 ≤1 键 0.433；已关闭路线清单；剩余选项预训练骨干/新任务族/记录边界需授权；只读 0 训练/0 采集） |
| 2026-12-27 | v3.101 | M657 预训练骨干路线 v1 657-ok（负结果：Florence-2-base 0.23B 冻结特征 + MLP/ridge 读数器在 GIMP 三套 29.0–33.5 px / 5.5–6.7 px、≤1 键 0，远差于 five_12345 0.263–0.374 px；0 采集 63.9s；>1e8 已授权；下一步 M658 窗口内微调 Florence 视觉塔或 Qwen3-VL-8B 4-bit） |
| 2026-12-27 | v3.102 | H' 深度复盘与路线重构见 `docs/H_PRIME_DEEP_REVIEW.md`（目标分层 C1/C2/C3、现有路线证伪根因、新范式合成数据+学习型主动探测+蒸馏、S0–S5 计划与停止规则；M658 改为 S0 合成渲染器；0 训练/0 采集） |
| 2026-12-27 | v3.103 | M658 合成视觉+动力学环境与简单基线 658-ok（base 2000+holdout 600；真实训练域 238 任务动力学对比；固定/LS 在线辨识 base 100%/100%、holdout 66.7%/59.0%；GIMP template_match 0.19–0.21 px/≤1 键 0.55–0.65、phase 2.6–3.3 px/0、M550 循环 0.0001 px*；0 采集/0 训练） |
| 2026-12-27 | v3.104 | M659 合成预训练紧凑可微对准网络 659-ok（验收失败停止：98,785 参数 60ep 30.05min；synth base 0.534 px/le1 0.557、holdout 80.61 px 越界崩溃、GIMP 0.836/0.831/1.176 px/le1 0.15/0.20/0.15；验收未过→停网络路线，转传统 template_match+系统辨识；0 采集） |
| 2026-12-27 | v3.105 | M660 传统 template match + 在线 LS 系统辨识闭环 660-ok（GIMP live 19/20=0.95、≤0.5 键 19/20、审计中位 1/max 7 px、≤1 px 18/20、总键 304、484.8s；超过 M565 18/20 与 five_12345 0.617；合成闭环 base 47–51%/holdout 34–44%；task14 视觉离群+red_not_detected；0 训练/0 采集） |
| 2026-12-27 | v3.106 | M661 M660 收口 + 学习型探测计划：§6.3.34（M660 template_match+LS GIMP live 19/20=0.95、≤0.5 键 19/20、审计中位 1/max 7 px、304 键/484.8s；超 M565 18/20 与 five_12345 0.617；task14 视觉离群+red_not_detected；合成闭环 base 47–51%/holdout 34–44%；M486 §8 下一步 M662 学习型探测/机制自适应 + 冻结 template match；只读 0 训练/0 采集） |
| 2026-12-27 | v3.107 | M662 小模型学习型探测/机制自适应策略 662-ok（合成验收失败：base fixed/LS 100%/100% vs learned 69.2%；holdout fixed 59.4%/LS 48.2%/learned 59.2%、总键 32.7、gain 误差 0.526；不跑 GIMP live，停止学习型探测路线；保留 M660 19/20=0.95；0 采集） |
| 2026-12-27 | v3.108 | M663 M662 收口 + 预训练微调窗口计划：§6.3.35（M662 tiny MLP <3k 参数 4000 episodes 48.4s；base fixed/LS 100%/100% vs learned 69.2%；holdout fixed 59.4%/LS 48.2%/learned 59.2%、gain 0.526；验收未达→不跑 GIMP live，停止学习型探测；保留 M660 19/20=0.95；M486 §8 剩余学习方向窗口门控 Florence DaViT 微调计划；只读 0 训练/0 采集） |
| 2026-12-27 | v3.109 | M664 Florence DaViT 视觉塔微调+池化差分流头 664-ok（验收失败：93.5M 参数、6ep 18.2min、MSE 59.97→59.80；synth base 10.18 px/holdout 88.46 px；GIMP 2.85/3.07/3.47 px、≤1 键 0；停止预训练微调路线；保留 M660 19/20=0.95 与 five_12345 0.617；0 采集） |
| 2026-12-27 | v3.110 | M665 M664 收口 + H' 最终边界：§6.3.36（M664 93.5M 微调 MSE 59.97→59.80、synth base 10.18/holdout 88.46 px、GIMP 2.85/3.07/3.47 px ≤1 键 0；全部学习路线关闭；非学习 M660 19/20=0.95 最佳，学习 five_12345 37/60=0.617；10¹⁰ 未测；状态转只读待命；只读 0 训练/0 采集） |
| 2026-12-28 | v3.111 | M667 窗口内 Qwen3-VL-8B 4-bit 零样本教师探针 667-ok（不可行关闭：GIMP 中心 MAE 17.41 px、位移 MAE 4.30 px、≤1 键 0/20；合成 20.30 px/0/20；teacher_viable False → 不做蒸馏关闭教师路线；0 训练/0 采集 61.3s） |
| 2026-12-28 | v3.112 | M668 混合域 98,785 参数 FFT 互相关对准网络 668-ok（验收失败停止：5521 对 30ep 21.35min；base 1.457 px/holdout realistic 1.081 px；GIMP 0.744/0.787/0.663 px、≤1 键 0.15/0.15/0.10；coarse-only 0.301/0.234/0.184 px；0 采集；下一步 M669 学习视觉+在线 LS 闭环 live） |
| 2026-12-28 | v3.113 | M669 冻结学习视觉 five_12345 TTA（68.5M<10⁸）+ M660 通用在线 LS 闭环 GIMP seed60 fresh-XCF live **669-live-ok / C1 met**（≤1 键 20/20=1.00、≤0.5 键 14/20=0.70、审计 median/max 1.0/1.0px 20/20≤1px、总键 272、454.9s、QGIS ok 无残留；0 训练/0 采集；超 M565 0.90 与 M660 0.95；10¹⁰ 未测；下一步 M670 seed61/62 跨规格 live） |
| 2026-12-28 | v3.114 | M670 跨规格复验 **670-live-ok**（seed61 20/20=1.00、seed62 19/20=0.95；40 合 39/40=0.975；与 M669 合 60 任务 59/60=0.9833、审计 ≤1px 58/60=0.967；唯一失败 seed62 task11 视觉卡滞 19px；QGIS ok 无残留；0 训练/0 采集 1044.6s；巩固 C1；10¹⁰ 未测；下一步 M671 收口 §6.3.37） |
| 2026-12-28 | v3.115 | M671 C1 最终收口 **671-ok**：§6.3.37（M669+M670 三套规格 60 任务 live 59/60=0.9833 ≤1 键、≤0.5 键 38/60=0.6333、审计 median 0.0/max 19.0px、≤1px 58/60=0.9667、总键 991；对照 M565 0.90 / M660 0.95 / 纯学习 0.617；失败模式 seed62 task11 视觉卡滞 19px、seed61 task18 审计 2px；claim/evidence 矩阵；诚实边界：学习视觉 68.5M + 解析在线 LS、GIMP 单 app 留出、10¹⁰ 未测/无权重不宣称打平；只读 0 训练/0 采集/0 推理） |
| 2026-12-28 | v3.116 | M672 非画布通用 GUI 多开源应用 probe+live **672-ok**（承认 C1 仅 canvas；装入 Notepad++/LibreOffice/Firefox/VLC/SumatraPDF；live 冻结 7,745 参数 M220 策略+通用反馈：Notepad++ 2/3、VS Code 3/3 M672_OK 文件校验、VLC 3/3，合计 8/9；LibreOffice/SumatraPDF probe 可用，Firefox window_not_found blocker；0 训练/0 采集 174.1s） |
| 2026-12-28 | v3.117 | M673 非画布扩展 **673-ok**（LibreOffice Writer 2/3 另存为对话框取消、SumatraPDF 3/3 翻页 UIA、Firefox 3/3 本地 HTML 表单 M673_OK 提交标题校验；合计 8/9；累计 6 个开源非画布 app live；冻结 7,745 参数 M220 策略；0 训练/0 采集 159.5s；无残留） |
| 2026-12-28 | v3.118 | M674 非画布扩展 **674-ok**（Calc 3/3 ODS content.xml 校验；Firefox 3/3 复选框+下拉表单标题 M674 true blue；VS Code 另存为对话框 0/3 严格：取消/关闭/文件未变均通过但 UIA+46–71/pd 0.33–0.36；累计 7 开源非画布 app live；0 训练/0 采集 162.2s；无残留） |
| 2026-12-28 | v3.119 | M675 非画布扩展 4 **675-ok**（Explorer 3/3、VLC Ctrl+O 对话框取消 3/3；VS Code Save As 取消后新增 52 UIA 元素为异步 Copilot 面板/通知 pd 0.343；0 训练/0 采集 95.9s；累计 8 应用非画布 live；下一步 M676 screenshot-only 标注数据集与定位基线） |
| 2026-12-28 | v3.120 | M676 非画布 screenshot-only 数据集+基线 **676-ok**（13 截图/890 UIA 标注框；Qwen3-VL-8B 4-bit 零样本 0/40、1.45s/条、800×450 下采样；Explorer UIA 0 缺口；全分辨率超 90min 终止；0 训练 197.7s；下一步 M677 合成 GUI 渲染器+小型 screenshot-only 定位模型） |
| 2026-12-28 | v3.121 | M677 合成 GUI 渲染器+107,249 参数 screenshot-only 定位模型 **677-ok（验收未达）**（合成 holdout 217/500=0.434；真实迁移 3/93=0.032 holdout 0/10 左上角巧合；1 训练 141.9s；0 采集；下一步 M678 per-word 热图头+stride4+60ep） |
| 2026-12-28 | v3.122 | M678 非画布 screenshot-only 定位 v2 **678-ok/合成达标**（53,342 参数 per-word 46 通道热图头 stride-4 cell=4px 30ep 230.5s；合成 holdout 374/500=0.748；真实 M676 零样本 0/93 域差；1 训练 0 采集；下一步 M679 扩容真实标注+高分辨率） |
| 2026-12-28 | v3.123 | M679 真实集扩容+域差诊断 **679-ok**（34 截图/2533 UIA 标注/318 词表匹配；M678 合成-only 模型 512/1024/1280 零样本均 0/318；Explorer UIA 0、VLC 菜单匹配缺口；0 训练/0 采集 127.9s；下一步 M680 真实域微调） |
| 2026-12-28 | v3.124 | M680 真实域混合微调 **680-ok（真实信号 0.151 但关闭按钮捷径）**（M679 train 305+合成 rehearsal 1:1 1024×576 12ep 88.2s；真实 48/318=0.151、holdout SumatraPDF 2/13 均关闭按钮、1280 0.110；合成 0.748→0.428 遗忘；1 训练 0 采集；下一步 M681 扩词表+多分辨率） |
| 2026-12-28 | v3.125 | M681 扩展词表 100+多分辨率联合训练 **681-ok（仍捷径）**（56,852 参数；合成 127/400=0.318；真实 1024 29/1656=0.0175 其中 26/29 为左上角系统图标、holdout 2/122 均系统；1280 22/1656；1 训练 94.1s 0 采集；下一步 M682 原生像素裁剪） |
| 2026-12-28 | v3.126 | M682 原生像素裁剪真实定位 **682-ok / 首个非捷径真实信号**（54,252 参数 vocab=60 过滤 系统/关闭 等捷径 15ep 32.2s；train crops 345/750=0.460；holdout SumatraPDF crops 17/336=0.051 vs chance 0.0196，命中词 打开/帮助/修改日期/本地磁盘；1 训练 0 采集；下一步 M683 扩容真实数据+新应用评估） |
| 2026-12-28 | v3.127 | M683 新状态/新应用扩容 **683-ok**（16 截图/283 标注；VLC 7 菜单/NPP prefs/Writer+Calc 属性选项/Sumatra zoom；Explorer/Obsidian/FreeCAD UIA 0；M682 crop 在新状态 12/48=0.25 vs 随机 0.0155 标签 帮助/打开/视图；0 训练/0 采集 81.7s；下一步 M684 crop v2） |
| 2026-12-28 | v3.128 | M684 合并真实 crop v2 **684-ok（holdout 未提升）**（55,552 参数 vocab80 20ep 53.0s；50 截图/1418 匹配；holdout SumatraPDF 17/342=0.0497 vs 随机 0.0194；train 491/1200=0.409；标签多样非捷径；1 训练 0 采集；下一步 M685 扩容第二轮） |
| 2026-12-28 | v3.129 | M685 数据扩容第二轮+crop v3 **685-ok（提升）**（15 截图/574 标注；VLC popup 合并、Writer 字符/插入表格、Calc 单元格对话框、还原窗口布局；Explorer UIA 3 次失败停止；65 截图/1602 匹配 vocab80 55,552 参数 25ep 79.5s；holdout SumatraPDF 23/333=0.0691 vs 随机 0.0196，train 693/1200=0.578；1 训练 0 采集 168.2s；下一步 M686 crop v4） |
| 2026-12-28 | v3.130 | M686 扩容第三轮+crop v4 **686-ok（holdout 持平）**（12 截图/822 标注；77 截图/1987 匹配 55,552 参数 30ep 111.9s；holdout SumatraPDF 22/333=0.0661 vs 随机 0.0197；train 711/1200=0.593；标签 修改日期/打开/帮助/名称；1 训练 0 采集 194.2s；下一步 M687 容量+增强） |
| 2026-12-28 | v3.131 | M687 crop v5 容量+增强 **687-ok 突破 plateau**（197,360 参数 GuiGroundV5 35ep 255.1s；holdout SumatraPDF 42/333=0.1261 vs 随机 0.0197（M686 0.0661）；train 907/1200=0.756（0.593）；标签 打开/修改日期/名称/帮助/类型/大小；1 训练 0 采集 262.2s；下一步 M688 crop v6 更大容量/增强） |
| 2026-12-28 | v3.132 | M688 crop v6 更大容量+更强增强 **688-ok（holdout 下降）**（583,856 参数 40ep 567.3s；holdout SumatraPDF 28/333=0.0841 vs M687 0.1261；train 895/1200=0.746 vs 0.756；M687 197k 温和增强仍最佳；1 训练 0 采集 576.7s；下一步 M689 集成/TTA） |
| 2026-12-28 | v3.133 | M689 seed1+2-seed 集成/尺度 TTA **689-ok（holdout 未提升）**（seed0 42/333=0.1261、seed1 25/333=0.0751、ens 38/333=0.1141、TTA 0.0841/0.0751/0.0811；train ens 0.777/ens+TTA 0.784；M687 seed0 仍最佳；1 训练 ~4.27min 0 采集；下一步 M690 Chrome headless web GUI 数据+crop v7） |
| 2026-12-29 | v3.134 | M690 Chrome headless Web GUI 数据+crop v7 **690-ok（负结果）**（75 页/3650 控件渲染 51s；真实 holdout 23/333=6.91% vs M687 12.61%；真实 train 0.603 vs 0.756；web holdout 4.67% < 随机 6.32%；1 训练 252.3s 0 采集；M687 仍最佳；下一步 M691 全屏滑窗定位评估） |
| 2026-12-29 | v3.135 | M691 M687 最佳模型全屏滑窗评估 **691-ok**（holdout SumatraPDF 2/111=1.80% vs 随机 0.000786、stride 64×48 同；train 8 屏 261/351=74.36%；0 训练/0 采集 21.3s；下一步 M692 全屏 softmax/contrastive 聚合校准） |
| 2026-12-29 | v3.136 | M692 全屏聚合校准 **692-ok（负结果）**（raw_max holdout 2/111=1.80%/train 261/351=74.36%；prob_max/margin_max/prob_mean/best_window_margin 均更差 holdout≤1/111、train 0.19–0.58；0 训练/0 采集 16.5s；下一步 M693 正则化） |
| 2026-12-29 | v3.137 | M693 正则化 crop v8 **693-ok（负结果）**（Spatial Dropout p0.2+wd1e-4+50ep 368.1s；holdout 12/333=3.60% vs M687 12.61%；train 0.659 vs 0.756；1 训练 0 采集；M687 仍最佳；下一步 M694 冻结 DaViT 特征+上采样头） |
| 2026-12-29 | v3.138 | M694 冻结 DaViT 90.4M 特征+289k 上采样头 **694-ok（持平略低）**（总参数 90,657,104<10⁸；holdout SumatraPDF 39/333=11.71% vs M687 12.61%；train 0.649 vs 0.756；特征 212.2s+头 210.6s 1 训练 0 采集；下一步 M695 端到端微调） |
| 2026-12-29 | v3.139 | M695 DaViT 90.4M+289k 头端到端微调 **695-ok（负结果）**（total 90,657,104<10⁸；holdout 36/333=10.81% vs M687 12.61%；train 979/1200=81.58% vs 0.756 过拟合；14.71min 1 训练 0 采集；M687 仍最佳；下一步 M696 真实应用数据扩展采集） |
| 2026-12-29 | v3.140 | M696 真实应用采集 round 4 **696-capture-ok**（20 新截图/1050 标注/8 应用 114.5s 0 训练；VS Code/Firefox 首次 UIA 成功，Impress/Draw 新增，旧 vocab80 匹配 140，英文标签 0 匹配需多语言词表；清理通过；下一步 M697 crop v9 + Firefox 第二 holdout） |
| 2026-12-29 | v3.141 | M697 crop v9 97 截图+多语言 V=160+Firefox holdout **697-ok（负结果）**（legacy holdout 23/333=6.91% vs M687 12.61%；Firefox 2/36=5.56%；train 0.7192；4.32min 1 训练 0 采集；下一步 M698 旧 vocab80+97 截图消融） |
| 2026-12-29 | v3.142 | M698 crop v10 消融（旧 V=80+97 截图） **698-ok**（legacy holdout 38/333=11.41% vs M697 6.91%/M687 12.61%；SumatraPDF 全匹配 42/351=11.97%；train 0.7508；4.19min 1 训练 0 采集；证实词表稀释；下一步 M699 RapidOCR 全屏评估 blocking-instrument） |
| 2026-12-29 | v3.143 | M699 离线 RapidOCR 全屏定位 **699-ok（blocking-instrument 0 训练/0 采集）**（holdout SumatraPDF 111 top1 5/111=4.50% vs 滑窗 1.80%；train strict 覆盖 3.70%/conditional 84.6%、loose 覆盖 25.36%；发现 open_dialog 96/111 标注为重复列头 UIA 假象；下一步 M700 上采样/分块 OCR + GT 去重审计） |
| 2026-12-29 | v3.144 | M700 OCR 预处理 sweep+GT 重复审计+冻结 M687 去重重评 **700-ok**（0 训练/0 采集 302.8s；数据集重复 17.39%（915/5262），legacy holdout 99/111 重复；OCR 预处理未提升召回 train strict 3.4–4.6%/loose 25–30%；M687 42/333 拆分重复标签 9.09%、唯一标签 41.67%；下一步 M701 tile3/低阈值 sweep） |
| 2026-12-29 | v3.145 | M701 OCR 召回抢救 sweep 2 **701-ok（未突破，记录 OCR 边界）**（train strict 覆盖 3.42–3.99%/loose 最高 31.62%，holdout top1 4.50%；0 训练/0 采集 345.5s；下一步 M702 去重 GT 训练 crop v11） |
| 2026-12-29 | v3.146 | M702 crop v11 去重 GT 重训 **702-ok（负结果）**（去 393/2009 重复后 train 1616；legacy 34/333=10.21% vs M687 12.61%；unique 6/36=16.67% vs 41.67%；dedup_first 25.49% vs 33.33%；train dedup 86.92%；4.18min 1 训练 0 采集；M687 仍最佳，下一步 M703 live UIA 新应用任务） |
| 2026-12-29 | v3.147 | M703 live 新应用任务 **partial 0/3**（Impress 保存成功文字未落地；Firefox 误选 Search TabItem；VS Code Ctrl+Shift+S 未弹框/基线 UIA 不稳；230.9s 0 训练/0 采集；M220 ranker OK；下一步 M704 修正重跑） |
| 2026-12-29 | v3.148 | M704 live 修复重跑 **partial 0/3 严格/功能前进**（Firefox 输入 tracking 命中+视觉恢复 pd 0.002/1 UIA 残差；VS Code 对话框+Cancel+稳定+文件未变 3/3 仅基线早于 Chat 面板加载；Impress 根因=模板选择模态框；216.2s 0 训练/0 采集；下一步 M705 第 3 次尝试） |
| 2026-12-29 | v3.149 | M705 live 新应用任务第 3 次 **705-ok（2/3 任务 3/3）**（Firefox prefs 搜索 3/3 视觉恢复 pd 0.0023–0.0030/动态残差 1–2；VS Code Save As 取消严格恢复 3/3 uia 0/0 pd≤0.0023 基线稳定化 8–10 轮；Impress 模板模态框边界按 §5 放弃；241.9s 0 训练/0 采集；下一步 M706 NPP Replace 可逆闭环） |
| 2026-12-29 | v3.150 | M706 Notepad++ Replace All 可逆文件反馈闭环 **706-ok 3/3**（对话框 #32770/33 候选，M220 双向 selected_correct 3/3；磁盘 NEW=2/OLD=0、反向 equals_original 3/3；89.8s 0 训练/0 采集；下一步 M707 三应用 live 任务） |
| 2026-12-29 | v3.151 | M707 live suite round 2 **partial 1/3**（Firefox addons 搜索 2/3；VLC Preferences 取消 1/3 严格恢复+误选 tooltip 窗；VS Code Settings 搜索框非 UIA Edit 0/3；154.6s 0 训练/0 采集；下一步 M708 修复重跑） |
| 2026-12-29 | v3.152 | M708 live suite round2 修复重跑 **708-ok 2/3**（VLC Preferences 取消严格恢复 3/3 pd≤0.00173 uia 0/0；Firefox addons 搜索 2/3；VS Code Settings 搜索 3/3 命中 8 wrap 文本但恢复 0/3 Ctrl+W 进 Welcome；227.3s 0 训练/0 采集；下一步 M709 设置页基线恢复） |
| 2026-12-29 | v3.153 | M709 VS Code Settings 搜索+恢复第 3 次 **partial 0/3 恢复**（搜索 3/3 命中 10 条 wrap 文本 pd 2.09；清除后设置列表虚拟化差异 pd_r 0.40/added 12/removed 10；第 3 次失败按 §5 放弃；172.3s 0 训练/0 采集；下一步 M710 五任务 live 套件 v1） |
| 2026-12-29 | v3.154 | M710 非画布 live 闭环套件 v1 **710-ok 5/5 任务 14/15 trials**（NPP 3/3；VLC prefs 3/3；FF prefs 2/3；FF addons 3/3；VSC Save As 3/3；328.5s 0 训练/0 采集；下一步 M711 菜单驱动 NPP/VLC 任务） |
| 2026-12-29 | v3.155 | M711 菜单驱动 live **partial 1/2**（NPP Search→Replace 可逆 3/3 磁盘验证+恢复；VLC 工具→偏好设置 0/3 因实际标签 `偏好设置(P) Ctrl+P` 未匹配；121.8s 0 训练/0 采集；下一步 M712 修正标签） |
| 2026-12-29 | v3.156 | M712 VLC 菜单 工具→偏好设置→Cancel 严格恢复 **712-ok 3/3**（M220 菜单/弹出项/Cancel 均 selected 3/3；closed 3/3，pd_restore 0.0328/0.0326/0.0325，uia 0/0；67.5s 0 训练/0 采集；菜单驱动 2/2 达标；下一步 M713 七任务套件 v2） |
| 2026-12-29 | v3.157 | M713 非画布 live 闭环套件 v2 **713-ok 7/7 任务 19/21 trials**（NPP 键盘+菜单均 3/3；VLC 键盘+菜单均 3/3 严格恢复；FF prefs 2/3；FF addons 3/3；VSC Save As 2/3；360.4s 0 训练/0 采集；下一步 M714 冻结 crop 模型 M696 新屏零样本泛化评估） |
| 2026-12-29 | v3.158 | M714 冻结 crop 模型 M696 新屏零样本泛化 **714-ok**（0 训练/0 采集 4.2s；M687 零样本 315/420=75.00% unique 79.42% Impress 81.7%/Draw 74.9%/VLC 88.9%/Sumatra 新状态 44.4%/NPP 20%；M698 83.57%/M702 83.33% 对照；M702 Sumatra 0/18；下一步 M715 全屏滑窗 M696 评估） |
| 2026-12-29 | v3.159 | M715 冻结 M687 全屏滑窗 M696 新屏零样本 **715-ok**（0 训练/0 采集 7.7s；75/140=53.57% unique 60.87% chance 139×；VLC 88.9%/Draw 57.9%/Impress 54.8%；NPP 0/5/Sumatra 0/6/Obsidian 0/1；对比 M691 1.80%/crop 75%；下一步 M716 全屏消融） |
| 2026-12-29 | v3.160 | M716 M696 全屏消融 **716-ok**（0 训练/0 采集 50.6s；M687/M698/M702 全屏均 ~53% unique ~0.59–0.61；stride 64×48 无改善；prob_max 31.43%/margin_max 26.43% 更差；跨风格 0–1/12；下一步 M717 live screenshot-only VLC 帮助菜单闭环） |
| 2026-12-29 | v3.161 | M717 live screenshot-only VLC 帮助菜单试点 **partial 0/3**（预测 0/3 在 GT 内；pixdiff 入参 PIL Image bug 中断闭环；17.3s 0 训练/0 采集；下一步 M718 修复+3 目标×3 trials） |
| 2026-12-29 | v3.162 | M718 修复后多目标 screenshot-only live **partial 0/3 严格**（pred_in_gt 6/9：媒体 3/3、视图 3/3、帮助 0/3；popup 反馈 9/9；Esc 后 pd_restore 0.186–0.274 疑 hover 残差→restored 0/9；61.8s 0 训练/0 采集；下一步 M719 移鼠标中性位置+收紧判据） |
| 2026-12-29 | v3.163 | M719 live screenshot-only 第 3 次 **partial 0/3 严格（uint8 pixdiff 回绕 bug）**（pred_in_gt 6/9 媒体/视图 3/3 帮助 0/3；popup 9/9 popup_after_esc 0/9；后验 float mean|Δ| 0.040 <0.05 恢复实际成功；68.9s 0 训练/0 采集；下一步 M720 float32 重跑确认） |
| 2026-12-29 | v3.164 | M720 float32 确认 live screenshot-only 闭环 **720-ok 2/3 目标达标**（媒体 3/3、视图 3/3 严格；帮助 0/3；opened 9/9 popup=1；restored 9/9 pd_restore 0.0401–0.0426 <0.05；infer 0.45–0.68s；69.4s 0 训练/0 采集；下一步 M721 新 3 目标复现） |
| 2026-12-29 | v3.165 | M721 live screenshot-only 新 3 目标 **721-ok 2/3 严格达标**（工具 3/3、播放 3/3 严格；播放列表 GT 限 MenuItem 遗漏 Button 实际空间正确；operational 9/9，restored 9/9 pd_restore 0.033–0.041；69.8s 0 训练/0 采集；下一步 M722 角色修正+字幕） |
| 2026-12-29 | v3.166 | M722 live screenshot-only 播放列表角色修正+字幕 **722-ok 6/6 严格（2/2 目标）**（播放列表 3/3 Button toggle restored 0.033；字幕 3/3 popup=1 restored 0.040；46.8s 0 训练/0 采集；累计 6/7 目标 18/21 严格；下一步 M723 七目标统一套件 v1） |
| 2026-12-29 | v3.167 | M723 live screenshot-only VLC 套件 v1 **723-ok 6/7 目标 18/21 严格**（operative/restored 21/21；媒体/视图/工具/播放/播放列表/字幕 3/3；帮助 0/3；pd_restore 0.033–0.042；161.7s 0 训练/0 采集；下一步 M724 LibreOffice Writer 跨应用） |
| 2026-12-29 | v3.168 | M724 跨应用 LibreOffice Writer live screenshot-only **partial 1/2 目标**（`查找与替换` 3/3 严格 pred [526,66] in GT [506,48,33,35] SALSUBFRAME pd_after 1.44 pd_restore 0.0014–0.0042；`直接导出为 PDF` 0/3 pred [946,66] 误定位 pd_r 0.15；145.1s 0 训练/0 采集；下一步 M725 Writer 拼写/打印） |
| 2026-12-29 | v3.169 | M725 Writer live screenshot-only round2 **partial 1/2**（打印 3/3 严格 pred [198,66] pd_r 0.0006–0.0011；拼写 pred_in_gt 3/3 pred [554,70] 开 SALSUBFRAME 但 Esc 未关 wins_after=1 pd_r 1.46；141.5s 0 训练/0 采集；下一步 M726 WM_CLOSE 恢复） |
| 2026-12-29 | v3.170 | M726 Writer `拼写` 恢复修正 **726-ok 3/3 严格**（pred [554,70] in GT [539,48,33,35]；SALSUBFRAME 开 3/3；Esc 未关→WM_CLOSE 3/3→pd_restore 0.00045–0.00176；infer 0.41–0.65s；76.2s 0 训练/0 采集；Writer 3/4 目标 9/9 严格；下一步 M727 Writer 三目标套件 v1） |
| 2026-12-29 | v3.171 | M727 Writer live screenshot-only 套件 v1 **727-ok 3/3 目标 8/9 严格**（打印 3/3、拼写 3/3 WM_CLOSE 恢复、查找与替换 2/3 trial1 过渡残差；两应用 9/10 目标 26/30 严格；229.7s 0 训练/0 采集；下一步 M728 第三应用 Calc） |
| 2026-12-29 | v3.172 | M728 LibreOffice Calc live screenshot-only 套件 **728-ok 3/3 目标 9/9 严格**（查找与替换/打印/拼写各 3/3；pd_restore ≤0.00185；三应用 12/13 应用-目标 35/39 严格；209.5s 0 训练/0 采集；下一步 M729 Calc 直接导出为 PDF/打印预览） |
| 2026-12-29 | v3.173 | M729 Calc round2 **729-ok 2/2 目标 6/6 严格**（直接导出为 PDF 3/3 pred [162,66] pd_restore ≤0.0012；打印预览 3/3 pred [226,70] pd_after 14.83 pd_restore ≤0.0016；143.1s 0 训练/0 采集；Writer PDF 0/3 非系统性边界；三应用 14/16 应用-目标；下一步 M730 跨三应用统一套件 v2） |
| 2026-12-29 | v3.174 | M730 跨三应用统一 live screenshot-only 套件 v2 **730-ok 14/14 目标 42/42 严格 42/42 operational**（VLC 6+Writer 3+Calc 5 各 3/3；pd_restore 全 <0.05；infer 0.37–0.60s；690.9s 0 训练/0 采集；下一步 M731 第四应用 Impress） |
| 2026-12-29 | v3.175 | M731 LibreOffice Impress live screenshot-only **partial 2/3**（模板模态主窗 UIA `关闭` 修正 9/9；直接导出为 PDF 3/3 严格、打印 3/3 严格；拼写 pred_in_gt 3/3 但 WM_CLOSE 后主窗 pd_r 0.55 疑拼写侧栏未关→0/3；290.8s 0 训练/0 采集；下一步 M732 拼写恢复修正） |
| 2026-12-29 | v3.176 | M732 Impress 拼写恢复修正尝试 **partial 0/3**（pred_in_gt 3/3；确认/拼写检查窗 WM_CLOSE closed 3/3、wins_close 0；2×Esc 后 pd_restore 0.5506/0.5513/0.5505；截图诊断右侧属性/布局面板持久改变：格式 16:9屏幕→用户、布局多一行 bbox x1139–2507 y186–1434 → 拼写 side-effect 边界，按 §5 放弃；95.9s 0 训练/0 采集；Impress 保留 PDF/打印 3/3；下一步 M733 第五应用 Draw 三目标） |
| 2026-12-29 | v3.177 | M733 第五应用 LibreOffice Draw（训练未见）live screenshot-only **partial 2/3 目标 6/9 严格、operational/restored 9/9**（PDF 3/3 严格 pred [198,66] in [177,48,33,35] pd_restore ≤0.0019；打印 3/3 严格 pred [230,66] in [210,48,33,35] pd_restore ≤0.0017；图像 0/3 误点打印窗 SALSUBFRAME、opened/restored 3/3 但 pred_in_gt 0/3；240.7s 0 训练/0 采集；五应用 18/22 应用-目标；下一步 M734 五应用统一套件 v3） |
| 2026-12-29 | v3.178 | M734 跨五应用统一 live screenshot-only 套件 v3 **734-ok 18/18 目标 54/54 严格 54/54 operational/restored**（VLC 6+Writer 3+Calc 5+Impress 2+Draw 2 各 3/3；Impress 模板模态主窗 UIA 关闭 6/6；Draw 未见应用 6/6；pd_restore 全 <0.05；infer 0.38–0.59s；1048.3s 0 训练/0 采集；下一步 M735 第六应用 held-out SumatraPDF `打开`/`打印`） |
| 2026-12-30 | v3.179 | M735 第六应用 SumatraPDF（M687 holdout、非 LO）live screenshot-only **partial 0/2 目标 0/6 严格，operational 3/6，restored 3/6**（打开 pred 底部 0/3 in GT、restored 3/3 但语义错动作；打印 pred 底部 0/3、误点系统托盘两次意外打开 Windows 安全中心，已手动 WM_CLOSE 清理并核对桌面；记录 M687 非 LO holdout OOD 边界 + client-area 安全护栏；事后 heat 诊断 打开掩码任务栏后 top-1 命中 GT；52.7s 0 训练/0 采集；下一步 M736 安全护栏复测） |
| 2026-12-30 | v3.180 | M736 SumatraPDF client-area 安全护栏复测 **736-ok**（`打开` 3/3 严格 raw [1234,1410]→掩码 [18,38] in GT [2,26,28,26]，pd_restore ≤0.00161；`打印` 0/3 掩码 [90,34] 不在 GT，pd_after ≤0.00186 无反馈；总严格 3/6 operational 3/6 restored 6/6 guard_violations 0 nonown_new_windows 0；51.7s 0 训练/0 采集；下一步 M737 六应用统一 guarded 套件 v4 20 目标 60 trials） |
| 2026-12-30 | v3.181 | M737 跨六应用统一 guarded live screenshot-only 套件 v4 **737-ok 19/20 目标 57/60 严格 57/60 operational 60/60 restored guard_violations 0 nonown_new 0**（VLC 6 18/18 + Writer 3 9/9 + Calc 5 15/15 + Impress 2 6/6 + Draw 2 6/6 + SumatraPDF 打开 3/3 严格/打印 0/3 OOD 边界；60/60 点击在 client 内；pd_restore 全 <0.05；infer 0.38–0.61s；1057.3s 0 训练/0 采集；下一步 M738 M698 97 屏专用策略边界 guarded 复测） |
| 2026-12-30 | v3.182 | M738 M698 97 屏专用策略边界 guarded 复测 **partial indomain 1/3，总严格 6/15 operational 9/15 restored 12/15 guard 0 nonown 0**（Draw 图像 3/3 严格 pred [662,66] in GT [646,48,33,35] raw [902,1410] 掩码；SumatraPDF 打开 3/3 严格；VLC 帮助 0/3 错菜单；Writer PDF 0/3 pred [942,66] pd_restore 0.148–0.150；SumatraPDF 打印 0/3 pred [406,50]；97 屏数据杠杆不足，M687/M737 仍主证据；223.1s 0 训练/0 采集；下一步 M739 M698 完整 21 目标套件 v5） |
| 2026-12-30 | v3.183 | M739 M698 97 屏专用策略完整 guarded 套件 v5 **739-ok 19/21 目标 57/63 严格 60/63 operational 63/63 restored guard 0 nonown 0**（VLC 6 18/18 + Writer 3 9/9 + Calc 12/15（打印预览 0/3 回归）+ Impress 2 6/6 + Draw 3 9/9（图像 3/3 严格修复）+ SumatraPDF 3/6（打开 3/3、打印 0/3）；M687 M737 19/20 目标 57/60 仍更高目标率；离线 ensemble 诊断支持 M740 2×197k 集成冲 20/21；1143.7s 0 训练/0 采集；下一步 M740） |
| 2026-12-30 | v3.184 | M740 M687+M698 双 197k（394,720 参数）平均 logits 集成 guarded 套件 v6 **740-ok 20/21 目标 60/63 严格 60/63 operational 63/63 restored guard 0 nonown 0**（Calc 打印预览 3/3 恢复 + Draw 图像 3/3 保持 + VLC6 18/18 + Writer3 9/9 + Calc5 15/15 + Impress2 6/6 + Draw3 9/9 + SumatraPDF 打开 3/3 严格/打印 0/3 唯一边界；infer 0.76–0.98s；1162.1s 0 训练/0 采集；新最佳；下一步 M741 Qwen3-VL-8B 4-bit 同输入 63 截图零样本对照） |
| 2026-12-30 | v3.185 | M741 same-input Qwen3-VL-8B 4-bit NF4 零样本基线 **741-ok**（M740 同 63 张 base 截图/21 目标：Qwen 静态点击 hit 1/63=1.59%，0/21 目标 ≥2/3，唯一命中 VLC 视图 r3；加载 21.9s、elapsed 121.5s、gen 中位 1.31s/张、parse_fail 0；对照 M740 394,720 参数集成 live strict 60/63 20/21 目标 guard 0；0 训练/0 采集；Qwen 8B 非 10^10、静态非 live 协议；下一步 M742 同协议 live Qwen baseline） |
| 2026-12-30 | v3.186 | M742 same-protocol live Qwen3-VL-8B 4-bit NF4 基线 **742-ok**（63 live trials；Qwen strict 1/63=1.59%、0/21 目标、operational 31/63、restored 52/63、拒绝 8、parse_fail 0、guard 0 nonown 0；唯一命中 VLC 视图 r3 [358.4,41.6] in GT；对照 M740 394,720 参数集成 live strict 60/63 20/21 目标 guard 0；infer 中位 1.36s；1200.9s 0 训练/0 采集；Qwen 8B 非 10^10、800×450 下采样边界；下一步 M743 1600×900 分辨率公平性对照） |
| 2026-12-30 | v3.187 | M743 Qwen3-VL-8B 4-bit 同输入 1600×900 静态分辨率对照 **743-ok**（无 OOM；hit 6/63=9.52%，2/21 目标：VLC 媒体 3/3 + SumatraPDF 打开 3/3；parse_fail 0；加载 11.9s、gen 中位 3.61s/张、elapsed 257.8s；对照 800×450 1/63/0 目标与 M740 集成 live 60/63/20 目标；分辨率不解释差距；0 训练/0 采集；下一步 M744 1600×900 同协议 live Qwen baseline） |
| 2026-12-30 | v3.188 | M744 1600×900 同协议 live Qwen3-VL-8B 4-bit NF4 公平基线 **744-ok**（63 live trials 完成 guard 0 nonown 0；strict 6/63=9.52%、2/21 目标：VLC 媒体 3/3 + SumatraPDF 打开 3/3；operational 58/63、restored 61/63、refusals 0、parse_fail 0；与静态 M743 1600×900 6 命中一致；infer 中位 3.61s；对照 M740 394,720 参数集成 live strict 60/63 20/21 目标 restored 63/63 infer 0.76–0.98s；1358.8s 0 训练/0 采集；Qwen 8B 非 10^10；下一步 M745 H' capstone 汇总与最终边界报告） |
| 2026-12-30 | v3.189 | M745 H' capstone 证据汇总与 claim-gap 最终边界报告（docs-only，0 训练/0 采集）：`H_PRIME_CAPSTONE_20261230.md` 汇总 M687/M698→M740 394,720 参数集成 live 6 应用 21 目标 20/21 目标 60/63 严格 60/63 operational 63/63 restored guard 0 infer 0.76–0.98s；M741–M744 Qwen3-VL-8B 4-bit 公平对照静态/live 800×450 1/63、1600×900 6/63（2/21 目标）→ 关闭分辨率与协议争议后小集成 60/63 vs 6/63；10^10 离线未测 boundary、live 延迟仅 ~4×（不宣称 1/100）、gen feedback 语义盲区、边界 Sumatra 打印/VLC 帮助/Writer PDF/Impress 拼写；离线候选 6-checkpoint 集成（1,184,160 params）掩码命中 Writer PDF/VLC 帮助，下一步 M746 23 目标 69 trials live 验证） |
| 2026-12-30 | v3.190 | M746 6-checkpoint 均值集成（1,184,160 参数）guarded 套件 v7 **746-ok 21/23 目标 63/69 严格 63/69 operational 66/69 restored guard 0 nonown 0**（VLC 帮助 3/3 严格修复 + Writer PDF 3/3 严格修复；in-domain 21/21 目标 63/63；但 Sumatra 打开回归 0/3 pred [102,38]、打印 0/3 restored 0/3；1357.3s 0 训练/0 采集；M740 20/21 95.24% 仍最佳；诊断不同目标需不同专家子集；下一步 M747 word-conditioned 路由：打开用 2 模型、其余用 6 模型，预期 22/23 66/69） |
| 2026-12-30 | v3.191 | M747 word-conditioned 路由集成（6 冻结 checkpoint 并集 1,184,160 参数）guarded 套件 v8 **747-ok 22/23 目标 66/69=95.65% 严格 66/69 operational 66/69 restored guard 0 nonown 0**（打开→2 模型分支 Sumatra 打开 3/3 严格 pred [18,38] infer 0.76–0.78s；其余 22 目标→6 模型分支 VLC 7/7 21/21（帮助 3/3 修复）+ Writer 4/4 12/12（PDF 3/3 修复）+ Calc 5/5 + Impress 2/2 + Draw 3/3；唯一失败 Sumatra 打印 0/3 pred [362,22] 未恢复 → restored 66/69；1348.6s 0 训练/0 采集；新最佳目标率/严格率；下一步 M748 把 打印 也路由 2 模型冲 restored 69/69） |
| 2026-12-30 | v3.192 | M748 路由 v9（打开+打印→2 模型）guarded 套件 **partial 20/23 目标 57/69 严格 57/69 operational 60/69 restored guard 0 nonown 0**（打印→2 模型达成：Sumatra 打印 restored 3/3 vs M747 0/3，打开 3/3 严格；Calc/Impress/Draw 全严格、Writer PDF 3/3；但 VLC 帮助 pred GT 3/3 restore 0/3 pd_r 0.186–4.016、媒体近并列误点 [62,306] 0/3、视图/Writer 打印/拼写各 2/3 瞬态恢复失败；infer 0.99–5.72s 慢 ~1.5–2×；1653.2s 0 训练/0 采集；M747 仍最佳；下一步 M749 加长恢复等待 + 媒体也走 2 模型稳健重试） |
| 2026-12-30 | v3.193 | M749 路由集成 v10（打开+打印+媒体→2 模型 / 其余 20 目标→6 模型 + 加长恢复等待）guarded 套件 **749-ok 22/23 目标 66/69=95.65% 严格 66/69 operational 69/69 restored=100% guard 0 nonown 0**（VLC 7/7 21/21 严格 incl 媒体 2 模型 3/3 + 帮助 6 模型 3/3；Writer 4/4 12/12 incl PDF 6 模型 3/3；Calc 5/5 15/15；Impress 6/6；Draw 9/9；Sumatra 打开 3/3 严格；打印 0/3 严格边界但 restored 3/3；restore failures 0；infer 0.97–3.48s median 2.95s；1478.1s 0 训练/0 采集；新最佳完整结果；下一步 M750 最小 6 模型路由 hunts infer median ≤1.3s） |
| 2026-12-30 | v3.194 | M750 最小 6 模型路由 v11（帮助+Writer PDF→6 模型；其余 21→2 模型）guarded 套件 **partial 21/23 目标 63/69 严格 64/69 operational 69/69 restored guard 0 nonown 0 infer_median 1.23s≤1.3**（效率达成 2.4× 快于 M749 2.95s；VLC 21/21、Writer 12/12、Impress 6/6、Draw 9/9 全严格；Calc 打印 0/3 唯一失败 pred GT 3/3 但 pd_after 0.001–0.004 无反馈 restored 3/3，判断慢系统下 1.2s 反馈等待不足；Sumatra 打开 3/3、打印 0/3 restored 3/3；1597.7s 0 训练/0 采集；M749 仍最佳；下一步 M751 同路由 + LO 点击后等待 2.0s 重试） |
| 2026-12-30 | v3.195 | M751 最小 6 模型路由 v12（点击后等待 VLC 1.2/LO 2.0/Sumatra 1.6）**partial 22/23 目标、infer_median 0.93s≤1.3（3.2× 快于 M749）、严格 63/69、operational 63/69、restored 66/69、guard 0 nonown 0**（Calc 打印 3/3 严格恢复 pd_r ≤0.0014；3 个非模型瞬态：Writer PDF t1 window_not_found 35s 超时、Impress 打印 t1 window_not_foreground、Impress PDF t3 base 含外部向日葵远程桌面通知浮窗致 pd_r 3.829；Sumatra 打开 3/3 严格、打印 0/3 restored 3/3；1436.0s 0 训练/0 采集；M749 仍最佳完整；下一步 M752 基线双截图稳定门 + LO 60s 超时 + ensure_fg 重试） |
| 2026-12-30 | v3.196 | M752 最小 6 模型路由 v13 环境稳健性重试 **partial 22/23 目标、infer_median 1.08s≤1.3、严格 64/69、operational 64/69、restored 67/69（差 1）、guard 0 nonown 0 errors []**（稳定门/60s 超时/ensure_fg 重试生效；Writer PDF t2 pd_r 0.10635 + Calc 查找 t1 pd_r 0.10581 两处微超阈；Sumatra 打开 3/3 严格、打印 0/3 严格 restored 3/3；1651.8s 0 训练/0 采集；最小路由 3 连败 M750/M751/M752 按 §5 停止，M749 仍最终最佳完整结果；下一步 M753 capstone 文档更新） |
| 2026-12-30 | v3.197 | M753 H' capstone v2.0 最终证据收口（docs-only，0 训练/0 采集/0 live）：`H_PRIME_CAPSTONE_20261230.md` 更新确认 **M749 最终最佳完整结果**（并集 1,184,160 ≤10⁸；固定目标词路由 打开/打印/媒体→2 模型 394,720，其余 20→6 模型；22/23 目标 95.65%、66/69 严格 95.65%、66/69 op、69/69 restored 100%、guard 0 nonown 0、infer median 2.95s、1478.1s；唯一严格边界 Sumatra 打印 0/3 restored 3/3）；完整纳入 M740 2 模型基线（20/21 目标 60/63 严格 restored 63/63 infer 0.76–0.98s）、M746–M748 演进、M750–M752 最小 6 模型路由三次 partial（median 1.23/0.93/1.08s≤1.3；M751/M752 22/23 目标；restored 69/66/67 未同时达 ≥68）与 §5 三连败停止、Qwen 8B 4-bit 公平对照（800×450 1/63 0/21；1600×900 静态/live 6/63 2/21 vs M740 60/63 20/21）、精确参数/存储/延迟比例、10¹⁰ 离线未测 boundary、M735 安全/清理与所有边界/不声明；M754 排队 offline blocking-instrument（0 训练/0 采集/0 live） |
| 2026-12-30 | v3.198 | M754 SumatraPDF `打印` OOD 边界离线阻塞仪诊断 **754-ok（诊断完成；决策 PARTIAL weak/inconclusive frozen signal；0 训练/0 采集/0 live/桌面未触碰；离线 GPU 99.3s）**：24 张已有 base（主集 M749/M752 6 张，复现集 M740–M752 24 张）+ 6 冻结 checkpoint；精确复现 2model [630,50] 6/6 match live；6 单 checkpoint + 63 均匀子集主集 0/6（全 24 0/24）top1 GT 命中；弱 GT 信号：2model GT best [38,50] logit -3.0316、rank 12–14 median 13、margin -0.3599、top20 6/6；6model logit -3.8074、rank 38–41 median 39.5、margin -0.7551、top50 6/6；m698 rank14–16 margin -0.7248 top20 6/6；按预注册 GO=false/NO_GO=false → PARTIAL weak/inconclusive；冻结内无 top1 可恢复信号，不重复冻结 Sumatra `打印` live；M749 主结果不变；capstone 边界行更新精确重放指标；下一步 M755 预注册 + 定向 SumatraPDF `打印` 工具栏新数据采集（≥12 屏/≥200 标注/≥12 GT；显式放弃 Sumatra holdout；0 训练/0 live；collection 1） |
| 2026-12-30 | v3.199 | M755 定向 SumatraPDF `打印` 工具栏新数据采集 **755-capture-ok（collection-only 0 训练/0 live；107.0s；36 唯一 2560×1440 新截图、792 UIA GT 标注、36 个 `打印` GT 箱全部 [30,26,28,26]）**：12 自建多页 PDF × main/find_bar/goto_page = 36/36 唯一屏、36/36 含打印 GT；792 标注（每状态 264；9 docs 23 控件、3 one-page docs 19 控件）；vocab80 匹配 72 条=打印36+打开36（其余 720 非 vocab80）；own pids 12 全结束、12 temp PDF 删除、own/nonown 新窗 0、guard 0、cleanup_ok=true、errors/skipped 空、现有用户 SumatraPDF 无；桌面探测 OK；**显式记录训练后 SumatraPDF 不再 holdout**（targeted augmentation/in-domain）；M749 主结果不变；下一步 M756 预注册训练新 197,360 GuiGroundV5 checkpoint + 离线在 M749/M752 保存 Sumatra print base 上评估（0 采集/0 live；目标离线 top1 ≥5/6 主集/≥20/24 历史且旧目标无回退；失败记负结果/§5 换路） |
| 2026-12-30 | v3.200 | M756 新 SumatraPDF 专家 checkpoint 离线训练+评估 **756-ok（选中 new_alone 197,360 params≤10⁸；1 GPU 训练 265.2s≈4.42min；0 采集/0 live/桌面未触碰；总 337.5s）**：133 screens（M698 97+M755 36），matched 2199（train 2198，holdout 1 obsidian），SumatraPDF 显式移除 holdout（train Sumatra 189=旧117+新72；train labels 打印75/打开97）；精确 M698 配方 35ep/batch32/lr1e-3/seed0/pos20/max1400，loss 0.22296→0.03190；离线 Eval A Sumatra 保存 base 24 张（主集 M749/M752 6）：new_alone 主集 **6/6**、全历史 **24/24** top1 GT 命中 [46,42] in GT [30,26,28,26]（baseline 0/6、0/24 rank13/margin-0.36）；Eval B 旧打印 12 张 **12/12**（Writer/Calc/Impress/Draw 各 3/3）；4 候选全通过按最低 params 选 new_alone；M749 主结果暂不变；10¹⁰ 离线 boundary 不变；下一步 M757 预注册 23 目标 guarded live（打印→new_alone、打开/媒体→M687+M698、其余20→6模型；并集 7×197,360=1,381,520≤10⁸；0 训练/0 采集；判据 23/23 目标、strict≥68/69、restored≥68/69、guard0、nonown0） |
| 2026-12-30 | v3.201 | M757 新 Sumatra 专家 23 目标 guarded live 套件 v1 **partial（23/23 目标达标；strict 68/69；op 68/69；restored 68/69；guard 3/nonown 3；infer median 2.68s；1557.6s；0 训练/0 采集）**：7 checkpoint 并集 1,381,520≤10⁸；打印→M756 new_alone，打开/媒体→M687+M698，其余 20→6 冻结；新模型 live 打印分支 Sumatra pred [46,42] in GT 3/3（infer 0.43–0.45s）+ 旧打印 4 目标 12/12 严格；VLC 21/21、Writer 12/12、Calc 15/15、Impress 6/6、Draw 9/9、Sumatra 打开 3/3 严格；但正确打印点击触发系统打印对话框（trial1 ApplicationFrameWindow 'SumatraPDF - 打印' pid9724；trial2/3 PrintDialog.exe 'Windows 打印' pid35012）被 non-own guard 判 3 次 + trial1 restore 未关闭 pd_r2.33682 → guard0/nonown0 未达判 partial，M749 仍最终最佳完整（22/23 目标 66/69 严格 restored 69/69 guard0）；无可见窗口/own 进程残留，PrintDialog.exe 后台无可见窗未强杀；下一步 M758 预注册预期系统打印对话框分类/关闭/restore 验证后重跑（0 训练/0 采集；判据 23/23 目标、strict≥68/69、restored≥68/69、guard0、nonown_other0） |
| 2026-12-30 | v3.202 | M758 23 目标 guarded live 套件 v2 **758-ok 新最佳完整结果（23/23 目标；strict 69/69=100%；op 69/69；restored 69/69=100%；guard0；nonown_other0；expected_print_dialogs 3 记录/关闭；infer 0.38–2.50s median 2.29s；1479.2s≈24.65min；0 训练/0 采集）**：7 checkpoint 并集 1,381,520≤10⁸；打印→M756 new_alone 197,360、打开/媒体→M687+M698 394,720、其余20→6冻结 1,184,160；新模型 live 打印分支 5 目标 15/15 严格（Sumatra pred [46,42] in GT 3/3 pd_r 0.00052/0.00113/0.00103；旧4应用 12/12；infer 0.38–0.41s）；expected_print_dialogs 3 次均 `SumatraPDF - 打印`/ApplicationFrameWindow/pid9724 记录并由 Esc 关闭（visible_after 0、restore_attempts1、guard0/nonown0）；VLC21/21 Writer12/12 Calc15/15 Impress6/6 Draw9/9 Sumatra6/6；M749 保留历史 22/23；Sumatra 不再显式 holdout（targeted in-domain）；10¹⁰ 离线 boundary 不变；无可见窗口/own进程残留（M757 PrintDialog.exe 后台无可见窗未强杀）；下一步 M759 capstone v3.0 文档收口（docs-only 0 训练/0 采集/0 live） |
| 2026-12-30 | v3.203 | M759 H' capstone v3.0 最终文档收口（docs-only，0 训练/0 采集/0 live）：`H_PRIME_CAPSTONE_20261230.md` v3.0 确认 **M758 新最佳完整结果**（7 checkpoints 并集1,381,520≤10⁸；路由 打印→M756 new_alone197,360、打开/媒体→M687+M698 394,720、其余20→6冻结1,184,160；23/23 目标、strict/op/restored 69/69=100%、guard0、nonown_other0、expected_print_dialogs 3 记录/关闭、infer median2.29s、1479.2s；0 训练/0 采集；新模型打印15/15严格 incl Sumatra[46,42] in GT 3/3）；**M749 历史**（6冻结1,184,160，22/23目标 66/69严格 restored69/69 guard0 median2.95s；Sumatra打印0/3 strict历史保留）；M754/M755/M756/M757/M758 完整证据链、Qwen 8B 同63图/21目标对照（6/63 vs M740 60/63；M758 未重跑Qwen如实注明）、精确参数/存储/延迟比例（并集~5,790×小；文件~5.57MB vs 17.55GB~3,150×；打印分支~8.8–9.5×，全median~1.58×；不宣称1/100）、诚实边界（Sumatra不再显式holdout/targeted in-domain；generic feedback语义盲区；Impress拼写排除；旧vocab80 6应用23目标固定非学习路由；10¹⁰离线未测boundary；不宣称screenshot-only通用GUI已解；M735安全与M757 PrintDialog后台无可见窗/M758预期打印对话框处理）；同步 GOAL v3.176/report v3.203/M486/state v1019；下一步 M760 新 goal-level lever 规划/预注册（0训练/0采集/0live） |
| 2026-12-30 | v3.204 | M760 新 goal-level lever 规划/预注册（docs/offline prep，0 训练/0 采集/0 live）：只读调研已安装开源应用+既有数据，选定 **Notepad++ 为第 7 个开源应用** + 独立 NPP 英文词表/专家 checkpoint + 可逆菜单 + Replace All 磁盘语义验证可选路线。NPP 依据：开源 GPL，M696 4 屏真实标注 80 规范标签（File/Edit/Search/View/Settings/Tools/Replace All/Find what:/Replace with: 等），UIA 矩形明确（File[0,23,33,19]/Edit[33,23,36,19]/Search[69,23,53,19]/View[122,23,41,19]/Settings[302,23,60,19]/Tools[362,23,46,19]；Replace All[1419,660,137,23]）；M706/M710/M711/M713 已证 NPP Replace All 可逆文件反馈闭环 3/3（当时 M220 UIA ranker）；旧 vocab80 与 NPP 英文标签几乎不匹配（M696 NPP 仅 5 条 `打开` 匹配）→ 需独立 NPP 词表/head（V=80 197,360、V=120 ~202,480 ≪10⁸；1 GPU run ~4–6min；不改旧 vocab80/旧 7 checkpoint/M758 路线）。其他已装应用为什么暂不优先：Firefox/VS Code/Obsidian restore/UIA 波动（M703–M709 2/3–3/3 partial、Obsidian 1屏4控件）；Inkscape/Scribus/Blender/FreeCAD/KiCad 旧 M4/M5 为剂量/非点击任务；GIMP/QGIS 不触碰。分阶段：M761 NPP 采集（目标 ≥24 唯一 2560×1440 屏、≥300 UIA GT 标注、≥20 新 NPP 规范标签；own NPP+own temp text；main/多文档/File/Edit/Search/View/Settings/Tools 菜单/Replace 对话框(Ctrl+H，采集阶段不点 Replace All)/Preferences；保存 dataset+vocab manifest；cleanup/guard0；0 训练/0 live；先写 M761_PREREG）；M762 离线训练 NPP 专家 checkpoint（GuiGroundV5(V_NPP) ≤10⁸；35ep/batch32/lr1e-3/seed0/pos20/max1400；1 GPU run；离线留出 NPP top1≥80% 目标；0采集/0live）；M763 NPP live 5 可逆菜单×3=15 trials（判据 ≥4/5 目标、strict≥13/15、restored≥14/15、guard0/nonown0）；M764 7应用28目标合并套件（旧23+NPP5；并集≈1.58M≤10⁸；0训练/0采集）；M765 可选 Replace All 磁盘 verifier 语义验证；边界：M760 0训练/0采集/0live、M758 主结果不变、SumatraPDF不再显式holdout、10¹⁰离线未测boundary、广义H'未证明；同步 GOAL v3.177/M486/state v1020；check_status_numbers + 命名 commit/push；下一步 M761 NPP 采集（needs_desktop=true） |
| 2026-12-30 | v3.205 | M761 Notepad++ 第 7 开源 app 定向采集+独立 NPP 词表 **761-capture-ok（collection-only 0 训练/0 live；最终 160.6s≈2.7min；首轮 partial 147.6s 缺 Replace All→focus editor+Search 菜单 fallback 修复重跑）**：4 own NPP docs×10 states（main/6 menus/replace Ctrl+H 不点 Replace All/find Ctrl+F/preferences 不保存）=**40 唯一 2560×1440 屏、1932 UIA GT 标注、186 去重规范标签、19/19 关键标签含 File/Edit/Search/View/Settings/Replace All**；Replace All rect[1419,660,137,23] 4/4；独立 **V_NPP=80** manifest `m761_npp_vocab.json`（旧 vocab80/旧 7 checkpoint/M758 路线未改）；own 4 pids 全杀、4 temp txt 删、own/nonown 新窗0、guard0、cleanup_ok、errors/skipped []；无可见 NPP/无 NPP 进程残留；无设置保存/无 Replace All 点击；M758 主结果不变；10¹⁰ 离线 boundary 不变；预算今日 train 1/4.42min、collect 1→3（2 次采集调用 cap unlimited）；下一步 M762 预注册离线训练 NPP 专家 checkpoint（V_NPP=80 197,360≤10⁸；train docs1–3 30屏，held-out doc04 10屏+M696 NPP 4屏；M698 配方 35ep；1 GPU train ≤90min；0采集/0live；目标 key menu top1≥80% 且 Replace All≥2/3；旧 M758 路线不改） |
| 2026-12-30 | v3.206 | M762 Notepad++ 独立英文词表专家离线训练+评估 **partial**（训练成功 canonical 180.8s≈3.01min、197,360 params≤10⁸、0采集/0live/桌面未触碰、audit PASS；V_NPP=80；train M761 docs1–3=30屏/1131标注/79标签；held-out eval-only doc04 10屏+M696 NPP 4屏=14屏；loss 0.26964→0.02540；首轮训练后聚合 KeyError 崩溃181.3s无JSON→修复重训，2 GPU train 合计≈6.04min，今日 train_runs=3 达§7.1上限不再训练）；**key menu 52/78=66.67%<80% FAIL**（Edit13/13、Settings12/13、Tools11/13强；View7/13、Search6/13、File3/13弱；rank2–6/margin -0.04..-2.70邻近混淆）；**Replace All 2/2=100% PASS**；其它 replace标签 Find Next/Replace with/Find what 0/2 近失（rank3.5–58 margin -0.45..-0.53）、Replace 0/2 rank9 margin -3.67（多GT rect tab+button/toolbar）、Close 0/2 rank29 margin -3.79；replace_dialog 2/12=16.67%；**不进入 live**，M758 主结果/路线不变；10¹⁰离线boundary不变；下一步 M763 离线失败诊断+recipe v2/新数据预注册（0训练/0采集/0live；今日训练上限已达） |
| 2026-12-30 | v3.207 | M763 Notepad++ M762 partial 离线失败诊断 + M764_PREREG（docs/offline only 0训练/0采集/0live；防抖动窗口）：定位 key menu 52/78=66.67% 失败模式——File 3/13（6/10 失败 pred 落 Tools GT [362,23,46,19]，如 [394,26] rank2 margin -0.0868）、View 7/13（3 次落 File GT [18,34]）、Search 6/13（落 Edit Popup ContextMenu/Load Session/Toggle Full Screen Mode 等弹窗命令或空白）；state menu_File/Search/View 各 3/6=50%、find_dialog 3/6、replace_dialog key 5/12=41.7% vs main 10/12=83.3%/menu_Tools 6/6=100%；doc04 vs train mean abs diff 0.0685、M696 vs train 0.9724，GT rect 完全一致→非布局漂移；训练诊断：File x=0 强制 flush-left 无左上下文；V_NPP=80/79 标签多任务稀释（task 12 标签仅 243/1131 行；35ep BCE 0.26964→0.02540 平台；crops 1121/1131）；Replace 18行/4 rect、Close 18行/5 rect、Find what 12行/4 rect、Replace with 6行/2 rect 多 rect 歧义 vs Replace All 3行单 rect 2/2=100%。M764_PREREG：M764 fresh NPP 第二轮采集（4 新 docs×10 states；目标 ≥40 唯一屏/≥1900 标注/≥100标签/Replace All 4/4；collection-only 0训练/0live needs_desktop；desktop 不可用则 fallback）；M765 recipe v2（新训练日/预算重置；V_task=12 GuiGroundV5=188,588 params≤10⁸；清理 GT 主 rect+Find field union；edge padding；70 epochs+rare oversample ≥15/epoch；训练 M761 40+M696 4=44屏/352 task 行；eval fresh M764 40屏 240 key+4 Replace All 屏；fallback 原 split 78 key+2 replace；判据 key menu≥80% 且 Replace All≥2/3；1 GPU train≤90min；0采集/0live）；M758 主结果/路线不变；10¹⁰离线boundary不变；§7.1 今日 train_runs=3 达上限不再训练；同步 GOAL v3.180/state v1023；check_status_numbers + commit/push；下一步 M764 NPP fresh 采集 |
| 2026-12-30 | v3.208 | M764 Notepad++ 第二轮 fresh 采集 **764-capture-ok（collection-only 0 训练/0 live；161.9s≈2.7min）**：own NPP + 4 新自建 docs 5–8 ×10 states（main/6 menus/replace Ctrl+H 不点 Replace All/find/preferences 不保存）=**40 唯一 2560×1440 新截图、1907 UIA GT 标注、186 标签、19/19 关键标签、12/12 必需标签含 File/Edit/Search/View/Settings/Tools/Replace All + Find Next/Replace/Close/Find what:/Replace with:；Replace All rect[1419,660,137,23] 4/4**；与 m761 V_NPP=80 兼容 76/80（缺 4 个为 M761 旧文件名标签非任务标签）；own 4 pids 全杀、4 temp txt 删、own/nonown 新窗0、guard0、cleanup_ok、errors/skipped []；无可见 NPP/无 NPP 进程残留；无设置保存/无 Replace All 点击；M758 主结果/路线不变；10¹⁰ 离线 boundary 不变；预算今日 collect 3→4、train 3/10.46min（§7.1 上限已达不再训练）；下一步 M765 docs/offline prep 写 M765_PREREG+recipe v2 脚本（V_task=12 GuiGroundV5=188,588 params/cleaned GT/edge padding/70ep/rare oversample；train 44屏/352 task 行，eval fresh M764 40屏 240 key+4 Replace All 屏；0训练/0采集/0live）→新训练日 M766 执行训练评估 |
| 2026-12-30 | v3.209 | M765 Notepad++ recipe v2 预注册+脚本 prep（docs/offline only 0 训练/0 采集/0 live；dry-check 通过；M766 新训练日执行）：写 `M765_PREREG.md` + `experiments/computer_use/m765_npp_expert_v2.py` + `M765_PREP_RESULTS.md`；py_compile 通过；`--dry-check` 0.21s 通过（0 训练/0 采集/0 live/desktop untouched/无 checkpoint/无训练 JSON）：V_task=12，GuiGroundV5(12)=188,588 params≤10⁸；m764 764-capture-ok auto=fresh；fresh 训练 44 屏（M761 40+M696 4）/清理 288 行（key 43、replace 5），eval 40 fresh 屏/264 实例（key 240=每 40；replace 24=每 4；Replace All 4），无路径/sha 交集；每 epoch 348 crops（额外 60，min 15，skipped 0，boxes_ok，edge 224）；fallback 训练 30 屏/198 行，eval 14 屏/90 实例（key 78=每 13；replace 12=每 2；Replace All 2），每 epoch 270 crops（额外 72，min 15，skipped 0，edge 154）；清理 GT 精确 rect/union（Find what 修正 [1086,602,226,21]；Replace with [1086,631,255,21]；key 菜单栏 rect；Replace All [1419,660,137,23]/Find Next [1419,602,137,23]/Replace [1419,631,137,23]/Close [1419,729,137,23]）；edge padding File [0,23,33,19] 30/30 越界 crop 形状通过（max_pad=64）；正常模式预算闸门拒绝 exit 1（today 2026-12-30 runs=3/minutes=10.46 上限，仅 --dry-check 允许），无 ckpt/JSON 生成；修正清理后行数 fresh 288/fallback 198（早期 352/243 为 V_NPP80 原始估算）；配方 v2 70ep/batch32/lr1e-3/seed0/pos20/max1400/rare oversample≥15/epoch/mild aug/BCE；判据 765-ok key menu≥80%（240/78）且 Replace All≥2/3（fresh 4 屏≥3/4；fallback 2 屏 2/2）；M758 主结果/路线不变；10¹⁰ 离线 boundary 不变；今日 §7.1 训练 3/10.46min 上限已达不再训练、collect 4 不变；同步 GOAL v3.182/state v1025；下一步 M766 新训练日先确认预算+audit PASS 后执行训练评估（1 GPU train≤90min；0 采集/0 live/桌面无关）→通过则 M767 NPP live |
| 2026-12-30 | v3.210 | M767 条件预注册 prep（docs only 0 训练/0 采集/0 live/桌面未触碰；M766 训练因今日 train_runs=3 上限保持排队）：运行开始 22:08:54 距 last_run 21:46:45=22m09s≥20min，但 budget date=2026-12-30 train_runs_today=3/10.46min 达 §7.1 上限 → 不训练，仅写作；写 `results/paper/M767_PREREG.md`：硬门仅 M766 `765-ok` 后执行；Notepad++ screenshot-only guarded live 5 可逆菜单 File/Edit/Search/View/Settings ×3=15 trials；单模型 M765 recipe v2 checkpoint 188,588 params（V_task=12；0 训练/不微调；断言 n_params/vocab/split）；仅 own NPP + 1 新自建 ASCII 临时文档 m767_live_doc.txt（已有用户 NPP abort；桌面探测）；推理仅 screenshot+目标词（M749/M736/M754 sliding raw_max stride128×96 cell4 512×288；NPP mask [2,0,2558,1390] 含菜单栏；UIA 仅 GT/安全验证不选点）；GT 菜单栏 rect；M752 稳健性/基线双截图稳定门/Esc/restore≤3 attempts 无 own 新窗无菜单无对话框 pd_restore<0.05；own kill_tree/temp 清理/guard0/nonown_other0/errors[]；判据 `767-ok` = 执行门 765-ok + 0训练/0采集 + 目标≥4/5（每目标≥2/3 strict）+ strict≥13/15 + restored≥14/15 + pred_in_client 15/15；未达 partial 不宣称 NPP live 可用；若通过→M768 7 应用 28 目标合并（旧 M758 6 应用 23 目标 + NPP 5 目标分支；先写 M768_PREREG）；边界：NPP in-domain 非 held-out、仅 5 可逆菜单、M758 主结果/路线不变、10¹⁰ 离线 boundary 不变、广义 H' 未证明、无 1/100 延迟主张；今日 train 3/10.46min 上限已达、collect 4 不变；state v1026；next_action 仍 M766 新训练日/预算重置后执行 recipe v2 训练评估 |
| 2026-12-30 | v3.211 | M766 preflight：M765 evaluate() 零训练仪器 smoke check（blocking-instrument；0 训练/0 采集/0 live/桌面未触碰；今日 train cap 3 仍禁训）：运行开始 22:38:52 距 last_run 22:10:49=28m03s≥20min，但 budget date=2026-12-30 train_runs_today=3/10.46min 达 §7.1 上限 → 不训练，做零训练评测预检；用未训练随机 GuiGroundV5(12) seed0（非能力结果，hits 不可解释）在 fresh M764 子集 m764_5_main+m764_5_replace_dialog 共 18 pairs（key12/rep6/RA1）跑 `m765_npp_expert_v2.evaluate()` CUDA 7.7s/7.91s；断言通过：params 188,588、18 pairs、聚合一致、metrics 字段齐全、19 failure 行含 pred_in_other_gt、无异常；未写训练 JSON/checkpoint/未改 M765 脚本/旧结果/vocab80；证据 `results/computer_use/m766_eval_smoke.json` + `M766_PREFLIGHT.md`（含新训练日 preflight checklist）；M758 主结果/路线不变；10¹⁰ 离线 boundary 不变；今日 train 3/10.46min 上限已达不再训练、collect 4 不变；state v1027；next_action 仍 M766（新训练日/预算重置+audit PASS 后执行 recipe v2 训练评估；通过→M767 live 脚本/执行，未达→partial 不 live） |
| 2026-12-30 | v3.212 | M768 7 应用 28 目标合并套件条件预注册 prep（docs only 0 训练/0 采集/0 live/桌面未触碰；M766 因今日 train cap 3 保持排队）：运行开始 23:08:51 距 last_run 22:41:00=27m51s≥20min，但 budget date=2026-12-30 train_runs_today=3/10.46min 达 §7.1 上限 → 不训练，仅写作；写 `results/paper/M768_PREREG.md`：硬门仅 M767 `767-ok` 已提交后执行；旧 6 应用 23 目标 M758 路线原样（7 冻结 checkpoint 并集 1,381,520 params；打印→M756 197,360；打开/媒体→M687+M698 394,720；其余 20→6 模型 1,184,160；VLC7/Writer4/Calc5/Impress2/Draw3/Sumatra2；M758 协议含 expected print dialogs）+ NPP 5 可逆菜单专家分支（单模型 M765 v2 188,588 params V_task=12；File/Edit/Search/View/Settings ×3=15 trials；M767 协议原样 own NPP+own temp doc/sliding mask [2,0,2558,1390]/M752/Esc/restore pd_restore<0.05/own cleanup/guard0/nonown0）；合并 1,570,108 params≤10⁸（0 训练/不微调）；28 目标×3=84 trials（预计 live ~30–40min；桌面探测 2560×1440）；判据 `768-ok` = M767 767-ok 已提交 + 0训练/0采集 + cleanup/guard0/nonown_other0/errors[] + 合计目标≥27/28 + strict≥82/84 + restored≥82/84 + pred_in_client 84/84 + NPP 分支≥4/5 目标/strict≥13/15/restored≥14/15 + 旧 6 应用≥22/23 目标/strict≥67/69/restored≥68/69 + expected_print_dialogs 记录/关闭/无残留；未达 partial 不宣称 7 应用合并新最佳、保留 M758/M767 结果、§5 换路；若通过→M769 capstone v3.1（边界：NPP in-domain 非 held-out、仅 5 可逆菜单、10¹⁰ 离线未测、通用 GUI 未解、无 1/100 延迟主张）；今日 train 3/10.46min 上限已达不再训练、collect 4 不变；state v1028；next_action 仍 M766 新训练日/预算重置后执行 recipe v2 训练评估 |
| 2026-12-30 | v3.213 | M766 就绪健康检查（只读等待窗口；0 训练/0 采集/0 live/桌面未触碰；今日 train cap 3 仍禁训）：运行开始 23:38:50 距 last_run 23:10:45=28m05s≥20min，但 budget date=2026-12-30 train_runs_today=3/10.46min 达 §7.1 上限 → 不训练，保持 M766 排队；只读检查全部通过：M765_PREREG/m765_npp_expert_v2.py/M767_PREREG/M768_PREREG/M766_PREFLIGHT/m766_eval_smoke 均存在；M766 产物 checkpoint/m765_npp_crop_v2.json/M765_RESULTS.md 均未生成；CUDA available True（947/12288 MiB）、无相关 python 进程；check_status_numbers OK、unpushed=0；证据 `results/computer_use/M766_READINESS_CHECK.md`；M758 主结果/路线与 10¹⁰ 离线 boundary 不变；state v1029；next_action 仍 M766（新训练日/预算重置+audit PASS 后执行 recipe v2 训练评估；通过→M767 live 脚本/执行，未达→partial 不 live） |
| 2026-12-31 | v3.214 | M765 recipe v2（M766 执行步）**765-ok**（新最佳 NPP 离线结果；1 GPU train run；0 采集/0 live/桌面未触碰）：新训练日 2026-12-31 预算重置；00:09 `nightly_audit.py --fast` exit0 FAIL0 crop_fit PASS 19 对 / label_health PASS 19 数据集；fresh train 44 屏/288 行（每 key 43、每 replace 5）；eval M764 40 fresh/264 pairs（key240、rep24、RA4）；V_task=12；188,588 params；70ep 348 crops/epoch（额外60，min15，0 skipped）edge_pad 15,549/24,360=0.6383；loss 0.39338→0.01295；train 116.9s（1.95min）eval 109.1s total 228.6s；checkpoint policy_gui_ground_m765_npp_v2.pt 759,781 bytes；**key menu 221/240=92.08% ≥80% PASS**（File/Edit/Search/View/Settings 40/40=100%；Tools 21/40=52.5% 弱项，19 failures pred[110,34] 落 Search GT）；**Replace All 4/4=100% ≥2/3 PASS**；replace_dialog 16/24（Replace/Find what/Replace with 4/4；Find Next 0/4 background；Close 0/4→File）；旧 7 checkpoint/vocab80/M758 路线未改；M758 主结果/10¹⁰ 离线 boundary 不变；NPP in-domain 第 7 app 非 held-out；Tools/Find Next/Close 弱项如实记录不宣称全控件可用；预算今日 2026-12-31 train 1/1.95min、collect 0、live 0；state v1030；next_action M767 NPP live（先写/py_compile m767_npp_live_suite_guarded.py + 桌面探测；5 可逆菜单×3=15 trials；判据 targets≥4/5 strict≥13/15 restored≥14/15 pred_in_client 15/15；0 训练/0 采集） |
| 2026-12-31 | v3.215 | M767 Notepad++ screenshot-only guarded live **767-ok**（strict 15/15、restored 15/15、operational 15/15、pred_in_client 15/15、targets≥2/3 5/5、guard0、nonown0、errors[]；infer 0.38–0.62s median 0.39s；134.8s；0 训练/0 采集）：单模型 M765 recipe v2 188,588 params V_task=12；5 可逆菜单 File/Edit/Search/View/Settings ×3=15 trials；仅 own NPP -multiInst -nosession + own temp doc；screenshot-only sliding mask [2,0,2558,1390]；每 trial 独立 NPP/基线稳定门/点击/菜单打开验证/Esc/restore≤3 pd_restore<0.05；pred_xy File[18,34]/Edit[50,38]/Search[102,34]/View[146,38]/Settings[330,34] 各 3/3 rank1 margin0；pd_restore 0.00098–0.00398 restore_attempts 全 1；15 pid 全清理/temp 删除/无可见 NPP/无进程/45 PNG；base_stability_tries/foreground_tries 序列化遗漏已如实记录并修复脚本（非判据失败）；M758 主结果/10¹⁰ 离线 boundary 不变；NPP in-domain 第 7 app 非 held-out、仅 5 可逆菜单、Tools/Find Next/Close 离线弱项不宣称全控件可用；预算今日 train 1/1.95min、collect 0、live 1；state v1031；next_action M768 7 应用 28 目标合并（先写/编脚本+桌面探测；判据 768-ok；0 训练/0 采集） |
| 2026-12-31 | v3.216 | M768 7 应用 28 目标 guarded live 合并 **768-ok**（合计 28/28 目标达标；strict/op/restored/pred_in_client/pred_in_gt 84/84=100%；guard0/nonown0/errors[]；print_dialogs 3 记录/关闭/visible_after0；合并 1,570,108 params≤10⁸；0 训练/0 采集；1 live 1620.1s≈27.0min）：旧 6 应用 M758 路线原样（7 ckpt 1,381,520 params；VLC7/Writer4/Calc5/Impress2/Draw3/Sumatra2；23/23 目标、69/69 strict/op/restored、1485.4s、infer median 2.3s、print dialogs 3）+ NPP M767 分支原样（单 M765 v2 188,588 params V_task=12；File/Edit/Search/View/Settings 5/5、15/15 strict/op/restored/pred_in_client、134.0s、infer median 0.39s；pred File[18,34]/Edit[50,38]/Search[102,34]/View[146,38]/Settings[330,34]）；wrapper leftover_app_processes=[]、nonown_new_windows=[]、cleanup_ok、无可见 app 窗口/无 app 进程、185 scratch 文件；M758/M749 历史保留；NPP in-domain 第 7 app 非 held-out、仅 5 可逆菜单、Tools/Find Next/Close 弱项与 10¹⁰ 离线 boundary 如实记录、无 1/100 延迟主张；预算今日 train 1/1.95min collect 0 live 2；state v1033；next_action M769 capstone v3.1 文档收口（0 训练/0 采集/0 live） |
| 2026-12-31 | v3.217 | M769 capstone v3.1 文档收口（docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 02:08:52 距 last_run 01:39:27=29m25s≥20min；更新 `H_PRIME_CAPSTONE_20261230.md` 为 v3.1（标题/范围/日期 + 顶部 `## 0.0 v3.1 新最佳合并结果` + 旧 v3.0 降为 `## 0.1` 保留 + 文末 v3.1 证据/冻结资产清单）：**M768 768-ok 7 应用 28 目标 84 trials**（28/28 目标、strict/op/restored/pred_in_client/pred_in_gt 84/84=100%、guard0/nonown0/errors[]、print dialogs 3 visible_after0、cleanup_ok、1,570,108 params≤10⁸、1 live 1620.1s≈27.0min、0 训练/0 采集）；旧 6 应用分支 758-ok 69/69/69 1485.4s infer median 2.3s + NPP 分支 767-ok 15/15/15/15 134.0s infer median 0.39s；NPP recipe v2 765-ok（key menu 221/240=92.08%、File/Edit/Search/View/Settings 40/40、Tools 21/40=52.5% 弱项、Replace All 4/4、replace_dialog 16/24、train 116.9s、188,588 params、edge_pad 0.6383、BCE 0.39338→0.01295）；边界如实：NPP in-domain 第 7 app 非 held-out、仅 5 可逆菜单、Tools/Find Next/Close 弱项、M758/M749 历史保留、10¹⁰ 离线 parity 未测、广义 H' 未证明、通用 GUI 未解、infer 仅报告无 1/100 主张、M768 未重跑 Qwen；预算今日 train 1/1.95min collect 0 live 2；state v1034；next_action M770 §9.1 下一 lever 规划/预注册（NPP Replace All 可逆多步磁盘语义反馈闭环；docs/offline 0 训练/0 采集/0 live） |
| 2026-12-31 | v3.218 | M770 下一 goal-level lever 规划/预注册：Notepad++ Replace All 可逆多步磁盘语义反馈闭环（docs/offline only 0 训练/0 采集/0 live/桌面未触碰；M771 执行 live）：运行开始 02:38:53 距 last_run 02:10:29=28m24s≥20min；写 `M770_PREREG.md`：在冻结 M765 recipe v2 单模型（188,588 params；离线 Replace All 4/4=100%、Find what: 4/4、Replace with: 4/4）上扩展多步可逆磁盘语义闭环（正向 old→new 精确替换 NEW=2/OLD=0；反向 new→old 逐字节/sha256 恢复原文；after-kill 仍 exact original）针对环境反馈语义盲区/步数缺口；M706 早期 UIA 版已验证磁盘 exact restore 3/3（89.8s；M220 7,745 params）但非 screenshot-only；M767 live 仅 5 菜单未验证 Replace 对话框（诚实注明）；安全：仅 own NPP `-multiInst -nosession` + own scratch ASCII 文件（2 处 M770_OLD）、pyautogui.write 纯 ASCII 不用剪贴板、不保存设置/不用用户文件、预测不在 GT/对话框未开则记失败 Esc/own WM_CLOSE 安全退出不盲点、own kill_tree/temp 清理/guard0/nonown0；M771 判据 771-ok = ≥2/3 trials 正向+反向磁盘语义验证成功 + Replace All 预测≥5/6 in_gt + 0训练/0采集/1 live/cleanup/guard0/errors[]；未达 partial 不宣称可用；NPP in-domain 第 7 应用非 held-out；M758/M768/capstone v3.1 结果与边界保留；10¹⁰ 离线未测 boundary 不变；无 1/100 延迟主张；预算今日 train 1/1.95min collect 0 live 2；state v1035；next_action M771 NPP Replace All 可逆多步磁盘语义闭环 live（先写/编脚本+干跑+桌面探测；needs_desktop=true） |
| 2026-12-31 | v3.219 | M771 Notepad++ Replace All 可逆多步磁盘语义反馈闭环 live **partial**（0 训练/0 采集；82.7s；1 live 3 trials）：运行开始 03:08:51 距 last_run 02:40:40=28m11s≥20min；桌面探测 OK；无已有用户 NPP；单冻结 M765 recipe v2 188,588 params V_task=12；own NPP -multiInst -nosession + own scratch ASCII（2×M770_OLD，CRLF sha 7f39230c…）；screenshot-only sliding mask [2,0,2558,1390] grounding **18/18 全 in_gt/rank1**（Replace All 6/6 pred [1494,674] in GT [1419,660,137,23]；Find what: 6/6；Replace with: 6/6）；**正向磁盘 0/3**（OLD=2/NEW=0，sha 不变，无消息框，无异常，Replace 对话框 #32770 打开/关闭，Ctrl+S 已执行）；反向/after-kill equals_original 3/3 仅因正向 no-op 平凡相等，不作恢复成功证据；closed-loop 0/3 不达 ≥2/3；cleanup_ok=true（own 3 pid 清理/temp 删除/无可见 NPP/9 scratch PNG）、guard0/nonown0/errors[]；判定 partial 不宣称 Replace All 闭环可用；初步诊断文本输入/焦点/IME 阶段失败（pyautogui.write 可能未正确写入 token）；按 §5 不盲目重复同配置；边界：M770/M769 capstone v3.1/M758/M768 保留、NPP in-domain 非 held-out、10¹⁰ 离线未测、无通用 GUI/1/100 主张；预算今日 train 1/1.95min collect 0 live 3；state v1036；next_action M772 离线诊断+改输入策略预注册（剪贴板保存/恢复粘贴或 UIA ValuePattern 回读等；docs/offline 0/0/0） |
| 2026-12-31 | v3.220 | M772 M771 partial 离线诊断 + 改输入策略预注册（docs/offline only 0 训练/0 采集/0 live/桌面未触碰；M773 live 重试）：运行开始 03:38:59 距 last_run 03:13:24=25m35s≥20min；写 `M772_PREREG.md`：只读像素对比 M771 forward dialog vs M764 doc05 replace_dialog——dialog/find_field/replace_field/replace_all 区域 mean abs diff 全 0.0（整体 0.4567）；字段为空；布局/GT/grounding 18/18 正确；M764 UIA 有 Find what: Edit[1089,605,203,15]/Replace with: Edit[1089,634,232,15]；M706 剪贴板粘贴同流程 3/3 成功且无消息框正常；M771 失败隔离在文本输入（pyautogui.write/IME/焦点/下划线），无反证 grounding/磁盘逻辑错误；不盲目重跑；M773 新输入策略：A 首选 UIA Edit ValuePattern/set_edit_text(token)+回读==token；B 备用剪贴板保存-恢复粘贴（仅文本/空剪贴板；不记录/不外传原文；设 own token→Ctrl+A/Ctrl+V→立即恢复；原非文本禁用；记录 restored/left_own_token）；C A/B 不能回读确认→不点 Replace All、记 input_readback_failed 安全关闭；Replace All 仍用 screenshot-only 预测点；判据 773-ok = 执行门/cleanup/guard0/nonown0/errors[]/剪贴板未残留 + ≥2/3 trials 正向 exact expected_forward NEW=2/OLD=0 + 反向 exact original bytes/sha256 + after-kill exact + Replace All pred_in_gt≥5/6 + 每 phase 两字段 readback_ok==token；未达 partial §5 换路；NPP in-domain 非 held-out；M758/M768/capstone v3.1/M771 partial/10¹⁰ 离线 boundary 不变；无 1/100 延迟主张；预算今日 train 1/1.95min collect 0 live 3；state v1037；next_action M773 live v2（先写/编脚本+干跑+桌面探测） |
| 2026-12-31 | v3.221 | M773 NPP Replace All 可逆多步磁盘语义反馈闭环 v2 live **773-ok**（0 训练/0 采集；61.3s；1 live 3 trials）：运行开始 04:08:52 距 last_run 03:40:27=28m25s≥20min；桌面探测 OK；无已有用户 NPP；单冻结 M765 recipe v2 188,588 params V_task=12；own NPP -multiInst -nosession + own scratch ASCII（2×M770_OLD CRLF len47 sha 7f39230c…）；screenshot-only sliding mask [2,0,2558,1390] grounding **18/18 in_gt/rank1**（Replace All 6/6 pred [1494,674] in GT[1419,660,137,23]；Find what 6/6；Replace with 6/6）；新输入策略 A UIA Edit set_edit_text+回读 **12/12 字段 readback==token**（Find Edit[1089,605,203,15]/Replace Edit[1089,634,232,15]）；策略 B clipboard 未使用/未记录内容；closed-loop **3/3**：正向 exact expected_forward NEW=2/OLD=0 sha 9e78d289… 3/3、反向 exact original bytes/sha256 7f39230c… 3/3、after-kill equals_original 3/3；message box 无（M706 同正常）；cleanup_ok=true（own 3 pid 清理/temp 删除/无可见 NPP/15 scratch PNG）、guard0/nonown0/errors[]；M771 partial 保留；边界：NPP in-domain 非 held-out、仅 Replace All 闭环、输入/回读用 UIA 非纯截图端到端、M758/M768/capstone v3.1/10¹⁰ 离线 boundary 不变、无通用 GUI/1/100 主张、M773 未重跑 Qwen；预算今日 train 1/1.95min collect 0 live 4；state v1038；next_action M774 capstone v3.2 addendum 文档收口（docs/offline 0/0/0） |
| 2026-12-31 | v3.222 | M774 capstone v3.2 addendum 文档收口（docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 04:38:52 距 last_run 04:12:44=26m08s≥20min；`H_PRIME_CAPSTONE_20261230.md` 更新为 v3.2（标题/范围/日期 + 顶部 `## v3.2 Addendum`；v3.1 正文保留）：M773 773-ok（3/3 closed-loop，正向 exact expected_forward NEW=2/OLD=0 sha 9e78d289…；反向 exact original 7f39230c…；after-kill exact；grounding 18/18 in_gt/rank1 Replace All 6/6[1494,674] in GT[1419,660,137,23]；UIA Edit set_edit_text+readback 12/12 字段；clipboard 未使用/未记录；message box 无；own 3 pid 清理/temp 删除/无可见 NPP/15 PNG；cleanup_ok/guard0/nonown0/errors[]；61.3s；0 训练/0 采集）+ 链路 M770 预注册/M771 partial（forward disk 0/3 no-op，reverse/after-kill 平凡相等不作证据）/M772 像素诊断（dialog/fields/buttons diff 0.0 → 布局 grounding 正确，输入失败）+ 新输入策略预注册；边界：M771 partial 保留、UIA 输入/回读非纯截图端到端、NPP in-domain 非 held-out 仅 Replace All 闭环、M758/M768/v3.1 保留、10¹⁰ 离线未测、广义 H' 未证明、无通用 GUI/1/100 主张、M773 未重跑 Qwen；预算今日 train 1/1.95min collect 0 live 4；state v1039；next_action M775 §9.1 下一 lever 评估/预注册（第 8 开源 app 可行性或 NPP 多步可逆菜单序列；docs/offline 0/0/0） |
| 2026-12-31 | v3.223 | M775 下一 goal-level lever 评估/预注册（docs/offline only 0 训练/0 采集/0 live/桌面未触碰；M776 live）：运行开始 05:08:53 距 last_run 04:39:48=29m05s≥20min；写 `M775_PREREG.md`：候选 A 第 8 app 只读评估——Pinta UIA 0/0+标定 fail/undo残差排除；Tiled UIA 15/2 少；Everything 无闭环价值；Firefox 英文 UIA 丰富但 restore 波动 2/3–3/3/动态 chrome；VS Code UIA 207 但 Electron 异步基线不稳；Obsidian UIA 4 阻塞；Inkscape/Scribus/Blender/FreeCAD/KiCad 仅旧 M4/M5 非点击数据且重/风险高；draw.io 无 exe；GIMP/QGIS 不触碰 → 不选第 8 app（不盲采/不盲训）；候选 B 选定 **NPP 多步可逆菜单序列**（frozen M765 v2 188,588 params；0 训练/0 采集；M767 5 菜单 15/15 + M773 Replace All 3/3 已证；同 own NPP 会话顺序 File→View→Settings 3 steps×3 trials=9 sequential steps；screenshot-only mask [2,0,2558,1390] 每步预测/点击/菜单打开验证/Esc/restore≤3 pd_restore<0.05；own kill_tree/temp/cleanup/guard0/nonown0/errors[]）；判据 776-ok = 执行门 + ≥2/3 trials 全 3 step strict + step strict≥8/9 + restored≥9/9 + pred_in_client 9/9 + 报告；未达 partial §5 换路；边界 NPP in-domain 非 held-out、M758/M768/v3.2 保留、10¹⁰ 离线未测、无通用 GUI/1/100 主张、M776 未重跑 Qwen；预算今日 train 1/1.95min collect 0 live 4；state v1040；next_action M776 live（先写/编脚本+干跑+桌面探测；needs_desktop=true） |
| 2026-12-31 | v3.224 | M776 Notepad++ 多步可逆菜单序列（File→View→Settings，3 trials×3 steps=9 sequential steps）**776-ok**（canonical attempt2；61.7s；0 训练/0 采集）：单冻结 M765 recipe v2 188,588 params V_task=12；own NPP -multiInst -nosession + own scratch ASCII doc（每 trial 重建/删除）；纯 screenshot-only sliding mask [2,0,2558,1390] 菜单选点（未用 UIA）+ 窗口/pixel feedback；trials 3/3 全 3-step strict；step strict 9/9（File/View/Settings 各 3/3）；restored 9/9（restore_attempts 全 1，pd_restore 0.00196–0.00497）；pred_in_client/pred_in_gt 9/9（File[18,34]/View[146,38]/Settings[330,34] 各 3/3，rank1/margin0）；menu_opened 9/9；cleanup_ok/guard0/nonown0/errors[]/own 3 pid 清理/temp 删除/无可见 NPP/27 scratch PNG；attempt1 partial 33.4s（trial1 3/3；trials2/3 temp doc 未按 trial 重建导致 own extra window 启动失败；JSON 保留）→ 修复后 attempt2 776-ok；2 次 live 会话计入 live_sessions_today=6；边界 NPP in-domain 非 held-out 仅 3-step 序列、无 UIA 选点、M758/M768/M771/M773/v3.2/10¹⁰ 离线 boundary 不变、无通用 GUI/1/100 延迟主张、M776 未重跑 Qwen；预算今日 train 1/1.95min collect 0 live 6；state v1041；next_action M777 capstone v3.3 addendum docs（0/0/0） |
| 2026-12-31 | v3.225 | M777 capstone v3.3 addendum 文档收口（docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 06:08:54 距 last_run 05:42:52=26m02s≥20min；`H_PRIME_CAPSTONE_20261230.md` 更新为 v3.3（标题/范围/日期 + 顶部 `## v3.3 Addendum`；v3.2/v3.1 正文保留）：M776 776-ok（canonical attempt2；3 trials×3 steps File→View→Settings=9 sequential steps；trials 3/3 full 3-step strict；step strict 9/9；restored 9/9 attempts all 1 pd_restore 0.00196–0.00497；pred_in_client/pred_in_gt 9/9 File[18,34]/View[146,38]/Settings[330,34] rank1/margin0；menu_opened 9/9；pd_after 0.31297–1.3534；infer 0.39–0.60s 仅报告；cleanup_ok/guard0/nonown0/errors[]/own 3 pid killed/temp removed/no visible NPP/27 PNG；61.7s；0 训练/0 采集；纯 screenshot-only 菜单选点未用 UIA）+ attempt1 partial 保留（33.4s trial1 3/3，trials2/3 temp doc 未按 trial 重建 own extra window；fix 后 attempt2 776-ok；2 live 会话计入 live_sessions_today=6）+ M775 第 8 app 只读评估推迟/拒绝原因；边界：NPP in-domain 非 held-out 仅 3-step 序列不覆盖 Replace All/全部控件/通用 GUI、M758/M768/M771/M773/v3.2 保留、10¹⁰ 离线未测、广义 H' 未证明、无通用 GUI/1/100 主张、M776 未重跑 Qwen；预算今日 train 1/1.95min collect 0 live 6；state v1042；next_action M778 §9.1 下一 lever 评估/预注册（NPP 5-step 更长序列/菜单+Replace All 组合链/第 8 app 可行性试点；docs/offline 0/0/0） |
| 2026-12-31 | v3.226 | M778 下一 goal-level lever 评估/预注册（docs/offline only 0 训练/0 采集/0 live/桌面未触碰；M779 live）：运行开始 06:38:59 距 last_run 06:09:48=29m11s≥20min；写 `M778_PREREG.md`：候选评估——(a) NPP 5-step 更长菜单序列可行但主要重复已验证步骤（fallback）；(b) **选定 NPP 组合链**：同一 own NPP/文档会话先 3-step 可逆菜单序列 File→View→Settings（M776 9/9 纯 screenshot-only）再 Replace All 可逆多步磁盘闭环（M773 3/3，UIA Edit set_edit_text+回读 12/12，正向 exact expected_forward NEW=2/OLD=0 / 反向 exact original bytes/sha256 / after-kill exact）；冻结 M765 v2 188,588 params，0 训练/0 采集；推进多任务链/步骤/多反馈类型；候选 (c) 第 8 app 仍推迟（M775 只读评估需新数据+训练/恢复风险）；诚实边界（菜单纯 screenshot-only；Replace All 输入/回读 UIA 非纯截图端到端；NPP in-domain 非 held-out；仅指定组合链）；M779 判据 779-ok = 执行门/cleanup/guard0/nonown0/errors[]/clipboard + ≥2/3 trials 同时 Part1 菜单 3/3 strict AND Part2 Replace All 正向+反向+after-kill 磁盘 exact + 菜单聚合 step strict≥8/9 restored≥9/9 pred_in_client 9/9 + Replace All pred_in_gt≥5/6 + 每 phase 两字段 readback==token + 报告；未达 partial §5 换路；边界 M758/M768/v3.3/10¹⁰ 离线 retained、无通用 GUI/1/100 主张、M779 未重跑 Qwen；预算今日 train 1/1.95min collect 0 live 6；state v1043；next_action M779 live（先写/编脚本+干跑+桌面探测；needs_desktop=true） |
| 2026-12-31 | v3.227 | M779 Notepad++ 组合链（3-step 可逆菜单 File→View→Settings + Replace All 可逆多步磁盘闭环，同一 own NPP/文档会话）**779-ok**（canonical attempt2；103.6s；0 训练/0 采集）：单冻结 M765 recipe v2 188,588 params V_task=12；own NPP -multiInst -nosession + own scratch ASCII（2×M770_OLD CRLF len47 sha 7f39230c…；每 trial 重建/删除）；Part1 菜单 9/9 strict/restored/pred_in_client（File[18,34]/View[146,38]/Settings[330,34]，rank1/margin0；restore_attempts 全 1 pd_restore 0.00237–0.00431；纯 screenshot-only 选点）→Part2 Replace All：grounding 18/18（Replace All 6/6 [1494,674] in GT[1419,660,137,23]；Find what/Replace with 6/6 各）；UIA Edit `set_edit_text`+回读 12/12 字段==token；clipboard 未使用/未记录；正向 exact expected_forward NEW=2/O=0 sha 9e78d289 3/3；反向 exact original 7f39230c 3/3；after-kill exact 3/3；组合链 3/3；cleanup_ok/guard0/nonown0/errors[]/own 3 pid killed/temp removed/no visible NPP/39 PNG；attempt1 partial 27.5s `where_ok` NameError bug 保留 JSON →修复后 attempt2 779-ok；2 live 会话计入 live_sessions_today=8（总 131.1s）；边界 NPP in-domain 非 held-out 仅组合链、菜单纯 screenshot-only/Replace 输入 UIA 诚实、M758/M768/M771/M773/M776/v3.3/10¹⁰ 离线 boundary 不变、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 1/1.95min collect 0 live 8；state v1044；next_action M780 capstone v3.4 addendum docs（0/0/0） |
| 2026-12-31 | v3.228 | M780 capstone v3.4 addendum 文档收口（docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 07:38:52 距 last_run 07:13:50=25m02s≥20min；`H_PRIME_CAPSTONE_20261230.md` 更新为 v3.4（标题/范围/日期 + 顶部 `## v3.4 Addendum`；v3.3/v3.2/v3.1 正文保留）：M779 779-ok（canonical attempt2；103.6s；3 trials 56 actions 33.31–33.60s）：组合链 3/3（Part1 菜单 9/9 strict/restored/pred_in_client File[18,34]/View[146,38]/Settings[330,34] 纯 screenshot-only；Part2 Replace All 6/6 in_gt[1494,674] in GT[1419,660,137,23]，UIA Edit set_edit_text+回读 12/12 字段==token，clipboard 未使用/未记录，正向 exact expected_forward NEW=2/OLD=0 sha 9e78d289 3/3，反向 exact original 7f39230c 3/3，after-kill exact 3/3）；cleanup_ok/guard0/nonown0/errors[]/own 3 pid killed/temp removed/no visible NPP/39 PNG；attempt1 partial 27.5s `where_ok` NameError bug 保留 JSON →修复后 attempt2 779-ok；2 live 会话计入 live_sessions_today=8（总 131.1s）；M778 候选评估/选择（5-step menu fallback；8th app 推迟）；边界：NPP in-domain 非 held-out 仅组合链、菜单纯 screenshot-only/Replace UIA 输入诚实、M758/M768/M771/M773/M776/v3.3 保留、10¹⁰ 离线未测、广义 H' 未证明、无通用 GUI/1/100 主张、M779 未重跑 Qwen；预算今日 train 1/1.95min collect 0 live 8；state v1045；next_action M781 §9.1 下一 lever 评估/预注册（第 8 app 可行性试点预注册 vs NPP 更长序列/更多任务族；docs/offline 0/0/0） |
| 2026-12-31 | v3.229 | M781 下一 goal-level lever 评估/预注册（docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 08:08:49 距 last_run 07:39:46=29m03s≥20min；写 `results/paper/M781_PREREG.md` 选定第 8 个开源 app Firefox 有界分阶段可行性试点（M782 采集→M783 训练/离线评估→M784 guarded live；每阶段硬 halt 门），候选 (b) NPP 5-step/组合链 fallback、(c) 其他第 8 应用复核不优先。既有只读证据：M696 Firefox 2 屏/129 UIA 标注（菜单栏 File/Edit/View/History/Bookmarks/Tools/Help rect 明确；旧 vocab80 0 匹配需独立新词表/新 checkpoint）；M703–M710 own temp profile `-profile <temp> -no-remote` 隔离 + only-own-delta-pids 清理 + Firefox about:preferences/about:addons 搜索 3/3–2/3、清除+Esc 视觉恢复 pd_restore 0.00225–0.00304/0.043–0.044 (<0.05)、nav 不变、动态 chrome UIA 残差 1–4 已知边界。M782 采集（`782-capture-ok`）own temp profile、base 用户 Firefox pids 不 kill、own 窗口外黑遮罩、仅本地 about: 页面、≥30 唯一屏（train ≥20+eval ≥10 无交集）、V_ff=12 独立词表（7 菜单栏标签+5 稳定英文控件）、7 菜单栏标签 ≥6 Alt 屏 rect 一致、cleanup/guard0/nonown0/errors[]；halt→782-partial 不训练/live 回退 NPP。M783 训练+离线（`783-ok`）仅 M782 masked 截图、GuiGroundV5(12)=188,588 params≤10⁸、recipe v1 沿用 NPP recipe v2、1 GPU run 预计 2–5min、audit gate、菜单栏 7 标签 fresh eval 整体 top1 ≥80.0%、0 采集/0 live；partial→783-partial 不 live。M784 live（`784-ok`）单冻结 M783 checkpoint、每 trial own temp profile、Part1 纯 screenshot-only 3-step 可逆菜单序列 File→View→Tools（Alt 菜单栏+基线稳定门+restore≤3 pd_restore<0.05）→Part2 可逆 preferences 搜索（screenshot-only 预测搜索框+UIA set_edit_text tracking+回读==token+响应命中+清除+视觉恢复<0.05+动态 chrome 残差仅记录）、≥2/3 组合 trial 成功/Part1 9/9 聚合/Part2 readback/cleanup/guard0/nonown0/errors[]；partial→784-partial 不宣称 8th app live 可用。边界：Firefox in-domain 定向专家路线非 held-out 泛化；菜单纯 screenshot-only、搜索 UIA 输入非纯截图端到端；动态 chrome/视觉恢复边界如实；M758/M768/M765/M767/M771/M773/M776/M779/M780/v3.4 保留；10¹⁰ 离线未测、广义 H' 未证明、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 1/1.95min collect 0 live 8 不变；state v1046；next_action M782 Firefox own-profile capture（needs_desktop=true；1 collect，0 train/0 live） |
| 2026-12-31 | v3.230 | M782 Firefox own-profile 采集（第 8 app 试点 stage 1）**`782-capture-ok` canonical attempt3 degraded scope（0 训练/0 live；3 采集会话 334.1s）**：运行开始 08:38:49 距 last_run 08:11:42=27m07s≥20min；桌面 OK 2560×1440；无用户 Firefox；own temp profile `m782_ff_*`；仅 own Firefox 窗口内像素（rect [0,0,2560,1400] 外 102,400 px 黑遮罩 40/40 verified）；本地 about:preferences only。40 唯一屏（train27/eval13 无交集）；15 Settings 分类点击成功；23 Alt 屏全含 7 菜单栏标签精确 rect；独立 V_ff=12 词表（7 菜单 File/Edit/View/History/Bookmarks/Tools/Help + 5 可见 chrome 控件 Open a new tab/Search and manage tabs/Reload/Sidebars/Extensions），clean rows 菜单各 23/chrome 各 40（全部 ≥20 total）；本地搜索 tracking/privacy/cleared；menu-open 5 屏仅 Esc 不点命令；cleanup_ok（9 own pids kill/remaining_delta=[]/temp removed/no visible Firefox）/guard0/nonown0/errors[]/canonical 110.9s。deviations：about:addons 未捕获（侧栏 Extensions and themes 不在 UIA；Ctrl+Shift+A 未切页；§5 三次停采降级）；attempt1 partial 118.7s（Ctrl+L 地址栏 Enter 未导航→35 屏无效自检保留）、attempt2 partial 104.5s（修复导航后 40 屏缺 addons）保留 JSON/vocab/screens；三次均安全清理。`M783_PREREG_AMENDMENT.md`（训练前修正 split：Alt 偶数 12→eval/奇数 11→train + 非 Alt 首屏 eval 1/其余 16 train；eval13/train27；菜单 84 实例判据 ≥80%=≥68/84；train 11 行/标签靠 oversample≥15 补；其余不变）。边界：Firefox in-domain 非 held-out、degraded 无 addons、M758/M768/M765/M767/M771/M773/M776/M779/M780/v3.4 保留、10¹⁰ 离线未测、广义 H' 未证明、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 1/1.95min collect 3 live 8；state v1047；next_action M783 Firefox recipe v1 训练+离线评估（仅 40 屏；1 GPU run，0 采集/0 live/桌面无关） |
| 2026-12-31 | v3.231 | M783 prep（Firefox recipe v1 训练+离线评估 docs/offline prep + dry-check；0 训练/0 采集/0 live/桌面未触碰；运行开始 09:08:53 距 last_run 2026-12-31T08:50:50=18m03s<20min，按 §7.1 仅小额工作，训练留待下一运行）：写 `experiments/computer_use/m783_firefox_expert_v1.py`（py_compile 通过；`--dry-check` 通过；audit gate 必须 `--audit-note` 含 crop_fit PASS + label_health PASS；budget guard weekday 600min/nonweekday 3 runs；断言 M782 verdict=782-capture-ok、40 屏、V_ff=12、train/eval 无交集）；V_ff=12（7 菜单 File/Edit/View/History/Bookmarks/Tools/Help + 5 可见 chrome 控件 Open a new tab/Search and manage tabs/Reload/Sidebars/Extensions）；GuiGroundV5(12)=188,588 params≤10⁸；split per M783_PREREG_AMENDMENT：train27（11 Alt+16 非 Alt）/212 rows（菜单每标签11、chrome每标签27）、eval13（12 Alt+1 非 Alt）/149 pairs（菜单84=12×7、chrome65=13×5）；每 epoch 240 crops（oversample extra28，菜单7×15、chrome 27），all labels≥15、skipped0、boxes_ok；edge padding File[0,0,32,20] 30/30 越界测试通过 MAX_PAD64；Firefox mask [0,0,2560,1400]；未写 checkpoint/结果 JSON；未触碰旧 checkpoint/vocab80/M758。边界：Firefox in-domain 非 held-out、degraded 无 about:addons、10¹⁰ 离线未测、广义 H' 未证明、无通用 GUI/1/100 主张、未重跑 Qwen；M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/v3.4 保留；预算今日 train 1/1.95min collect 3 live 8 不变；state v1048；next_action M783 Firefox recipe v1 训练+离线评估执行（下一运行，1 GPU run 3–6min，0 采集/0 live/桌面无关） |
| 2026-12-31 | v3.232 | M783 Firefox recipe v1 训练+离线评估（第 8 app 试点 stage 2）**partial（训练门通过；菜单 7 标签 fresh eval 49/84=58.33% <80%；chrome 诊断 38/65=58.46%；0 采集/0 live；1 GPU train run 146.2s；不进入 live）**：运行开始 09:38:54 距 last_run 09:10:53=27m59s≥20min；audit fast exit0 crop_fit PASS label_health PASS；M782 40 屏分层 split train27/eval13（212/149 rows，menu84/chrome65，路径无交集）；V_ff=12 GuiGroundV5(12)=188,588 params；70 epochs/240 crops/epoch/extra28/all≥15/skipped0/loss 0.53168→0.01330；edge_pad 15,461/16,800=0.9203；train 146.2s（2.44min）+eval 90.1s+其他=241.4s；checkpoint 759,845 bytes；菜单 File 10/12、Help 10/12、View 10/12、History 9/12、Tools 9/12、Bookmarks 1/12、Edit 0/12；混淆 background 27、View 8（Bookmarks→View）；chrome Extensions 13/13、Open a new tab 12/13、Reload 12/13、Search and manage tabs 1/13、Sidebars 0/13；失败归因：Edit 预测固定背景 [2238,1314] rank3 margin -1.2471、Bookmarks→View [90,14] rank2 -0.2277；每菜单标签仅 11 train rows 稀疏 + edge_pad 0.9203（y=0 top 菜单栏 + bottom mask）→布局捷径/边缘泛化不足；§5 第 1 次失败 partial 不盲重复不 live；边界 Firefox in-domain 非 held-out、degraded 无 about:addons、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/v3.4/10¹⁰ 离线边界保留、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 2/4.39min collect 3 live 8；state v1049；next_action M784 docs/offline 下一 lever 评估/预注册（NPP 5-step 回退 vs Firefox recipe v2 修正预注册 vs 其他） |
| 2026-12-31 | v3.233 | M784 下一 goal-level lever 评估/预注册（M783 partial 后；docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 10:09:40 距 last_run 09:44:43=24m57s≥20min；写 `results/paper/M784_PREREG.md` 选定 Firefox recipe v2（M785 定向 Alt 菜单栏采集 round2 → M786 修正数据/采样/增强训练+同 eval 离线评估 → 条件 M787 live）；候选 b NPP 5-step 冻结 M765 回退；候选 c 其他不选。依据 M783 partial 归因：菜单 49/84=58.33%（Edit 0/12 固定背景 [2238,1314]；Bookmarks 1/12 预测 [90,14] 落 View GT；File/Help/View 10/12、History/Tools 9/12；每菜单标签 11 train rows + edge_pad 0.9203）；§5 第 1 次失败不盲重复不 live。M785 预注册（`785-capture-ok`；needs_desktop=true；1 采集；0 训练/0 live）：`m785_firefox_menu_capture.py`；own temp profile m785_ff_*；base pids 不 kill；own 窗口外黑遮罩；仅本地 about:preferences；UIA 点击 15 Settings 分类 + 本地搜索 12 通用查询词（仅本地过滤不保存设置）+ 7 菜单打开后 Esc（不点命令）；所有新屏 Alt 菜单栏捕获；判据 ≥30 唯一 Alt 屏全含 7 菜单栏标签精确 rect、≥5 menu-open 屏、5 chrome 控件每标签 ≥30 clean rows、隐私/cleanup/guard0/nonown0/errors[]；halt→785-partial 回退 NPP。M786 预注册（`786-ok`；0 采集/0 live/桌面无关；1 GPU run）：`m786_firefox_expert_v2.py`（py_compile+dry-check；audit fast PASS+预算闸门）；固定 eval=M782 eval 13 屏（84 menu/65 chrome，与 M783 完全同集）；train=M782 train 27 屏 + M785 全部唯一 Alt 屏（N785≥30，M785 不入 eval，路径/sha 无交集）；GuiGroundV5(12)=188,588 params≤10⁸；配方 v2：(1) 采样 clamp 图像内禁止负坐标 replicate padding（GT box 可 flush 边缘；edge_pad_count=0 断言）；(2) 菜单每标签每 epoch ≥30 oversample、MAX_TRAIN_ANN_PER_EP=800、epoch crops=12×N785+212≤800；(3) 增强 v2 M687.aug_batch + scale jitter 0.85–1.15；(4) EPOCHS=60/BATCH32/Adam LR1e-3/SEED0/POS_W20/BCE/Firefox mask [0,0,2560,1400]；训练预计 4–7min ≤90min；判据 training_ok + 断言 + 菜单 7 标签 fresh eval 整体 top1 ≥80.0%（≥68/84 对比 v1 49/84）；partial→786-partial 不 live/§5 回退。M787 live 仅 786-ok 后按 M781 §4 框架细化。边界：Firefox in-domain 非 held-out、degraded 无 about:addons、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/v3.4 保留、10¹⁰ 离线未测、广义 H' 未证明、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 2/4.39min collect 3 live 8 不变；state v1050；next_action M785 Firefox 定向 Alt 菜单栏采集 round2（needs_desktop=true；1 collect，0 train/0 live） |
| 2026-12-31 | v3.234 | M785 Firefox 定向 Alt 菜单栏采集 round2（第 8 app 试点 recipe v2 stage 1）**`785-capture-ok` 首次通过（0 训练/0 live；1 采集会话 186.7s）**：运行开始 10:38:59 距 last_run 10:11:11=27m48s≥20min；桌面 OK 2560×1440；无用户 Firefox；own temp profile m785_ff_* + about:preferences；own 窗口 rect [0,0,2560,1400] 外 102,400 px 黑遮罩 38/38 verified；仅本地 about:preferences。38 唯一 Alt 屏（全部 38/38 含 7 菜单栏标签精确 rect）；menu-open 唯一 6（History 重复跳 1）；15 Settings 分类 + 16 本地搜索查询（本地过滤不保存设置）+ cleared；5 可见 chrome 控件各 38 clean rows（unique rect/screen）；复用 m782 V_ff=12；视觉抽检 cat_02_alt 真实菜单栏+Settings Search 页；cleanup_ok（base [] 未杀、10 own pids killed、temp removed、no visible Firefox）/guard0/nonown0/errors[]；186.7s；criteria 全 true。M786 数据预期：train M782 train27 + M785 38 屏（菜单每标签 49、chrome 65、epoch rows 668≤800）；固定 eval=M782 eval13（84 menu/65 chrome，同 M783 可对比 v1 49/84）；M785 不入 eval；edge_pad 0 clamp。边界：Firefox in-domain 非 held-out、degraded 无 about:addons、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/v3.4/10¹⁰ 离线保留、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 2/4.39min collect 4 live 8；state v1051；next_action M786 Firefox recipe v2 训练+离线评估（1 GPU run 预计 5–7min；0 采集/0 live/桌面无关；若 last_run<20min 仅写/dry-check 推迟训练） |
| 2026-12-31 | v3.235 | M786 Firefox recipe v2 训练+离线评估 **partial（训练门/断言全通过；菜单 7 标签 fresh eval 56/84=66.67% <80% ≥68/84；chrome 诊断 51/65=78.46%；0 采集/0 live；2 GPU runs 含 attempt1 aborted + canonical attempt2；不进入 live）**：运行开始 11:08:53 距 last_run 10:44:29=24m24s≥20min；audit fast exit0 crop_fit PASS label_health PASS；M782 40 + M785 38（M785 不入 eval）；固定 eval=M782 eval13（149 pairs/84 menu/65 chrome 与 M783 同集）；train 65 屏/668 rows（菜单49×7、chrome65×5）；GuiGroundV5(12)=188,588 params；配方 v2 in-image clamp 采样 edge_pad 0/boxes_bad 0/skipped 0、MAX800、scale jitter 0.85–1.15、EPOCHS60、loss 0.28126→0.01220、train 202.4s+eval 67.3s=273.6s、checkpoint 759,973 bytes；菜单 Tools 11/12、Bookmarks 10/12（v1 1/12）、Edit 10/12（v1 0/12）、History 10/12、View 10/12、File 5/12（v1 10/12）、Help 0/12（v1 10/12）；混淆 background 15（File 7）、Edit 11（Help 10/12→[50,10]）、Search and manage tabs 2；chrome Extensions/Open a new tab/Search and manage tabs 各 13/13、Sidebars 12/13、Reload 0/13；attempt1 aborted 204.6s boxes_bad=2 float eps 断言中止（无 checkpoint/JSON；修正 eps clamp 重跑；保留 attempt1 JSON）；失败归因：v2 修复 Edit/Bookmarks 但 Help/File 回退，v1/v2 失败标签互补仍差 12 命中，188k 单模型在 12 类同屏小字菜单栏+5 chrome 控件不稳定；§5 两次配方失败+attempt1 中止：不盲调不 live，回退候选 b NPP 5-step；边界 Firefox in-domain 非 held-out、degraded 无 addons、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/v3.4/10¹⁰ 离线保留、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 8；state v1052；next_action M787 docs/offline fallback 预注册（NPP 5-step 冻结 M765 v2，3 trials×5 steps，0 训练/0 采集） |
| 2026-12-31 | v3.236 | M787 fallback 下一 lever 评估/预注册（M786 Firefox recipe v2 partial 后；docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 11:38:53 距 last_run 11:21:20=17m33s<20min（docs/小额允许）；写 `results/paper/M787_PREREG.md` 选定候选 (b) NPP 5-step 可逆菜单序列 live（M788，冻结 M765 recipe v2 188,588 params，纯 screenshot-only，File→Edit→Search→View→Settings 3 trials×5=15 sequential steps，0 训练/0 采集）；Firefox 第 8 app 路线 blocker 记录（M783 v1 49/84、M786 v2 56/84 两次配方失败+M786 attempt1 aborted；检查点/JSON 保留负结果资产；不 live）；候选 (a) Firefox v3 不选（§5 不盲重复）；候选 (c) 其他 app/10¹⁰ 不选。M788 预注册（`788-ok`；needs_desktop=true；1 live；0 训练/0 采集）：`m788_npp_5step_menu_sequence_guarded.py`（py_compile+dry-run）；单冻结 M765 v2；own NPP -multiInst -nosession+own scratch ASCII m788_live_doc.txt（每 trial 重建/删除；已有用户 NPP abort；桌面探测 2560×1440；own kill_tree/temp；guard0/nonown0/errors[]；不用剪贴板）；每 trial 同一 own NPP/文档 File→Edit→Search→View→Settings；每 step 前台无 extra+基线双截图稳定门 max5/0.6s/pd≤0.01→sliding mask [2,0,2558,1390] 预测（GT File[0,23,33,19]/Edit[33,23,36,19]/Search[69,23,53,19]/View[122,23,41,19]/Settings[302,23,60,19]；不在 GT/client 不盲点）→点击→1.2s 菜单打开验证→Esc→restore≤3 pd_restore<0.05→下一步；判据 ≥2/3 trials 全 5/5 strict、聚合 step strict≥14/15、restored 15/15、pred_in_client 15/15、menu_opened≥14/15、cleanup/guard0/nonown0/errors[]；partial→不宣称/§5 换路；边界 NPP in-domain 第 7 应用非 held-out、仅 5-step 菜单不覆盖 Replace All/全部控件/通用 GUI、Firefox 路线 blocker 保留、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/v3.4/10¹⁰ 离线边界不变、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 8 不变；state v1053；next_action M788 NPP 5-step 菜单序列 live（needs_desktop=true；1 live，0 train/0 collect） |
| 2026-12-31 | v3.237 | M788 NPP 5-step 可逆菜单序列 guarded live（回退 lever，冻结 M765 recipe v2）**`788-ok`（canonical 首次通过；0 训练/0 采集；1 live 94.9s）**：运行开始 12:08:52 距 last_run 11:40:54=27m58s≥20min；桌面 OK 2560×1440；无用户 NPP；py_compile+dry-run 通过后按 M787_PREREG §2；own NPP -multiInst -nosession + own scratch ASCII m788_live_doc.txt（每 trial 重建/删除）；单冻结 M765 v2 188,588 params V_task=12；每 trial 同一 NPP/doc File→Edit→Search→View→Settings 3 trials×5=15 sequential steps（每 trial 45 actions、31.33/30.16/30.13s）；3/3 trials 全部 5/5 strict；step strict 15/15；restored 15/15（attempts 全 1；pd_restore 0.00148–0.00477）；pred_in_client 15/15；pred_in_gt 15/15（File[18,34]/Edit[50,38]/Search[102,34]/View[146,38]/Settings[330,34] 各 3 次）；menu_opened 15/15（pd_after 0.31183–1.67766）；infer 0.42–0.65s 仅报告；cleanup_ok（pids [10644,14920,388] killed、temp removed、无可见 NPP、45 PNG）/guard0/nonown0/errors[]；命名修正（输出常量重命名 m788_npp_5step_menu_sequence_guarded.json，脚本同步，JSON 未改写）；边界 NPP in-domain 非 held-out、仅 5-step 菜单不覆盖 Replace All/全部控件/通用 GUI、Firefox blocker 保留（M783 49/84、M786 56/84 负结果资产不 live）、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/v3.4/10¹⁰ 离线边界保留、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 9；state v1054；next_action M789 capstone v3.5 addendum 文档收口（0/0/0） |
| 2026-12-31 | v3.238 | M789 capstone v3.5 addendum 文档收口（docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 12:38:52 距 last_run 12:13:57=24m55s≥20min；`H_PRIME_CAPSTONE_20261230.md` 更新为 v3.5（标题/范围/日期 + 顶部 `## v3.5 Addendum`；v3.4/v3.3/v3.2/v3.1 正文保留）：汇总 M782–M788——M788 `788-ok` 首次通过（NPP 5-step 可逆菜单序列 File→Edit→Search→View→Settings 3 trials×5=15 sequential steps；冻结 M765 v2 188,588 params 纯 screenshot-only；3/3 trials 5/5 strict；step strict 15/15；restored 15/15 attempts 全 1 pd_restore 0.00148–0.00477；pred_in_client 15/15；pred_in_gt 15/15 File[18,34]/Edit[50,38]/Search[102,34]/View[146,38]/Settings[330,34]；menu_opened 15/15 pd_after 0.31183–1.67766；45 actions/trial 31.33/30.16/30.13s；总 94.9s；infer 0.42–0.65s 仅报告；cleanup/guard0/nonown0/errors[]/45 PNG；0 训练/0 采集）；M787 候选评估（回退 b 选定，a Firefox v3 不选，c 其他不选）；Firefox 第 8 app 试点负结果/blocker 完整记录（M781 预注册；M782 782-capture-ok degraded 40 屏 no addons/attempt1+2 partial/334.1s；M783 v1 offline partial 49/84=58.33% checkpoint 759,845 bytes；M785 785-capture-ok 38 Alt 186.7s；M786 v2 offline partial 56/84=66.67% + attempt1 aborted 204.6s JSON retained checkpoint 759,973 bytes；§5 两次配方失败 blocker 不盲调/不 live；负结果资产保留；未加入主 app 计数）；边界 NPP in-domain 非 held-out、仅 5-step 菜单不覆盖 Replace All/全部控件/通用 GUI、重复已验证菜单、Firefox 无 live/无 about:addons/负结果、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/v3.4 保留、10¹⁰ 离线未测、广义 H' 未证明、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 9 不变；state v1055；next_action M790 §9.1 下一 lever 评估/预注册（docs/offline 0/0/0） |
| 2026-12-31 | v3.239 | M790 下一 goal-level lever 评估/预注册（capstone v3.5 后；docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 13:10:23 距 last_run 12:41:09=29m14s≥20min；写 `results/paper/M790_PREREG.md` 选定候选 (a) Firefox 双冻结模型等权热图集成 policy（v1 49/84 + v2 56/84 失败标签互补；各 188,588 params 合计 377,176≤10⁸；同 V_ff=12；同 mask [0,0,2560,1400]；固定评估公式 heat_ens=0.5*(heat_v1+heat_v2)，不调权重/不按标签/oracle）固定 eval M782 eval13 149 pairs/84 menu/65 chrome（与 M783/M786 同集）离线评估（M791，0 训练/0 采集/desktop-free ~2–4min GPU）→ 条件 M792 集成 guarded live 框架；候选 (b) Firefox 菜单专用 7 类重训（去 chrome）保留 (a) 失败后可选新预注册；候选 (c) NPP 组合链扩展 5-step 菜单+Replace All 回退；候选 (d) 其他 app/10¹⁰ 不选。M791 预注册判据 `791-ok`：执行门+两 checkpoint 资产/参数 188,588×2=377,176≤10⁸/vocab/eval 断言+0 训练/0 采集/0 live/desktop untouched+集成 policy 菜单 7 标签 fresh eval 整体 top1 ≥80.0%（≥68/84）；报告单模型 v1/v2 基线 49/84、56/84 与集成各标签/混淆/失败；chrome 集成仅诊断；partial→791-partial 不 live、关闭当前 Firefox 路线（不盲训）回退 NPP 组合链另行预注册。边界：Firefox in-domain 非 held-out、共享 M782 数据源、degraded 无 about:addons、即使 791-ok 仅离线同 eval 不宣称 live/通用 GUI、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/v3.4/v3.5 保留、10¹⁰ 离线未测、广义 H' 未证明、无通用 GUI/1/100 主张（集成 2× 仅报告）、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 9 不变；state v1056；next_action M791 Firefox ensemble 离线评估（0 train/0 collect/0 live；desktop-free） |
| 2026-12-31 | v3.240 | M791 Firefox 双冻结模型等权热图集成固定 eval 离线评估 **partial（集成菜单 62/84=73.81% <80% ≥68/84；v1 49/84→v2 56/84→ens 62/84；chrome 集成 62/65=95.38%；0 训练/0 采集/0 live；desktop-free 136.7s；不进入 M792 live；关闭当前 Firefox 路线）**：运行开始 13:39:06 距 last_run 13:11:41=27m25s≥20min；py_compile+dry-run 通过；两冻结 GuiGroundV5(12)=188,588 each 合计 377,176≤10⁸；V_ff=12 mask [0,0,2560,1400]；固定 eval M782 eval13 149 pairs/84 menu/65 chrome 同 M783/M786；固定公式 heat_ens=0.5*(heat_v1+heat_v2) 无调权重/无 oracle；单模型基线复现 v1 49/84 v2 56/84；集成菜单各标签 File 11/12、Edit/View/History/Bookmarks/Tools 各 10/12、Help 1/12（9/12 预测 [50,10] Edit GT、2/12 背景）；混淆 background 13 Edit 9；失败 22 条（Help 11 + 其余 11）；chrome Extensions/Search and manage tabs 13/13、Open a new tab/Reload/Sidebars 12/13；失败解读 Help 系统性瓶颈（v1 Help 10/12 但 v2 Edit 峰压过；固定等权不调）；partial → 不进入 M792 live、按预注册关闭当前 Firefox 路线（v1/v2/ens 均 <80% 不盲训/不盲调；checkpoints/JSON 负结果资产；Firefox 未加入 app 计数/无 about:addons）；边界 Firefox in-domain 非 held-out、共享 M782 数据、degraded 无 addons、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/v3.4/v3.5/10¹⁰ 离线保留、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 9 不变；state v1057；next_action M792 docs/offline fallback 预注册（NPP 5-step 菜单+Replace All 组合链） |
| 2026-12-31 | v3.241 | M792 fallback 下一 lever 评估/预注册（M791 Firefox 集成 partial 后；docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 14:08:58 距 last_run 13:44:54=24m04s≥20min；写 `results/paper/M792_PREREG.md` 选定候选 (c) NPP 组合链扩展 = 5-step 可逆菜单序列 File→Edit→Search→View→Settings（M788 协议 15 sequential steps 纯 screenshot-only）+ Replace All 可逆多步磁盘闭环（M773 v2/M779 协议：Ctrl+H own Replace dialog、screenshot-only 预测 Find what:/Replace with:/Replace All、UIA Edit set_edit_text+回读==token、Replace All 点击、消息框安全、Ctrl+S、磁盘正向 exact expected_forward NEW=2/OLD=0 sha 9e78d289...、反向 exact original sha 7f39230c...、after-kill exact）同一 own NPP/doc 3 trials，冻结 M765 v2 188,588 params，0 训练/0 采集；候选 (a) Firefox 新路线不选（已关闭 v1/v2/ens 49/84/56/84/62/84 负结果资产）、(b) 其他第 8 app/10¹⁰ 不选、(d) 其他任务族暂不选。M793 预注册（`793-ok`；needs_desktop=true；1 live；0 训练/0 采集）：`m793_npp_5step_replaceall_chain_guarded.py`（py_compile+dry-run）；own NPP -multiInst -nosession + own scratch ASCII m793_live_doc.txt（3 行 CRLF 2×M770_OLD len47 sha 7f39230c...；每 trial 重建/删除；已有用户 NPP abort；桌面探测 2560×1440；own kill_tree/temp；guard0/nonown0/errors[]；clipboard 仅 B fallback 保存/恢复/永不记录）；Part1 菜单 GT File[0,23,33,19]/Edit[33,23,36,19]/Search[69,23,53,19]/View[122,23,41,19]/Settings[302,23,60,19] mask [2,0,2558,1390] 基线稳定门→预测→点击→1.2s 菜单打开→Esc→restore≤3 pd_restore<0.05→下一步；Part2 预测 GT Find what:[1086,602,226,21]/Replace with:[1086,631,255,21]/Replace All[1419,660,137,23]→UIA set_edit_text+回读==token（B fallback 不记录/立即恢复；C 无回读不点 Replace All）→Replace All→消息框→Ctrl+S→正向 exact expected_forward 3/3→反向 exact original 3/3→after-kill exact 3/3；判据 ≥2/3 trials 组合成功（Part1 菜单 5/5 strict AND Part2 正/反/after-kill exact）+菜单聚合 step strict≥14/15、restored 15/15、pred_in_client 15/15+Replace All 预测 6/6 in_gt+输入回读 12/12 字段==token+cleanup/guard0/nonown0/errors[]；partial→不宣称/§5 换路；边界 NPP in-domain 非 held-out、仅组合链不覆盖全部控件/通用 GUI、菜单纯 screenshot-only/Replace UIA 输入非纯截图端到端、Firefox 路线关闭负结果资产保留、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/v3.4/v3.5/10¹⁰ 离线保留、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 9 不变；state v1058；next_action M793 NPP 5-step 菜单+Replace All 组合链 guarded live（needs_desktop=true；1 live，0 train/0 collect） |
| 2026-12-31 | v3.242 | M793 NPP 5-step 可逆菜单序列 + Replace All 可逆多步磁盘闭环组合链 guarded live **`793-ok`（canonical 首次通过；0 训练/0 采集；1 live 134.0s）**：运行开始 14:39:09 距 last_run 14:10:53=28m16s≥20min；桌面 OK 2560×1440；无用户 NPP；py_compile+dry-run 通过后按 M792_PREREG §2；单冻结 M765 v2 188,588 params V_task=12；own NPP -multiInst -nosession + own scratch ASCII m793_live_doc.txt（3 行 CRLF 2×M770_OLD len47 sha 7f39230c...；每 trial 重建/删除）；每 trial 72 actions（43.61/43.42/43.67s）；组合链 3/3；菜单 3/3 trials 5/5 steps strict（File[18,34]/Edit[50,38]/Search[102,34]/View[146,38]/Settings[330,34]）、step strict 15/15、restored 15/15（attempts 全 1；pd_restore 0.00208–0.00559）、pred_in_client 15/15、menu_opened 15/15；Replace All 6/6 in_gt（pred [1494,674] in GT [1419,660,137,23]）；Find what/Replace with 各 6/6 in_gt；UIA set_edit_text+回读 12/12 字段==token；clipboard 未使用/未记录；正向 exact expected_forward NEW=2/OLD=0 sha 9e78d289 3/3；反向 exact original 7f39230c 3/3；after-kill exact 3/3；infer 0.37–0.57s 仅报告；cleanup/guard0/nonown0/errors[]（pids [15572,39136,25308] killed、temp removed、无可见 NPP、57 PNG）；对比 M779 3-step 组合链 103.6s，现 5-step 组合链更长仍全 strict/磁盘 exact；边界 NPP in-domain 非 held-out/仅指定组合链不覆盖全部控件/通用 GUI、菜单纯 screenshot-only/Replace UIA 输入非纯截图端到端、Firefox 路线关闭负结果资产保留、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/v3.4/v3.5/10¹⁰ 离线保留、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 10；state v1059；next_action M794 capstone v3.6 addendum 文档收口（0/0/0） |
| 2026-12-31 | v3.243 | M794 capstone v3.6 addendum 文档收口（docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 15:08:57 距 last_run 14:44:51=24m06s≥20min；`H_PRIME_CAPSTONE_20261230.md` 更新为 v3.6（标题/范围/日期 + 顶部 `## v3.6 Addendum`；v3.5/v3.4/v3.3/v3.2/v3.1 正文保留；清理历史重复 v3.5/v3.4 heading 各 1 个并修正 v3.6 一处错字）：汇总 M790–M793——M793 `793-ok` 首次通过（0 训练/0 采集；1 live 134.0s；每 trial 72 actions 43.61/43.42/43.67s）：NPP 5-step 菜单 File→Edit→Search→View→Settings（15 sequential steps 纯 screenshot-only）+ Replace All 可逆多步磁盘闭环（同一 own NPP/doc 3 trials；冻结 M765 v2 188,588 params）；组合链 3/3；菜单 3/3 trials 5/5 steps strict、step strict 15/15、restored 15/15（attempts 全 1；pd_restore 0.00208–0.00559）、pred_in_client 15/15、menu_opened 15/15；Replace All 6/6 in_gt（pred [1494,674] in GT [1419,660,137,23]）；Find what/Replace with 各 6/6 in_gt；UIA 回读 12/12 字段==token；clipboard 未使用/未记录；正向 exact expected_forward NEW=2/OLD=0 sha 9e78d289 3/3；反向 exact original 7f39230c 3/3；after-kill exact 3/3；infer 0.37–0.57s 仅报告；cleanup/guard0/nonown0/errors[]/pids [15572,39136,25308] killed/temp removed/no visible NPP/57 PNG；M790 候选评估；M791 Firefox 双冻结等权热图集成离线 partial（菜单 62/84=73.81% <80% ≥68/84；v1 49/84→v2 56/84→ens 62/84；chrome 62/65=95.38%；Help 1/12 瓶颈；0 训练/0 采集/0 live 136.7s）→ 按预注册关闭当前 Firefox 路线（负结果资产保留/无 live/未加入 app 计数）；M792 预注册回退 NPP 组合链；边界 NPP in-domain 非 held-out/仅指定组合链不覆盖全部控件/通用 GUI、菜单纯 screenshot-only/Replace UIA 输入非纯截图端到端、重复已验证能力但 3→5 steps 更长链+磁盘多反馈、Firefox 路线关闭负结果、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/v3.4/v3.5 保留、10¹⁰ 离线未测、广义 H' 未证明、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 10 不变；state v1060；next_action M795 §9.1 下一 lever 评估/预注册（docs/offline 0/0/0） |
| 2026-12-31 | v3.244 | M795 下一 goal-level lever 评估/预注册（capstone v3.6 后；docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 15:39:34 距 last_run 15:13:46=25m48s≥20min；写 `results/paper/M795_PREREG.md` 选定候选 (a) NPP Replace All 纯 screenshot-only 定位 + 剪贴板粘贴输入/内存回读（无 UIA Edit set_edit_text / 无 UIA 控件寻址）可逆多步磁盘闭环 live（M796，冻结 M765 v2 188,588 params，0 训练/0 采集）；候选 (b) Firefox 不选（v1 49/84、v2 56/84、ens 62/84 均 <80%，§5 换路/关闭负结果资产）、(c) 其他第 8 app/10¹⁰ 不选、(d) NPP 重复组合不选（M793 已 5-step+ReplaceAll 3/3）。M796 预注册（`796-ok`；needs_desktop=true；1 live；0 训练/0 采集）：`m796_npp_replaceall_pure_screenshot_clipboard_guarded.py`（py_compile+dry-run）；own NPP -multiInst -nosession + own scratch ASCII m796_live_doc.txt（3 行 CRLF 2×M770_OLD len47 sha 7f39230c...；每 trial 重建/删除；已有用户 NPP abort；桌面探测 2560×1440；own kill_tree/temp；guard0/nonown0/errors[]）；**剪贴板安全**先 win32clipboard 枚举快照原始全部 formats 到内存（不写盘/不日志内容仅 metadata；无法安全快照则 abort 不修改剪贴板；期间剪贴板仅合成 token/字段复制仅内存比对；结束恢复原始 formats 验证 restored/left_own_token=false/content_never_logged=true）；协议无 UIA Edit 输入/无 UIA 控件寻址：Ctrl+H own Replace #32770→截图稳定门→screenshot-only 预测 Find what:/Replace with:/Replace All（GT [1086,602,226,21]/[1086,631,255,21]/[1419,660,137,23]）→点击预测 Find 字段→Ctrl+A→剪贴板 token→Ctrl+V→等0.3s→Ctrl+A Ctrl+C→内存比对==token（只记 readback_ok/length，input_method=clipboard_paste+memory_readback）→Replace 字段同样→两字段 readback==token 且 Replace All pred 合法才点击→1.0s→消息框安全→Esc/WM_CLOSE→Ctrl+S→磁盘正向 exact expected_forward NEW=2/OLD=0 sha 9e78d289...→反向 Find=M770_NEW/Replace=M770_OLD 同样→磁盘 exact original sha 7f39230c...→kill_tree→after-kill exact→恢复剪贴板→temp 删除；判据 ≥2/3 trials 全部成功（正/反/after-kill exact + 12/12 字段 readback_ok + clipboard_restored_ok）+正/反/after-kill 各≥2/3+Replace All 预测 6/6 in_gt+Find/Replace 预测各 6/6 in_gt+无 UIA 输入调用+cleanup/guard0/nonown0/errors[]；partial→不宣称/§5 换路；边界 NPP in-domain 非 held-out、仅 Replace All 任务、剪贴板/键盘输入非纯像素打字、消除 UIA 输入边界、Firefox 路线关闭负结果资产、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/v3.4/v3.5/v3.6/10¹⁰ 离线保留、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 10 不变；state v1061；next_action M796 NPP Replace All 纯 screenshot-only+剪贴板输入闭环 live（needs_desktop=true；1 live，0 train/0 collect） |
| 2026-12-31 | v3.245 | M796 NPP Replace All 纯 screenshot-only 定位 + 剪贴板粘贴输入/内存回读（无 UIA Edit 输入/无 UIA 控件寻址）可逆多步磁盘闭环 guarded live **`796-ok`（canonical attempt2；0 训练/0 采集；2 live 会话：attempt1 aborted + attempt2 80.4s）**：运行开始 16:09:01 距 last_run 15:41:38=27m23s≥20min；桌面 OK 2560×1440；无用户 NPP；py_compile+dry-run 通过后按 M795_PREREG §2；单冻结 M765 v2 188,588 params；own NPP -multiInst -nosession + scratch ASCII m796_live_doc.txt（per-trial 重建/删除）；剪贴板全 formats 快照/恢复只存内存不日志内容（probe formats=4 restored=true left_own=false；12/12 字段 restore restored=true left_own=false；全局 used_any=true/all_restored=true/left_own_token_any=false/content_never_logged=true；实测 formats [13,1,16,7] 非 token）；协议无 UIA 输入/寻址：Ctrl+H #32770→稳定截图门→screenshot-only 预测 Find what/Replace with/Replace All（6/6 each in_gt）→点击预测 Find 字段→Ctrl+A 剪贴板 token Ctrl+V→Ctrl+A Ctrl+C 内存比对==token（readback_len=8）→Replace 字段同法→两字段 readback==token 才点击预测 Replace All→消息框正常无→关闭→Ctrl+S→正向 exact expected_forward NEW=2/OLD=0 sha 9e78d289 3/3→反向 Find=M770_NEW/Replace=M770_OLD 同法→exact original sha 7f39230c 3/3→kill_tree→after-kill exact 3/3→恢复剪贴板→temp 删除；每 trial 41 actions 25.77/25.66/25.70s；3/3 trials full success；12/12 字段回读 attempts 全1 input_method clipboard_paste+memory_readback；UIA input calls=0；infer 0.36–0.68s 仅报告；cleanup/guard0/nonown0/errors[]（pids [24788,17716,26004] killed、temp removed、无可见 NPP、15 PNG）；attempt1 aborted 保留 JSON（probe 块误入 dry_run → NameError 无结果 JSON；trial1 rev Find 回读失败/trial2-3 成功/2 trials full success；cleanup safe/clipboard restored；计 1 live）；attempt2 后处理 derived trial_full_success ordering 修复并记录 postprocess_note（raw 未改）；边界 NPP in-domain 非 held-out/仅 Replace All 任务、剪贴板+键盘输入非纯像素打字但消除 UIA 输入/寻址依赖、Firefox 路线关闭负结果资产、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/v3.4/v3.5/v3.6/10¹⁰ 离线保留、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 12；state v1062；next_action M797 capstone v3.7 addendum 文档收口（0/0/0） |
| 2026-12-31 | v3.246 | M797 capstone v3.7 addendum 文档收口（docs/offline only 0 训练/0 采集/0 live/桌面未触碰；运行开始 16:39:15 距 last_run 16:20:16=18m59s<20min → docs/小额允许）：`H_PRIME_CAPSTONE_20261230.md` 更新为 v3.7（标题/范围/日期 + 顶部 `## v3.7 Addendum`；v3.6/v3.5/v3.4/v3.3/v3.2/v3.1 正文保留）：汇总 M795–M796——M796 `796-ok` canonical attempt2（0 训练/0 采集；2 live 会话：attempt1 aborted + canonical 80.4s）：NPP Replace All 纯 screenshot-only 定位 + 剪贴板粘贴/内存回读输入（无 UIA Edit 输入/无 UIA 控件寻址）+ 可逆多步磁盘闭环；3/3 trials full success；正向 exact expected_forward NEW=2/OLD=0 len47 sha 9e78d289 3/3；反向 exact original 7f39230c 3/3；after-kill exact 3/3；Replace All 预测 6/6 in_gt [1494,674] in GT [1419,660,137,23] logit 2.9886 rank1 margin0；Find what/Replace with 各 6/6 in_gt（Find 正向[1102,614]/反向[1158,614]；Replace 正向[1102,642]/反向[1162,642]）；12/12 字段剪贴板内存回读 readback_ok=true len==8 attempts 全1 input_method clipboard_paste+memory_readback；UIA input calls=0/control addressing calls=0；剪贴板全 formats 快照/恢复（probe formats=4 restored=true left_own=false；12/12 字段恢复 restored=true left_own=false；全局 all_restored=true left_own_token_any=false content_never_logged=true；实测 formats [13,1,16,7] 非 own token）；infer 0.36–0.68s 仅报告；cleanup/guard0/nonown0/errors[]（pids [24788,17716,26004] 全 kill、temp removed、无可见 NPP、15 PNG）；attempt1 aborted 保留 JSON（probe 块误入 dry_run→NameError 无结果 JSON；trial1 rev Find 回读失败/11/12、trial2-3 成功 2/3；cleanup safe/剪贴板恢复；计 1 live 第11次）；attempt2 postprocess derived trial_full_success ordering 修正并记录 postprocess_note（raw 未改）；边界 NPP in-domain 非 held-out/仅 Replace All 任务不覆盖全部控件/通用 GUI、剪贴板+键盘输入非纯像素打字但消除 UIA 输入/寻址依赖、Firefox 路线关闭负结果资产保留（M783/M786/M791 无 live/未加入 app 计数）、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/v3.4/v3.5/v3.6 保留、10¹⁰ 离线未测、广义 H' 未证明、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 12 不变；state v1063；next_action M798 §9.1 下一 lever 评估/预注册（docs/offline 0/0/0） |
| 2026-12-31 | v3.247 | M798 下一 goal-level lever 评估/预注册（capstone v3.7 后；docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 17:09:06 距 last_run 16:41:10=27m56s≥20min；写 `results/paper/M798_PREREG.md` 选定候选 (a) NPP Replace All 纯键盘输入（无剪贴板粘贴）+ 剪贴板只读内存回读 gate + 可逆多步磁盘闭环 live（M799，冻结 M765 v2 188,588 params，0 训练/0 采集）；候选 (b) Firefox 新路线不选（v3.7 关闭负结果资产）、(c) 其他第 8 app/10¹⁰ 不选、(d) NPP 重复组合不选。M799 预注册（`799-ok`；needs_desktop=true；1 live；0 训练/0 采集）：`m799_npp_replaceall_keyboard_readback_guarded.py`（py_compile+dry-run）；own NPP -multiInst -nosession + scratch ASCII m799_live_doc.txt（per-trial 重建/删除；3 行 CRLF 2×M770_OLD len47 sha 7f39230c...；已有用户 NPP abort；桌面探测 2560×1440；own kill_tree/temp；guard0/nonown0/errors[]）；剪贴板全 formats 快照/恢复仅内存不日志内容（probe +每 trial 快照 + 每字段恢复验证 restored/left_own=false +全局 all_restored=true left_own_token_any=false content_never_logged=true）；协议无 UIA Edit 输入/无 UIA 控件寻址/无剪贴板粘贴（clipboard_paste_count=0）：Ctrl+H #32770→稳定截图门→screenshot-only 预测 Find/Replace/ReplaceAll（GT [1086,602,226,21]/[1086,631,255,21]/[1419,660,137,23]）→点击预测 Find 字段中心→等0.3s→Ctrl+A→键盘输入 token（最多2尝试：pyautogui.write interval0.05 / explicit shift 映射大写与_）→Ctrl+A Ctrl+C→内存比对==token（仅 readback_ok/length；input_method keyboard:write 或 keyboard:explicit_shift）→恢复剪贴板→Replace 字段同法→两字段回读==token 且 ReplaceAll pred 合法才点击→1.0s→消息框安全→关闭→Ctrl+S→正向 exact expected_forward NEW=2/OLD=0 sha 9e78d289 3/3→反向 Find=M770_NEW/Replace=M770_OLD 同法→exact original sha 7f39230c 3/3→kill_tree→after-kill exact 3/3→恢复剪贴板→temp 删除；判据 ≥2/3 trials full success（正/反/after-kill exact + 12/12 字段回读 + clipboard_restored_ok）+正/反/after-kill 各≥2/3+各控件预测 6/6 in_gt+所有 input_method keyboard 且 clipboard_paste_count=0+UIA input calls=0+cleanup/guard0/nonown0/errors[]；partial→不宣称/§5 换路；边界 NPP in-domain 非 held-out/仅 Replace All 任务不覆盖全部控件/通用 GUI、键盘输入非像素打字/剪贴板仍只读回读非完全无剪贴板但 clipboard_paste_count=0 消除剪贴板粘贴输入通道+消除 UIA 输入/寻址、Firefox 路线关闭负结果资产、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/v3.4/v3.5/v3.6/v3.7/10¹⁰ 离线保留、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 12 不变；state v1064；next_action M799 NPP Replace All 纯键盘输入+剪贴板只读回读 live（needs_desktop=true；1 live，0 train/0 collect） |
| 2026-12-31 | v3.248 | M799 预检（offline preflight：脚本编写 + py_compile + --dry-run；docs/offline only；0 训练/0 采集/0 live/桌面未触碰）：运行开始 ~17:14 距 last_run 17:12:05<20min → §7.1 防抖动只做离线小额工作，live 推迟到下一次运行。编写 `experiments/computer_use/m799_npp_replaceall_keyboard_readback_guarded.py`（基于 M796 改造）：单冻结 M765 v2 188,588 params V_task=12；纯键盘输入（无剪贴板粘贴 clipboard_paste_count=0）+ 剪贴板只读内存回读 gate + screenshot-only 定位；点击预测字段中心→0.3s→Ctrl+A→键盘输入最多 2 次尝试（pyautogui.write interval0.05 keyboard:write；显式 Shift 映射大写/_ keyboard:explicit_shift）→Ctrl+A Ctrl+C→内存比对==token（仅 readback_ok/len）→每次尝试后立即恢复原全部 formats 并验证；失败不点击 Replace All 安全关闭；两字段 readback==token 且 Replace All pred 合法才点击；正向 exact expected_forward sha 9e78d289/反向 exact original 7f39230c/after-kill exact；剪贴板全 formats 快照/恢复只存内存永不记录内容；无 UIA 输入/寻址；python -m py_compile 通过；--dry-run 通过（m798_prereg_exists=true checkpoint policy_gui_ground_m765_npp_v2.pt 759781 bytes GuiGroundV5 188588 params vocab12 split=fresh tokens M770_OLD/M770_NEW GT [1086,602,226,21]/[1086,631,255,21]/[1419,660,137,23] mask [2,0,2558,1390]），output_written=false desktop_untouched=true 未触碰桌面/剪贴板；边界 NPP in-domain/仅 Replace All 任务/键盘输入非像素打字/剪贴板只读回读非完全无剪贴板但 clipboard_paste_count=0/eliminate UIA input+addressing/Firefox route closed/M758...v3.7/10^10 offline preserved/no general GUI/1/100 claim/not rerun Qwen；预算今日 train 4/11.17min collect 4 live 12 不变；state v1065；next_action M799 live（needs_desktop=true；1 live，0 train/0 collect） |
| 2026-12-31 | v3.249 | M799 NPP Replace All 纯键盘输入（无剪贴板粘贴 clipboard_paste_count=0）+ 剪贴板只读内存回读 gate + screenshot-only 定位 guarded live **`799-partial`**（未达 `799-ok`；0 训练/0 采集；1 live 会话 125.1s）：运行开始 ~17:39:04 距 last_run 17:15:57=23m07s≥20min；桌面 [2560,1440] OK；无用户 NPP；单冻结 M765 v2 188,588 params；own NPP + scratch ASCII m799_live_doc.txt（per-trial 重建/删除）；剪贴板 8 formats 全快照/恢复仅内存永不记录内容（probe restored=true left_own=false；逐字段恢复验证；全局 all_restored=true left_own_token_any=false content_never_logged=true；实测恢复）；协议 Ctrl+H #32770→稳定截图门→screenshot-only 三控件→点预测字段中心→Ctrl+A→纯键盘两尝试（keyboard:write pyautogui.write interval0.05 / keyboard:explicit_shift 显式 Shift 映射大写/_）→Ctrl+A Ctrl+C→内存比对==token（仅 readback_ok/len；clipboard_paste_used=false；clipboard_paste_count=0；uia_input_calls=0）→失败不点击 Replace All 安全关闭；结果 3 trials（43 steps、40.68/40.52/40.53s）预测三控件全部 6/6 in_gt/in_client（Find[1102,614] Replace[1102,642] ReplaceAll[1494,674] rank1 margin0）；**12/12 字段 readback 失败 readback_len 恒326（≠8）**两尝试均失败→forward/reverse 0/3、after-kill exact 原件 3/3（未改盘）、trial_full_success 0/3；失败判据 trials_full_success_ge_2/forward_disk_ok_ge_2/reverse_disk_ok_ge_2/input_readback_fields_12_all_ok=false；cleanup/guard0/nonown0/errors[]（pids [15724,21420,34976] kill、temp 删、无可见 NPP）；**诚实分析**：恒定 readback_len=326 暗示 NPP Replace 对话框 Ctrl+C 为 no-op（剪贴板仍原内容；只记录长度不记录内容）→gate 测剪贴板非字段无效；M796 解释更正：其 readback 可能仅读到粘贴 token 的剪贴板状态（非字段独立证明），但 M796 正/反/after-kill 磁盘 exact 3/3 仍证粘贴闭环有效；原始 JSON/判定未改仅记录 caveat；`799-partial` 不宣称纯键盘路径可用、不盲重跑（键盘路线 M771+M799 两次未成）→按 §5 组件分析换路；边界 NPP in-domain/仅 Replace All 任务/键盘非像素打字/剪贴板只读回读但 clipboard_paste_count=0/Firefox route closed/M758...v3.7/10^10 offline preserved/no general GUI/1/100 claim/not rerun Qwen；预算今日 train 4/11.17min collect 4 live 13；state v1066；next_action M800 docs/offline 预注册/组件分析（0/0/0） |
| 2026-12-31 | v3.250 | M800 M799 partial 后组件分析/换路预注册（docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 18:08:51 距 last_run 17:43:00=25m51s≥20min；写 `results/paper/M800_PREREG.md` 选定候选 (a) NPP Replace All 纯键盘输入（完全无剪贴板使用）+ screenshot-only 定位 + 磁盘语义验证器唯一输入后验证器 + 可逆多步闭环 live（M801，冻结 M765 v2 188,588 params，0 训练/0 采集）；依据 M799 三控件预测 6/6 in_gt rank1、12/12 readback 失败 readback_len 恒 326 提示对话框 Ctrl+C no-op→gate 无效；M796 readback 解释更正记录（磁盘 exact 3/3 仍有效）；M771+M799 键盘两次未成 §5 不盲重跑组件换路（移除无效 gate 与剪贴板依赖）；候选 (b) Firefox 不选（v3.7 关闭负结果资产）、(c) 其他 app/10¹⁰ 不选、(d) 重复 M796/M793 不选。M801 预注册（`801-ok`；needs_desktop=true；1 live；0 训练/0 采集）：`m801_npp_replaceall_keyboard_diskverify_guarded.py`（py_compile+dry-run）；own NPP + scratch ASCII m801_live_doc.txt（per-trial 重建/删除；3 行 CRLF 2×M770_OLD len47 sha 7f39230c...）；无剪贴板使用（不调用剪贴板 API/不 Ctrl+C/V；clipboard_touched=false clipboard_paste_count=0 clipboard_copy_count=0 content_never_logged=true）；键盘策略自适应（A keyboard:explicit_shift 显式 Shift 映射大写/_；B keyboard:write pyautogui.write interval0.05；trial1 A，成功沿用否则 trial2 B/trial3 A）；无 Ctrl+C readback gate/无 UIA 输入/寻址；协议 Ctrl+H #32770→稳定截图门→screenshot-only 预测三控件（GT [1086,602,226,21]/[1086,631,255,21]/[1419,660,137,23]，pred 不在 GT/client 不盲点）→点预测字段中心→0.3s→Ctrl+A→0.12s→键盘输入 token（Find=M770_OLD/Replace=M770_NEW）→点预测 Replace All→1.0s→消息框安全→关闭→Ctrl+S→0.7s→磁盘语义验证正向 exact expected_forward sha 9e78d289（NEW=2/OLD=0）→失败跳过 reverse→成功则反向 Find=M770_NEW/Replace=M770_OLD→exact original sha 7f39230c→失败 kill 前写回原字节 own scratch→kill_tree→after-kill exact original→temp 删除；判据 ≥2/3 trials full success（forward+reverse+after-kill exact+reverse_attempted+cleanup）+正/反/after-kill 各≥2/3+所有实际执行三控件预测 in_gt/in_client+forward 各控件 3/3 in_gt+reverse 各≥2/3+所有输入 input_method∈{explicit_shift,write}+clipboard_touched=false/paste=0/copy=0+UIA input calls=0+cleanup/guard0/nonown0/errors[]；partial→不宣称/§5 换路；边界 NPP in-domain not held-out/仅 Replace All 任务/键盘非像素打字/无预点击字段读回（磁盘语义唯一输入后验证）/完全无剪贴板使用/Firefox route closed/M758...v3.7/10^10 offline preserved/no general GUI/1/100 claim/not rerun Qwen；预算今日 train 4/11.17min collect 4 live 13 不变；state v1067；next_action M801 live（needs_desktop=true；1 live，0 train/0 collect） |
| 2026-12-31 | v3.251 | M801 NPP Replace All 纯键盘输入（完全无剪贴板使用 clipboard_touched=false/paste=0/copy=0）+ screenshot-only 定位 + 磁盘语义验证器唯一输入后验证器 guarded live **`801-partial`**（未达 `801-ok`；0 训练/0 采集；1 live 会话 54.2s）：运行开始 ~18:40:27 距 last_run 18:11:05≈29m22s≥20min；桌面 [2560,1440] OK；无用户 NPP；单冻结 M765 v2 188,588 params；own NPP + scratch ASCII m801_live_doc.txt（per-trial 重建/删除，原字节内存备份失败写回）；无剪贴板 API/Ctrl+C/Ctrl+V/不读不写不记录内容（clipboard_touched=false paste=0 copy=0 api_calls=0 content_never_logged=true inputs_clipboard_untouched=true）；无 Ctrl+C readback gate/无 UIA 输入/寻址；自适应键盘策略 A explicit_shift 逐字符显式 Shift A-Z/_、B write pyautogui.write interval0.05（trial1 A→trial2 B→trial3 A）；协议 Ctrl+H #32770→稳定截图门→screenshot-only 预测三控件（预测 9/9 in_gt/in_client：Find[1102,614]/Replace[1102,642]/ReplaceAll[1494,674] rank1 margin0）→点预测字段中心→0.3s→Ctrl+A→0.12s→键盘输入 token→点预测 Replace All→1.0s→msgbox 安全→关闭→Ctrl+S→磁盘语义验证正向 exact expected_forward；结果 3 trials（20 steps、18.10/14.70/18.07s）replace_all_clicked=true dialog_closed=true save_ok=true，但 forward 磁盘验证 0/3 磁盘完全未变（47 bytes sha 7f39230c old2 new0）→ Replace All no-op 因字段未收到键盘文本；forward_ok 0/3、reverse 跳过 3/3、after_kill original 3/3、trial_full_success 0/3；失败判据 trials_full_success_ge_2/forward_disk_ok_ge_2/reverse_disk_ok_ge_2/reverse_executed_ge_6_all_in_gt；其余 true（forward controls 3/3 in_gt、input_method_all_keyboard、clipboard_touched_false、uia_input_calls=0、cleanup/guard0/nonown0/errors[] pids [33412,38208,11864] kill/temp 删/无可见 NPP）；失败分析：两种纯键盘策略在点击预测字段+Ctrl+A（M796 粘贴成功同协议）后均未输入字段，与 M771 一致并解释 M799；纯键盘路线累计 3 次未成（M771/M799/M801）→§5 pyautogui 纯键盘 NPP Replace 对话框路线 blocked 不盲重跑；无剪贴板安全协议运行干净；有效能力边界保持 M796 796-ok/M793 793-ok；边界 NPP in-domain/仅 Replace All/键盘非像素打字/无新能力主张/Firefox route closed/M758...v3.7/10^10 offline preserved/no general GUI/1/100 claim/not rerun Qwen；预算今日 train 4/11.17min collect 4 live 14；state v1068；next_action M802 docs/offline 组件分析+下一路线预注册（0/0/0） |
| 2026-12-31 | v3.252 | M802 M801 partial 后组件分析/下一路线预注册（docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 19:08:50 距 last_run 18:43:27=25m23s≥20min；写 `results/paper/M802_PREREG.md` 选定候选 (a) Windows SendInput Unicode 字符注入（KEYEVENTF_UNICODE，替换 pyautogui 旧 keybd_event 路线）+ screenshot-only 定位 + 磁盘语义验证器唯一输入后验证器 + 无剪贴板使用 + 可逆多步闭环 live（M803，冻结 M765 v2 188,588 params，0 训练/0 采集）；依据 M801 前向预测 9/9 in_gt 但两种 pyautogui 键盘策略均未输入字段（磁盘原样 0/3，Replace All no-op），纯键盘路线 M771+M799+M801 3 次未成→§5 pyautogui 旧 keybd_event blocked；换输入注入机制 SendInput Unicode 绕过布局/Shift/IME，仍无 UIA/剪贴板；候选 (b) Firefox 不选（v3.7 关闭负结果资产）、(c) 其他第 8 app/NPP 新任务暂不选为 M803 首选（可作 fallback）、(d) UIA 不选（违反无 UIA 边界）、(e) 重复 M796/M793 不选。M803 预注册（`803-ok`；needs_desktop=true；1 live；0 训练/0 采集）：`m803_npp_replaceall_sendinput_unicode_guarded.py`（py_compile+dry-run）；own NPP + scratch ASCII m803_live_doc.txt（per-trial 重建/删除；3 行 CRLF 2×M770_OLD len47 sha 7f39230c...；失败 kill 前写回原字节）；无剪贴板使用（不调用任何剪贴板 API/不 Ctrl+C/V/不读写记录内容；clipboard_touched=false paste=0 copy=0 api_calls=0 content_never_logged=true）；无 UIA Edit/控件寻址/无 Ctrl+C readback gate；输入唯一机制变化 `keyboard:sendinput_unicode`（ctypes user32.SendInput 每字符 INPUT type=1 KEYBDINPUT wVk=0 wScan=ord(ch) dwFlags=KEYEVENTF_UNICODE 0x0004 keydown + 0x0006 keyup，字符间 sleep0.04–0.05s）+ screenshot-only 定位 + pyautogui.click + Ctrl+A；协议 Ctrl+H #32770→稳定截图门→screenshot-only raw_max 预测三控件（GT [1086,602,226,21]/[1086,631,255,21]/[1419,660,137,23]；pred 不在 GT/client 不盲点）→点预测 Find 字段中心→0.3s→Ctrl+A→0.12s→SendInput Unicode 输入 M770_OLD→0.3s→Replace 字段同法 M770_NEW→点预测 Replace All→1.0s→消息框安全→关闭→Ctrl+S→0.7s→磁盘语义验证正向 exact expected_forward sha 9e78d289（NEW=2/OLD=0）→失败跳过 reverse→成功则反向 Find=M770_NEW/Replace=M770_OLD→exact original sha 7f39230c→失败写回原字节→kill_tree→after-kill exact original→temp 删除；判据 ≥2/3 trials full success（forward+reverse+after-kill exact+reverse_attempted+cleanup）+正/反/after-kill 各≥2/3+所有实际执行三控件预测 in_gt/in_client+forward 各控件 3/3 in_gt+reverse 各≥2/3+所有输入 input_method==keyboard:sendinput_unicode+clipboard_touched=false/paste=0/copy=0/api_calls=0+UIA input calls=0+cleanup/guard0/nonown0/errors[]；partial→不宣称/§5 记录第 4 次键盘注入 blocker 并降级换路（不再同对话框键盘注入，转向 NPP 新任务/反馈或 M775 新 app 可行性）；边界 NPP in-domain not held-out/仅 Replace All 任务/合成 Unicode 事件非像素打字/无预点击字段读回（磁盘语义唯一输入后验证）/完全无剪贴板/Firefox route closed/M758...v3.7/10^10 offline preserved/no general GUI/1/100 claim/not rerun Qwen；预算今日 train 4/11.17min collect 4 live 14 不变；state v1069；next_action M803 live（needs_desktop=true；1 live，0 train/0 collect） |
| 2026-12-31 | v3.253 | M803 NPP Replace All 纯 SendInput Unicode 键盘输入（KEYEVENTF_UNICODE 替换 pyautogui 旧 keybd_event；完全无剪贴板 clipboard_touched=false/paste=0/copy=0/api_calls=0；无 Ctrl+C readback gate；无 UIA）+ screenshot-only 定位 + 磁盘语义验证器唯一输入后验证器 + 可逆多步闭环 guarded live **`803-ok`**（22/22 判据 true；0 训练/0 采集；1 live 会话 77.3s）：运行开始 ~19:34:42 距 last_run 19:10:55=23m47s≥20min；桌面 [2560,1440] OK；无用户 NPP；单冻结 M765 v2 188,588 params；own NPP + scratch ASCII m803_live_doc.txt（per-trial 重建/删除）；无剪贴板使用（0 API/Ctrl+C/Ctrl+V/不读写记录；clipboard_touched=false paste=0 copy=0 api_calls=0 content_never_logged=true inputs_clipboard_untouched=true）；无 UIA 输入/寻址/无 readback gate；ctypes user32.SendInput KEYEVENTF_UNICODE 每字符 keydown 0x0004 + keyup 0x0006 wVk=0 wScan=ord(ch) sleep0.05s；协议 Ctrl+H #32770→稳定截图门→screenshot-only 预测三控件（18/18 in_gt/in_client：forward 9/9 Find[1102,614]/Replace[1102,642]/ReplaceAll[1494,674]，reverse 9/9 Find[1158,614]/Replace[1162,642]/ReplaceAll[1494,674]，全部 rank1 margin0；ReplaceAll 6/6 in_gt）→点预测字段中心→Ctrl+A→SendInput Unicode token→点预测 Replace All→msgbox 安全→关闭→Ctrl+S→磁盘验证正向 exact expected_forward sha 9e78d289 3/3（NEW=2/OLD=0 len47）→反向 exact original sha 7f39230c 3/3 逐字节→kill_tree→after-kill exact original 3/3→temp 删；结果 3/3 trials full success（33 steps、25.01/24.21/24.70s，总77.3s）；12/12 字段 keyboard:sendinput_unicode（typed_len8 chars8 units16 clipboard_used=false uia_used=false）；infer 0.46–0.82s 仅报告；cleanup/guard0/nonown0/errors[]（pids [26764,31680,13972] kill、temp 删、无可见 NPP）；postprocess note 脚本 verdict 标签误留 801-ok 已修 803-ok 并按 criteria 22/22 重算 raw 未改；边界 NPP in-domain/仅 Replace All 任务/合成 Unicode 事件非物理键盘非像素打字/无预点击字段读回磁盘语义唯一验证/剪贴板完全未触碰/Firefox route closed/M758...v3.7/10^10 offline preserved/no general GUI/1/100 claim/not rerun Qwen；预算今日 train 4/11.17min collect 4 live 15；state v1070；next_action M804 docs/offline 下一 lever 评估/预注册（0/0/0） |
| 2026-12-31 | v3.254 | M804 M803 803-ok 后下一 lever 评估/预注册（docs/offline only 0 训练/0 采集/0 live/桌面未触碰）：运行开始 19:38:56 距 last_run 19:37:43=1m13s<20min→§7.1 docs 小额；写 `results/paper/M804_PREREG.md` 选定候选 (a) NPP 5-step 可逆菜单序列（File→Edit→Search→View→Settings，screenshot-only）+ SendInput Unicode 纯键盘 Replace All 可逆多步磁盘闭环组合链 live（M805，同一 own NPP/文档；冻结 M765 v2 188,588 params，0 训练/0 采集）；依据 M788 菜单 15/15 strict/restored/pred_in_client、M793 组合链 3/3（旧 UIA）、M803 SendInput Unicode 无剪贴板/无 UIA ReplaceAll 3/3 full success（18/18 in_gt、12/12 字段、正/反/after-kill exact、77.3s）；推进多技能同会话长链并替换旧 UIA/剪贴板输入边界；候选 (b) 第 8 app 不选（M775 只读评估无安全候选；Firefox 已关闭负结果资产；GIMP/QGIS 不触碰）、(c) NPP 弱项控件新任务不选（需新采集/训练）、(d) 重复 M803/M793 不选、(e) capstone v3.8 暂不同轮。M805 预注册（`805-ok`；needs_desktop=true；1 live；0 训练/0 采集）：`m805_npp_5step_sendinput_replaceall_chain_guarded.py`（py_compile+dry-run）；own NPP + scratch ASCII m805_live_doc.txt（per-trial 重建/删除；3 行 CRLF 2×M770_OLD len47 sha 7f39230c...；失败写回原字节）；无剪贴板使用（0 API/Ctrl+C/V/不读写记录；clipboard_touched=false paste=0 copy=0 api_calls=0 content_never_logged=true）；无 UIA 输入/寻址/无 readback gate；输入 `keyboard:sendinput_unicode`（ctypes user32.SendInput KEYEVENTF_UNICODE 0x0004 keydown+0x0006 keyup wVk=0 wScan=ord(ch) sleep0.05s）；每 trial 顺序：Part 1 5-step 可逆菜单序列（每 step 稳定截图门→screenshot-only 预测菜单 GT File[0,23,33,19]/Edit[33,23,36,19]/Search[69,23,53,19]/View[122,23,41,19]/Settings[302,23,60,19]→pred 全 in GT/client 才点击→1.2s 验证 menu_opened→Esc→restore≤3 pd<0.05→下一步）→Part 2 ReplaceAll 闭环（Ctrl+H #32770→稳定门→预测三控件 GT [1086,602,226,21]/[1086,631,255,21]/[1419,660,137,23]→点预测 Find 字段中心→Ctrl+A→SendInput Unicode M770_OLD→Replace 字段同法 M770_NEW→点预测 Replace All→msgbox 安全→关闭→Ctrl+S→磁盘验证正向 exact expected_forward NEW=2/OLD=0 sha 9e78d289→失败跳过 reverse→成功则反向 Find=M770_NEW/Replace=M770_OLD→exact original sha 7f39230c→失败写回原字节→kill_tree→after-kill exact→temp 删）；判据 ≥2/3 trials 组合链全成功（菜单 5/5 strict + forward/reverse/after-kill exact + reverse_attempted + cleanup）+菜单 step strict/restored/pred_in_client/menu_opened 各 15/15+ReplaceAll 正/反/after-kill 各≥2/3+ReplaceAll 6/6 in_gt+Find/Replace 各 6/6 in_gt+所有输入 input_method==keyboard:sendinput_unicode+clipboard_touched=false/paste=0/copy=0/api_calls=0+UIA input calls=0+cleanup/guard0/nonown0/errors[]；partial→不宣称/§5 换路；边界 NPP in-domain not held-out/仅指定菜单+ReplaceAll 任务/菜单点击+合成 Unicode 非像素打字/无预点击字段读回磁盘语义唯一验证/无剪贴板/无 UIA/Firefox route closed/M758...v3.7/10^10 offline preserved/no general GUI/1/100 claim/not rerun Qwen；预算今日 train 4/11.17min collect 4 live 15 不变；state v1071；next_action M805 live（needs_desktop=true；1 live，0 train/0 collect） |
