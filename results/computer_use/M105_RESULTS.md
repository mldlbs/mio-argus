# M105 结果：回归审计通过（`nightly_audit --fast` 6 项 0 FAIL；pytest 与基线一致）

> 日期：2026-12-15　类型：回归检查（blocking-instrument）
> 成本：**0 训练 / 0 采集**；墙钟 0.8 分钟

---

## 1. 夜间体检（`python experiments/paper/nightly_audit.py --fast`）

检 6 项，**FAIL 0**，新增事实 0：

| 检查 | 结果 | 详情 |
|---|---|---|
| git_sync | PASS | 未提交 86 / 未推送 0 |
| data_leak | ACK | 历史数据集已确认（既有 ACK） |
| g6_coverage | PASS | 21 tested / 11 skipped / 0 missing（共 32） |
| **crop_fit** | **PASS** | 19 对数据集/裁剪框已核验 |
| **label_health** | **PASS** | 19 个数据集标签误差已核验（p90 ≤ 24px） |
| ledger_fresh | PASS | 最后一条事实 0.2 天前 |

⇒ 开跑闸门要求的 `crop_fit` 与 `label_health` 均 PASS。

## 2. pytest（`python -m pytest -q`，`TRANSFORMERS_OFFLINE=1`）

```
1 failed, 42 passed, 18 warnings, 1 error in 40.32s
```

| 项 | 结果 | 判定 |
|---|---|---|
| passed | **42** | 与基线一致 |
| `test_model.py::test_model` | FAIL（既有：`coord_head`/`scroll_head` 键缺失，旧 checkpoint 格式） | 已知既有，不属本轮回归 |
| `test_vm_e2e.py::test_vm_e2e_metrics` | ERROR（既有：模型缓存路径） | 已知既有，不属本轮回归 |

## 3. 结论

`M100`（`--deterministic`）、`M101`（SDPA 强制 math 后端）、`M96`（`--labelset` 启动校验）三处代码改动**没有引入回归**：
审计 6 项 0 FAIL，pytest 42 passed 与基线一致，两个既有红项与之前完全相同。

记分板未变：apps **5/5 ✅** · steps **20/20 ✅** · vs_big_model **✅** · cost **~1/90 ❌** · offline **✅** = **4/5**。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-15 | v1.0 | 回归审计：6 项 0 FAIL（crop_fit/label_health PASS）；pytest 42 passed + 2 个既有 red 项，无回归 |
