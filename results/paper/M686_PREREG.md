# M686 预注册（真实数据扩容第三轮 + 合并 crop v4（vocab=80，30 epochs）；1 训练 ≤90min；0 采集）

> 日期：2026-12-28（M685 数据扩容第二轮使 holdout 0.0497→0.0691、train 0.409→0.578；本步继续扩容第三轮 + crop v4 检验趋势）
> - `experiments/computer_use/m686_round3_crop_v4.py`：
>   1. **安全捕获新状态**（菜单→Esc、对话框→Cancel/Esc、无状态/文件变更；只杀自启 pids；Explorer UIA 路线已 3 次失败停止不再尝试）：
>      - LibreOffice Writer：菜单 `样式`/`表单`/`帮助` 展开态；`格式→段落` 对话框、`工具→字数统计` 对话框（若可用，捕获+取消）。
>      - LibreOffice Calc：菜单 `样式`/`工作表`/`数据`/`工具` 展开态；`插入→函数` 或 `插入→函数向导` 对话框（若可用，捕获+取消）。
>      - Notepad++：`Search→Replace...` 对话框（捕获+取消/Esc）。
>      - SumatraPDF：`缩小` 后状态、`单页视图` 切换后状态。
>      新截图+标注存 `artifacts/computer_use/m5v/noncanvas_ground/m686_screens/` 与 `results/computer_use/m686_real_dataset.json`。
>   2. **合并 crop v4**：合并 M679+M683+M685+M686 标注；词表 train_apps 高频 top **80**（同 M685 口径，过滤角落捷径标签，不用 holdout 标签）；`GuiGroundV2(vocab=80)` 55k 参数从头训练 **30 epochs**（512×288 原生随机偏移裁剪，每 epoch 最多 1400 标注，batch32 lr1e-3 pos_weight20 seed0；1 次训练 ≤90min）。
>   3. **评估**：holdout_apps SumatraPDF 全部匹配标注 ×3 裁剪 top1-in-box（含 M686 新 Sumatra 状态若匹配）+ train_apps 抽样 400×3 sanity；报告命中词/随机下界；对比 M685（holdout 23/333=6.91%，train 57.8%）。
> - **判定**：`686-ok` = 扩容 + crop v4 训练评估 + JSON/MD + check_status_numbers；0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 1. 边界
- 1 次训练 seed0 ≤90min；holdout 仅评估不调参；0 采集；安全 UI 探索；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **686-ok**：扩容 + 训练 + 评估 + JSON/MD + check_status_numbers；**partial**：缺项。
