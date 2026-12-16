# M216 结果：端到端微调 Florence-2-base 232M（3426 行、4 epoch、64.8 分钟）fresh55 **0/55** ⇒ fail，关闭 Florence 路线

> 日期：2026-12-16　预注册：`M216_PREREG.md`（强通过 ≥40% 且 >8B16.4%；20–40 partial；<20 fail 关闭 Florence 线）
> 成本：**0 采集**；单个后台训练 64.8 分钟（4/4 epoch，13704 步，未触发 80-min 墙钟）；今日训练预算 **104.1/600 分钟**

---

## 1. 训练执行

- 数据：3426 行真实 QGIS 增广训练（base 2153 = audit 216 + m1d_train 1102 + demo 835；+ button 通用副本 897 + combobox 通用副本 376）；
  fresh55 的 55 张图与训练图 resolve 交集 **0**（脚本断言通过）。
- 模型：`microsoft/Florence-2-base`（232M）全参，AdamW lr=1e-5、fp16 autocast、GradScaler、accum=2、batch=1、seed=20261216；
  - ep1–ep4 全部完成：ep1 15.4min、ep2 15.2min、ep3 17.0min、ep4 17.6min；**总 64.8 分钟**；
  - 最终 epoch loss 0.4549（ep4 日志内波动 0.20–0.86）；checkpoints `artifacts/computer_use_inloop/m216_finetune_qgis/ep{1..4}.pth` + `final.pth`。
- 评估：`F.evaluate`（beams=3, gen_tokens=32, 无裁剪）在 fresh55 一次评估；预测屏幕坐标对 `target_rect` 判 hit。

## 2. fresh55 结果（同一独立 55 行/55 图/20 链；与 8B 同集参照）

| 指标 | M213/M214/M215 frozen pointer | **M216 端到端 Florence 232M** | 同集 8B 4-bit |
|---|---|---|---|
| **hit@target_rect** | 0% / 9.1% / 1.8% | **0/55 = 0.0%** | **9/55 = 16.4%** |
| hit@26px(center) | — | **0/55 = 0.0%** | — |
| 中位误差到框中心 | — | **405.7 px** | 179.9 px |
| parse_fail | — | 0 | 0 |
| 按指令 `Click the button`(12) | — | **0/12** | — |
| 按指令 `Click the combobox`(43) | — | **0/43** | — |

- 预测退化：多条样本输出同一串重复 loc token（如 `<loc_109><loc_155><loc_126><loc_172>...`），位置塌到先验区，未对未见链/通用模板生成正确框；
- 预注册判定：**0% <20% = fail**，且 8B 16.4% > 学生 0%。

## 3. 判定：关闭 Florence 路线

按 `M216_PREREG` stop rule（<20%）：
- **关闭 Florence 路线**：不再在 Florence-2-base 上进行更多 epoch、head、重标或数据堆叠（frozen-pointer M208–M215 + 端到端 M216 均失败）；
- 记录边界：在 12GB 3060 上 3426 行×4 epoch 全参微调仅 64.8min，loss 0.45 未收敛/泛化；
  未见链+仅两种歧义通用指令（combobox 目标 4 个重复顶栏矩形）对 232M 端到端模型仍不可学；8B 零样本也仅 16.4%；
- 所有 10⁸ 路线目前真实 GUI 独立集最好结果：**M214 9.1%**（frozen pointer）；**8B 16.4%** 仍为同集上限参照；
  M212 58.7% 作废、audit 216 的 54% 仅旧分布折内。

## 4. 下一步（`M217`）

按 stop rule 转向 **新数据采集 / 任务重定义 / 其他预训练 UI 模型**：
- 今日采集预算 **0/2**（尚未使用）：尝试用现有 QGIS bridge/采集脚本产出**新的真实 QGIS 链/界面**（优先带具体目标名称的任务，而非仅 `Click the combobox` 歧义模板），
  形成新的独立训练/测试数据；若当前工具无法起新链，记录 blocker；
- 备选：检查可用其他 UI 预训练定位模型（UGround-2B 等）在同 fresh55/新采集上的零样本和蒸馏可行性；或把 fresh55 并入训练、用新采集集做独立评测（任务重定义）；
- 0 新训练在本轮；不再把 216/已撤回 M212 数字称为真实 GUI 泛化。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | M216 端到端 Florence-2-base 232M 4 epoch/3426 行（64.8min，loss 0.45）fresh55 0/55 fail（hit26 0，m405.7px，预测塌缩）；按预注册关闭 Florence 路线；下一步 M217 新真实 QGIS 采集/任务重定义或更强 UI 预训练模型 |
