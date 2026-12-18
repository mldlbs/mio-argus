# M5 真实 GUI 证据报告（环境反馈策略 / 多步闭环 / 可逆状态 / 跨应用 / 成本）— 2026-12-17

> 用途：收口 M218–M283 的真实 GUI（QGIS + Notepad）主张、证据、数字、判据与**明确边界**；0 新采集 / 0 训练（仅文档）。
> 重要区分：**M4 的 5/5 记分板**（合成 Tk，见 `M4_ACHIEVED_1216.md`、`GOAL_MILESTONES.md`）已完成且口径不变；本报告是随后 M5 真实 GUI 线的可追溯证据表，不替换/不改写 M0–M4 定义。

---

## 1. Claim 总表（带证据路径与判据）

| 编号 | 主张（带条件） | 关键数字 | 证据 |
|---|---|---|---|
| **M5-1** | 真实 QGIS 具名可访问候选排序：7,745 参数环境反馈 ranker 在全新 fanout_v2 175 行（14 图）上泛化 | **171/175 = 97.71%** top1；lexical2 96.57%、exact-label 97.71%；唯一标签子集（167 行）167/167=100%；4 错全为重名 UIA 按钮（Refresh/Collapse All/关闭/悬浮） | `M218_RESULTS.md`、`m218_fanout_ranker.json`、`M222_RESULTS.md`、`fanout_v2/20261217_004010` |
| **M5-2** | 同 175 行有效 1536×864 图，Qwen3-VL-8B 4-bit 零样本（仅截图+指令）同集对照 | **51/175 = 29.14%**（parse_errors 31；中位延迟 2,557.5 ms；9.34 min/175）；环境反馈 97.71% 高 +68.57pt | `M223_RESULTS.md`、`m223_fanout_v2_8b.json`；M221 黑图 46 行作废见 `M221_RESULTS.md` |
| **M5-3** | Live QGIS 单步环境反馈闭环（真实 UIA/桥候选池） | 精确菜单 12/13=92.3% strong（选择 13/13；Web 验证失败）；名称词保持改写对话框 **10/10**（精确与改写均 10/10） | `M219_RESULTS.md`、`M220_RESULTS.md` |
| **M5-4** | Live QGIS 多步闭环 strong（安全菜单→对话框→取消，均在窗口/环境反馈验证与恢复下） | 两步 **14/14** strong（M229 7/7 + M231 7/7；M224 5/7 lazy-dialog 问题修复）；本地化 3 步 **14/15** strong（M234 5/5、M235 5/6、M236 4/4）；4 步 **5/5** strong（M237）；6 步 **5/5 + 6/6 = 11/11** strong（M238/M239） | `M229_RESULTS.md`、`M231_RESULTS.md`、`M234`–`M239` 各自 `*_RESULTS.md` 与 JSON |
| **M5-5** | QGIS 可逆**状态改变**（真正 checkable toggle） | `Temporal Controller` **5/5**：checked False→True→False 5/5，pixel after≈7.496 / restore≈0.001；3 其他动作（Show Map Tips / Show Unplaced Labels / Filter Browser）×2 = **6/6**；4 步双 toggle 序列 **5/6** strong（restore 6/6） | `M244_RESULTS.md`、`M245_RESULTS.md`、`M246_RESULTS.md`、`M243_RESULTS.md`（非 checkable 失败记录） |
| **M5-6** | 跨应用（未训练过的 Notepad 中文 UI）环境反馈菜单打开 | M247 选择/打开 6/6 但像素恢复 5/6 严格 fail；**M248 fresh-process 隔离 6/6 strong**（`文件`/`编辑`/`查看` 精确中文可访问名；MenuItem 4→17/19/8；清理 6/6，无输入/保存） | `M247_RESULTS.md`、`M248_RESULTS.md`、JSON |
| **M5-7** | 真实 GUI 活跃单步延迟/成本（不含固定等待/点击） | M240 旧观测 2,021.9 ms（观测占 2,020.6；评分 1.04–8.44 ms）→ M241 优化观测 262.73 ms strong（候选集与旧池 Jaccard 1.0，Project top1 一致）→ M242 接入 3 步闭环 5/5 strong，15 步活跃中位 **245.25 ms**（观测 244.2 + 评分 1.68）；比值 **10.43×** vs 8B screenshot-only（**未达 1/100**）、**342.3×** vs 8B+candidate 教师（达 1/100） | `M240_RESULTS.md`、`M241_RESULTS.md`、`M242_RESULTS.md`、JSON |
| **M5-8** | 跨应用 Notepad 顺序/动作：fresh-process 3 菜单顺序打开/Esc/UIA 恢复；以及 `文件→新建标签*` 菜单项状态改变（TabItem 增加） | **M250**：2 序列×3 菜单=**6/6 menu steps strong**（MenuItem 4→17/19/8→4；Esc 1 次/步；清理 2/2 remaining=[]）；**M251**：3/3 strong（`文件` 4→17；唯一 `新建标签页` 菜单项选中点击；TabItem 1→2/2→3/3→4；清理 3/3）；边界：现代 Notepad 跨进程恢复上次会话标签，baseline 1/2/3 而非全新，增量每 trial 成立 | `M250_RESULTS.md`、`M251_RESULTS.md`、JSON |
| **M5-9** | 跨应用 Notepad **可逆**新建→关闭标签（**负结果/边界**） | **M253 0/3 fail**：4 步（`文件`→`新建标签页` Tab+1→重开 `文件`→`关闭选项卡`）所有 top1/安全闸/点击均正确，但点击后 1.0s UIA TabItem 未减少（仍=base+1）；Notepad 跨进程会话标签累积 **4→5→6→7**；清理 3/3 remaining=[]；无输入/保存；已记 blocker 并停止同配置；跨应用可逆状态不成立（可逆性仍以 QGIS M244–M246 为准） | `M253_RESULTS.md`、`M253_PREREG.md`、`m253_notepad_close_tab.json` |
| **M5-10** | 跨应用 Notepad **菜单→主窗内嵌页面设置对话框→Esc 恢复**（无状态改变） | M255 0/3（检测口径错+Esc wiring，仪器问题）；**M256 诊断**：`页面设置` 是主窗内嵌模态（主窗 UIA 新增 36 控件含 `页面设置` `[136,130,550,358]` `#32770`、`确定` `[510,444,75,23]`、`取消` `[591,444,75,23]`，无新顶层窗；Esc 1 次 UIA 0 diff、pd_restore 0.0042）；**M257 修正后 3/3 strong**：`文件` 菜单打开 3/3、`页面设置` top1/点击 3/3、UIA 对话框 +36 3/3、Esc 1 次 UIA 0 增/0 删且 pd_restore 0.0010–0.0019、清理 3/3 remaining=[] | `M255_RESULTS.md`、`M256_RESULTS.md`、`M257_RESULTS.md`、JSON |
| **M5-11** | 真实 QGIS 观测降本：M259 bridge+UIA → M261 去 bridge → M263 step3 Button-only（4/5 仪器误判）→ M264 单次 25.25ms（101.29×）→ M266 重复 26.91ms（95.04× partial）→ **M268 step1 缓存 28.15ms（90.85× partial）** | **M259** 90.99ms；**M261** 30.26ms；**M263** 22.56ms 但 4/5 fail（helper 误判）；**M264** 修正 dialog_h 关闭判据：5/5 strong、活跃中位 25.25ms（obs 24.23+score 0.94；**101.29×** vs screenshot-only 单次边缘过 1/100）、3,324.9× vs teacher；**M266 3× 重复（15 episodes/45 步）**：15/15 成功/恢复、覆盖 45/45、0 fallback/helper，中位 **26.91ms**（obs 26.09+score 1.13；per-repeat 26.76/27.42/29.53）→ **95.04× partial**；**M268 再重复 + step1 静态菜单栏候选缓存（14 项，构建 17.05ms/摊销 0.38ms/步）**：15/15 成功/恢复、覆盖 45/45、0 fallback/helper；step1 活跃中位 **0.95ms**，但 step2 31.91/step3 31.61ms 主导，45 步中位 **28.15ms**（per-repeat 24.82/19.92/29.66）→ **90.85× partial**、2,982.3× vs teacher；**系列结论：1/100 活跃步未稳定复现（约 90–101×；M264 101.29× 为单次边缘），可靠成立为 15/15 闭环与近 1/100**；仅活跃步口径（不含固定等待/点击/参考/清理/缓存构建；task_seconds ~10.2–10.4s 含 2.5s settle），单软件/精确可访问名/输入不对称 caveat 仍在 | `M259`/`M261`/`M263`/`M264`/`M266`/`M268_RESULTS.md`、`m268_cached_menubar_loop.json` |
| **M5-12** | **新任务泛化**（非原 5 任务）：M264 协议观测泛化到新安全 QGIS 对话框任务 + 本地化关闭按钮发现 | **M270 5 新任务 fail 1/5**：step1/2 **5/5**、恢复 5/5、0 错误点击；step3 仅 Embed Layers 有 `取消`→成功；Snapping/Keyboard/History 对话框只有 `关闭`（无 `取消`，安全闸拒绝）、Plugins 弹出外部 `Fetching repositories` 瞬态空按钮池；诊断中位 26.02ms 不作成功主张。**M271 修正 4 新任务**（去掉 Plugins；step3 从 Button-only 池发现 enabled `{取消,关闭}` 优先取消并用实际文本指令）：**4/4 strong**（Snapping/Keyboard/History 用 `关闭`，Embed 用 `取消`）；恢复 4/4、覆盖 12/12、0 fallback/helper；12 步活跃中位 **25.31ms**（obs 24.36+score 0.92；按步骤 23.77/32.57/25.20）= **101.05×** vs screenshot-only（单次 4-task 边缘，余量 0.265ms）、3,317.0× vs teacher；**单次 n=4 边缘结果，不推翻系列“1/100 未稳定复现”结论** | `M270_RESULTS.md`、`M271_RESULTS.md`、`m271_localized_close_4tasks.json` |
| **M5-13** | **事件驱动等待**（100ms 轮询替代固定 2.5s settle + 1.0s close）端到端任务墙钟降本 | **M273 5/5 strong**：同 M264 5 任务；step2 点击菜单项后每 100ms 轮询 `visible_windows` 直到新窗（cap 4s，记录 settle_wait）；step3 点击 `取消` 后每 100ms 轮询直到真实 `dialog_h` 消失（cap 2s，记录 close_wait）；**`task_seconds` 中位 7.32s**（均值 7.13；p25–p75 6.81–7.36；min–max 6.70–7.46；每任务 7.46/7.36/6.70/7.32/6.81）vs M264 ~10.1–10.4s；settle_wait 中位 0.61s（3×0.61、2×0.0）、close_wait 全 0.0s；恢复 5/5、覆盖 15/15、0 fallback/helper/still；活跃步 26.78ms（obs 25.15+score 1.14；按步骤 21.37/35.25/30.65）=95.5× vs screenshot-only **仅诊断**；`task_seconds` 仍含 0.75s 菜单等待/参考观测/cleanup，**非端到端实时性主张** | `M273_RESULTS.md`、`M273_PREREG.md`、`m273_event_wait_loop.json` |
| **M5-14** | **事件等待 + 本地化关闭发现**组合泛化到 **4 新任务**（M275）+ **3× 重复**（M277）+ **统一 9 任务**（M279） | **M275 单次 4/4 strong**：新任务 Snapping/Keyboard/History/Embed；step3 发现 `{取消,关闭}`（3 个 `关闭`、Embed `取消`）；step2/3 100ms 事件轮询；`task_seconds` 中位 6.70s（min–max 6.65–6.95）vs M271 10.12–10.23s；诊断活跃 19.87ms。**M277 3× 重复（12 episodes/36 步）strong**：12/12 成功/恢复、覆盖 36/36、0 fallback/helper/still；36 次 `task_seconds` 中位 **6.68s**（6.61–6.87；逐 repeat 6.71/6.66/6.67s）；settle/close 0.0s；诊断活跃 22.27ms。**M279 统一协议 9 任务（原 5 + 新 4）单次 strong**：**9/9 成功/恢复、覆盖 27/27、0 fallback/helper/still**；关闭按钮 6×`取消`（原 5 + Embed）+ 3×`关闭`（Snapping/Keyboard/History）；`task_seconds` 中位 **7.12s**（均值 7.31；p25–p75 7.05–7.73；min–max 6.95–7.90；每任务 7.73/7.80/7.07/7.90/7.12/6.95/7.15/7.04/7.05）；settle_wait 中位 0.0s（max 0.82s）/close_wait 0.0s；诊断活跃 30.74ms（obs 29.70+score 1.13；按步骤 28.88/40.42/24.85）=83.20× vs screenshot-only、2,731.1× vs teacher（**仅诊断**）；单软件/限 `{取消,关闭}`/排除 Plugins 瞬态；task_seconds 仍含 0.75s 菜单等待/参考/cleanup，**非端到端实时性** | `M275`/`M277`/`M279_RESULTS.md`、`m279_unified_9tasks.json` |
| **M5-15** | **动作中断/恢复试点（负/未完成边界）**：策略打开安全对话框后外部注入 1 次 Esc，不点关闭 | **M281 fail（按 stop rule 中止，n=3）**：trial1 `Project→Properties…` Esc 后 dialog_h **102.66ms** 消失、restored；trial2 `Settings→Custom Projections…` **102.79ms**、restored（中位 102.72ms、0 fallback/helper/still/错误点击）；trial3 `Settings→Interface Customization…` 4s 内无新窗（settle 4.08s），未触发 Esc，`dd_end=1`→restored=False 中止；完整 **2/3**，覆盖 6/6。**M283 5 稳定任务重试 fail 3/5**：trial1–3（Properties/Custom Projections/Options）Esc 恢复 **101.70/101.46/101.84ms**（中位 101.70ms）、restored；trial4 `Raster→Raster Calculator…`、trial5 `Project→Snapping Options…` 策略精确点击后 4s 内无新窗（4.05/4.04s，未触发 Esc；restored True）；整体 3/5、restored 5/5、覆盖 10/10、0 fallback/错误点击/helper/still；环境差异：本轮 QGIS 最大化 `[0,23,2560,1369]`、base_pool 290/base_dd 1 vs 之前 240/0；**不宣称中断恢复 strong/5-of-5（两次试点失败，待 M285 重启 QGIS/修正检测后再定）** | `M281_RESULTS.md`、`M283_RESULTS.md`、`m283_interruption_retry_5stable.json` |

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
- **M255→M256→M257 Notepad 对话框仪器更正**：M255 用“同新 pid 额外顶层窗口”检测 `页面设置` 得 0/3，且 `dialog_appeared=False` 时未发 Esc（wiring bug），pd2 0.0045/1.6472/1.6486；M256 blocking-instrument 查明 `页面设置` 是**主窗内嵌 Win32 `#32770` 模态面板**（无新顶层窗；UIA 新增 36 控件含 `确定`/`取消`；Esc 1 次后 UIA 0 diff、pd 0.0042）；M257 改为主窗全量 UIA 差异检测 + 无条件 Esc，3/3 strong（Esc 1 次恢复 UIA 0/0、pd_restore 0.0010–0.0019）。
- **M259 观测口径**：step1/2 主观测只用 bridge structure + UIA `MenuItem`；参考 targeted 6 类观测仅用于覆盖校验且不计 active（10/10 top1 一致、10/10 目标覆盖）；bridge structure 中位 62.91ms 为当时瓶颈，UIA MenuItem 27.0ms；比值为同截图/教师参照的活跃步（不含固定等待/点击/参考/清理）。
- **M261 观测口径**：step1/2 主观测去掉 bridge structure，仅 `qg.descendants(control_type="MenuItem")`（UIA 中位 25.52ms）；候选池 step1 14、step2 20–33；参考 targeted+bridge 观测不计 active，覆盖 10/10 top1 一致/10/10 目标存在；step3 仍为 M36 对话框窗口作用域（中位 52.94ms，剩余主要成本）。
- **M263→M264 step3 Button-only 与关闭判据**：M263 step3 改为 `win32gui.GetWindowText(dialog_h)` + `M36.wrap_hwnd(dialog_h)` + `descendants(control_type="Button")`（候选 5–40），活跃中位 22.56ms，但 task5 Raster 的 `new_wins` 同时含空标题 `FlutterMultiWindow` helper 与真实 `Raster Calculator` 对话框；旧判据要求 all new_wins 消失，被 helper 误判 False 而触发 fallback（4/5 fail）。M264 判据改为 `dialog_closed = (真实 dialog_h not in wins_after3)`；helper 单列 `helper_new_windows` 并在 cleanup 关闭；本轮 5/5 helper 为空、`still_before/after_cleanup` 5/5 空、真实 dialog_h closed 5/5；即 M263 helper 为瞬态。
- **M264 成本口径边界**：15 步活跃中位 25.25ms = obs+score（不含 2.5s 对话框 settle、0.75/1.0s 等待、参考观测与 cleanup）；`task_seconds` ~10.1s/任务仅作透明记录，**不是端到端实时性主张**；ratio vs screenshot-only 101.29× 仅比阈值低 0.325ms（25.575ms），n=5/task 小样本；输入不对称 caveat 仍在（环境反馈候选 vs 8B screenshot-only）。
- **M266 重复验证**：M264 协议 5 tasks ×3 repeats=15 episodes/45 steps（单次 M220 重训 31.9s）得到 15/15 完整成功、恢复 15/15、0 fallback、helper 0、still_before/after 0、覆盖 45/45；45 步活跃中位 **26.91ms**（obs 26.09+score 1.13；per-repeat 26.76/27.42/29.53ms 均 >25.575ms；按步骤 23.20/33.86/23.65ms），比值 **95.04×** vs screenshot-only、3,119.8× vs teacher；task_seconds 中位 10.38s；按预注册 **partial**（15/15 成功但中位未 ≤25.575ms），M264 的 101.29× 仅为单次边缘结果，未稳定复现 1/100。
- **M268 时序缓存重复**：run 开始一次 live UIA MenuItem 得缓存菜单栏 **14 项**（系统/Project/.../Help），缓存耗时 **17.05ms**（摊销 0.38ms/步），15 episodes step1 复用缓存（obs=0，仅评分）；15/15 成功/恢复、覆盖 45/45、0 fallback/helper；step1 活跃中位 **0.95ms**（15/15 选择/菜单打开正确），但 step2 31.91ms/step3 31.61ms 主导，45 步活跃中位 **28.15ms**（per-repeat 24.82/19.92/29.66ms）= **90.85×** vs screenshot-only、2,982.3× vs teacher；按预注册 **partial**；说明仅压缩 step1 不能稳定把总中位压到 1/100 阈值下，step2/3 的 run-to-run 波动主导。
- **M270→M271 泛化/按钮词表**：M270 在 5 个新任务上 step1/2 5/5、恢复 5/5、0 错误点击，但 step3 仅 1/5：Snapping Options（池 `[关闭, All Layers(disabled), Vertex(disabled)]`）、Keyboard Shortcuts（`[关闭, ..., Save…]`）、History（`[关闭, 帮助, Clear, Save As…]`）均无 `取消` 而只有本地化 `关闭`；Plugins 打开 `Fetching repositories` 瞬态进度窗（Button-only 池空，wrap 147.5ms），fallback 关闭其余窗；M270 诊断中位 26.02ms 不作成功主张。M271 在 4 个稳定新任务（去 Plugins）step3 从 Button-only 池发现 enabled `{取消,关闭}`（优先取消）并用实际文本生成指令：Snapping/Keyboard/History 选择 `关闭`、Embed 选择 `取消`，4/4 strong、恢复 4/4、覆盖 12/12、0 fallback/helper；12 步活跃中位 25.31ms（obs 24.36+score 0.92；按步骤 23.77/32.57/25.20）= 101.05× vs screenshot-only 单次边缘（余量 0.265ms）、3,317.0× vs teacher；task_seconds 10.12–10.23s；说明 step1/2 观测泛化成立，step3 需本地化关闭词表发现（{取消,关闭}）；Plugins/Fetching repositories 因外部网络瞬态排除。
- **M273 事件驱动等待口径**：固定 2.5s settle + 1.0s close 替换为 100ms 轮询（cap 4s/2s 未触达）；task_seconds 中位 7.32s（min 6.70 / max 7.46；每任务 7.46/7.36/6.70/7.32/6.81），settle_wait 0.61s（3×0.61、2×0.0）、close_wait 0.0s；task_seconds 为完整任务墙钟（含 0.75s 菜单等待、参考观测、esc_fast cleanup、固定与轮询等待），active_ms 26.78ms 仅诊断；不宣称端到端实时/Skydive 式连续视频，也不把 task_seconds 与 active_ms 混用。
- **M275 组合泛化口径**：4 新任务（同 M271）+ 本地化关闭发现 `{取消,关闭}` + M273 事件轮询：4/4 strong、覆盖 12/12、0 fallback/helper；task_seconds 中位 6.70s（6.65–6.95）vs M271 10.12–10.23s；settle_wait 0.0s（max 0.2s）、close_wait 0.0s；诊断活跃 19.87ms（128.71×）仅诊断（非判定、非稳定 1/100 主张）；单次 n=4/12 步，未优化菜单 0.75s/参考/cleanup。
- **M277 M275 协议 3× 重复**：12/12 成功/恢复、覆盖 36/36、0 fallback/helper/still；task_seconds 中位 6.68s（6.61–6.87；逐 repeat 6.71/6.66/6.67）稳定复现约 -34% 墙钟；settle_wait 0.0s（max 0.2s）/close_wait 0.0s；诊断活跃 22.27ms（obs 21.07+score 1.00；按步骤 20.24/37.42/18.87）=114.84× vs screenshot-only/3,769.8× vs teacher 仅诊断；未优化菜单 0.75s/参考/cleanup，非端到端实时性。
- **M279 统一 9 任务口径**：同 M277 handler 用于 9 任务（原 5 + 新 4）单次：9/9 strong、覆盖 27/27、0 fallback/helper/still；task_seconds 中位 7.12s（6.95–7.90；每任务 7.73/7.80/7.07/7.90/7.12/6.95/7.15/7.04/7.05）；settle_wait 0.0s（max 0.82s）、close_wait 0.0s；关闭按钮 6×`取消` + 3×`关闭`；诊断活跃 30.74ms（obs 29.70+score 1.13；83.20×）仅诊断；task_seconds 含 0.75s 菜单等待/参考/cleanup，非端到端实时性。
- **M281 中断试点口径/失败点**：策略打开安全菜单→对话框后不点击关闭，注入 1 次外部 Esc；成功完成的 trial1/2（Project Properties、Custom Projections）Esc 后 dialog_h 102.66/102.79ms（中位 102.72ms）消失、restored=True、0 fallback/helper/still/错误点击；trial3 Interface Customization 策略 Step1/2 精确选择/点击后 4s 内无新窗（settle cap 4.08s）、未触发 Esc、`dd_end=1>base 0` → restored=False → 按 stop rule 中止，n=3 完整中断 2/3（非 5/5）；覆盖 6/6；不得把中断恢复写成 strong/5-of-5。
- **M283 中断重试口径/失败点**：5 稳定任务（Properties/Custom Projections/Options/Raster Calculator/Snapping Options；排除 Interface Customization）；trial1–3 Esc 恢复 101.70/101.46/101.84ms（中位 101.70ms）restored；trial4/5 策略精确点击后 4s 内无新窗（4.05/4.04s，未触发 Esc；restored True）；整体 fail 3/5、restored 5/5、覆盖 10/10、0 fallback/错误点击/helper/still；本轮 QGIS 主窗最大化 `[0,23,2560,1369]`、base_pool 290/dd 1（环境差异），未重复同配置；下一步 M285 重启 QGIS/修正检测后复测，第 3 次失败则按 §5 停该路线。

---

## 4. 明确不主张（Claim 边界）

1. **不主张**“纯视觉 10⁸ 小模型超过 8B/10¹⁰”：M5-1/M5-2 中环境反馈使用 UIA/菜单候选文本+类型+矩形，8B 是 screenshot-only 1536×864；输入不对称，且 8B 31/175 parse errors；只能表述“10⁸ 小策略 + 环境候选反馈 vs 10¹⁰ 通用 screenshot-only 模型”。
2. **不主张**自然语言语义改写/跨语言翻译已解：M225–M228 失败；M247/M248 的中文 `文件/编辑/查看` 是精确可访问名匹配，不是英文→中文语义翻译。
3. **不主张**无条件或端到端成本 1/100，也不主张已稳定达到 1/100：真实 GUI **活跃步口径**（obs+score，不含固定等待/点击/参考/清理/缓存构建）M264 单次 25.25ms = **101.29×** vs 8B screenshot-only 2,557.5ms（仅比阈值 25.575ms 低 0.325ms，边缘）；**M266 重复 26.91ms = 95.04×（partial）**、**M268 缓存 step1 仍 28.15ms = 90.85×（partial）**，**1/100 未稳定复现**；稳定成立的是 15/15 闭环与约 **90–101×** vs screenshot-only；相对 8B+candidate 教师 83,953ms 的 **2,982–3,325×** 已达标；单任务 `task_seconds` ~10.2–10.4s 含 2.5s settle 等固定等待，**不是端到端实时性主张**；输入不对称 caveat 仍在（环境反馈候选+几何 vs 8B screenshot-only 1536×864）；M4 合成 Tk ~1/112 独立口径，不得混用。
4. **不主张**跨软件通用 GUI：仅 QGIS（主）+ Notepad 菜单打开/顺序打开/`新建标签页` 菜单项/`页面设置` 对话框打开-Esc 取消（fresh-process、中文精确标签）；未做文件写/复杂状态/长任务跨应用；**不主张** Notepad 新建标签动作可逆（M253 关闭标签恢复 0/3 fail，会话标签反而累积）；M257 仅打开/取消安全对话框，**未改变任何应用状态**，不构成可逆状态改变；**QGIS 新任务泛化有限**：M270 固定 `取消` 模板仅 1/5、M271/M275/M277 在 4 个稳定新任务用本地化 `{取消,关闭}` 发现后 4/4/4/4/12-12 strong（M279 统一原 5+新 4 共 9 任务 9/9 strong）；Plugins/Fetching repositories 因外部网络瞬态排除；不主张泛化到任意对话框/任意按钮词表或任意任务数。
5. **不主张** M220 的改写 10/10 是语义泛化（名称词保持，lexical2 也 10/10）；**不主张** M218 97.71% 外推到未见指令类型（fresh55 0/10、M216 0/55 已示边界）。
6. 所有 live 结果 n 小（4–175），单机/单屏/环境为 QGIS 3.44.15（QGIS 重启后 pid 30708）+ Notepad；恢复/验证依赖 UIA/bridge/像素；活跃步/端到端墙钟口径分离；未声明的统计泛化不成立。
7. **不主张**端到端实时性：M273 事件轮询把同 5 任务 `task_seconds` 从 ~10.1–10.4s 降到 7.32s；M275/M277 在 4 新任务组合本地化关闭发现 + 事件轮询到 **6.68s（3× 重复 12/12 稳定复现）**；M279 统一 9 任务为 **7.12s（9/9 strong）**；但 task_seconds 仍含 0.75s 菜单展开等待、参考观测、esc_fast cleanup 等，且只测有限安全任务；不等于 Skydive 式连续视频实时控制，不把 task_seconds 与 active_ms 混用；M275/M277/M279 诊断活跃 19.87/22.27/30.74ms 不构成稳定 1/100 主张（系列 M264–M268 仍为活跃步未稳定复现）。
8. **不主张**动作中断/恢复已成立：M281 仅 2/3 完成（前两个 trial Esc ~102.7ms 恢复，trial3 对话框未检出→中止，restored 2/3），M283 5 稳定任务重试 3/5（前 3 个 Esc ~101.7ms 恢复，trial4/5 对话框 4s 未检出→失败，restored 5/5）；中断机制在已检出的对话框上可 ~102ms 恢复，但两次试点均未达 5/5，且只测单次 Esc、不测点击中途竞态/多指令/键盘输入；中断恢复仍为未闭合缺口。

---

## 5. 复现入口（按线）

- 数据：`artifacts/computer_use_inloop/fanout_v2/20261217_004010/`（`demo.json`、`shots/`、`shots_1536/`、`v2_manifest.json`）；旧 fanout `artifacts/computer_use_inloop/fanout/20261216_214101/`（仅文本/几何可用，黑图不可视觉评测）。
- 8B/教师：`experiments/computer_use/m223_fanout_v2_8b.py`（8B 同集 1536）、`m226_8b_semantic_teacher.py` + `m226_teacher_server.py`（hard 教师）。
- 策略：`m220_paraphrase_policy.py`（M220 配方/训练）、`m241_optimize_observer.py`（优化观测）、`m236_dialog_scoped_close.py`（对话框窗口作用域 UIA 帮助）、`m242_fast_live_loop.py`（优化观测 3 步闭环）、`m259_menuitem_only_loop.py`（MenuItem-only UIA+bridge 观测闭环）、`m261_bridgefree_loop.py`（无 bridge UIA MenuItem 观测闭环）、`m263_dialog_buttononly_loop.py`/`m264_buttononly_fixed_closure.py`（step3 Button-only 观测与修正 dialog_h 关闭判据）、`m266_replication_loop.py`（M264 协议 3× 重复）、`m268_cached_menubar_loop.py`（step1 菜单栏候选缓存重复）、`m270_generalize_new_tasks.py`/`m271_localized_close_4tasks.py`（新任务泛化与本地化关闭按钮发现）、`m273_event_wait_loop.py`/`m275_event_wait_localized_close_4tasks.py`/`m277_replicate_m275_12episodes.py`/`m279_unified_9tasks.py`/`m281_interruption_recovery.py`/`m283_interruption_retry_5stable.py`（事件驱动等待、组合泛化、3× 重复、统一 9 任务与中断试点/重试）、`m244_checkable_temporal_toggle.py`/`m245_checkable_actions.py`/`m246_checkable_sequences.py`（checkable 状态）、`m247_notepad_pilot.py`/`m248_notepad_fresh_process.py`/`m250_notepad_menu_sequence.py`/`m251_notepad_new_tab.py`/`m253_notepad_close_tab.py`/`m255_notepad_dialog.py`/`m256_notepad_dialog_probe.py`/`m257_notepad_dialog_restore.py`（跨应用 Notepad）。
- 结果/判据：M217–M283 各 `results/paper/MXXX_PREREG.md` 与 `results/computer_use/MXXX_RESULTS.md`；机器可读 JSON 同目录 `mXXX_*.json`；状态源 `results/paper/AUTONOMY_STATE.json`。

---

## 6. 当前主要 blockers / 下一步候选

- **语义自然语言（M225–M228）**：当前 7,745 参数词面/角色/几何 features + 教师改写/GPT2 编码器均未解低词面重叠 hard paraphrase；如需继续需更强语义编码/更大教师数据或任务重定义（当前按 §5 已暂停该配置重复）。
- **成本 1/100 vs screenshot-only（活跃步口径）**：M259 90.99ms（28.11×）→ M261 30.26ms（84.52×）→ M264 单次 25.25ms（101.29×，边缘）→ M266 重复 26.91ms（95.04×，partial）→ M268 step1 缓存后 28.15ms（90.85×，partial；step1 0.95ms 但 step2/3 主导）→ M271 4 新任务本地化关闭发现后单次 25.31ms（101.05×，边缘）；**系列结论：1/100 活跃步未稳定复现，可靠成立约 90–101× vs 8B screenshot-only 与 2,982–3,317× vs candidate teacher；不再微调同配置**；活跃步不含固定等待/点击/参考/清理/缓存构建（task_seconds ~10.2–10.4s 含 settle），输入不对称 caveat 仍在；下一步候选：动作中断/纠正或省略固定等待的端到端墙钟（另立 prereg）。
- **端到端墙钟（M273/M275/M277/M279）**：事件轮询替代固定等待把同 5 任务 `task_seconds` 中位从 ~10.1–10.4s 降到 **7.32s**（M273，5/5 strong）；4 新任务组合本地化关闭发现 + 事件轮询 M275 6.70s、**M277 3× 重复 12/12 strong、36/36 覆盖、0 fallback/helper、task_seconds 中位 6.68s（逐 repeat 6.71/6.66/6.67）稳定复现 ~-34%**；**M279 统一 9 任务（原 5 + 新 4）9/9 strong、覆盖 27/27、0 fallback/helper、task_seconds 中位 7.12s（6.95–7.90）、关闭按钮 6×取消 + 3×关闭**；剩余固定成本含菜单展开 0.75s、参考观测、esc_fast cleanup；下一步候选 M281 动作中断/恢复试点（对话框打开后注入 Esc 中断并验证恢复）；不宣称端到端实时性。
- **新任务泛化（M270/M271）**：M270 固定 `取消` 模板在 5 个新任务 fail 1/5（3 对话框仅 `关闭`、Plugins 弹出外部 `Fetching repositories` 瞬态）；M271 在 4 个稳定新任务加入本地化关闭发现 `{取消,关闭}`（优先取消）后 4/4 strong、覆盖 12/12、0 fallback/helper；M279 统一 9 任务（原 5 + 新 4）9/9 strong、覆盖 27/27；限 `{取消,关闭}` 且排除 Plugins 瞬态，不主张任意按钮词表/任意任务。
- **动作中断/恢复（M281/M283）**：M281 fail/aborted（n=3）trial1/2 Esc ~102.7ms 恢复、trial3 Interface Customization 无新窗 4.08s + dd_end=1 中止；M283 5 稳定任务重试 fail 3/5（trial1–3 Esc 101.7ms 恢复、restored；trial4/5 Raster Calculator/Snapping Options 策略点击后 4s 无新窗，restored 5/5、覆盖 10/10、0 fallback/错误点击）；环境差异：QGIS 最大化 base_pool 290/dd1；中断恢复未成立（非 5/5）；下一步候选 M285 重启 QGIS 清状态+双检测（visible+UIA）后第 3 次复测，仍失败则按 §5 停止该路线；不重训 Florence。
- **跨应用/状态验证稳健性**：M248 Notepad 单菜单 6/6、M250 顺序 6 菜单 6/6、M251 `新建标签页` 3/3 strong 已完成；M253 `关闭选项卡` 恢复 0/3 fail（会话标签累积 4→7，已停该配置）；M257 `文件→页面设置` 主窗内嵌对话框→Esc 恢复 **3/3 strong**（仅打开/取消、无状态改变）；不再重复 Notepad close-tab 配置；不再重训 Florence。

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
