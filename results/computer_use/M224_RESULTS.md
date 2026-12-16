# M224 结果：live 两步状态依赖闭环 **5/7 = 71.4%（partial）**；选择 **14/14 全对**、菜单打开 7/7、恢复 7/7；2 例点击后未检测到对话框

> 日期：2026-12-17　预注册：`M224_PREREG.md`（strong ≥6/7，partial 5/7，fail ≤4/7；恢复必须 100%）
> 成本：**0 采集**；M220 配方确定性 CPU 重训 **30.0 秒**（0.5 训练分钟）；live 7 个任务总脚本 **2.27 分钟**；今日预算训练 **0.5/600 分钟**、采集 **1/2**。

---

## 1. 结果（7 个安全 菜单→菜单项→对话框 任务）

| 指标 | 结果 |
|---|---:|
| 完整 2 步闭环成功 | **5/7 = 71.43%**（判定 **partial**） |
| Step1 菜单选择正确 | **7/7 = 100%** |
| Step1 下拉菜单打开验证 | **7/7 = 100%**（dd 0→18 / 0→5 / 0→6） |
| Step2 菜单项选择正确 | **7/7 = 100%**（在扩展后的候选池上重新观察：191→197–210 候选） |
| Step2 对话框打开验证 | **5/7 = 71.4%** |
| 安全恢复（关闭对话框+收菜单+ping） | **7/7 = 100%** |
| lexical2 Step1 选择正确（参考） | 见下/记录：Project、Settings、Raster 等基本对；模型选择 14/14 全对 |

**成功（5）**：
- Project → Snapping Options… → `Project Snapping Settings`（992×80）
- Settings → Keyboard Shortcuts… → `Keyboard Shortcuts`（401×343）
- Settings → Interface Customization… → `Interface Customization`（519×409）
- Settings → Options… → `Options — User Defined CRS`（1045×773）
- Raster → Raster Calculator… → `Raster Calculator`（947×615）

**未完成完整 2 步（2）——都是选择正确且点击后未见新顶层对话框**：
- Project → `Properties…`：step2 top1=`Properties…`（rect `[6,303,307,25]`，点击点 `(159.5,315.5)`，safe=true，clicked=true），1.1s 后 `new_windows=[]` → `dialog_opened=false`；restored=true；
- Settings → `Custom Projections…`：step2 top1=`Custom Projections…`（rect `[182,95,244,25]`，点击点 `(304,107.5)`，safe=true，clicked=true），1.1s 后 `new_windows=[]` → `dialog_opened=false`；restored=true；
- 这两例的模型选择/菜单项文本/坐标均正确（与旧 fanout 菜单项一致），但验证器未检测到对话框（可能菜单项在当前状态为禁用/无操作，或对话框懒加载/首次初始化超过 1.1s 等待；本轮未追加重试，避免事后调参/重复同配置）；会话结束 bridge ping ok、close_dialogs closed=0、屏幕恢复、无遗留窗口。

## 2. 判定与边界

- 预注册判定 **partial（5/7 = 71.4%，未达 ≥6/7 strong）**；**不是选择能力失败**：所有 14 个步骤 top-1 选择正确（menubar 7/7、menu item 7/7），且 7/7 菜单真实打开、7/7 安全恢复；瓶颈在“点选后环境状态变化验证” 5/7（2 个菜单项没观察到新窗口/或用例本身不可用）；
- 这验证了候选池在步骤间变化（191→197–210）时重新观察和选择可行；但完整任务成功受个别菜单项可用性/对话框时序影响；
- 仅 7 任务/14 步、3 个菜单（Project/Settings/Raster）、精确可访问名模板；不能外推自然语言改写或跨软件；本轮复用的 7,745 参数 ranker 是确定性重训 M220 配方（旧 68 + fanout 175，972 变体，无 live 标签），训练 30s 已计预算；
- 未重训 Florence；0 采集。

## 3. 下一步（`M225`）

- 对 M220/M224 的“自然语言鲁棒”做**更强压力测试**：同一 10 个安全对话框控件的**低词面重叠改写**（如 `Create a blank page for making a map poster` → `New Print Layout…`、`Add a throwaway drawing surface` → `New Temporary Scratch Layer…`、`Edit how layers are drawn` → `Style Manager…` 等 10 条人工 hard paraphrase），用同一 M220 策略/候选池 live 测试精确对比；同时报告 lexical2；
- 预注册判据：hard 改写 ≥50% 闭环=partial、≥70%=strong；<25%=fail/语义瓶颈 blocker（说明词面/模板策略不能做无名称重叠的自然语言映射，下一歩转语义蒸馏/更强文本编码）；0 采集、live ≤30 分钟，单次会话不重复调参；
- 若 hard 改写失败，下一步按 §5 转向语义教师蒸馏（例如用 8B 生成 grounded 改写/候选手选标签训练小模型），不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M224 live 两步状态依赖闭环 5/7=71.4% partial：step1 菜单打开 7/7、选择 14/14 全对、恢复 7/7；2 例（Properties…/Custom Projections…）点击后无新对话框验证；下一步 M225 低词面重叠 hard paraphrase 压力测试 |
