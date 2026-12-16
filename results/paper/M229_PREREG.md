# M229 预注册：M224 两步闭环验证瓶颈跟进（同 7 个安全任务；对话框等待 2.5s + enabled 诊断）

> 日期：2026-12-17（今日训练预算 1.6/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5 训练分钟；live ≤30 分钟）
> 背景：`M224` 同一 7 个安全菜单→对话框两步任务：选择 14/14 全对、step1 菜单打开 7/7、恢复 7/7，但 step2 对话框打开验证仅 5/7（Project→Properties…、Settings→Custom Projections… 点选正确但 1.1s 后未见新顶层窗口）⇒ partial 5/7。按 §5 任务重定义/多步深化：先确认这 2 个失败是**懒加载对话框 >1.1s** 还是**目标控件 disabled/no-op**，用 2.5s 等待 + 候选 `enabled` 标志重测同一套 7 个安全任务。
> `moves:` M5 多步闭环深化 + 任务重定义：验证 M224 选择/恢复已全对下的验证时序/enabled 状态，决定两步任务是否可达 strong 或需把主任务重定义为可验证单步/菜单打开任务。
> `expected_delta:` 同 7 个任务原始完整 2 步闭环从 M224 **5/7=71.4%** 提升到 **≥6/7=85.7%（strong）**；5/7 partial；≤4/7 fail；恢复必须 100%；记录 step2 目标候选 `enabled` 标志与 2.5s 后窗口标题，分类之前 2 个失败（Properties…/Custom Projections…）是 lazy dialog 还是 disabled/no-op。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（旧 68+fanout 175，不接触 live 标签）；仅 7 个安全白名单任务，点选后 2.5s 等窗口并关闭恢复；若仍 ≤2/7 或恢复失败记 blocker；若 3–5/7 记录边界并按 §5 把主任务重定义为已验证的单步/菜单打开任务（不重复同配置、不重训 Florence）。

## 1. 设置（锁定）

- 同一 7 个安全任务（同 M224）：
  1. Project → Properties…
  2. Project → Snapping Options…
  3. Settings → Custom Projections…
  4. Settings → Keyboard Shortcuts…
  5. Settings → Interface Customization…
  6. Settings → Options…
  7. Raster → Raster Calculator…
- 策略：M220 确定性重训 7,745 参数 ranker（旧 `cand_manifest` 68 可召回 + fanout 175，4 变体=972，54 维特征，hidden64，seed20261216，CPU ~30s）；每步 live `qgis_observation`+dedupe 候选池重新观察；
- Step1：指令 `Click the '<menu>' menuitem`；白名单菜单栏名 + 中心 y≤60 才点击；0.75s 后 UIA y>50 MenuItem 数增加 ⇒ 菜单打开；菜单保持打开；
- Step2：立即重新取候选池；指令 `Click the '<item>' menuitem`；白名单菜单项 + 中心 y>45 才点击；**记录所有候选池中 clean_text==item 的候选的 enabled 标志与 rect，以及 top-1 的 enabled 标志**；点击后等待 **2.5s**（由 M224 的 1.1s 提升），可见新顶层窗口（≥40×30 非 tooltip）⇒ 对话框打开；记录窗口标题；
- 关闭：对每个新窗口 WM_CLOSE（必要时 Esc/bridge close_dialogs），Esc 收菜单，验证无残留新窗口、y>50 MenuItem 数回 baseline、bridge ping ok ⇒ restored；
- 完整 2 步成功 = step1 选择正确 & 安全 & 菜单打开 & step2 选择正确 & 安全 & 对话框打开 & restored；若恢复失败立即停止后续任务；**不因 enabled=false 临时换任务（照常点击/记录）**。

## 2. 判据（锁定）

| 原始 7 任务完整 2-step 成功 | 判定 |
|---|---|
| **≥6/7（≥85.7%）** | strong |
| **5/7（71.4%）** | partial |
| **≤4/7** | fail（≤2/7 记 blocker） |

- 恢复必须 100%（7/7），否则 fail/blocker 并中止；
- 另报告：step2 top-1 文本正确数、enabled 标志、对话框打开数、新窗口标题；对 M224 两个失败项单独分类（若 2.5s 后窗口出现 ⇒ lazy dialog/timing；若 enabled=false 或仍无窗口 ⇒ disabled/no-op 环境项，非选择能力失败）；
- 0 采集、0 新数据、0 Florence 重训；live 标签不进入训练；小 ranker 确定性重训计 0.5 分钟。

## 3. 边界

- 同一 7 任务与 M224 完全一致（允许与 M224 历史结果对照，但本步是预注册的时序/诊断重测，不是事后调参选例）；单 QGIS/3 菜单/2-step；
- 若把任务重定义为单步/菜单打开，须在结果/状态单独写清新口径，不混用旧指标；不外推跨软件。
