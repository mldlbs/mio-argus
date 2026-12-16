# M216 预注册：**端到端微调 Florence-2-base 232M**（3426 增广真实 QGIS 行；fresh55 独立留出）

> 日期：2026-12-16（今日训练预算 39.3/600 分钟；0 采集；单次训练上限 ≤90 分钟）
> 背景：`M212` 已撤回；`M213` 真 fresh55 学生 0/55、8B 16.4%；`M214` 扩 2153 行→9.1%；`M215` 模板增广→主臂 1.8% fail，按 stop rule **硬停 frozen Florence 空间 token + pointer 架构**。
> 本步按 `M216` 换架构：**端到端微调 Florence-2-base**（不再冻结视觉/手工 pointer；正常 loc-token 生成），在真实 QGIS 3426 行（base 2153 + 通用模板副本）上训练，fresh55 完全留出。
> `expected_delta:` fresh55 rect-hit（同 M213 判据）从 0–9% 提到 **≥20%（partial）**；**≥40% 且 >8B 16.4%** 为强通过；<20% ⇒ 关 Florence 路线（记录边界，不再加 epoch/换 head）。
> `stop_rule:` 一次端到端训练（最多 4 epoch，墙钟截止 ≤80 分钟，单次 ≤90）；**不**用 fresh55 标签做早停/选 checkpoint/调参；固定跑完（或墙钟到）拿最后完成 epoch 评估；<20% 停线。
> 成本：0 采集；预计 3426 行×4 epoch×~0.26s/样本 ≈ 60–70 分钟（墙钟保护 80 分钟）；预算 39.3/600 剩余充足；GPU 12GB Florence 232M 全参微调可行（M200 已跑过 24 行探针）。

## 1. 训练集（真实 QGIS，fresh55 图/行排除）

| 源 | 行数 | 行格式（F 训练 schema） |
|---|---|---|
| audit 216 | 216 | screenshot=audit image；instruction 原；params=rect_full 中心（屏幕）；screen=[2560,1440]；meta={} |
| m1d_train | 1102 | screenshot/screenshot；instruction；params=点击屏幕坐标 x,y；screen；meta={} |
| demo 未用行 | 835 | click+target_rect、resolve 后不含 fresh55 的 55 图；params=target_rect 中心屏幕；instruction；screen；meta={} |
| base 小计 | **2153** | — |
| 通用模板副本 | +897 button +376 combobox（47×8，同 M215） | 只改 instruction 为 `Click the button`/`Click the combobox`，其余同源行 |
| **总计** | **3426** | 与原 3426 增广行完全同源；不触碰 fresh55 55 图/标签 |

- 训练标签：沿用 `finetune_florence_tk.build_example`：params 为屏幕目标点，回退 `[x-60,y-12,120,24]` 归一化 loc tokens（无裁剪/无 jitter）；`screen` 2560×1440；
- 模型/优化：`microsoft/Florence-2-base` 预训练权重（非 Tk ckpt）；全部参数可训；`AdamW(lr=1e-5)`、`fp16 autocast`、`GradScaler`、accum=2、batch=1、seed=20261216；
- 4 epoch 串行；每完成 1 epoch 保存 `artifacts/computer_use_inloop/m216_finetune_qgis/ep{ep}.pth`（最终用最后完成的 epoch）；墙钟超过 80 分钟则停止于当前 epoch 后评估（记录实际 epochs）；
- 训练前打印每 100 步 loss/秒；不因为 val 指标选 epoch（fresh55 仅最终评估一次）。

## 2. fresh55 评估（同 M213/M214 集合与判据）

- 55 行/55 图/20 链；`Click the combobox` 43 + `Click the button` 12；与训练图 resolve 交集 0；
- 用 `finetune_florence_tk.evaluate`（beams=3, gen_tokens=32；无裁剪）得到 `last_rows` 的预测屏幕坐标 (cx,cy)；
- 命中：`(cx,cy)` 落入 `target_rect`（屏幕 xyxy）即 hit；另报按指令拆分、原 26px-center 口径（仅参照）、中位误差、预测/未解析行；
- 不训练/不微调 fresh55；不调 beams/gen 参数（固定 3/32 与旧 Tk eval 同）。

## 3. 判据（锁定）

| fresh55 rect-hit | 判定 |
|---|---|
| **≥40% 且 >8B 16.4%** | 强通过：端到端 Florence 232M 适配后真泛化并超过 8B |
| **20–40%** | partial：记录相对 frozen-pointer 进展与失败模式 |
| **<20%** | fail：关闭 Florence 路线（不再 ep/head/数据重试）；下一步转其他预训练 UI 模型或新采集/任务重定义 |

## 4. 边界

- 单次端到端微调在 12GB RTX3060 上 3426 行 4 epoch 可能欠训/过拟合；若实际 epoch<4 记时间限制；
- `Click the button/combobox` 指令歧义（combo 目标 4 个重复顶部矩形）；fresh55 仅 55 行单 QGIS；不是跨软件/闭环；
- 训练类目标用 params 中心（box fallback 120×24）；与评测 rect 框宽高不同，只评中心落框；不是所有 demo 行（仅 click+target_rect 835 行）加入；
- 0 采集；不修改旧 216/已撤回 M212 证据；部署参数 232M（>1e8 如实记，Florence 232M 仍是 10⁸ 量级）。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 预注册：端到端微调 Florence-2-base 232M on 3426 增广真实行，4 epoch/80min wall cap；fresh55 rect-hit ≥40%且>8B 强，20–40 partial，<20 fail 关 Florence 线 |
