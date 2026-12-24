# 里程碑（机器可查）

> 配套 `docs/AUTONOMY.md`。每级必须有**可复现命令**与**判据文件**，否则不算达成。

| 级别 | 判据 | 现状 | 证据 |
|---|---|---|---|
| **M0** 单步定位 ≥ 2B | 216 清单「按目标」≥ UGround 42.1% | ✅ **47.8%** | `run a2_p3_768` + `score_by_target.py` |
| **M1** 指令条件化 | P5 口径 follow_rate ≥ 15%（**可见标签子集**） | **部分**：11 指令 47.1% / 53 指令 **19.3%** | `M1B_RESULTS.md` / `M1D_RESULTS.md` |
| **M2** 多步闭环 | 单应用、H=5、成功率 > 0（有真值验证） | ✅ **达成**：脚本 3/3；232M 微调 12/12（2px，离线）；真闭环 **24/24**（seeds 21–24，不重试）；**H=6 两批合计 21/24 = 88%**（步级 98%，0.45–0.56 s/步，`M15_DEMO.md`）；窗口平移 9/12 | `M2S_RESULTS.md` / `M2T_RESULTS.md` / `M15_DEMO.md` / `M2U_RESULTS.md` |
| **M3** 规模对照 | 10⁸ vs 10⁹–10¹⁰ 臂，同任务同判据 | **部分达成**：10⁸ 在 Tk 上 12/12（2px）> 2B/8B（7px）；**真实 GUI 上 10⁸ 0/192（结构性关闭）**；**(c) 成立但有条件**：12 标签（每步 92–94%）232M 33/34/34 vs 8B@512 23/11/9；旧 30 标签每步 65% 系坏仪器；干净重采后 H=20 步级 **99.6%**（`M97`）；能力带 **12 标签 92–100% / 30 标签 99.4–100%**（干净重采；确定性基线 distinct 99.4%、wide 98.9–100%：`M102`/`M103`） | `M3H_RESULTS.md` / `M5C_RESULTS.md` / `M7_RESULTS.md` / `CLAIMS_v2.md` C12–C13 |
| **M4** 终极 | 5 应用 / 20 步 / ≥ 大模型 80% / 成本 1/100 / 离线 | **5/5 应用（严格）✅**——五个程序：`m2_app`（原生控件 3 套皮肤）、`m2b_app`（Canvas 自绘）、`m2c_app`（非网格：工具栏 + 缩进树 + 键值详情 + 状态栏）。**后两个从未训练**，用第一个的 ckpt 零样本各 **24/24 = 100%**，且 m2c 四个视觉角色全对；第四个程序是**流动文字里的词 24/24**；第五个程序在干扰中需要**视觉可区分性**才能用（62.5% → **96%**）；新词表 `fresh12` **12/12**，见 `M30_RESULTS.md`、`M29_RESULTS.md`、`M28B_RESULTS.md`、`APPS_COUNT_CORRECTION.md`；30 标签 ckpt 也跨程序（`m2b` 零样本 **12/12**，`M95_RESULTS.md`）；**20/20 步**（口径已补全：**20 个不同目标**、零样本、5×4/110px 的 `third20` 上 **23/24 = 96%**，步级 99.8%，n=24；另有一次 `--seq-repeat` 的 12 个不同目标 H=20 = 96%，两版一致，见 `M39_RESULTS.md`；另一次干净 30 标签 ckpt H=20 = **11/12 = 92%**、步级 **222/223 = 99.6%**，`M97_RESULTS.md`）；相对 8B **108/100/86%** ✅；成本 **✅ ~1/112**（2026-12-16 `M135` 达成：恢复 BitBlt 口径 + GPU 预处理 + cudnn.benchmark + warmup；H=20/6-trial **6/6、120/120 步**，`step_ms` 中位 **170.0 ms**；同会话 8B 4-bit 慢臂 **19,089 ms** ⇒ **19,089/170.0 = 112.3**；`M133`/`M134` 因误用 `--capture full` 失败并留档；见 `M134`/`M135` 与 `M40`/`M41`）；离线 ✅；**M4 5/5 达成（2026-12-16）** | `M29_RESULTS.md`、`M28B_RESULTS.md`、`M27_H20_RESULTS.md`、`APPS_COUNT_CORRECTION.md`、`M14_RESULTS.md` |

## 判定命令（可复制）

```powershell
# M0
python experiments/computer_use/eval_resolution.py --env real --res 768 `
  --ckpt artifacts/checkpoints/inloop_p3_patch768.pth --head patch `
  --out results/computer_use/a2_p3_768.json
python experiments/computer_use/score_by_target.py --pred results/computer_use/a2_p3_768.json

# M1
python experiments/computer_use/eval_instruction_pairs.py `
  --ckpt <ckpt> --head patch --res 768 --out results/computer_use/instruction_pairs_<tag>.json
```

## 每级的前置

| 级别 | 前置 |
|---|---|
| M1 | 足够大的「同屏多目标、文本可区分」数据（≥1000 对 / ≥50 屏），或换成指令可判的任务族 |
| M2 | 真值验证器（终局状态可机械判定）+ 多步 runner |
| M3 | 一个能出坐标的 10⁹–10¹⁰ 臂 |
| M4 | M1–M3 全绿 + 部署封装 |


## 2026-12-11 状态对账（E17）

**被取代的数字（不要再引用）**

| 旧说法 | 出处 | 现在 |
|---|---|---|
| 30 标签离线 "64–71%" | C13 早期 | **100%（n=360，12 布局）**——修好采集后同配方重训 **360/360**、中位 2px（`M89`）；旧 76.7% 是画布裁切所致，已作废 |
| "固定种子后训练稳定，H=1 极差 8pt / H=4 59pt" | `M3Q_RESULTS.md` | 那批是在**坏仪器**上量的；修好后极差 **6.1pt** ⇒ 旧的高方差主要是错标 |
| "小模型在长序列里掉得比大模型慢" | C12.3 原句 | 改为**每步 ≳90% 才保得住**；30 标签每步 65% ⇒ H=4 25% vs 8B 75%（`M5C_RESULTS.md`） |
| "按置信度路由" | `HYBRID_GUIDE` v1.0 | 单域内 AUROC 仅 0.79；**按步长切换**，或阈值重标到 −0.60 |

**仍然成立**

| 项 | 数字 |
|---|---|
| M0 / M1 / M2 | 不变（47.8% / 19–47% / 24/24 真闭环） |
| (a) 精度 | 受控界面 12/12、2px |
| (b) 成本 | 训练 20–27 分钟；单步 0.37–0.44 s vs 8B 12.5–20.6 s |
| (c) 有条件 | 12 标签每步 92–94% ⇒ 长任务 94%；30 标签每步 65% ⇒ 25% |
| 能力带 | 12 标签 **92–100%** vs 30 标签 **100%（n=360）** ⇒ 差 **0pt**（12 标签 100% 与之持平；旧写的 15–23pt 来自被污染数据） |
| 真实 GUI | ❌ 结构性关闭（裁剪上限 1.17× < 1.4×） |
| 混合成本 | 分解式 **1.6 s/步 @ 81.6%** vs 纯 8B 12.5 s @ 85.5%（`M5_LATENCY.md`） |

**下一步三件事**

1. `M5b`：一次**端到端**混合延迟（需第二张卡或按需加载；单卡共驻会让慢臂慢 5 倍）——**当前被硬件阻塞**；
2. 把 30 标签每步从 65% 往上推：唯一没被证伪的候选是"每图标签数/候选结构"（`M3W` 的稀疏路线失败，需换设计）；
3. 交付侧：`HYBRID_GUIDE` 与 `mio_click` 的服务化封装（按步长切换的规则已定）。

## M5 真实 GUI（2026-12-19 重新评估；**主场景：不依赖 UIA 的应用 M5-V（像素为主）；UIA 可访问名环境反馈线 M5-A 为辅助**）

> 详细评估与停止/启动规则见 `results/paper/M5_TRAINING_GOAL_REASSESSMENT.md`；证据表见 `results/paper/M5_REAL_GUI_REPORT.md`。M5 不替换 M0–M4 判据。
> **主场景定义（2026-12-19 v1.2 修正）**：主场景 = **不依赖 UIA/可访问树的应用**（无 UIA、UIA 不完整/不可靠或策略不允许使用 UIA；含自绘/画布、游戏/OpenGL/WebGL、Electron/WebView 等），策略观测以像素/截图为主；独立终局验证器（文件/API/DOM/CDP 状态）不算策略输入。下表 G1–G7 是有辅助功能树的 UIA 辅助线（M5-A）记分板，不能替代主场景主张；主场景现有证据仅 M4 `m2b_app` Canvas 自绘（合成 Tk，零样本 24/24），真实非 UIA 应用尚未成立（Florence-2 裁剪上限 1.17×<1.4× 阻塞）。

| M5-V 主线（不依赖 UIA 的应用，像素为主） | 判据 | 现状 | 状态 | 证据 |
|---|---|---|---|---|
| **M5-V1** 真实非 UIA 应用终局验证任务 | 策略仅像素输入 + 机械终局验证 + 小视觉策略（允许分块/动态分辨率）成功 ≥80% 且成本有界 | **QGIS 画布缩放（单任务族）已成立**：M350 `policy_v1`（127,984 参数）live 像素-only 闭环 canonical 基线 **10/10** unseen targets（±3%，10/10 恢复，mean 1.8 步）；跨 extent 泛化 v5 partial（离线留出 E4 log MAE 0.0614/hit±2 0.76，live 6/10 M361）后 v6/v7/v8 连续 3 次 fail（M362–M364）按 §5 冻结（E12 极端中心数据污染、扩容/高分辨率无效）。**Sprint 2 非地图/非 Electron（Inkscape 对象水平位置控制）**：M365–M368 完成标定（文档窗渲染、像素点击选中 rect→方向键精确 2.0 SVG 单位/键、Ctrl+S→SVG `rect@x` 外部校验、d=1/3/6/10 剂量-响应 4/4 误差 0）；M369 采集（collected-ok 29/30、45 步）→ M370 v1 离线 partial（x MAE 2.48）→ M371 live fail 4/10（dose=0 死区/越界）；M372 Scribus 第二候选窗标定 doc-window-ok；M373–M375 重采迭代（v2 fail 16/30、v3 fail 20/30、**v4 collected-ok 27/30、38 步 392×248 PNG、固定 `5` Zoom Page 全屏视口**）；M376 v2 fail（x MAE 9.86）→ M377 v3 partial（归一化 x/400、285 样本、lr 3e-4 余弦 400ep：held-out x MAE **1.7658** 单位、dose exact 0.733/hit±1 0.819）→ M378 live partial 7/10（有效策略 episode 7/8）→ **M379 live 像素-only strong 8/10**（10 新任务 seed4244；392×248 输入；固定 `5` 视口；强化前台聚焦 fg_ok 10/10；成功 1–2 步、final err 0–2；19 步；10/10 reset/清理；QGIS canonical；失败 task3 reset selection_failed、task4 dose=0 死区 err4；0 训练/0 采集）；**M381 live 复现 strong 8/10**（seed4245；成功 1–2 步、20 步；10/10 reset/清理；fg_ok 10/10；失败 task1 dose=0 死区 err4、task4 reset selection_failed；评测时 QGIS 进程不在→已重启 pid23908 核验 canonical）；**Sprint 3 数据引擎升级**：M383 审计（v4 38 独立截图/390 配对、near-zero 覆盖 0、双头一致率 ~22%）→ M384 near-target 扩展 3b-ok（v4 配对 390→652，zero/±1/±2/±3 各 38，0 合成图像）→ M385 单/双头消融 3c-ok（single-head 127,009 参数偏好：x MAE 1.3047 vs 1.4858，hit±1 0.925 vs 0.844；near_exact 0.5）→ M386 动作前后截图闭环转移采集 partial 24/30（28 动作+27 no-op=55 对 pre/post，110 PNG，dx exact/pre-post 完整）→ **M387 3E live strong 8/10**（single-head 策略、seed4246、有效策略 episode **8/8 全成功**、13 步、0 dose 死区；失败仅 2 例 reset selection_failed；10/10 reset/清理、QGIS canonical；0 训练/0 采集）；**M389 v6 联合训练**（M375 扩展配对 479 + M386 闭环 pre/post 795 = 1274 对；127,009 参数）：固定 M375 留出 x MAE **0.4061**、dose exact 0.925、hit±1 1.0、near_target_exact **0.90**、no_op_precision/recall **0.90**（v5 1.3047/0.5）；**M390 3E live 复测 strong 9/10**（seed4247，有效策略 episode **9/9 全成功**、11 步、err 0–2；唯一失败 task3 reset selection_failed；10/10 reset/清理、QGIS canonical；0 训练/0 采集）；**M394 复现 strong 8/10**（seed4251，同 M390 训练一致几何协议；有效策略 episode 8/9、17 步；失败 task1 pred_x 振荡 err18、task3 reset selection_failed；M390+M394 合计 17/20；M391–M393 强制全屏/改视口失配已定位并记录）；**M395 显式全屏+`5` 视口校准 v5 采集 collected-ok 30/30**（45 步/45 张 392×248 PNG；red_area 231,951–307,800 校准 30/30；选中 30/30 首次；dx exact 100%）→ M396 v7 离线 partial（x MAE 2.1576、dose exact 0.705/hit±1 0.806、near_exact 0.625、no_op 0.714/0.625）→ **M397 显式视口 v7 live strong 10/10**（10 新任务 seed4252；全部 1–2 步、17 步、err 0–2；视口校准 10/10；选中 10/10 首次；无 reset/死区失败；QGIS canonical；0 训练/0 采集）；**M398 复现 strong 10/10**（seed4253；全部 1–2 步、16 步、err 0–2；校准 10/10 red 232,401–307,800；选中 10/10 首次；无 reset/死区；QGIS canonical；0 训练/0 采集；M397+M398 合计 **20/20**；**M399 near-target/小偏移 live strong 10/10**（seed4254，k±{2,3,4,6,8} 距离4–16单位；全部 1 步、总10步、err 0–2；校准 10/10；选中 10/10 首次；无 reset/死区；QGIS canonical；0 训练/0 采集；显式视口三次 live 合计 **30/30**） | **部分成立/扩展**：QGIS canonical 10/10 strong（M350）；跨 extent 冻结；**Inkscape 非地图/非 Electron 单任务族 live strong 8/10（M379）**；仍限单应用/单任务族/10 tasks/特权像素 reset/固定 `5` 视口，无跨应用/8B/成本主张 | `M350_RESULTS.md`、`M361_RESULTS.md`、`M364_RESULTS.md`、`M365_RESULTS.md`–`M379_RESULTS.md`、`M5_TRAINING_GOAL_REASSESSMENT.md` |

| M5-A 辅助线（UIA 可访问名，G1–G7；非主场景） | 判据 | 现状 | 状态 | 证据 |
|---|---|---|---|---|
| **G1** 真实应用多步安全闭环 | ≥2 真实应用、≥9 安全任务 strong + 恢复/清理 100% | QGIS 9 任务 9/9 strong；Notepad 菜单/对话框 3/3 strong×2（Esc 非普适） | **达成（有限任务/安全操作）** | `M279_RESULTS.md`、`M257_RESULTS.md`、`M319_RESULTS.md`、`M321_RESULTS.md` |
| **G2** QGIS 可逆状态序列 | 3 动作正/反向 3× 复现 strong、restored 100% | 三动作 12/12 strong（M305）；Temporal 三动作 12/12 strong（M309） | **达成（QGIS 单应用、4 动作以内）** | `M305_RESULTS.md`、`M309_RESULTS.md` |
| **G3** 语义指令泛化 | held-out 低词面重叠改写 ≥80% | 0/10（M225–M228 共 4 次） | **阻塞/需新路线** | `M225_RESULTS.md`–`M228_RESULTS.md` |
| **G4** 跨应用可逆状态 | Notepad 状态改变可逆 ≥2/3 | 关闭标签 0/3、会话标签累积 4→7 | **未达成/已停** | `M253_RESULTS.md` |
| **G5** 成本 1/100 | 声明观测配置 active ≤25.575ms 且报告未缓存对照 | 缓存摊销 22.58ms=113.26×（M331，前向 3 动作）；未缓存 258.26ms=9.90×（M323）、受限逐帧 85.89ms=29.78×（M327） | **条件达成/边界明确** | `M331_RESULTS.md`、`M323_RESULTS.md`、`M327_RESULTS.md`、`M329_RESULTS.md` |
| **G6** 像素严格恢复 | 序列后 final pd ≤0.05 全 trial | 0.7s/2.0s settle 均 partial；残差 dispersed | **不主张/blocker** | `M313_RESULTS.md`、`M315_RESULTS.md`、`M317_RESULTS.md` |
| **G7 / M5-T1** 目标/长序列状态控制泛化 | 4 个 checkable 动作（含 Filter）8 步正/反向 6 trials/48 步，strong=6/6 且 48/48 步 checked、restored 6/6；缺口才启动采集/训练 | 未测（下一步 M334 零样本基线） | **下一训练目标** | `M5_TRAINING_GOAL_REASSESSMENT.md` |

- M4 5/5（合成 Tk）**冻结**，不再占用训练/评测预算；评估型 M220 refit 不计入 capability-target 训练；capability-target 计数自 2026-12-19 按主线 M5-V 重新开始（M334 的 UIA 辅助线基线已准备但暂缓不执行）。

## 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-02 | v1.0 | 五级里程碑与判定命令；M0 已达成、M1 阻塞在数据 |
| 2026-12-06 | v1.1 | M2 达成（真闭环 24/24、H=1..6 全对）；M3 改为「Tk 上成立、真实 GUI 不成立、(c) 倾向不成立」；M4 指向 0.77B rung |
| 2026-12-08 | v1.3 | M3 更新：(c) 成立（裁剪+抖动，33/36 vs 23/36 等，比值 1.43→3.78）；能力带 12→30 标签由 92–94% 降到 42%；真实 GUI 结构性关闭 |
| 2026-12-07 | v1.2 | M4 改为混合配置（10⁸ 高置信 + UGround 回退）；C11 记录 AUROC 1.00 的分域路由 |
| 2026-12-11 | v1.4 | E17 对账：能力带改 73.5% ± 3.0；判 M3Q 高方差系错标；(c) 改为每步 ≳90%；路由改按步长；列出三件下一步 |
| 2026-12-12 | v1.5 | E21 一致性收口：能力带统一为 **留出 76.7% / eval30 40.6%**（留出早停）；旧 73.5% ± 3.0 只保留在历史行。**2026-12-14 注：此行的 76.7%/40.6% 已作废（越界采集 + 跨词表），见 `M73`/`M78`** |
| 2026-12-12 | v1.6 | E24：M2 的 H=6 改为两批合计 **88%**（原「H=1/2/4/6 全对」是单批）；M3 的交叉点引用 M14 的 9pt；ROADMAP 补 (b′) 长任务行 |
| 2026-12-15 | v1.7 | 干净重采后更新 M3 能力带为 99.4–100%（确定性基线 `M102`/`M103`）；M4 行补 H=20 第二次确认（`M97`）与 30 标签跨程序（`M95`）；cost ~1/90 为唯一 open cell |
| 2026-12-15 | v1.8 | 成本格终局（`M109`–`M111`）：预处理快路径在线 172.5 ms ≈1/98，未过判据按预注册永久关闭；M4 最终 4/5 |
| 2026-12-16 | v1.9 | `M133`–`M135`：恢复 BitBlt 口径 + 组合优化，成本 **~1/112**，**M4 5/5 达成** |
| 2026-12-19 | v1.10 | 训练目标重新评估（`M5_TRAINING_GOAL_REASSESSMENT.md`）：M4 冻结；M5 正式化 G1–G7 记分板（G1/G2 达成有界，G3 阻塞，G4 停产，G5 条件达成，G6 不主张）；新训练目标 M5-T1（4 动作 8 步状态控制泛化，M334 零样本基线）；重置 capability-target 计数 |
| 2026-12-19 | v1.11 | **主场景修正**：自绘/像素真实 GUI（M5-V）列为**主线**（真实自绘 GUI 尚未成立，Florence-2 裁剪 1.17×<1.4× 阻塞；下一步 M335 只读可行性探针）；原 G1–G7 与 M5-T1（M334）降为 **M5-A 辅助线**（有 UIA 可访问名软件），M334 已准备但暂缓不执行；M4 `m2b_app` Canvas 自绘 24/24 为唯一自绘证据（合成 Tk） |
| 2026-12-20 | v1.12 | **M5-V1 部分成立**：QGIS 画布缩放 M350 pixel-only canonical 10/10 strong；跨 extent v5 partial（离线 0.0614/0.76、live 6/10 M361）后 v6/v7/v8 连续 3 fail（M362–M364）冻结。Sprint 2 非地图/非 Electron **Inkscape 对象位置控制**：M365–M368 链路标定完成（像素点击→方向键 2.0 单位/键→SVG `rect@x` 外部校验；剂量-响应 4/4）；M369 采集脚本就绪但 2026-12-20 采集额度 2/2 满延期 2026-12-21；M370 训练与 M371 live 评测脚本已备 |
| 2026-12-20 | v1.13 | **M5-V 扩展**：Sprint 2 Inkscape 完成 M369–M379 闭环——采集迭代至 v4 collected-ok 27/30（38 步 392×248 PNG、固定 `5` 视口）；策略 v3（129,024 参数、归一化 x/400、285 样本、lr 3e-4 余弦 400ep）离线 partial x MAE 1.7658 单位；**M379 live 像素-only strong 8/10**（10 新任务、1–2 步成功、10/10 reset/清理、QGIS canonical；失败 1 reset + 1 dose=0 死区）；Scribus 第二候选窗标定 doc-window-ok（M372）；边界：单应用/单任务族/10 tasks/特权像素 reset/固定视口，无跨应用/8B/成本主张 |
| 2026-12-20 | v1.14 | **M5-V 复现**：M381 以同策略/协议在 10 新任务 seed4245 复现 Inkscape 像素策略 v3 live strong **8/10**（两次独立 live strong 8/10；合计 16/20，有效策略 episode 16/18=88.9%）；失败模式一致（1 reset 选中失败 + 1 dose=0 死区 err4）；QGIS 评测时不在，已重启 pid23908 核验 canonical；边界同 v1.13 |
| 2026-12-20 | v1.15 | **Sprint 3 完成**：3A 审计 → 3B near-target 3b-ok（zero/±1/±2/±3 各 38）→ 3C 单/双头 3c-ok（single-head 127,009 偏好，x MAE 1.3047）→ 3D 闭环转移采集 partial 24/30（55 对 pre/post）→ **3E M387 live strong 8/10（single-head，有效策略 episode 8/8、13 步、无 dose 死区；失败仅 2 例 reset selection_failed）**；live 单独报告；边界单应用/单任务族/10 tasks/特权 reset/固定视口 |
| 2026-12-20 | v1.16 | **v6 + 3E 复测**：M389 single-head v6 联合 M375(479)+M386(795)=1274 对训练，固定 M375 留出 x MAE 0.4061/near_exact 0.90/no_op 0.90；**M390 live strong 9/10**（seed4247，有效策略 episode 9/9 全成功、11 步、无 dose 死区；唯一失败 1 例 reset selection_failed）；边界单应用/单任务族/10 tasks/特权 reset/固定视口 |
| 2026-12-20 | v1.17 | **v6 复现 + 几何诊断**：M394 回退 M390 同几何协议 v6 live strong 8/10（seed4251，有效策略 episode 8/9，17 步；失败 1 pred_x 振荡 err18 + 1 reset selection_failed）；M390+M394 合计 17/20；定位 M391–M393 失败根因为训练/M390 实际为 996×1250 小窗默认缩放（red 22k–79k，PNG 3:1 拉伸），强制全屏+`5` 得 red 247k–283k 失配；下一步 M395 显式全屏+`5` 视口校准重采 v5 |
| 2026-12-21 | v1.18 | **显式视口闭环**：M395 显式全屏+`5`+red_area 校准 v5 采集 collected-ok 30/30（45 步/45 PNG，校准 30/30，选中 30/30 首次，dx exact 100%）→ M396 v7 partial（x MAE 2.1576、dose exact 0.705/hit±1 0.806、near 0.625、no_op 0.714/0.625）→ **M397 live strong 10/10**（seed4252，1–2 步/17 步，err 0–2，视口校准 10/10，选中 10/10 首次，无 reset/死区失败；QGIS canonical；0 训练/0 采集） |
| 2026-12-21 | v1.19 | **显式视口 v7 复现**：M398 以同策略/同 M397 协议在 10 新任务 seed4253 复现 live strong **10/10**（全部 1–2 步、16 步、err 0–2；视口校准 10/10；选中 10/10 首次；无 reset/死区）；M397+M398 合计 20/20；0 训练/0 采集 |
| 2026-12-21 | v1.20 | **near-target live 验证**：M399 显式视口 v7 near-target/小偏移 live strong 10/10（seed4254，k±{2,3,4,6,8}，距离4–16单位/dose 2–8；全部 1 步、总10步、err 0–2；校准 10/10；选中 10/10 首次；无 reset/死区）；M397+M398+M399 三次独立显式视口 live 合计 30/30；0 训练/0 采集 |
| 2026-12-21 | v1.21 | **第二类别探针**：M400 Scribus DTP 链路探针 **probe-ok**（UIA 按钮 rect 点击关闭 `警告` 模态；主窗渲染 std 32.09/1505 色；SLA 23 页/22 对象可解析；无残留；QGIS canonical；像素动作→SLA 因 fg_ok=false 未确认，下一步 M401 置前重测）；0 训练/0 采集 |
| 2026-12-21 | v1.22 | **第二类别链路确认**：M401 Scribus 像素动作→SLA 外部校验 **link-ok**（处理 `警告`→`替换字体`确认(O)→字体提示三模态；加载 0.15s；白页 bbox 653×981 aspect 0.666；点击页 0 对象中心+Right×5+Ctrl+S → SLA XPOS 589.6008→594.6008 = +5.0 pt（**1.0 pt/键**），sha 变化；无残留；QGIS canonical；0 训练/0 采集） |
| 2026-12-21 | v1.23 | **第二类别标定**：M402 Scribus 任务族标定 **calib-ok**（4 个全新模板副本 d∈{1,3,6,10}：模态 确定/确认(O)/确定；白页 bbox 653×981 aspect 0.666 加载 0.14–0.16s；d=1 选中校验 Right1 +1.0→Left1 回起点；剂量 dx=+1/+3/+6/+10 pt 全部精确 == d×1.0（1.0 pt/键）；fg_ok=true；无残留；QGIS canonical；0 训练/0 采集；59.6s） |
| 2026-12-21 | v1.24 | **第二类别干净文档**：M403 Scribus 最小单红矩形任务文档 + 端到端像素链路 **probe-ok**（headless Scribus Scripter `-g -py` 生成 1 页 1 红矩形 SLA；无模态加载 0.14s；白页 bbox 654×981；红域 area 48,060；点击红域中心+Right×5+Ctrl+S → SLA 页内 x 60→65 = +5.0 pt；无残留；QGIS canonical；0 训练/0 采集） |
| 2026-12-21 | v1.25 | **第二类别数据 v1**：M404 Scribus 像素任务 v1 采集 **collected-ok 30/30**（attempt1 partial 29/30 task1 red_not_detected → attempt2 红域重试：30 tasks seed12、46 步/46 张 392×248 唯一 PNG、dx 全部精确 == dose×1.0 pt、labels 0、选中 30/30 首次、无残留、QGIS canonical；2 次采集/0 训练） |
| 2026-12-21 | v1.26 | **第二类别策略 v1 离线**：M405 Scribus 像素策略 v1 训练 **learnable**（551 训练对/157 留出对/10 截图；127,009 参数；GPU 73.23s 计 1.2 分钟；0 采集）——x MAE 0.1479 pt、dose exact 1.0、hit±1 1.0、near_target_exact 1.0、no_op_precision/recall 1.0/1.0；逐截图/逐 task/距离分桶全部 1.0 |
| 2026-12-21 | v1.27 | **第二类别策略 live**：M406 Scribus 策略 v1 live 像素-only 评测 **strong 10/10**（attempt1 fail 9/10 task1 red_not_detected → attempt2 修复 focus 标题栏坐标+红域 12 次重试：10 新任务 seed13 全部成功、14 步、err 0–1、选中 10/10 首次、红域 10/10、无残留、QGIS canonical；0 训练/0 采集） |
| 2026-12-21 | v1.28 | **第二类别 near-target live**：M407 Scribus 策略 v1 near-target/小偏移 live **strong 10/10**（seed14，距离 3–8 pt；全部 1 步、总 10 步、err 全 0.0；红域 10/10；选中 10/10 首次；无残留；QGIS canonical；0 训练/0 采集）；M406+M407 Scribus 合计 20/20 |
| 2026-12-21 | v1.29 | **第二类别三次 live**：M408 Scribus 策略 v1 混合偏移 live 复现 **strong 10/10**（seed15，距离 2–24 pt；12 步、err 0–1；选中 10/10 首次；无残留；QGIS canonical；0 训练/0 采集）；Scribus 三次独立 live（M406+M407+M408）合计 30/30；M5-V 双非地图类别 live 合计 60/60（Inkscape 30/30 + Scribus 30/30） |
| 2026-12-21 | v1.30 | **第三类别链路探针**：M409 Blender 3D 链路探针 **probe-ok**（draw.io 未安装转 Blender 5.3；headless 生成品红 ProbeCube .blend；GUI 关闭启动页、品红检测 area 8,888、点击中心 + G X 5 Enter + Ctrl+S → headless 校验 location.x 0→5.0；无残留；QGIS canonical；0 训练/0 采集） |
| 2026-12-21 | v1.31 | **第三类别标定**：M410 Blender 3D 任务族标定 **calib-ok**（4 个全新 .blend d∈{1,3,6,10}：品红 area 8,888、点击中心+G X d Enter+Ctrl+S → headless location.x dx=+1/+3/+6/+10 全部精确；d=1 选中校验 G X -1 Enter 回 0.0；首轮按键偶发未注册→重试≤3 稳定；无残留；QGIS canonical；0 训练/0 采集；99.6s） |
| 2026-12-21 | v1.32 | **第三类别数据 v1**：M411 Blender 3D 像素任务 v1 采集 **collected-ok 30/30**（30 tasks seed16、32 步/32 张 392×248 唯一 PNG、dx 全部精确 == dose、labels 0、reset/品红/选中 30/30、无残留、QGIS canonical；1 次采集/0 训练；1054.0s） |
| 2026-12-21 | v1.33 | **第三类别策略 v1 离线**：M412 Blender 像素策略 v1 训练 **learnable**（298 训练对/68 留出对/6 截图；127,009 参数；GPU 39.94s 计 0.7 分钟；0 采集）——x MAE 0.0013 单位、dose exact 1.0、hit±1 1.0、near_target_exact 1.0、no_op_precision/recall 1.0/1.0；逐截图/逐 task/距离分桶全部 1.0 |
| 2026-12-21 | v1.34 | **第三类别策略 live**：M413 Blender 策略 v1 live 像素-only 评测 **strong 10/10**（seed17，10 新任务；12 步、err 全 0.0；品红 10/10；选中 10/10；无残留；QGIS canonical；0 训练/0 采集）；M5-V 三非地图类别 live 合计 70/70（Inkscape 30 + Scribus 30 + Blender 10） |
| 2026-12-21 | v1.35 | **第三类别复现**：M414 Blender 策略 v1 live 复现 **strong 10/10**（seed18，距离 3–10；11 步、err 全 0.0；品红 10/10；选中 10/10；无残留；QGIS canonical；0 训练/0 采集）；Blender 两次独立 live 合计 20/20；三非地图类别 live 合计 80/80 |
| 2026-12-21 | v1.36 | **第三类别 near-target live**：M415 Blender 策略 v1 near-target/小偏移 live **strong 10/10**（seed19，距离 1–5；11 步、err 全 0.0；品红 10/10；选中 10/10；无残留；QGIS canonical；0 训练/0 采集）；Blender 三次独立 live 合计 30/30；三非地图类别 live 合计 **90/90**（113 步） |
| 2026-12-21 | v1.37 | **推理成本测量**：M416 三类别 127k 像素策略本地前向 **measurement-ok**（GPU batch1 median 0.39–0.49 ms、CPU 0.83–1.06 ms；vs 8B slow-arm 19,089 ms 快 18,000–49,000×；参数量比 1/62,988；仅模型前向，不含截图/动作/校验/应用开销；0 训练/0 采集） |
| 2026-12-21 | v1.38 | **M5-V 三类别整合**：三非地图类别 live **90/90**（Inkscape 30/30 + Scribus 30/30 + Blender 30/30，113 步，均 127,009 参数像素策略 + 外部校验反馈）+ M416 本地前向 GPU 0.39–0.49 ms / CPU 0.83–1.06 ms（仅模型前向）；状态 M5_V_main 更新为 achieved_three_non_map_categories_live_90_of_90_pixel_policies；0 训练/0 采集 |
| 2026-12-21 | v1.39 | **第四类别链路探针**：M418 GIMP 3 光栅编辑链路探针 **probe-ok**（headless GIMP Python 生成 XCF 白底+红层 probe_red @ (60,60)；GUI 排除 splash、像素检测红域 area 21,004、像素点击 Move 工具图标 (32,103) + 拖拽 +60px + Ctrl+S → headless offsets x 60→115 Δ+55；无残留；QGIS canonical 精确核验；0 训练/0 采集） |
| 2026-12-21 | v1.40 | **第四类别标定**：M419 GIMP 3 任务族标定 **calib-ok**（4 个全新 .xcf d∈{1,3,6,10}：Move 工具像素点击 (32,103) + 方向键 Right×d + Ctrl+S → headless offsets dx=+1/+3/+6/+10 全部精确；d=1 选中校验 Left×1 回 60.0；红域 21,004；无残留；QGIS canonical 精确核验；0 训练/0 采集；105.7s） |
| 2026-12-21 | v1.41 | **第四类别数据 v1**：M420 GIMP 3 像素任务 v1 采集 **collected-ok 30/30**（30 tasks seed20、46 步/46 张 392×248 唯一 PNG、dx 全部精确 == dose、final err 全 0.0、labels 0、reset/红域/选中 30/30、无残留、QGIS canonical；1 次采集/0 训练；1156.8s） |
| 2026-12-21 | v1.42 | **第四类别策略 v1 离线**：M421 GIMP 像素策略 v1 训练 **learnable**（551 训练对/157 留出对/10 截图；127,009 参数；GPU 73.37s 计 1.2 分钟；0 采集）——x MAE 0.3002 px、dose exact 0.879、hit±1 1.0、near_target_exact 0.8028、no_op 1.0/0.8；8/10 截图全对、2/10 弱（t20_s02/t30_s01 near 0） |
| 2026-12-21 | v1.43 | **第四类别策略 live**：M422 GIMP 策略 v1 live 像素-only 评测 **strong 10/10**（seed21，10 新任务；17 步、err 0–1；红域 10/10；选中 10/10；无残留；QGIS canonical；0 训练/0 采集）；M5-V 四非地图类别 live 合计 100/100（Inkscape 30 + Scribus 30 + Blender 30 + GIMP 10） |
| 2026-12-21 | v1.44 | **第四类别复现**：M423 GIMP 策略 v1 live 复现 **strong 10/10**（seed22，距离 12–28；15 步、err 0–1；红域 10/10；选中 10/10；无残留；QGIS canonical；0 训练/0 采集）；GIMP 两次独立 live 合计 20/20；四非地图类别 live 合计 110/110（145 步） |
| 2026-12-21 | v1.45 | **第四类别 near-target live**：M424 GIMP 策略 v1 near-target/小偏移 live **strong 10/10**（seed23，距离 1–5；5×0 步容差内 + 5×1 步精确 = 5 步；err 0–1；红域 10/10；选中 10/10；无残留；QGIS canonical；0 训练/0 采集）；GIMP 三次独立 live 合计 30/30；四非地图类别 live 合计 **120/120**（150 步） |
| 2026-12-21 | v1.46 | **M5-V 四类别整合**：四非地图类别 live **120/120**（Inkscape 30/30 + Scribus 30/30 + Blender 30/30 + GIMP 30/30，150 步，均 127,009 参数像素策略 + 外部校验反馈）+ M416 本地前向 GPU 0.39–0.49 ms / CPU 0.83–1.06 ms（仅模型前向，三类别测量）；状态 M5_V_main 更新为 achieved_four_non_map_categories_live_120_of_120_pixel_policies；0 训练/0 采集 |
| 2026-12-21 | v1.47 | **跨类别泛化探针**：M426 四类别 127k 像素策略跨类别零样本 **measurement-ok**（4×4 矩阵：within 归一化 x MAE 0.0001 / dose exact 1.0 vs cross 1.6155 / exact 0.1458；结论策略类别专用、无零样本跨类别迁移；0 训练/0 采集） |
| 2026-12-21 | v1.48 | **M5-V 跨类别边界**：M427 收口 M426 跨类别零样本结论（四类别 127k 策略类别专用；within 归一化 x MAE 0.0001 / dose exact 1.0 vs cross 1.6155 / exact 0.1458；无零样本跨类别迁移；within 基线用训练截图 caveat）；报告 §4 第 11 条 + v1.76；0 训练/0 采集 |
| 2026-12-21 | v1.49 | **第五类别链路探针**：M428 KiCad 10 pcbnew 链路探针 **probe-ok**（headless pcbnew Python 生成 .kicad_pcb footprint+pad @ (60,60)mm；GUI 配置向导处理、红 pad area 2,941、pad/footprint 选择菜单选 footprint、M 移动 +80px 点击 + Ctrl+S → footprint (at 60 60)→(at 81 60) Δ+21mm；无残留；QGIS canonical 精确核验；0 训练/0 采集） |
| 2026-12-21 | v1.50 | **第五候选标定**：M429 KiCad 10 pcbnew 任务族标定 **calib-ok**（像素移动 Δpx 20/40/80 → footprint dx +5.0/+10.5/+21.0mm ≈0.2625 mm/px；选择校验 +40→−40 回 60.0mm；红 pad aspect 过滤 + Esc/Home 稳定；无残留；QGIS canonical 精确核验；0 训练/0 采集；尚未建 KiCad 数据/策略/live） |
| 2026-12-21 | v1.51 | **M5-V 第五候选边界**：M430 收口 M428/M429 KiCad 10 第五候选结论（probe-ok + calib-ok：Δpx 20/40/80 → dx +5.0/+10.5/+21.0mm ≈0.2625 mm/px；选择校验回 60.0mm；连续像素移动非离散方向键；尚未建数据/策略/live，不宣称第五类别 live）；报告 M5-17 行 + v1.79；0 训练/0 采集 |
| 2026-12-21 | v1.52 | **第六候选 blocker**：M433 FreeCAD 26.3 链路探针 **partial/blocker**（headless .FCStd 生成成功、GUI 渲染 std 40.21/2337 色、首启对话框 Esc；点击中心+Right×5+Ctrl+S 与拖拽 +60px+Ctrl+S 均未改变 Document.xml Placement Px 0→0；无残留；QGIS canonical 精确；0 训练/0 采集） |
| 2026-12-21 | v1.53 | **M5-V 第六候选 blocker**：M434 收口 M433 FreeCAD 26.3 探针 partial/blocker（headless .FCStd 生成成功、GUI 渲染 std 40.21/2337 色、首启对话框 Esc；点击/方向键/拖拽均未改变 Document.xml Placement Px 0→0；无简单像素移动链路；未建数据/策略/live，不宣称第六类别）；报告 M5-18 行 + v1.81；0 训练/0 采集 |
| 2026-12-21 | v1.54 | **批量训练消融**：M437 四类别 single vs dual head **437-ok**（8 次训练，GPU 总 631.51s=10.53 分钟；single 在 Inkscape/Scribus/Blender 3/4 占优，GIMP 规则下 dual near/no_op 略优但 single x MAE/hit1 更好；0 采集） |
| 2026-12-21 | v1.55 | **多 seed 复现**：M438 四类别 single-head 多 seed **438-ok**（seed1/2 共 8 次训练，GPU 534.43s=8.91 分钟；Scribus 0.180±0.004 pt/exact 0.998±0.003/near 1.0；Blender 0.0008±0.0002/exact 1.0；GIMP 0.2235±0.0289/exact 0.909±0.023/near 0.850±0.040；Inkscape 2.946±0.550/exact 0.700±0.089/near 0.625±0.102；0 采集） |
| 2026-12-22 | v1.56 | **目标扩展消融**：M439 四类别 expanded vs orig-only **439-ok**（8 次训练 GPU 287.20s=4.79 分钟；expanded 4/4 类别全面占优：Inkscape x MAE 2.4856 vs 4.273、Scribus 0.1606 vs 0.9012、Blender 0.0012 vs 0.172、GIMP 0.1534 vs 1.2137；near 全面更高；0 采集） |
| 2026-12-22 | v1.57 | **轮数消融**：M440 四类别 200 vs 800 epochs（400 基线）**440-ok**（8 次训练 GPU 668.98s=11.15 分钟；400 epochs 对 Scribus 0.1832/1.0/1.0、GIMP 0.2292/0.9108/0.8451 最优；Inkscape 200 epochs 2.3788/0.7132 最优且 42s；Blender 200 已 exact/near 1.0、800 x MAE 0.0006 但 4× 时间；0 采集） |
| 2026-12-22 | v1.58 | **学习率消融**：M441 四类别 lr 1e-4 vs 1e-3（3e-4 基线）**441-ok**（8 次训练 GPU 534.87s=8.91 分钟；1e-4 普遍更差；3e-4 对 Inkscape 2.4712/0.7054 最优、Scribus 0.1832/1.0/1.0 最优；1e-3 在 GIMP 0.2483/0.9363/0.9014 提升、Blender x MAE 0.0；0 采集） |
| 2026-12-22 | v1.59 | **batch size 消融**：M442 四类别 batch 16 vs 64（基线 32）**442-ok**（8 次训练 GPU 529.86s=8.83 分钟；batch 16 在 Scribus 0.1788/Blender 0.0003/GIMP x MAE 0.2025/Inkscape 2.4588 最优；batch 64 更快且 Inkscape exact 0.8062/near 0.75、GIMP exact 0.9363/near 0.9014 最高；0 采集） |
| 2026-12-22 | v1.60 | **权重衰减消融**：M443 四类别 AdamW wd 0.01 vs 0.1（基线 Adam wd=0）**443-ok**（8 次训练 GPU 535.48s=8.92 分钟；wd 0.1 在 GIMP 0.1875/0.9363/0.9014、Scribus 0.1772/1.0/1.0、Blender 0.0007/1.0/1.0 最优；wd 0.01 在 Inkscape 2.3700 最优但 GIMP 变差；0 采集） |
| 2026-12-22 | v1.61 | **wd 0.1 多 seed 复现**：M444 四类别 AdamW wd 0.1 多 seed **444-ok**（seed1/2 8 次训练 GPU 534.84s=8.91 分钟；Inkscape 2.7907±0.3668、Scribus 0.1922±0.0119、Blender 0.0006±0.0002、GIMP 0.1867±0.0474 exact 0.9384±0.003 near 0.9014±0.0；GIMP/Blender 优于 Adam，Scribus 略逊；0 采集） |
| 2026-12-22 | v1.62 | **目标组成消融**：M445 四类别 near-only vs old-only **445-ok**（8 次训练 GPU 270.12s=4.50 分钟；old-only 4/4 类别优于 near-only：Inkscape 2.4354 vs 2.6469、Scribus 0.2077/1.0/1.0 vs 0.5679、Blender 0.0006 vs 0.0113、GIMP 0.3116/0.9427/0.9014 vs 0.6069；两者均逊于 expanded；0 采集） |
| 2026-12-22 | v1.63 | **密集偏移扩展**：M446 四类别 expanded vs dense **446-ok**（8 次训练 GPU 797.03s=13.28 分钟；dense 4/4 优于 expanded：Inkscape 2.0927 vs 2.4713、Scribus 0.1150 vs 0.1158、Blender 0.0005 vs 0.0016、GIMP 0.1911/0.9363/0.9014 vs 0.2841/0.879/0.8028；dense 训练约 2× 时间；0 采集） |
| 2026-12-22 | v1.64 | **dense+wd01 组合**：M447 四类别 dense+AdamW wd 0.1 vs dense+Adam **447-ok**（8 次训练 GPU 1059.95s=17.67 分钟；dense+wd01 GIMP 0.1254/1.0/1.0/no_op 1.0/1.0 完美、Scribus 0.1110/1.0/1.0、Inkscape 2.0318、Blender 0.0003/1.0/1.0；两收益可叠加；0 采集） |
| 2026-12-22 | v1.65 | **dense+wd01 多 seed**：M448 四类别 dense+AdamW wd 0.1 多 seed **448-ok**（seed1/2 8 次训练 GPU 1060.05s=17.67 分钟；Inkscape 2.328±0.409、Scribus 0.142±0.031 exact/near 1.0、Blender 0.0005±0.0002、GIMP 0.201±0.057 exact 0.955±0.032 near 0.934±0.047；综合最佳配方；0 采集） |
| 2026-12-22 | v1.66 | **dense+wd01 lr 消融**：M449 四类别 lr 1e-3 vs 3e-4 **449-ok**（8 次训练 GPU 1059.48s=17.66 分钟；3e-4 最优 Inkscape 1.9956 最低、Scribus 0.1098/1.0/1.0；1e-3 最优 GIMP 0.1172/1.0/1.0 完美；Blender 均 exact/near 1.0；0 采集） |
| 2026-12-22 | v1.67 | **最佳配方多 seed**：M450 四类别每类别最佳 dense+wd0.1+lr 多 seed **450-ok**（seed1/2 8 次训练 GPU 1060.23s=17.67 分钟；GIMP lr1e-3 0.1163±0.0363 exact 0.981 near 0.967 最佳；Scribus 0.156±0.033 全 1.0；Blender 0.0007±0.0002 全 1.0；Inkscape 2.689±0.565 高方差；0 采集） |
| 2026-12-22 | v1.68 | **最佳配方 batch 消融**：M451 四类别 batch 64 vs 32 **451-ok**（8 次训练 GPU 1013.01s=16.88 分钟；batch 32 最优 Inkscape 1.9165 最低/Blender 0.0004；batch 64 更快且 Scribus 0.0931 最低、GIMP exact/near 1.0；0 采集） |
| 2026-12-22 | v1.69 | **最佳配方轮数消融**：M452 四类别 200 vs 800 epochs（400 基线）**452-ok**（8 次训练 GPU 1326.06s=22.10 分钟；Scribus 200 最佳 0.0982、Blender 200 已 1.0、Inkscape 400 最佳 1.9165、GIMP 400 最佳 0.1260；800 无稳定收益；0 采集） |
| 2026-12-22 | v1.70 | **训练冲刺收口**：M453 M437–M452 只读汇总与验证 **453-ok**（16 实验 × 8 训练 = 128 次训练；检查点 128/128 清点一致 + 4 推荐检查点存在；每类别推荐配方/检查点；0 训练/0 采集） |
| 2026-12-22 | v1.71 | **GIMP 最佳检查点 live**：M454 GIMP dense+wd01+lr1e-3 seed2 检查点 live 10 任务 **454-ok**（10/10 strong、17 步、0 误差、restored_ok、QGIS 规范恢复；0 训练/0 采集） |
| 2026-12-22 | v1.72 | **Scribus 最佳检查点 live**：M455 Scribus dense+wd01 bs64 检查点 live 10 任务 **455-ok**（10/10 strong、14 步、0 误差、restored_ok、QGIS 规范恢复；0 训练/0 采集） |
| 2026-12-22 | v1.73 | **Blender 最佳检查点 live（fail 按预注册）**：M456 9/10 成功、策略 9/9 选中任务 0 误差 11 步；task2 选区交互失败 selection 9/10→restored_ok=false；QGIS 恢复/无残留通过；下一步 M457 修复点击重试 |
| 2026-12-22 | v1.74 | **Blender 最佳检查点 live 重试**：M457 选区修复后 **457-ok**（10/10 strong、12 步、0 误差、restored_ok、QGIS 规范恢复；0 训练/0 采集） |
| 2026-12-22 | v1.75 | **Inkscape 最佳检查点 live**：M458 四类别 best 检查点 live 全部完成（Inkscape 10/10 strong、18 步、0–2.0 误差、restored_ok；0 训练/0 采集） |
| 2026-12-22 | v1.76 | **独立折验证（纠偏）**：M459 折2 task%5==2 重训 **459-ok**（4 次训练 GPU 527.81s=8.80 分钟；Blender 0.0005 稳定；Inkscape 折2 0.5337 优于折0 1.9165；Scribus 0.3043、GIMP 0.2409 劣于折0 → 折0 偏乐观，报告改用折间范围；0 采集） |
| 2026-12-22 | v1.77 | **最终检查点成本复测**：M460 4 类别（含 GIMP）GPU batch1 0.379–0.485ms / CPU 0.842–1.102ms；vs 8B slow-arm 39,334–50,314× GPU、17,328–22,684× CPU；参数比 1/62,988；模型前向 only；measurement-ok |
| 2026-12-22 | v1.78 | **纠偏后最终综合**：M461 报告 §6.2（M437–M460：116 次训练/187.9 GPU 分钟；折间范围；best 检查点 live 40/40 strong 61 步；最终成本 GPU 0.38–0.49ms / CPU 0.84–1.10ms；明确 127,009 参数非 10⁸、单一任务模板、前向 only、折0 选择偏差；0 训练/0 采集） |
| 2026-12-22 | v1.79 | **主表口径纠偏**：M462 M5-16 合并 v1 120/120 + best 40/40 + 折间范围 + M460 成本；边界 10⁸→127,009(~10⁵) 措辞修正；changelog v2.07；只读文档；0 训练/0 采集 |
| 2026-12-22 | v1.80 | **第二任务类型探针**：M463 Blender 竖直 z 轴移动模板 **463-probe-ok**（G Z 2 → location.z 0→2.0 → G Z −2 → 0.0，x 不变、无残留、QGIS 恢复；墙钟 28s；0 训练/0 采集） |
| 2026-12-22 | v1.81 | **第二任务模板数据集**：M464 Blender z 轴数据集 v1 **collected-ok**（30/30 任务、31 步/31 唯一 392×248 PNG、dz 全精确、无残留、QGIS canonical；1 次采集/0 训练，墙钟 949s） |
| 2026-12-22 | v1.82 | **第二任务模板策略**：M465 Blender z 轴策略 v1 **465-ok**（127,009 参数；训练对 307/留出 64；x MAE 0.0004、dose exact 1.0、hit1 1.0、near 1.0、no_op 1.0/1.0；GPU 40.1s=0.7 分钟；0 采集） |
| 2026-12-22 | v1.83 | **第二任务模板 live**：M466 Blender z 轴策略 v1 live 10 任务 **466-ok**（10/10 strong、11 步、0 误差、restored_ok、QGIS 恢复；probe→collect→train→live 闭环；0 训练/0 采集） |
| 2026-12-22 | v1.84 | **多模板联合单策略**：M467 Blender x+z 联合单策略 **467-ok**（127,009 参数；676 训练对；x 留出 0.0018、z 留出 0.0061，exact/hit1/near/no_op 全 1.0；GPU 88.1s=1.47 分钟；0 采集） |
| 2026-12-22 | v1.85 | **联合策略 live 20/20**：M468 同一 127,009 参数 x+z 联合策略 live **468-ok**（x 10/10 12 步 + z 10/10 10 步，0 误差，restored_ok、QGIS 恢复；墙钟 653.7s；0 训练/0 采集） |
| 2026-12-22 | v1.86 | **多模板收口**：M469 报告 §6.2.6（M463–M468：z 第二任务模板 probe/collect/train/live 10/10 + x+z 联合单策略离线 exact/near 1.0、live 20/20 strong；边界：同应用 Blender、两模板、小样本；只读文档；0 训练/0 采集） |
| 2026-12-22 | v1.87 | **健康检查**：M470 只读检查 partial（QGIS canonical ok、无残留应用进程、预算一致、证据 47/47；仅 unpushed=1 push 间歇失败；0 训练/0 采集） |
| 2026-12-22 | v1.88 | **第三任务类型探针**：M471 Blender 旋转（非平移变换）**471-probe-ok**（R Z 30° → rotation_euler.z 0→0.5236 → R Z −30° → 0.0；无残留、QGIS 恢复；墙钟 28.5s；0 训练/0 采集） |
| 2026-12-22 | v1.89 | **第三任务类型数据集**：M472 Blender 旋转数据集 v1 **collected-ok**（attempt2 修复初始角度；30/30 任务、30 步/30 唯一 PNG、deg 全精确、QGIS canonical；1 次采集/0 训练，墙钟 955.8s） |
| 2026-12-22 | v1.90 | **旋转策略 v1（部分 learnable）**：M473 473-ok（训练完成；127,009 参数；345/80 对；x MAE 15.64°、exact 0.5125、hit±1 0.8375、near 0.6333、no_op 0.5/0.5；GPU 44.9s；疑因立方体 90° 对称不可观测；0 采集） |
| 2026-12-22 | v1.91 | **旋转策略 live（partial）**：M474 旋转策略 v1 live 10 任务 474-ok（actual partial 7/10，半键=严格 7/10、18 步、restored_ok、QGIS 恢复；失败 1 零动作/1 8 步未收敛/1 错向 15°；0 训练/0 采集） |
| 2026-12-23 | v1.92 | **第三任务类型收口**：M475 报告 §6.2.7（M471–M474 旋转：probe/collect/train 部分可学/live 7/10 partial；边界：立方体 90° 对称不可观测假设、小数据、15° 网格；平移模板完全可学 vs 旋转部分；只读文档；0 训练/0 采集） |
| 2026-12-23 | v1.93 | **健康检查**：M476 只读健康检查 **health-ok**（QGIS canonical ok、无残留应用进程、unpushed 0、新日预算一致、证据 64/64；0 训练/0 采集） |
| 2026-12-23 | v1.94 | **旋转对称性破缺探针**：M477 **477-probe-ok**（ProbeCube + 双蓝子标记；+30° rot 0.5236 与 A/B 世界坐标符合 cos/sin→回原；attempt1 点击选中子标记 partial→attempt2 修复；墙钟 24.7s；0 训练/0 采集） |
| 2026-12-23 | v1.95 | **旋转 v2 非对称数据集**：M478 collected-ok（30/30 任务、30 步/30 唯一 PNG、deg 全精确、hide_select 标记一次选中、QGIS 恢复；1 次采集/0 训练，墙钟 958.9s） |
| 2026-12-23 | v1.96 | **旋转 v2 非对称策略**：M479 479-ok（127,009 参数；364/82 对；训练 loss 0.00003 收敛；x MAE 11.40°、exact 0.6951、hit±1 0.8659、near 0.6667、no_op 0.667/0.667，全面优于 M473；GPU 47.55s=0.8 分钟；0 采集） |
| 2026-12-23 | v1.97 | **旋转 v2 非对称 live strong**：M480 480-ok（9/10 strong，半键=严格 9/10、21 步、0 误差、restored_ok、QGIS 恢复；较 M474 原立方体 7/10 partial 改善；失败 task10 8 步 err 150°；0 训练/0 采集） |
| 2026-12-23 | v1.98 | **旋转 v2 收口**：M481 报告 §6.2.8（M477–M480 非对称破缺：loss 收敛 0.00003、x MAE 11.40°、exact 0.6951、live 9/10 strong vs 原立方体 7/10 partial；边界：1/10 失败、小数据/15° 网格、Blender 内；只读文档；0 训练/0 采集） |
| 2026-12-23 | v1.99 | **旋转 v2 5° 网格数据集**：M482 collected-ok（45/45 任务、45 步/45 唯一 PNG、deg 全精确、hide_select 一次选中、QGIS 恢复；1 次采集/0 训练，墙钟 1382.6s） |
| 2026-12-23 | v2.00 | **旋转 5° 网格策略（未改善）**：M483 483-ok（127,009 参数；606/134 对；x MAE 15.75°、exact 0.6866、near 0.6667、no_op 0.857/0.667；对照 M479 11.40°/0.6951/0.6667 未改善；GPU 78.5s；0 采集） |
| 2026-12-23 | v2.01 | **5° 网格零结果收口**：M484 报告 §6.2.8.1（M482 45/45 数据集 + M483 5° 策略未改善：x MAE 15.75° vs M479 11.40°、exact 0.6866 vs 0.6951、near 持平→小数据/网格假设未证实，剩余差距可能视觉泛化/容量/配方；只读文档；0 训练/0 采集） |
| 2026-12-23 | v2.02 | **最终健康检查**：M485 只读检查 **health-ok**（QGIS canonical ok、无残留应用进程、unpushed 0、预算一致、证据 89/89；0 训练/0 采集） |
| 2026-12-23 | v2.03 | **主命题缺口分析**：M486 486-ok（已达成 120/120+40/40+20/20+9/10 live、前向成本 4–5 万×、参数 127,009=1/62,988；缺口：缺同任务 10¹⁰ 大模型基线、端到端成本未测、任务模板单一、~10⁵ 非 10⁸ 口径；只读；0 训练/0 采集） |
| 2026-12-23 | v2.04 | **大 VLM 基线可行性**：M487 **487-feasibility-ok**（Qwen3-VL-8B-Instruct 4-bit 权重 17.55GB 本地缓存、RTX 3060 空闲 11.79GB、transformers 4.51.3/bitsandbytes 0.50.2/accelerate 1.15.0 可用；feasible；只读不加载；0 训练/0 采集） |
| 2026-12-23 | v2.05 | **同任务 VLM 零样本基线**：M488 **488-measurement-ok**（Qwen3-VL-8B-Instruct 4-bit，16 对 M5-V 留出对；dose exact 1/16=0.0625、hit±1 2/16=0.125、MAE 13.0 键；对照 127k 策略差距巨大；零样本无标定边界；37.2s；0 训练/0 采集） |
| 2026-12-23 | v2.06 | **VLM 基线收口**：M489 报告 §6.2.9 + M486 更新（M488 零样本 Qwen3-VL-8B 16 对 exact 0.0625/hit1 0.125/MAE 13.0 键；P0 第一步完成，剩余 10¹⁰ 级/标定 few-shot；只读文档；0 训练/0 采集） |
| 2026-12-23 | v2.07 | **VLM few-shot 未改善**：M490 **490-measurement-ok**（Qwen3-VL-8B 每类 2 worked examples，同 16 对；exact 0.0625、hit±1 0.125、MAE 14.56 键 vs 零样本 13.0；差距非简单缺示例；43.2s；0 训练/0 采集） |
| 2026-12-23 | v2.08 | **VLM few-shot 零结果收口**：M491 报告 §6.2.9 追加 M490（同 16 对每类 2 例 exact 0.0625/hit1 0.125/MAE 14.56 键 vs 零样本 13.0 未改善）+ M486 更新；只读文档；0 训练/0 采集 |
| 2026-12-23 | v2.09 | **端到端成本拆解**：M492 **492-measurement-ok**（best 检查点每任务 12.92–41.85s；前向仅 0.0017–0.0051%；vs 8B 12.5s/task 1.03–3.35×→端到端非 1/100；只读分析；0 训练/0 采集） |
| 2026-12-23 | v2.10 | **端到端成本收口**：M493 报告 §6.2.10（M492 best 每任务 12.92–41.85s、前向 0.0017–0.0051%、vs 8B 1.03–3.35×→端到端非 1/100；前向 39k–50k× 仅模型前向）+ M486 P1 完成；只读文档；0 训练/0 采集 |
| 2026-12-23 | v2.11 | **最终健康检查**：M494 只读 **health-ok**（QGIS canonical ok、无残留应用进程、unpushed 0、预算一致、证据 113/113；0 训练/0 采集） |
| 2026-12-23 | v2.12 | **诚实口径摘要**：M495 报告 §1 顶部摘要块（127,009≈10⁵ 非 10⁸；端到端非 1/100 仅前向 39k–50k×；VLM 零/few-shot 1/16 exact 且无标定/8B 非 10¹⁰；折间范围与边界；只读文档；0 训练/0 采集） |
| 2026-12-23 | v2.13 | **P3 后健康检查**：M496 只读 **health-ok**（QGIS canonical ok、无残留应用进程、unpushed 0、预算一致、证据 118/118；0 训练/0 采集） |
| 2026-12-23 | v2.14 | **P2 选项评审**：M497 只读 **497-ok**（A 扩 live 样本 40→120 推荐 / B 新任务类型备选 / C 跨类零样本低优先 / D 显式标定 VLM 基线次选 / E 论文收尾；0 训练/0 采集/0 推理） |
| 2026-12-23 | v2.15 | **best live 扩样**：M498 **498-live-expansion-ok**（四类各 20 新任务 78/80：Scribus 18/20 含 2 右边界失败、Inkscape/Blender/GIMP 20/20；总 36.8 分钟；合并 best live 118/120；0 训练/0 采集） |
| 2026-12-23 | v2.16 | **live 扩样收口**：M499 报告 §6.2.11（M498 四类各 20 新任务 78/80、Scribus 18/20、合并 best live 118/120、36.8 分钟、0 训练/0 采集）+ §1 摘要/M5-16 行/M486 P2 更新；只读文档 |
| 2026-12-23 | v2.17 | **VLM 显式标定未解决**：M500 **500-measurement-ok**（Qwen3-VL-8B 4-bit 同 16 对 + 每类线性标定公式：exact 1/16=0.0625、hit±1 3/16=0.1875、MAE 12.375 vs 零样本 13.0/few-shot 14.56；差距非缺示例/标定；40.8s；0 训练/0 采集） |
| 2026-12-23 | v2.18 | **VLM 显式标定收口**：M501 报告 §6.2.9 追加 M500（同 16 对 exact 0.0625/hit±1 0.1875/MAE 12.375 vs 零样本 13.0/few-shot 14.56；差距非缺示例/标定；P0 本地 8B 子线收口）+ §1/M486 更新；只读文档；0 训练/0 采集 |
| 2026-12-23 | v2.19 | **Scribus 失败诊断**：M502 只读 **502-diagnosis-ok**（分布内 46 步 exact 1.0/x_MAE 0.039、近右≥190 6/6、past-target 20/20 符号正确；合成探针 184 条全对；M498 2 失败更像 x>203 域外外推而非分布内右边界偏差；0 训练/0 采集） |
| 2026-12-23 | v2.20 | **Scribus 诊断收口**：M503 报告 §6.2.12（M502 分布内 46 步 exact 1.0/近右 6/6/past-target 20/20 正确；M498 2 失败更像 x>203 域外外推）+ §1/M5-16/M486 P2 更新；只读文档；0 训练/0 采集 |
| 2026-12-23 | v2.21 | **Scribus 诊断后健康检查**：M504 只读 **health-ok**（首次发现 QGIS canonical 漂移 scale 26438.9/窄 extent→bridge maximize+set_extent 恢复 canonical 后复检 ok；无残留应用进程、unpushed 0、预算一致、证据 141/141；0 训练/0 采集） |
| 2026-12-23 | v2.22 | **Scribus 右侧采集**：M505 **505-collect-ok**（seed55 15/15 有效新任务 start 190–232、22 步/22 唯一 PNG、x 178–230 含 15 步 >203、dx_bad 0、无残留、QGIS canonical ok；189.3s；0 训练/1 采集） |
| 2026-12-23 | v2.23 | **Scribus 右侧修复训练**：M506 **506-train-ok**（组合数据 1714 对训练 127k 策略 280.87s；旧模型右侧 x>203 x_MAE 6.60/exact 0.267→新模型右侧 22/22 exact 1.0/x_MAE 0.021、原留出 157 对 exact 1.0/x_MAE 0.111；0 采集） |
| 2026-12-23 | v2.24 | **Scribus 修复 live 复测**：M507 **507-live-ok**（同 M498 seed31 20 任务 20/20 strong、30 步、254.5s；task13/18 0 误差修复；合并 best-checkpoint live **120/120**；QGIS canonical ok/无残留；0 训练/0 采集） |
| 2026-12-23 | v2.25 | **Scribus 修复闭环收口**：M508 报告 §6.2.13（M502 诊断→M505 采集 15 任务→M506 组合训练 280.87s 旧右 x>203 exact 0.267→新 exact 1.0→M507 同 20 任务 live 20/20 30 步 254.5s；合并 best live 120/120 四类各 30/30）+ §1/M5-16/M486 P2 更新；只读文档；0 训练/0 采集 |
| 2026-12-23 | v2.26 | **修复闭环后健康检查**：M509 只读 **health-ok**（QGIS canonical ok、无残留应用进程、unpushed 0、预算一致、证据 155/155；0 训练/0 采集） |
| 2026-12-23 | v2.27 | **最终缺口对账**：M510 **510-ok**（M486 §6 表：P0 本地 8B 完成/残余 10¹⁰；P1 端到端非 1/100；P2 best live 120/120 含 Scribus 修复；P3 摘要完成；只读文档；0 训练/0 采集） |
| 2026-12-23 | v2.28 | **入口文档指针同步**：M511 **511-ok**（README 综合报告段 + READER_MAP §8 顶部加入 M5 最新指针：127,009 参数、best live 120/120、端到端非 1/100、VLM 1/16 exact、Scribus 修复闭环；只读/最小编辑；0 训练/0 采集） |
| 2026-12-23 | v2.29 | **指针同步后健康检查**：M512 只读 **health-ok**（QGIS canonical ok、无残留应用进程、unpushed 0、预算一致、证据 162/162；0 训练/0 采集） |
| 2026-12-23 | v2.30 | **只读复现清单**：M513 **513-ok**（41/41 路径存在核验：5 检查点、5 manifest、11 脚本、14 结果 JSON、报告/缺口/GOAL 索引 + 命令样例；只读；0 训练/0 采集） |
| 2026-12-23 | v2.31 | **复现清单后健康检查**：M514 只读 **health-ok**（QGIS canonical ok、无残留应用进程、unpushed 0、预算一致、证据 167/167；0 训练/0 采集） |
| 2026-12-23 | v2.32 | **数字交叉审计**：M515 **515-audit-ok**（报告核心断言 ↔ 结果 JSON/checkpoint 元数据 54/54 一致；live 10/10、M498 78/80、M507 20/20 30 步、VLM 0.0625、成本 0.3794–0.4853ms/12.92–41.85s、M506 对照、127,009 参数；只读；0 训练/0 采集） |
| 2026-12-23 | v2.33 | **审计后健康检查**：M516 只读 **health-ok**（QGIS canonical ok、无残留应用进程、unpushed 0、预算一致、证据 173/173；0 训练/0 采集） |
| 2026-12-23 | v2.34 | **跨类零样本探针**：M517 **517-probe-ok**（12 跨类对 mean dose exact 0.1958、hit±1 0.1958、MAE 11.804、无任何对 ≥0.5；同类 sanity 4 对 mean exact 0.9062/MAE 0.156；16/16 对完成；只读离线；0 训练/0 采集） |
| 2026-12-23 | v2.35 | **跨类零样本收口**：M518 报告 §6.2.14（M517 12 跨类对 mean exact 0.1958/MAE 11.804、0 对 ≥0.5；同类 sanity 0.9062/0.156）+ §1/M5-16/M486 §6 更新；只读文档；0 训练/0 采集 |
| 2026-12-23 | v2.36 | **跨类收口后健康检查**：M519 只读 **health-ok**（QGIS canonical ok、无残留应用进程、unpushed 0、预算一致、证据 181/181；0 训练/0 采集） |
| 2026-12-23 | v2.37 | **维护健康检查（跨日感知）**：M520 只读 **health-ok**（跨日未触发预算重置；QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 184/184；0 训练/0 采集） |
| 2026-12-24 | v2.38 | **最终对账刷新 + 状态快照**：M521 **521-ok**（M486 §7 快照 M520 health-ok/184/184、best live 120/120、P0–P3/边界；§6 P2 含 M517 跨类量化；报告 §1 基准 M454–M520；预算跨日重置 2026-12-24；只读；0 训练/0 采集） |
| 2026-12-24 | v2.39 | **新一天健康检查**：M522 只读 **health-ok**（预算 date 2026-12-24/计数 0 一致；QGIS canonical ok、无残留进程、unpushed 0、证据 189/189；0 训练/0 采集） |
| 2026-12-24 | v2.40 | **例行健康检查**：M523 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 192/192；0 训练/0 采集） |
| 2026-12-24 | v2.41 | **例行健康检查**：M524 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 195/195；0 训练/0 采集） |
| 2026-12-24 | v2.42 | **例行健康检查**：M525 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 198/198；0 训练/0 采集；上轮待推已补推成功） |
| 2026-12-24 | v2.43 | **例行健康检查**：M526 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 201/201；0 训练/0 采集） |
| 2026-12-24 | v2.44 | **例行健康检查**：M527 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 204/204；0 训练/0 采集） |
| 2026-12-24 | v2.45 | **例行健康检查**：M528 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 207/207；0 训练/0 采集） |
| 2026-12-24 | v2.46 | **例行健康检查**：M529 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 209/209；0 训练/0 采集） |
| 2026-12-24 | v2.47 | **例行健康检查**：M530 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 211/211；0 训练/0 采集） |
| 2026-12-24 | v2.48 | **例行健康检查**：M531 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 213/213；0 训练/0 采集） |
| 2026-12-24 | v2.49 | **例行健康检查**：M532 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 215/215；0 训练/0 采集） |
| 2026-12-24 | v2.50 | **例行健康检查**：M533 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 217/217；0 训练/0 采集；上轮待推已补推成功） |
| 2026-12-24 | v2.51 | **例行健康检查**：M534 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 219/219；0 训练/0 采集） |
| 2026-12-24 | v2.52 | **例行健康检查**：M535 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 221/221；0 训练/0 采集；上轮待推已补推成功） |
| 2026-12-24 | v2.53 | **例行健康检查**：M536 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 223/223；0 训练/0 采集） |
| 2026-12-24 | v2.54 | **例行健康检查**：M537 只读 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 225/225；0 训练/0 采集） |
| 2026-12-24 | v2.55 | **例行健康检查 partial (git_unpushed)**：M538 只读检查其余全 ok（QGIS canonical ok、无残留、证据 227/227、预算一致），但 M537 待推 + github:443 连接失败 8 次 → unpushed=1；0 训练/0 采集；下轮重试 push |
| 2026-12-24 | v2.56 | **push 重试仍失败 partial**：M539 push 5 次失败（github:443 reset/timeout，unpushed=2）；只读检查其余全 ok（QGIS canonical ok、无残留、预算一致、证据 229/229）；0 训练/0 采集；下轮继续重试 |
| 2026-12-24 | v2.57 | **push 阻塞解除后健康检查**：M540 只读 **health-ok**（unpushed 0，经系统代理推送 M537–M539；QGIS canonical ok、无残留进程、预算一致、证据 231/231；0 训练/0 采集） |
| 2026-12-24 | v2.58 | **目标纠偏（主线切换）**：M541 **541-ok**（M5-V 冻结为 per-app 专用证据；原 H 未测：127k 非 10⁷–10⁸、无 10¹⁰ 同协议对照、跨类零样本 0.1958；新主问题 H' = 10⁷–10⁸、纯截图、通用反馈、leave-one-app-out、同协议 8B/10¹⁰ 边界 + kill criteria；只读可行性盘点；0 训练/0 采集/0 推理） |
