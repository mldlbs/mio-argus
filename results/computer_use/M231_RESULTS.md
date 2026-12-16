# M231 结果：step1 menubar 区域过滤后同 7 新任务两步闭环 **7/7 = 100%（strong）**；M230 三失败全部修复

> 日期：2026-12-17　预注册：`M231_PREREG.md`（同 M230 7 新任务；step1 过滤到 menubar 区域 y<60；strong ≥6/7、partial 5/7、fail ≤4/7）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **31.8 秒**（0.5 训练分钟）；live 7 任务脚本 **2.45 分钟**；今日训练预算 **3.1/600 分钟**、采集 **1/2**。

---

## 1. 结果（7 个新安全菜单→对话框任务；step1 menubar 过滤；2.5s 等待）

| 指标 | M230（无 step1 过滤） | **M231（menubar 区域过滤）** |
|---|---:|---:|
| 完整 2 步闭环成功 | 4/7 = 57.1%（fail） | **7/7 = 100%（strong）** |
| Step1 菜单选择正确 | 5/7 | **7/7** |
| Step1 菜单打开验证 | 4/7 | **7/7** |
| Step2 菜单项选择正确 | 4/7 | **7/7** |
| Step2 对话框打开验证 | 4/7 | **7/7** |
| 安全恢复 | 7/7 | **7/7** |

- 7/7 全部完整两步 + 对话框验证 + 恢复成功（新窗口标题）：
  1. Plugins → Manage and Install Plugins… → `Fetching repositories`
  2. Layer → Embed Layers and Groups… → `Select Layers and Groups to Embed`
  3. Layer → Georeferencer… → `Georeferencer`
  4. Raster → Align Rasters… → `Raster tools - Align rasters`
  5. **Mesh → Mesh Calculator… → `Mesh Calculator`**（M230 失败；过滤后 top1=`Mesh` menubar）
  6. **Processing → Model Designer… → `Model Designer: model`**（M230 失败；过滤后 top1=`Processing` menubar）
  7. **Processing → History… → `Processing History`**（M230 失败；过滤后 top1=`Processing` menubar）
- step1 过滤前 live 池 235，过滤到 menubar 区域后候选仅屏幕顶部条（约 13 个 menu 文本含少量顶部候选；逐任务 `n_cands_all/n_cands_menubar_filtered` 已记录在结果 JSON）；所有 step2 目标候选 top-1 enabled=True；
- 7/7 restored、bridge ping ok、`close_dialogs closed=0`、无遗留窗口/对话框；0 错误点击。

## 2. 判定与边界

- 预注册判定 **strong（7/7=100%）**；修复完全符合 M230 归因：3 个失败都是 step1 top-1 被非菜单栏同名/近似候选（Mesh 面板项 y395、Processing Toolbox offscreen x4524）挤占，menubar 区域过滤（环境几何先验）后全部恢复正确；
- 与 M229（Project/Settings/Raster 7/7）合计：**2 套独立 7 任务 = 14 个安全两步任务全成功**（同协议；不同菜单集合），支持环境反馈多步策略在新菜单/新任务上的泛化（on grounded accessible-name tasks）；
- 边界：仍是 QGIS 单应用、精确可访问名模板、安全打开-关闭对话框、2 步；非 hard NL 语义（M225-M228 blockers 记录）、非跨软件；0 采集、未重训 Florence；live 标签未入训练；单次 0.5 训练分钟已计。

## 3. 下一步（`M232`）

- 推进到 **3 步闭环（菜单→菜单项→对话框→关闭对话框）**：在 M229 已验证的对话框型任务子集（6 个：Project→Properties…、Project→Snapping Options…、Settings→Keyboard Shortcuts…、Settings→Interface Customization…、Settings→Options…、Raster→Raster Calculator…；均打开带 Cancel 按钮的设置/计算器/属性对话框）上：
  - Step1/2 同 M229（menubar 过滤 step1、2.5s 等待验证对话框打开）；
  - Step3 新观察：枚举 QGIS 进程所有可见顶层窗口（主窗 + 打开的对话框）的 UIA 控件，构建候选池；指令 `Click the 'Cancel' button`；安全闸仅允许文本 `Cancel` 的白名单按钮；点击后 1.0s 验证对话框窗口消失且主窗恢复；Esc/bridge close_dialogs 兜底；
- 预注册判据：完整 3 步闭环（menu 打开→dialog 打开→Cancel 关闭→主窗恢复）≥5/6 = strong、4/6 = partial、≤3/6 = fail；恢复 100%；0 采集、live ≤30 分钟、小重训 0.5 分钟；若 ≤1/6 或恢复失败记 blocker；不重训 Florence、不重复 hard NL。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M231：step1 menubar 区域过滤后同 7 新任务两步闭环 7/7=100% strong（选择 14/14、菜单 7/7、对话框 7/7、恢复 7/7；Mesh/Processing 3 例修复）；下一步 M232 3 步闭环含对话框 Cancel 交互 |
