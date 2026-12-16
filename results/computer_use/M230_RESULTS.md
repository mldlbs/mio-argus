# M230 结果：新菜单/新任务两步闭环 **4/7 = 57.1%（fail）**；3 个失败全是 step1 top-1 落在**非菜单栏候选**（安全闸未点击）

> 日期：2026-12-17　预注册：`M230_PREREG.md`（新 7 安全任务，M229 协议 2.5s 等待 + enabled；strong ≥6/7、partial 5/7、fail ≤4/7）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **32.3 秒**（0.5 训练分钟）；live 7 任务脚本 **2.09 分钟**；今日训练预算 **2.6/600 分钟**、采集 **1/2**。

---

## 1. 结果（7 个新安全菜单→对话框任务，live 235 候选池，2.5s 等待）

| 指标 | 结果 |
|---|---:|
| 完整 2 步闭环成功 | **4/7 = 57.14%（fail）** |
| Step1 菜单选择正确 | 5/7 |
| Step1 菜单打开验证 | 4/7 |
| Step2 菜单项选择正确 | 4/7 |
| Step2 对话框打开验证 | 4/7 |
| 安全恢复 | **7/7 = 100%** |

**成功 4（完整两步+对话框+恢复）**：
- Plugins → Manage and Install Plugins… → 新窗口 `Fetching repositories`（537×371）
- Layer → Embed Layers and Groups… → `Select Layers and Groups to Embed`（416×339）
- Layer → Georeferencer… → `Georeferencer`（888×660）
- Raster → Align Rasters… → `Raster tools - Align rasters`（704×562）

**失败 3——全是 step1 top-1 正确文本但落在非菜单栏候选，被安全闸拦截未点击**：
- **Mesh → Mesh Calculator…**：step1 top1=`Mesh` 但 rect `[2283,386,276,19]`，click center `(2421.0,395.5)`（y=395.5 > 60，非 menubar）→ `safe_menubar=false`，未点击；
- **Processing → Model Designer…**：step1 top1=`Processing Toolbox`（rect `[4524,223,298,1241]`，x=4524 甚至在屏幕外），`selected_correct=false`、`safe_menubar=false` → 未点击；lexical2 top1=`Processing`（正确）；
- **Processing → History…**：同上，top1=`Processing Toolbox` offscreen → 未点击；
- 7/7 restored；会话结束 bridge ping ok、`close_dialogs closed=0`、QGIS 状态未变（0 次失败点击）。

## 2. 判定与边界

- 预注册判定：**4/7 = 57.1% = fail**（未达 5/7 partial / 6/7 strong）；恢复 7/7 通过；
- **失败归因清晰**：不是点击后对话框没开，而是 step1 在完整 235 候选池里被**同名/近似非菜单栏候选**（面板中的 `Mesh` 条目、offscreen 的 `Processing Toolbox` 大面板）挤到 top-1，随后被 menubar 安全闸拦截；策略本身没有点击错误；
- 成功 4 显示新菜单（Plugins/Layer/Raster）两步闭环+恢复可靠；Plugins 对话框标题是 `Fetching repositories`（插件管理窗口加载状态），已安全关闭；
- M229 的 7/7 在同一协议下成功，M230 的差异集中在 **step1 未限制候选到菜单栏几何区域**；任务仍是精确可访问名模板，非 hard NL；单 QGIS/5 菜单/7 任务；0 采集、未重训 Florence。

## 3. 下一步（`M231`，接口先验修复 + 重验）

- 预注册：step1 指令明确是菜单栏 `Click the '<menu>' menuitem`，因此在 step1 只对**菜单位置候选**排序——live 候选中筛选中心在屏幕内（0≤x<2560, 0≤y<60）且几何在 menubar 区域的候选（环境反馈的接口先验：菜单栏是屏幕顶部条），再让同一 M220 ranker/lexical2 选择；step2 不变（仍 2.5s 等待、白名单、关闭恢复）；
- 同 7 个 M230 新任务重测（**这是方法改动：候选区域过滤，而非原配置重复**）；预期修复 Mesh/Processing 3 例（若 menubar 中对应名字存在），目标 **≥6/7 strong**；同时报告筛选后候选数、top1、enabled、对话框标题、恢复；
- 0 采集，live ≤30 分钟，确定性 M220 配方重训 0.5 分钟；若仍 ≤2/7 或恢复失败记 blocker；3–5/7 记录边界并按 §5 再评估任务定义；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M230 新 7 任务两步闭环 4/7=57.1% fail（恢复 7/7）；3 失败均为 step1 top1 非 menubar 候选（Mesh 面板项 y395、Processing Toolbox offscreen x4524）被安全闸拦截；下一步 M231 加 menubar 区域候选过滤后重测同 7 任务 |
