# M101 结果：**找到了不可复现的根因——SDPA 注意力核**；关掉后两次训练**逐位相同**

> 日期：2026-12-15　预注册：`M101_PREREG.md`（判据：相对差 ≤1e-4 ⇒ 确定性可用；>1e-2 ⇒ 停用"种子"）
> 成本：**2 对短训练**（各 2 epoch，合计约 18 分钟）、0 采集

---

## 1. 第一次尝试（只开 `use_deterministic_algorithms` + `cudnn.deterministic`）：**不够**

| epoch | 运行 A | 运行 B | 相对差 |
|---|---|---|---|
| 1 | 4.5950 | 4.7242 | **2.8e-2** |
| 2 | 1.0885 | 1.1474 | **5.4e-2** |

⇒ 按判据 >1e-2：仍不可复现。

读日志发现一条关键警告：`UserWarning: Memory Efficient attention…` ⇒ **SDPA（scaled_dot_product_attention）走了 flash/mem-efficient 核**，这些核的反向用原子加，不受 `cudnn.deterministic` 管。

## 2. 第二次尝试：**强制 SDPA 走 math 后端** ⇒ 逐位相同

```python
torch.backends.cuda.enable_flash_sdp(False)
torch.backends.cuda.enable_mem_efficient_sdp(False)
torch.backends.cuda.enable_math_sdp(True)
```

| epoch | 运行 A | 运行 B | 相对差 |
|---|---|---|---|
| 1 | **5.8237** | **5.8237** | **0.00e+00** |
| 2 | **3.0658** | **3.0658** | **0.00e+00** |

两对训练总耗时 8.9 → 9.4 分钟（**约 +5% 开销**，远低于 2× 的 stop_rule）⇒ 确定性**便宜**。

## 3. 判定

| 预注册判据 | 结果 |
|---|---|
| ≤1e-4 ⇒ 确定性可用 | ✅ **0.00e+00** |
| 代价 | +5%，可接受 |

⇒ **`--seed` 重新成为有效变量**（在 `--deterministic 1` 下）。
此前 `M98`/`M99` 的"同种子两次不同"**已定位到 SDPA 核**，不是模型或数据。

## 4. 对之前结论的影响（要诚实说）

1. `M98`/`M99` 的 **wide 2/3 vs 1/3** 是在**不确定**模式下测的 ⇒ 那 1/3 的 59.4% 既可能是种子、也可能是核的随机性；
2. **今后任何"种子/方差"结论必须在 `--deterministic 1` 下重测**（否则不可归因）；
3. 之前 100%/99.7% 的结果**不受影响**（它们是实测值），只是在不确定模式下得到的单次结果。

## 5. 记分板（未变）

apps **5/5 ✅** · steps **20/20 ✅** · vs_big_model **✅** · cost **~1/90 ❌** · offline **✅** = **4/5**

今日训练 **265 / 600 分钟**（cap 已按用户批准放宽）。

## 6. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-15 | v1.0 | 定位不可复现根因 = SDPA flash/mem-efficient 核；强制 math 后端后两次训练 **逐位相同**（相对差 0）；开销 +5%；今后种子/方差结论须在 `--deterministic 1` 下测 |
