# 读者地图：从哪看、怎么复现、什么**不**主张

> 日期：2026-12-12　用途：一页入口。每条主张给"命令 / 结果文件"，每个"不主张"给原因。
> **引用数字前先读**：`MEASUREMENT_CONVENTIONS.md`（四条口径必问 + 三个延迟坑 + 四个推理陷阱）
> 全量证据在 `CLAIMS_v2.md`（C1–C17（含 12-14 的仪器缺陷更正））；状态三分在 `PROJECT_STATUS.md`；时间线在 `ROADMAP.md`。

> **12-12 收尾**：`CLOSING_REPORT_1212.md`（建了什么 / 量到什么 / 证伪 8 条 / 撤回 3 条）
> **12-13 收尾**：`CLOSING_REPORT_1213.md`（应用格 1→5、步数补全为 20 个不同目标、成本 1/35→1/90、三处仪器/口径修复）
> **12-14 收尾**：`CLOSING_REPORT_1214.md`（裁切缺陷吃掉 17pt、闸门与重采驱动、`Join` 词级弱点、口径文档）
> **12-15 收尾**：`CLOSING_REPORT_1215.md`（干净重采：30 标签 **100% / 99.7%**；撤回「12 vs 30 差 15–23pt」与「wide 更难」）

---

## 1. 最硬的四条结论（先看这几条）

| 结论 | 数字 | 怎么复现 |
|---|---|---|
| **12 标签受控界面：10⁸ 全离线、0.5 s/步** | H=6 两批合计 **21/24 = 88%**（步级 98%） | `m3e_online.py --ckpt artifacts/computer_use_inloop/florence_tk_hard_jitter/final.pth --crop 120,120,1000,520 --horizon 6 --labelset confusable` → `M15_DEMO.md` |
| **30 标签：99.4–100%（distinct）/ 98.9–100%（wide，确定性）** | distinct 3 次运行 99.4–100% + 确定性 99.4%；wide 确定性 3 种子 98.9/99.2/100%（不确定模式下的 59.4% 是 SDPA 内核噪声）；旧 76.7% 是画布裁切所致 | `M89_RESULTS.md`、`M94_RESULTS.md`、`M102_RESULTS.md`、`M103_RESULTS.md` |
| **交叉点由"每步准确率"决定** | H=1 **+8pt 小模型** / H=2 平 / H=4 **−9pt**；整任务 ≈ 每步^H | `M13_RESULTS.md`、`M14_RESULTS.md`（n=36 与 n=24） |
| **零样本跨程序：同一 232M ckpt 用在四个从未训练的程序上** | **24/24、24/24、24/24、23/24** | `M28B_RESULTS.md`、`M29_RESULTS.md`、`M30_RESULTS.md`、`M32_RESULTS.md` |

## 2. 其余主张（按编号）

| 主张 | 一句话 | 结果文件 |
|---|---|---|
| C1–C2 | 固定布局上位置先验能赢 2B；指令条件化只在窄词表成立 | `M1B_RESULTS.md`、`M2I_RESULTS.md` |
| C3–C5 | 数据捷径的三种形态；"接地训练 > 参数量" | `M2L_PROBE.md`、`M2S_RESULTS.md` |
| C6–C8 | 墙在主干不在数据；10⁸ 是真空、10⁹≈10¹⁰ | `M2N_RESULTS.md`、`M4A_RESULTS.md` |
| C9 | 232M + 108 对 + 12 分钟 → 留出 12/12（2px） | `M2S_RESULTS.md` |
| C10 | 同批 48 行上 8B > 2B 接地（26px 口径） | `E9_SLOW_ARM.md` |
| C11 | 混合配置：跨域路由 AUROC 1.00；**单域内应按步长切换** | `E4_RESULTS.md`、`M4HY_RESULTS.md`、`M5_LATENCY.md` |
| C12 | 长任务取决于每步准确率（连乘），不是"小模型掉得慢" | `M5C_RESULTS.md`、`M13`、`M14` |
| C13 | 任务几何决定裁剪是否有效（≥1.4×）；能力带 12 vs 30 标签 | `M3G_RESULTS.md`、`M8_RESULTS.md` |

## 3. 维护检查（每轮先跑这三条）

```powershell
python experiments/paper/nightly_audit.py          # 期望 0 FAIL；含 crop_fit / label_health / 43 测试
python experiments/paper/check_status_numbers.py   # 期望 "OK: 19 numbers..."
python experiments/paper/check_deliverable.py      # 期望 "DELIVERABLE: OK"
python experiments/paper/compound_check.py         # 重算「每步^H」预测：97 run 平均误差 1.2pt
```

## 4. 明确**不**主张（四条，都有证据支撑"不能"）

| 不主张 | 原因 | 出处 |
|---|---|---|
| 真实 GUI 上 10⁸ 可用 | 目标铺满整屏，裁剪上限 **1.17× < 1.4×** 门槛；0/192 | `M3G_RESULTS.md`、`M4C_RESOLUTION_CEILING.md` |
| 混合的端到端延迟 | 单张 12 GB 卡两臂共驻，慢臂调用慢 **5×**；只能给分解式 | `M5_LATENCY.md` |
| "候选数是能力带的主因" | 稀疏网格两版都训不起来（最好 16.7% / train-fit 4.2%） | `M3W_RESULTS.md` |
| 30 标签的长任务与 8B 平起平坐 | H=4 差 **9pt**；每步差 4pt 在连乘下放大 | `M14_RESULTS.md` |
| 单次 n=12 的任何精确差值 | 在线 CI ±14–20pt，已两次因此误判（离线/在线差、交叉点 22→9pt） | `M11_RESULTS.md`、`M14_RESULTS.md` |

## 5. 下一步（待办）

| 项 | 需要什么 | 出处 |
|---|---|---|
| 端到端混合延迟 | 第二张卡，或慢臂按需加载 | `M5_LATENCY.md` §4 |
| 候选数解耦 | 新实验装置（同画面切 12/30 候选） | `M3W_RESULTS.md` §4 |
| 30 标签每步 → 90% | 待定方向（已排除错标/前缀/偏移/干扰/字号） | `M3U_RESULTS.md`、`M3V_RESULTS.md` |

## 6. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-12 | v1.0 | 首版：三条最硬结论、其余主张索引、维护三连、五条"不主张"、三项待办 |

## 7. M4 记分板（2026-12-13）

| 格 | 目标 | 现状 | 出处 |
|---|---|---|---|
| 应用数 | 5 | **严格 5/5 ✅**（五个程序，后四个零样本；第五个需目标视觉可区分：62.5% → **96%**） | `M32_RESULTS.md`、`M30_RESULTS.md` |
| 最长步数（≥80%） | 20 | **20/20 ✅**（**20 个不同目标**、零样本，H=20 = **96%**，n=24） | `M39_RESULTS.md` |
| 相对大模型 | ≥80% | H=1 **108%**、H=2 100%、H=4 **86%** | M14_RESULTS.md |
| 成本 | 1/100 | **✅ ~1/112**（同会话：8B 4-bit 慢臂 19,089 ms vs 快臂 170.0 ms；BitBlt + GPU 预处理 + cudnn.benchmark，`M135`；`M133`/`M134` 失败留档） | `M135_RESULTS.md`、`M134_RESULTS.md`、`M41_RESULTS.md` |
| 离线 | 必须 | ✅ | M15_DEMO.md |
> **12-16 里程碑**：M4_ACHIEVED_1216.md（**M4 5/5**：apps 5/5、steps 20/20、vs_big 108/100/86、cost ~1/112、offline ✅）

## 8. M5 真实 GUI 线（2026-12-17 收口）

> **2026-12-23 最新指针（M454–M510，覆盖下方 2026-12-17 旧范围）**：当前主命题 = **M5-V 四个非地图桌面应用**（Inkscape/Scribus/Blender/GIMP）的 **127,009 参数**（~10⁵，非 10⁸；1/62,988 of 8B）single-head 像素策略 + 外部校验反馈。最新证据在 `M5_REAL_GUI_REPORT.md` **§1 诚实口径摘要**（基于 M454–M507）、**§6.2.9**（同任务 Qwen3-VL-8B 4-bit 零样本/few-shot/显式标定 exact 均 1/16，MAE 13.0/14.56/12.375；边界：8B 级非 10¹⁰）、**§6.2.10**（端到端 live 12.92–41.85 s/task 与 8B 12.5s/task 同量级、**非 1/100**；仅模型前向 GPU 0.379–0.485ms 约 39,334–50,314×）、**§6.2.11–§6.2.13**（best-checkpoint live 扩样 118/120 → Scribus 域外失败诊断→采集→训练→同 20 任务 live 20/20 修复 → 合并 best live **120/120**，四类各 30/30；与 v1 120/120 双套）；缺口最终对账见 `M486_CLAIM_GAP_ANALYSIS.md` §6；里程碑见 `GOAL_MILESTONES.md`。

> **主文档**：`M5_REAL_GUI_REPORT.md`（M218–M248 的可追溯主张、证据路径、判据与边界；0 新采集/0 训练）。
> 快速定位：
> - 环境反馈候选排序 fanout_v2 175 行 **97.71%** vs 同集 Qwen3-VL-8B 4-bit screenshot-only **29.14%**（输入不对称 caveat）：`M218_RESULTS.md`、`M223_RESULTS.md`、`M222_RESULTS.md`。
> - Live QGIS 多步闭环 strong：两步 **14/14**（`M229`/`M231`）、本地化三步 **14/15**（`M234`–`M236`）、四步 **5/5**（`M237`）、六步 **11/11**（`M238`/`M239`）。
> - 可逆 checkable 状态：Temporal **5/5**、3 动作 **6/6**、4 步序列 **5/6**（`M244`–`M246`）；跨应用 Notepad fresh-process 菜单 **6/6**（`M248`）、3 菜单顺序 **6/6**（`M250`）、`文件→新建标签页` 菜单项动作 **3/3**（`M251`，含会话跨进程恢复边界）；**负结果**：`新建标签页→关闭选项卡` **0/3**（`M253`，点击正确但 TabItem 不回基线、会话标签累积 4→7，已停该配置）；**对话框安全循环**：`文件→页面设置→Esc` 修正检测后 **3/3 strong**（`M257`；M255 检测口径错 0/3 → M256 诊断证实主窗内嵌模态 #32770 +36 UIA 控件 → M257 Esc 1 次 UIA 0/0、pd_restore 0.0010–0.0019；仅打开/取消无状态改变；**M319 新进程复测 3/3 strong**：UIA +36、Esc 1、UIA 0/0、pd_restore 0.0011–0.0029、cleanup 3/3、trial_seconds 中位 8.04s；**M321 `编辑→转到` 3 trials partial**：3/3 对话框出现（UIA +12），Esc ≤2 次 0/3 恢复（UIA 12/0、pd≈23.65），安全 `取消` 按钮 3/3 恢复（UIA 0/0、pd 0.0001–0.0014），cleanup 3/3 → Esc 恢复不普适、取消兜底有效）。
> - 成本：优化 live 活跃步 **245.25 ms**（M240–M242）；M259 90.99ms；M261 30.26ms；M264 单次 25.25ms（101.29×，边缘）；**M266 重复 26.91ms（95.04×）；M268 step1 缓存后 28.15ms（90.85×；step1 active 0.95ms 但 step2/3 主导；逐 repeat 24.82/19.92/29.66）→ 1/100 活跃步未稳定复现，可靠成立约 90–101× vs screenshot-only、2,982–3,325× vs candidate teacher**；**M323 一般 checkable 三动作序列活跃步 258.26ms（obs 249.52 + score 7.50）= 9.90× → fail（UIA 全池 ~250ms 瓶颈；90–101× 仅限 M259–M268 特定观测优化配置）**；**M325 分类型诊断 spread（Button 44.77ms/28.29%、TreeItem 30.66/19.38%、CheckBox 22.65/14.11%，Top2 47.67%；独立整池 172.44ms vs M323 序列内 249.52ms，差未定位；无单一类型主导）**；**M327 类型受限观测（Button+CheckBox）checkable 三动作序列 18/18 步、restored 3/3；active 中位 85.89ms（obs 81.72 + score 4.42）= 29.78× vs screenshot-only（预注册 strong <100ms；vs M323 −67%），仍远未达 80–100×/1/100**；**M329 受限池 API 拆分 enumeration-dominant（枚举 55.31ms/55.67%、window_text 26.03、rectangle 10.34、is_enabled 7.58、dedupe 0.10；池 71 Button+30 CheckBox → 91 保留/71 enabled；跳过 is_enabled 仅省 ~7.6%；参照 108.81ms vs M327 obs 81.72ms 差未定位）**；活跃步不含固定等待/点击/参考/清理/缓存构建（task ~10.2–10.4s 非端到端实时性）；M4 Tk ~1/112 独立口径。
> - 语义 hard paraphrase 明确失败：M225 0/10、M226 教师 6/10 partial、M227 蒸馏 fresh 0/10、M228 GPT2 0/10（边界，不宣称语义泛化）。
> - 新任务泛化：M270 固定 `取消` 模板 5 新任务 fail 1/5（3 对话框仅 `关闭`、Plugins `Fetching repositories` 瞬态）；**M271** 4 新任务 + 本地化 `{取消,关闭}` 按钮发现后 **4/4 strong**（覆盖 12/12、0 fallback/helper、12 步中位 25.31ms=101.05× 单次边缘 vs screenshot-only；3,317× vs teacher）。
> - 事件驱动等待：**M273** 轮询替代固定 2.5s/1.0s 等待 **5/5 strong**：`task_seconds` 中位 **7.32s**（vs ~10.1–10.4s）、settle_wait 0.61s、close_wait 0.0s、覆盖 15/15、0 fallback/helper；活跃步 26.78ms 仅诊断（95.5×）；**M275** 4 新任务组合本地化关闭发现 + 事件等待 **4/4 strong**：task_seconds 中位 **6.70s**（6.65–6.95 vs M271 10.12–10.23s）、覆盖 12/12、0 fallback/helper；**M277 3× 重复 12/12 strong**：36/36 覆盖、0 fallback/helper、task_seconds 中位 **6.68s**（逐 repeat 6.71/6.66/6.67，范围 6.61–6.87，稳定 ~-34%）、settle/close 0.0s、活跃 22.27ms 仅诊断；**M279 统一 9 任务 9/9 strong**：覆盖 27/27、0 fallback/helper、task_seconds 中位 **7.12s**（6.95–7.90）、关闭按钮 6×取消 + 3×关闭、活跃 30.74ms 仅诊断；task 仍含 0.75s 菜单等待/参考/cleanup，不宣称端到端实时性。
> - 动作中断/恢复：**M281 fail（中止 n=3）**——trial1/2 Esc ~102.7ms 恢复、trial3 no window 4.08s+dd_end=1 中止；完整 2/3（非 5/5），覆盖 6/6。**M283 fail 3/5**（5 稳定任务）：trial1–3 Esc ~101.7ms 恢复；trial4/5 4s 无新窗（未触发 Esc，restored True）；restored 5/5、覆盖 10/10；QGIS 最大化 base_pool290/dd1。**M285 fresh QGIS（pid10408/base_pool238/dd0）+ visible+UIA 双检测第 3 次 fail 3/5**：trial1–3 Esc 102.34/103.51/103.52ms 恢复；trial4/5 双检测 4.06s 无新窗；restored 5/5、覆盖 10/10、0 fallback/错误点击；连续 3 次失败→按 §5 停止中断路线并记 blocker；中断恢复未成立，不再重复。
> - 可逆状态 fresh QGIS 复测：**M287 6/6 strong**（3 checkable actions ×2：Show Map Tips True→False→True；Show Unplaced Labels/Filter Browser False→True→False；state_changed/restored 6/6、top1 精确、0 错误点击；个别像素残余 caveat）。**M289 两步动作顺序序列 `[A,A,B,B]` 3 pairs×2 = 6/6 strong**（24/24 步 checked 轨迹、restored 6/6、recovery 0、final symdiff 0、final pd 0–0.0547、trial_seconds 8.22–8.34）；**M291 3× 重复（3 pairs×6=18 trials/72 步）18/18 strong**（72/72 步 checked、restored 18/18、recovery 0、final symdiff 0、final pd 0.0003–0.0556、trial_seconds 7.72–7.86）；**M293 三动作正/反向序列 fail 4/6**（反向 3/3、正向 1/3；trial2/3 Step1 MapTips clicked 但 checked 未翻转→break；restored 6/6、final symdiff 0/1、final pd 0.0004–0.1769；三动作序列不成立）；**M295 事件轮询 checked 两步序列 6/6 strong**（24/24 步、restored 6/6、recovery 0、final symdiff 0、final pd 0.0001–0.0063；trial_seconds 中位 4.29s vs M289 8.22–8.34s、step wait 中位 54.47ms）；**M297 事件轮询 3× 重复 18/18 strong**（72/72 步 checked、restored 18/18、recovery 0、final symdiff 0、final pd 0.0003–0.0543；trial_seconds 中位 3.85s [3.70–4.12]、step wait 中位 61.11ms）；**M299 Temporal Controller 事件轮询两步序列 6/6 strong**（24/24 步 checked、restored 6/6、recovery 0、trial_seconds 中位 3.94s、step wait 60.18ms、final pd 0.0014–0.0908、symdiff 0/1）；**M301 3× 重复 12/12 strong**（48/48 步 checked、restored 12/12、recovery 0、trial_seconds 中位 3.92s [3.83–3.97]、step_wait 61.81ms、final pd 0.0005–0.0906、symdiff 0/1）；**M303 三动作正/反向序列改事件轮询 checked 6/6 strong**（36/36 步、restored 6/6、recovery 0、trial_seconds 中位 6.03s、step_wait 60.73ms、final pd 0.0016–0.0437、symdiff 0/1；对比 M293 固定等待 fail 4/6）；**M305 3× 重复 12/12 strong**（72/72 步 checked、restored 12/12、recovery 0、trial_seconds 中位 5.66s [5.60–5.77]、step_wait 62.26ms、final pd 0.0001–0.0428、symdiff 0/1）；**M307 Temporal Controller 三动作正/反向事件轮询 4/4 strong**（24/24 步、restored 4/4、recovery 0、trial_seconds 中位 5.17s [5.13–5.20]、step_wait 59.49ms、final symdiff 0、final pd 0.0005–0.1764）；**M309 3× 重复 12/12 strong**（72/72 步 checked、restored 12/12、recovery 0、trial_seconds 中位 5.16s [5.09–5.25]、step_wait 58.45ms、final symdiff 全 0；final pd 多数 0.0005–0.1769、trial9 13.097 经 **M311 诊断**为 Temporal 关闭动画过渡帧：+0.05/0.2s ≈0.17 → +0.5s 起 0.0015–0.0051，checked/sym 2/2 恢复，非持续残余）；**M313 最终截图前加 0.7s settle 复跑 4 trials partial**（4/4 步/restored、recovery 0、final symdiff 全 0；final pd 0.0058/0.2831/0.0016/0.1696，2/4 >0.05；0.7s 消除 13 级残差但小残差仍存）；**M315 2.0s settle 复跑仍 partial**（4/4 步/restored、final symdiff 0；final pd 0.0538/0.1582/0.0081/0.0004，2/4 >0.05、max 0.1582；settle 延长路线连续 2 次 partial 按 §5 停止/blocker，像素严格归零主张放弃）；**M317 只读残差定位 dispersed**（mean_abs 0.0529、1693 px >10 / 1691 >25、bbox 705×1347、质心 (1301,700)、动作控件矩形内 0%、restored/symdiff 0；残差位于画布/面板区域、具体来源未定位）；**M319 Notepad 复测 3/3 strong**（UIA +36、Esc 1、UIA 0/0、pd_restore 0.0011–0.0029、cleanup 3/3、trial_seconds 中位 8.04s）；**M321 Notepad `编辑→转到` partial**（3/3 对话框 UIA +12、Esc 0/3、安全取消 3/3 恢复 UIA 0/0 pd 0.0001–0.0014、cleanup 3/3）；以 bridge checked 主验证。
> - 仪器/作废：M221 黑图作废 / M222 修复；M243 非 checkable 失败（已由 M244 修复）；M247 像素恢复失败（M248 fresh-process 修复）。
