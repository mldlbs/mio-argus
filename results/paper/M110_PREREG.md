# M110 预注册：**预处理优化——GPU torch BICUBIC resize+normalize 能否把 ~42 ms 压到 ≤10 ms？**

> 日期：2026-12-15
> 闸门：推进唯一 open cell — **cost 1/100**（现 ~1/90；预算每步 189 → ≤169 ms）
> `expected_delta:` 若 `processor` 从 ~42–52 ms 降到 ≤10 ms（省 ≥30 ms），投影步时 **≤159 ms**，有望达到 **~1/109（过 1/100）**
> `stop_rule:` 只做一次离线配对基准 + 一次在线 6-trial 复核；若离线省 <25 ms 或输出框差 >2 px，记录并**永久关闭 cost 格**
> 成本：**0 训练 / 0 采集**（离线基准 ~1 分钟；在线复核若有 ~2 分钟，复用已有 ckpt 与评测）

## 1. 依据（`M109`）

`M109` 离线测速：eager generate 中位 159.35 ms；同一会话 `AutoProcessor` 中位 52.2 ms（单独 profile 42.2 ms），
其中 `image_processor` = CLIPImageProcessor(768×768, BICUBIC, rescale+normalize) 占 42.2 ms，tokenizer 0.1 ms。
⇒ 预处理占步时 22–27%，是比 `cudnn.benchmark`（仅省 8.2 ms）大得多的可动项；此前六杠杆未覆盖。

## 2. 设计（离线配对）

- 数据：`eval_distinct2` 12 个未见布局帧，1072×512/508 同线上裁剪；prompt 同线上。
- 模型/生成：`florence_tk_distinct2/student.pth` fp16、`beams=3`、8 token（与 `--policy fast --max-new-tokens 8` 一致）——两臂完全相同。
- 臂 A（基线）：`proc(text=..., images=feed, return_tensors="pt").to("cuda")`（含 H2D + fp16 转换）。
- 臂 B（GPU 快路径）：
  `PIL → uint8 numpy → GPU tensor → F.interpolate(size=(768,768), mode="bicubic", align_corners=False, antialias=True) → (x/255 - mean)/std → fp16`
  + 同一 tokenizer（`proc.tokenizer(proc._construct_prompts([prompt]), return_tensors="pt")`，并用基线 `input_ids` 核对一致）。
- 每臂先 1 次 warm-up，再 12 帧 × 3 次重复取**预处理中位耗时**（含 tokenizer/H2D/同步，不含 generate）；
  两臂各自跑模型生成，比较 12 帧的框（相对裁剪的归一化中心，差 ≤2 px 记为一致），并记录像素最大值差（参考）。

## 3. 判据（锁定）

| 结果 | 判定 |
|---|---|
| **臂 B 中位 ≤10 ms 且省 ≥30 ms 且 12/12 框差 ≤2 px** | 通过 ⇒ 投影步时 ≤159 ms；下一步在线 6-trial 复核，若一致则把 cost 改判 ~1/100 |
| 省 25–29 ms 或框差 2–4 px | 记录，不立即在线；按 `stop_rule` 关闭 cost 格 |
| **省 <25 ms 或框差 >4 px** | 失败 ⇒ 写 blocker，**永久关闭 cost 格** |

## 4. 风险

1. torch BICUBIC（`antialias=True`）与 PIL BICUBIC 核略不同 ⇒ 若框差超限，允许在臂 B 内试 `antialias=False`（仍预注册为同一臂的变体，取更接近者，不改判据）；
2. 计时受 GPU 其它进程影响 ⇒ 两臂在同一会话内交替/顺序配对测量，并记录各自中位与每次样本；
3. 该优化只改输入预处理，不改变精度口径；在线复核仍用区域命中。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-15 | v1.0 | 预注册：GPU torch BICUBIC 预处理 vs 基线 processor 配对基准；≤10 ms、省 ≥30 ms、框差 ≤2 px 才进在线复核；否则永久关闭 cost 格 |
