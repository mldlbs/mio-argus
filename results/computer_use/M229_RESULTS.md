# M229 结果：两步状态依赖闭环 **7/7 = 100%（strong）**；M224 2 例失败确认为 **lazy dialog >1.1s**（enabled=True，2.5s 后正常打开）

> 日期：2026-12-17　预注册：`M229_PREREG.md`（同 7 安全任务；等待从 1.1s→2.5s + enabled 诊断；strong ≥6/7、partial 5/7、fail ≤4/7）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **31.9 秒**（计 0.5 训练分钟）；live 7 任务总脚本 **2.5 分钟**；今日训练预算 **2.1/600 分钟**、采集 **1/2**。

---

## 1. 结果（7 个安全菜单→对话框两步任务，等待 2.5s，live 235 候选池）

| 指标 | M224（1.1s 等待） | **M229（2.5s 等待 + enabled 诊断）** |
|---|---:|---:|
| 完整 2 步闭环成功 | 5/7 = 71.4%（partial） | **7/7 = 100%（strong）** |
| Step1 菜单选择正确 | 7/7 | **7/7** |
| Step1 下拉打开验证 | 7/7 | **7/7** |
| Step2 菜单项选择正确 | 7/7 | **7/7** |
| Step2 对话框打开验证 | 5/7 | **7/7** |
| 安全恢复（关闭+收菜单+ping） | 7/7 | **7/7** |

- 7/7 全部完整 2 步成功：
  1. Project → Properties… → `Project Properties — CRS`
  2. Project → Snapping Options… → `Project Snapping Settings`
  3. Settings → Custom Projections… → `Options — User Defined CRS`
  4. Settings → Keyboard Shortcuts… → `Keyboard Shortcuts`
  5. Settings → Interface Customization… → `Interface Customization`
  6. Settings → Options… → `Options — User Defined CRS`
  7. Raster → Raster Calculator… → `Raster Calculator`
- **M224 两个失败项分类**（预注册诊断）：
  - `Properties…`：top-1 enabled=**True**，目标候选 enabled=True，2.5s 后打开 `Project Properties — CRS` → **lazy dialog / 首次打开超过 1.1s**；
  - `Custom Projections…`：top-1 enabled=**True**，目标候选 enabled=True，2.5s 后打开 `Options — User Defined CRS` → **lazy dialog**；
  - 两者均**不是** disabled/no-op 项，也不是选择错误；M224 partial 是验证等待过短（1.1s）的假阴性。
- 现场状态：7/7 restored（无遗留窗口、dropdown 回 0、bridge ping ok、close_dialogs closed=0）；live 候选池本轮 235（与 M228 一致，UIA 树异步内容）。

## 2. 判定与边界

- 预注册判定 **strong（7/7 = 100%）**；确认：同一 7 个安全两步任务在策略（M220 配方确定性重训 7,745 参数 ranker）下选择 14/14 正确、菜单打开 7/7、对话框打开 7/7、恢复 7/7；M224 的 2 例失败确认为 lazy dialog 时序；
- 边界：仍同一 7 任务（3 菜单 Project/Settings/Raster，2 步），精确可访问名模板；不是自然语言 hard paraphrase（M225-M228 语义路线受挫已记录 blockers）；单 QGIS/单布局；0 采集、未重训 Florence；live 标签未进入训练；
- 本轮确定性 M220 配方重训 31.9s 已计 0.5 训练分钟；结果不外推跨软件。

## 3. 下一步（`M230`）

- 多步闭环**换菜单/任务泛化**：用同一 M229 协议（2.5s 等待、安全白名单、关闭恢复、M220 配方确定性重训）在 **7 个新安全菜单→对话框任务**上测试（不再用 M229 的 3 个菜单）：
  - Plugins → Manage and Install Plugins…
  - Layer → Embed Layers and Groups…
  - Layer → Georeferencer…
  - Raster → Align Rasters…
  - Mesh → Mesh Calculator…
  - Processing → Model Designer…
  - Processing → History…
- 预注册判据：完整 2 步 ≥6/7 = strong、5/7 = partial、≤4/7 = fail；恢复 100%；同时记录 target enabled 标志；0 采集、live ≤30 分钟、小重训 0.5 分钟；若仍 ≤2/7 或恢复失败记 blocker；若部分失败按 enabled/窗口类型区分环境项与策略错误；不重复 hard NL 语义配置、不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M229：同 7 安全两步任务 2.5s 等待+enabled 诊断 → 7/7=100% strong（step1/step2 selection 14/14、菜单 7/7、对话框 7/7、恢复 7/7）；M224 两失败项均为 lazy dialog（enabled=True，2.5s 后打开）；下一步 M230 新菜单/新任务两步闭环泛化 |
