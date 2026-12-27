# M667 预注册（窗口内独立教师探针：Qwen3-VL-8B-Instruct 4-bit 零样本坐标提取是否具备该任务价值；0 采集/0 训练）

> 日期：2026-12-28 00:xx（本地 00:00–07:00 用户授权窗口，限制全开；本步为独立可选教师探针，不把蒸馏列为必经；0 采集；GIMP 仅评估）
> 背景：M665 最终边界后剩余选项含 Qwen3-VL-8B 4-bit 教师（未测此任务）。用户明确：应先证明教师输出提供有效信息，否则不做蒸馏。本步用本地缓存 Qwen3-VL-8B-Instruct（4-bit NF4，6.75GB，RTX3060 12GB；每图生成 ~1.7s）做**零样本单图中心坐标提取探针**：
> - `experiments/computer_use/m667_qwen3vl_teacher_probe.py`（system python；transformers 5.15.1 + bitsandbytes 0.50.2；离线缓存）：
>   - 样本：GIMP seed60 20 任务 pre_png + target_template_png（40 图；eval-only）；合成 M658 base 前 20 对（40 图，解析中心真值）；共 80 图；
>   - 提示词固定：要求输出最饱和彩色对象中心的水平 x 像素（0–392），仅一个数字；解析第一个整数；失败记为 None；
>   - 评估：单图中心误差（vs GIMP 冻结 M550 中心 / 合成解析中心）px 中位/均值/max；对 20 对任务计算 d_pred=(x_tgt−x_cur)/392 的位移误差 px/键当量/≤1 键率，对照 M550 质心差、template_match（M658）与 five_12345（0.263–0.374 px）；
>   - **判定 667-ok = 80 图探针完成 + 中心/位移指标 JSON/MD + check_status_numbers 通过**；0 采集/0 训练；GIMP 留出仅评估；**结论规则**：若零样本中心误差过大（如位移 MAE >1 px 或 ≤1 键率接近 0）→ 记录 Qwen3-VL-8B 零样本教师路线不可行并关闭（不再做蒸馏）；若意外有效（位移 ≤0.15 px 且 ≤1 键 ≥0.70）→ 记录并预注册后续教师/蒸馏验证。

## 1. 判定（锁定）
- **667-ok**：探针评估完成 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：加载/推理失败。

## 2. 边界
- 独立教师探针（0 训练/0 采集）；GIMP 仅评估不调参；不宣称 H' 已解。
