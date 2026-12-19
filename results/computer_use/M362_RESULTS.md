# M362 结果：像素策略 v6（扩容 655k CNN + 全部 11 真实中心 317 样本）离线 **fail_no_signal**——canonical 极佳（log MAE 0.0054）但留出 E4 退化（0.1279；hit±2 0.60）

> 日期：2026-12-20　预注册：`M362_PREREG.md`（strong-offline = canonical log MAE ≤0.10 且 E4 log MAE ≤0.02 且 E4 log 头 hit±2 ≥0.90；partial = E4 log MAE ≤0.05 或 hit±2 ≥0.76；fail 其他）
> 成本：**0 采集、训练 1.0 分钟**（GPU 15.64s / 总 ~32s）；今日训练预算 **3.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（训练 317 样本 = canonical 42 步 + E1–E3 75 + E5–E12 200；**留出仅整个 extent E4**；模型 v6 655,376 参数 5 conv 32-64-128-128 + GroupNorm + FC128；200 epochs cosine；无合成增广）

| 验证集 | log-scale MAE | log 头 dose MAE / hit±2 | 分类头 dose hit±2 |
|---|---:|---|---:|
| Canonical val（12 步） | **0.00544** | 0.167 / **1.0** | 0.75 |
| **留出 E4**（5 图×5=25 组合） | **0.12785**（v5 0.06136） | 3.72 / **0.60**（v5 0.76） | 0.72 |

- **预注册判定 fail_no_signal**：canonical 精度极高（log MAE 0.0054、hit±2 1.0），但留出 E4 从 v5 的 0.0614 退化到 0.1279、hit±2 从 0.76 降到 0.60。
- **解读**：扩容（128k→655k）且加入第 11 个中心 E12 后模型对训练中心过拟合（拟中心化），未改善留出视野；"更大模型 + 更多同域中心"不是跨 extent 泛化的正确杠杆。v5（小模型 127,984 参数、10 中心）目前仍是留出 E4 的最佳离线结果（0.0614 / hit 0.76），但 M361 live 仅 6/10（精度不足以多步收敛）。
- 保存 `policy_v6.pt` + `m362_pixel_policy_v6.json`；0 采集；训练计数 today train 3.0/600、runs 3、capability runs=7。

## 2. 边界

- 单留出 extent E4 离线 25 组合；0 live；0 采集；跨 extent 仍 fail；不宣称泛化成立。

## 3. 下一步（`M363`：控制变量消融——小模型 v5 架构（127,984 参数，原 epochs 120）用全部 11 中心 317 样本训练，留出 E4；0 采集）

- 假设：v6 的退化来自扩容过拟合而非数据；用与 v5 相同的小架构 + 多出的 E12 数据（317 vs 292 样本）训练 v7，直接比较 E4 log MAE/hit±2 与 canonical 精度。
- 预注册判据：**learnable-small = canonical log MAE ≤0.10 且 E4 log MAE ≤0.05 且 E4 log 头 hit±2 ≥0.80（优于 v5 0.0614/0.76）；partial = E4 log MAE ≤0.0614 或 hit±2 ≥0.76；fail 其他**；0 采集、1.0 训练分钟；保存 `policy_v7.pt`+JSON。
- 若仍未达 ≤0.02 精度（live 收敛所需），按 §5 换路：不再单纯堆数据/扩容，转向跨 extent 尺度估计的检索/回归混合方案（如按近邻真实截图的 log-scale 先验 + 在线残差反馈），或等次日采集额度补更多独立中心后做 leave-one-extent-out 交叉验证选配。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M362：v6 扩容 655k 参数 + 11 中心 317 样本离线 fail_no_signal（canonical 0.0054/hit 1.0；留出 E4 退化 0.1279/hit 0.60 vs v5 0.0614/0.76）；训练 15.64s 计 1.0 分钟、0 采集；下一步 M363 小架构控制变量 v7（全部 11 中心、留出 E4） |
