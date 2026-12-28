# M681 预注册（扩展词表 ~100 真实高频标签 + 合成重渲染 + 原生多分辨率联合训练 GuiGround 模型；1 次训练 ≤90min；0 采集）

> 日期：2026-12-28（M680 真实信号 0.151 但为关闭按钮捷径 + 合成遗忘 0.748→0.428；根因：46 词表仅覆盖 318/2533 真实标注 + 上采样 rehearsal 尺度不匹配）
> - `experiments/computer_use/m681_expanded_vocab_multires.py`：
>   1. **扩展词表**：从 M679 train_apps 标注（Writer/Calc/Notepad++/VLC，**不使用 holdout SumatraPDF/Explorer 标签选词**）规范化文本（去 tab 快捷键/尾括号/&）统计高频标签取 top **100**；新词默认 role=button（原 46 词保留原 role）。
>   2. **合成数据重渲染**：复用 M677 渲染器并替换词表（PIL 中英文字体）；生成 2500 train / 400 holdout（512×288，按扩展词表均衡目标，短语/框精确）到 `artifacts/computer_use/m5v/synth_gui/m681/`。
>   3. **模型**：`GuiGroundV2(vocab=100)`（共享 CNN stride4 → 128×72 原生 512 特征；per-word 100 通道 1×1 热图头），从头训练（无 M678 权重，因 head 维度不同）。
>   4. **原生多分辨率联合训练**：每 epoch 随机 **600 真实 train_apps** 标注（M679 截图 resize 1024×576，GT 框 ×0.4，一屏多标注可重复）+ **600 合成 train**（原生 512×288，不缩放，GT 框原生），各自 batch32，Adam lr 1e-3、pos_weight 20、**12 epochs**、seed0；不超参搜索。
>   5. **评估**：① 合成 holdout 400（512×288 原生）top1-in-box；② 真实 holdout_apps SumatraPDF 全部可匹配扩展词表标注（1024×576 与 1280×720）top1-in-box，并**单独报告非关闭按钮命中率**（排除含 `关闭` 标签，检验是否仍依赖 M680 关闭按钮捷径）；③ 真实 train_apps 匹配标注命中（1024×576）；报告随机面积下界。
> - **判定**：`681-ok` = 训练+评估+JSON/MD+check_status_numbers；合成保持参考 ≥0.50；真实 holdout 非关闭命中 >0 为期望信号；若仍 0/捷径 → 如实记录负边界。1 次训练 ≤90min；0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 1. 边界
- 词表仅用 train_apps 标签；真实 holdout 仅评估不调参；1 次训练 seed0；0 采集；不宣称通用 GUI 已解或 10¹⁰。

## 2. 判定
- **681-ok**：训练+评估+JSON/MD+check_status_numbers；**partial**：缺项。
