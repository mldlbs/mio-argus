# M676 结果：非画布通用 GUI screenshot-only 数据集 + Qwen3-VL-8B 零样本定位基线 **676-ok**——13 截图/890 UIA 自动标注框（5 应用，Explorer UIA 0 控件）；Qwen3-VL-8B 4-bit 零样本点击 grounding **0/40**（解析失败 0，中位 1.45s/条，输入 800×450 下采样）；0 训练

> 日期：2026-12-28（用户要求通用 GUI 不止画布/记事本；M672–M675 的 live 用 7,745 参数 UIA 排序器；本步迈出 screenshot-only 通用 GUI 第一步：多应用截图+UIA 自动框数据集 + 本地 8B 视觉点击定位基线）　预注册：`M676_PREREG.md`（676-ok = dataset + stats + 40 条 Qwen 基线 + MD + check_status_numbers）
> 成本：**0 训练**；最终 run elapsed 197.7s（含捕获+Qwen 加载 27.5s+40 条推理）；输入截图 2560×1440 保存于 `artifacts/computer_use/m5v/noncanvas_ground/m676_screens/`（gitignored）。

## 1. 数据集（`experiments/computer_use/m676_grounding_dataset.py` → `results/computer_use/m676_grounding_dataset.json`）
- 安全静态/菜单/对话框状态捕获（打开菜单后 Esc、对话框取消/Esc；仅杀自启进程；Explorer 仅 WM_CLOSE 新窗口；无状态变更）：
  - **13 张 2560×1440 截图，890 个 UIA 自动标注控件框**（非空文本+启用+屏幕内 rect）；
  - 截图分布：Notepad++ 2（main/File menu）、VLC 4（main/tools menu/preferences dialog/open dialog）、LibreOffice Writer 3（main/File menu/SaveAs dialog）、LibreOffice Calc 1（main）、SumatraPDF 2（main/open dialog）、Explorer 1（main）；
  - 标注分布：LibreOffice Writer 332、VLC 235、SumatraPDF 177、LibreOffice Calc 89、Notepad++ 57、Explorer **0**（该窗口捕获时 UIA 未返回控件，仅截图——记录为采集缺口）；
  - 控件类型：Button 246、Edit 242、MenuItem 141、ListItem 106、SplitButton 71、TreeItem 28、CheckBox 26、ComboBox 20、TabItem 6、RadioButton 4；
  - 预注册划分：train_apps = {LibreOffice Writer/Calc, Notepad++, VLC}（637 标注）；holdout_apps = {SumatraPDF, Explorer}（177 标注；Explorer 0）。
- 说明：初始 attempt 用 2560×1440 全分辨率跑 Qwen 超过单次 ≤90 分钟上限被终止（无结果），改为 800×450 输入并把预测坐标 ×3.2 映射回 2560×1440 与 GT 框比对（仪器修正，记录在案）。

## 2. Qwen3-VL-8B-Instruct 4-bit 零样本点击定位基线（40 条确定性采样指令）
- 模型：本地缓存 Qwen3-VL-8B-Instruct 4-bit NF4（**8B，不是 10¹⁰**），加载 27.5s；输入截图 resize 800×450；prompt `"Click the '<text>' <role>. The screenshot is 800x450 pixels. Reply with only the pixel coordinates x,y."`；解析前两个整数 ×3.2 映射回屏幕，命中 = 落在 GT 控件 rect 内。
- 结果：**hit 0/40（0.0%）**；解析失败 0/40；生成中位 **1.45s/条**；按 app：Writer 0/11、VLC 0/14、Notepad++ 0/7、SumatraPDF 0/5、Calc 0/3（输出坐标多为 [104,119] 等图片尺度粗值，映射后远离 2560×1440 桌面控件框；输入下采样也限制细小中文控件文本辨识）。
- **诚实边界**：8B 非 10¹⁰；基线输入下采样 + 40 条小样本；数据集仅 13 截图/5 应用有标注（Explorer UIA 0）；零样本 8B 在该桌面 screenshot-only 控件定位上不可用——说明需要专门训练的小型/合成增强视觉定位策略，而不是直接套用通用 VLM 零样本。

## 3. 下一步（M677）
- 构建**程序化非画布 GUI 合成渲染器**（随机窗口/菜单/对话框/按钮/输入框/复选/列表/工具栏/中英文标签/布局/颜色/字号，自动精确框标注），生成数千张带标签截图并与 13 张真实截图混合；训练 ≤10⁸ screenshot-only 控件定位模型（紧凑 CNN/文本条件回归或热图），在真实应用 held-out 标注与合成 holdout 上评 top1-in-box 命中率；0 采集（离线合成）/训练在预算内。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M676：非画布 screenshot-only 数据集 **676-ok**（13 截图/890 UIA 标注/5 应用有标注；Explorer UIA 0；Qwen3-VL-8B 4-bit 零样本 0/40，800×450 下采样，1.45s/条；全分辨率首跑超 90min 被终止；0 训练 197.7s） |
