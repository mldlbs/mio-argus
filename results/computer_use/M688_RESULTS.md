# M688 结果：crop v6 更大容量（583,856 参数）+ 更强增强 **688-ok（holdout 下降：8.41% vs M687 12.61%）**——train sanity 895/1200=0.746（M687 0.756 持平）；更强增强/更大容量未带来泛化提升；40 epochs、567.3s、0 采集

> 日期：2026-12-28（M687 197k 参数+温和增强突破 plateau：holdout 12.61%，train 75.6%；本步测试更大容量+更强增强）　预注册：`M688_PREREG.md`（688-ok = 训练+评估+JSON/MD+check_status_numbers）
> 成本：**1 次训练**（train 567.3s=9.46min；总 576.7s）；0 采集；**583,856 参数**（<10⁸）；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m688_crop_v6.pt`（gitignored）。

## 1. 设置（`experiments/computer_use/m688_crop_v6_capacity_aug.py` → `results/computer_use/m688_crop_v6.json`）
- 数据同 M687：合并 77 截图 / 1876 train_apps / 111 holdout SumatraPDF 匹配标注（vocab80 过滤捷径）。
- 模型 `GuiGroundV6`：3→48 s2(k5)→96 s2→128 s1→160 s1→160 s1 + per-word 80 通道头，**583,856 参数**（M687 197,360）。
- 更强增强：尺度抖动 0.85–1.15、旋转 ±3°（p=0.3，GPU affine grid_sample + GT 中心同步旋转）、亮度/对比 0.7–1.3、噪声 σ=0.03、3×3 模糊 p=0.3、随机量化 p=0.2；40 epochs、每 epoch 最多 1400 标注、batch32、lr1e-3、seed0；BCE 0.21345(ep1)→0.02628(ep40)。

## 2. 结果
| 评估 | M688 crop v6 | M687 crop v5 |
|---|---:|---:|
| **holdout SumatraPDF 裁剪（333）** | **28/333 = 0.0841**（随机 0.019662，4.28×；**下降 −33% 相对**） | 42/333=0.1261（6.41×） |
| 命中词（holdout） | 名称12/修改日期5/打开4/帮助3/大小3/图库1 | 打开16/修改日期13/名称7/帮助3/类型2/大小1 |
| **train sanity（1200）** | **895/1200 = 0.7458**（随机 0.01158；Calc 257/360=0.714、Writer 527/675=0.781、VLC 111/162=0.685） | 907/1200=0.7558 |
- 结论：更大容量（3×参数）与更强增强（±3° 旋转/更宽尺度/量化）**没有提升泛化，holdout 反而从 12.61% 降至 8.41%**，train 持平 74.6%；说明 M687 配置（197k 参数 + 0.9–1.1 尺度 + 亮度/对比/噪声/模糊）已处局部最优，继续加容量/激进增强会伤害泛化（旋转/大尺度抖动引入与真实截图分布不一致或标签近似噪声；更大模型在 77 截图/1876 标注上过拟合）。
- 诚实边界：holdout 仅 SumatraPDF 单应用 111 标注（333 裁剪）；绝对命中仍低；crop 评估非全屏定位；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M689）
- 回到 M687 最优配置（197,360 参数 + 温和增强）但换**集成/测试时增强**杠杆：训练 M687-config seed1（1 次训练 ~4.3min，0 采集），评估 seed0 / seed1 / 2-seed 热图平均集成 + 简单 TTA（原裁剪 + 两尺度 0.95/1.05 热图平均）在 holdout SumatraPDF 与 train sanity 的效果；若集成/TTA 提升 holdout，记录并保存；否则记录负边界并转回数据/全屏滑窗。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M688：crop v6 更大容量+更强增强 **688-ok（holdout 下降）**（583,856 参数 40ep 567.3s；holdout SumatraPDF 28/333=0.0841 vs M687 42/333=0.1261；train 895/1200=0.746；1 训练 0 采集 576.7s） |
