# M231 预注册：step1 **menubar 区域候选过滤**（环境几何先验）后重测同 7 个新安全两步任务

> 日期：2026-12-17（今日训练预算 2.6/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5 训练分钟；live ≤30 分钟）
> 背景：`M230` 新 7 任务两步闭环 4/7=57.1% fail；3 个失败全是 **step1 top-1 落在非菜单栏候选**被安全闸拦截未点击：`Mesh` 选到面板项 rect `[2283,386,276,19]`（y=395.5）；`Processing` 两次选到 `Processing Toolbox` offscreen rect `[4524,223,298,1241]`（x=4524），而 lexical2 选 `Processing` 是对的。M239/M229 旧任务 7/7 strong。本步是**方法改动**（不是原配置重复）：step1 指令明确针对菜单栏 `menuitem`，因此利用环境几何先验——**step1 候选先过滤到菜单栏区域（中心在屏幕内且 y<60）**再排序；step2 不变（完整扩展池、2.5s 等待、白名单、关闭恢复）。
> `moves:` M5 多步闭环泛化：用环境接口先验（菜单栏是屏幕顶部条）消除非菜单栏同名/相近候选歧义，检验同 7 个新菜单/新任务是否可达强通过。
> `expected_delta:` 同 7 个 M230 新任务完整两步闭环从 **4/7=57.1% fail → ≥6/7=85.7% strong**（5/7 partial，≤4/7 fail）；恢复必须 100%；报告 step1 过滤前后候选数（235→约 13）、过滤后 top1/rect、enabled、对话框标题与恢复；lexical2 过滤前后对照。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；仅白名单 7 安全任务；确定性复用 M220 配方（不接触 live 标签）；点击后 2.5s 等窗口并关闭恢复；若仍 ≤2/7 或恢复失败记 blocker；3–5/7 记录边界并按 §5 重评估任务定义（不重复同配置）；不重训 Florence。

## 1. 设置（锁定）

- 同 M230 的 7 个新安全任务：
  1. Plugins → Manage and Install Plugins…
  2. Layer → Embed Layers and Groups…
  3. Layer → Georeferencer…
  4. Raster → Align Rasters…
  5. Mesh → Mesh Calculator…
  6. Processing → Model Designer…
  7. Processing → History…
- 策略：M220 确定性重训 7,745 参数 ranker（旧 68 可召回+fanout 175，4 变体=972，54 维，hidden64，seed20261216，CPU ~30s；0 live 标签）；
- **Step1 新过滤**：在 live 候选池（~235）中先只保留中心点满足 `0 ≤ x_center < 2560` 且 `0 ≤ y_center < 60` 的候选（菜单栏区域），记录 `n_before/n_filtered` 与保留候选文本；在过滤后的候选池上用同一 ranker/lexical2 对 `Click the '<menu>' menuitem` 排序；安全闸保持：top1 文本在 13 menubar 白名单且中心 y≤60；
- 点击后 0.75s 验证 y>50 MenuItem 数增加 ⇒ 菜单打开；保持打开；
- Step2 不变：完整 live 扩展候选池（菜单打开后），指令 `Click the '<item>' menuitem`；白名单 7 项且中心 y>45；记录目标候选 enabled 标志；点击后等待 **2.5s**，出现新可见顶层窗口（≥40×30 非 tooltip）⇒ dialog_opened；记录标题/尺寸/class；
- 关闭 WM_CLOSE + Esc/close_dialogs；验证无残留新窗口、dropdown 回 baseline、bridge ping ok ⇒ restored；恢复失败立即停止；
- 完整 2 步成功 = step1 选择正确 & safe & 菜单打开 & step2 选择正确 & safe & 对话框打开 & restored；0 错误点击。

## 2. 判据（锁定）

| 同 7 新任务完整 2-step 成功 | 判定 |
|---|---|
| **≥6/7（≥85.7%）** | strong（menubar 先验下新菜单/任务两步闭环泛化成立） |
| **5/7（71.4%）** | partial |
| **≤4/7** | fail（≤2/7 记 blocker） |

- 恢复必须 100%（7/7），否则 fail/blocker 并中止；报告 step1 过滤前后候选数与选择、step2 选择/对话框/新窗口标题/enabled/恢复；0 采集、未重训 Florence；不外推跨软件/hard NL。

## 3. 边界

- 任务同 M230（7 任务/5 新菜单）；只是 step1 加菜单栏区域环境几何先验；仍是 QGIS 单应用/精确可访问名模板/安全打开-关闭对话框；
- 若某目标菜单在过滤后候选池缺失则按实记录（不临时换任务）；与 M230 4/7 对照；不重训 Florence。
