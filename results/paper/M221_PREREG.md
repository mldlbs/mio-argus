# M221 预注册（blocking-instrument）：M217 fanout 175 行同集 **Qwen3-VL-8B-Instruct 4-bit 零样本**对照

> 日期：2026-12-16（今日训练预算 104.8/600 分钟；采集 1/2；本步 **0 训练 / 0 采集**；GPU 推理 ≤30 分钟）
> 标记：`blocking-instrument`——M218/M220 的新真实 GUI 强结果（环境反馈 7,745 参数 ranker 在 175 行 fanout 上 top-1 97.71%、live 精确/改写 10/10）尚缺**同一 175 行/14 图**上的 10¹⁰ 通用模型零样本对照。M4 的 vs_big_model 仅覆盖合成 Tk；本步补齐真实 GUI 同集基线，否则不能对“10⁸+环境反馈 vs 10¹⁰通用模型”作相对主张。
> `moves:` M5 blocking-instrument：在 `artifacts/computer_use_inloop/fanout/20261216_214101/demo.json`（M217，175 行/14 图，具名可访问标签）上跑已缓存 `Qwen3-VL-8B-Instruct` 4-bit 零样本坐标预测，与 M218 环境反馈 ranker（同集 171/175=97.71%）直接同集比较。
> `expected_delta:` 获得 8B 4-bit 零样本同集 `hit@target_rect` top-1（整体/按角色/解析失败/中位误差/中位延迟）；若 <97.71%，记录 10⁸+环境反馈在本集优于通用 8B（并注明环境反馈用了 UIA 候选池、8B 只看截图）；若 ≥97.71%，如实记录边界、不挑子集不改判。
> `stop_rule:` 一次预注册推理 ≤30 分钟；0 训练、0 采集；slow_arm_server 最多启动 2 次；若 30 分钟内跑不完 175 行，记录完成数与失败/超时日志并停止，**不**静默缩小评测集、不重复同配置。

## 1. 评测设置（与 M218 完全相同的数据/判据）

- 数据：`fanout/20261216_214101/demo.json` 175 行 / 14 图（175 图行，14 张 2560×1440 全屏截图）；每行 `instruction` 原样作为 8B 输入；`target_rect = meta.rect`（xyxy 屏幕坐标=图像坐标），判 hit = 8B 预测点落入目标 rect；每行唯一目标，重名行仍按原始目标 rect 判；
- 模型：`Qwen3-VL-8B-Instruct` 4-bit NF4（`slow_arm_server.py`，主环境 transformers；`TRANSFORMERS_OFFLINE=1`；`side=0` 原图 2560×1440；`do_sample=False`、max_new_tokens=48；prompt 沿用历史 8B 口径：“Locate where to click. Answer ... normalized to 0-1000 (x,y)”）；
- 坐标转换：`px = x/1000 * W`、`py = y/1000 * H`（W,H=2560,1440）；
- 输出指标：整体 hit /175、按角色（menu/menuitem/button/checkbox/edit）hit、parse_errors、中位误差到目标 rect 中心、中位延迟 ms、总耗时；与 M218 环境反馈 ranker 的同集 171/175=97.71% 对照（记录 4 个重名行差异）；
- 不训练、不调参数、不挑子集；1 次服务器启动优先（失败最多再启 1 次）。

## 2. 判据（解释规则锁定）

| 结果 | 记录 |
|---|---|
| 8B hit < 171/175 (97.71%) | 环境反馈 10⁸ 小策略在本集高于同集零样本 8B；同时记录“环境反馈有 UIA 候选、8B 仅截图”的不对称与 8B 绝对水平 |
| 8B hit ≥ 171/175 | 记录 8B 同集 ≥ 环境反馈小策略，不宣称 10⁸ 超过 8B；分析 8B 正确/错误与重名歧义 |
| 超时/服务器失败/未完成 175 | blocking-instrument 失败：记录 blocker 与完成行数，不重试同配置、不缩小集 |

## 3. 边界

- 单 QGIS/单布局/14 帧/175 行，指令为可访问名模板；8B 只看截图，不使用 UIA/桥候选池；环境反馈 ranker 使用 UIA/桥候选列表；
- 0 采集、0 训练、不重训 Florence；不对外主张泛化；时间在 30 分钟硬上限内，若加载/推理超时按 stop rule 停止。
