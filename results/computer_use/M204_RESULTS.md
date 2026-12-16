# M204 结果：真实 QGIS **点击-环境反馈闭环 4/4 成功**（安全 UIA 命名按钮试点，top-1 全中、零重试）

> 日期：2026-12-16　预注册：`M204_PREREG.md`（判据：可用安全任务 ≥3；闭环成功 ≥3/4 通过；bridge 2 次失败转 blocker）
> 成本：**0 新采集**；最终排序器在 68 可召回行全量拟合（<1 分钟）+ 实时试点（bridge 就绪后 33.1 秒）；今日训练预算 ~14/600 分钟

---

## 1. 实时环境

- QGIS 3.44.15 由 `D:\QGIS\bin\qgis-ltr.bat` + `qgis_bridge/_startup.py` 启动；首次尝试 **16 s bridge 就绪**，`ping` 正常；
- 主窗口 `QgisApp` 通过 pywinauto UIA 枚举到 **55 个 Button**（rect 屏幕坐标）；
- 4 个预注册安全对话框任务全部在实时 UIA 中存在（0 unavailable）：
  `Data Source Manager`、`Layout Manager…`、`New Print Layout…`、`Style Manager…`。
- 最终排序器：M203 trio 特征（54 metadata + tight ViT PCA32 + wide ViT PCA32，118 维），
  在全部 68 可召回行上拟合 PCA + listwise MLP（80 epoch），导出 `artifacts/computer_use_inloop/m204_live_ranker.pt`；
  实时候选每个任务重新取截图并算 tight/wide 裁剪 ViT CLS + metadata。

## 2. 闭环结果

| 任务（UIA 名称） | top-1 候选 | top-1 对 | 尝试次数 | 环境反馈（新可见窗口标题） | 闭环成功 | 排序耗时 |
|---|---|---|---|---|---|---|
| `Data Source Manager` | `Data Source Manager` | ✅ | **1** | `Data Source Manager — Browser` | **✅** | 1.18 s |
| `Layout Manager…` | `Layout Manager…` | ✅ | **1** | `Layout Manager` | **✅** | 0.67 s |
| `New Print Layout…` | `New Print Layout…` | ✅ | **1** | `Create print layout` | **✅** | 0.73 s |
| `Style Manager…` | `Style Manager…` | ✅ | **1** | `Style Manager` | **✅** | 0.72 s |

- **闭环任务成功 4/4 = 100%**（预注册判据 ≥3/4 = 75% 通过）；
- top-1 候选命中 4/4，全部一次点击即由环境反馈确认（新顶层窗口出现），无需 top-2/top-3 fallback；
- 每任务流程：聚焦 QGIS 主窗 → 实时截图 → UIA 候选 → 排序 → top-1 中心点击 → 1.0 s 后 EnumWindows 检测新窗口 → `WM_CLOSE` 关闭对话框 → 下一任务。

## 3. 这条证据是什么 / 不是什么（边界）

**是**：M5 的**闭环基础设施与反馈路径**在真实 QGIS 上跑通：环境枚举候选 → M202/M203 风格冻结 ViT+metadata 排序器 → 真实鼠标点击 →
环境窗口反馈确认 → 清理对话框。它证明闭环可执行，且 UIA 可命名任务上一次命中。

**不是**：
1. **不是能力上限证明**：这 4 个任务在实时 UIA 里文本与指令短语**精确同名**，metadata 特征即可轻松选中；没有同名/重复/隐藏候选（这是离线 `M201`–`M203` 的难点），
   因此 **不能** 与 8B QGIS 29.2%/可见 34.1% 或 2B active-zoom 62.5% 作比值比较；
2. 反馈只检测“是否出现新顶层窗口”，不验证打开对话框的内容是否正确（任务语义成功）；
3. 仅 4 任务、单软件、QGIS 单实例；用的是环境 UIA（非纯像素），最终排序器训练数据来自离线 manifest，实时任务 domain 略有差异；
4. 首次运行脚本在 `SetForegroundWindow` 崩溃过一次（已修：先用 `qg.set_focus()`，再兜底），QGIS 随即保持运行；第二次脚本完成 4/4。
   这属于实现修复，不是模型失败；bridge 本身一次启动成功（16s）。

## 4. 下一步（`M205`）

- 在同一实时 QGIS 上做**更难闭环**：含同名/重复文本候选、非精确文本（`确定`/颜色编辑/combobox/背景隐藏对话框）、需要多步菜单或状态变化的任务；
  验证 top-1/top-3 + 环境反馈是否真正有增益，并记录失败模式与尝试次数；
- 若难以安全自动化出这些实时状态，则转 **2B GUI-Actor active-zoom 蒸馏** 试点，对冻结 QGIS 数据训练 10⁸ 学生；
- 不再做离线视觉特征调参（`M203` stop rule）。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 真实 QGIS 点击-反馈闭环 4/4 成功（4 个安全 UIA 命名按钮任务，top-1 全中、一次点击、环境新窗口反馈确认）；明确为易任务闭环管线验证，非能力上限 |
