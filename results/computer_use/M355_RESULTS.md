# M355 结果：像素策略 v3（扩展 zoom-out k∈[0.68,1.15] + 平移增强）离线 **partial（canonical held-out 回归：log MAE 0.0395、log 头 hit±2 0.5、代理闭环 0/6）**

> 日期：2026-12-19　预注册：`M355_PREREG.md`（learnable = 主分类头 hit±2 ≥0.70 且 log MAE ≤0.10；partial = hit±2 ≥0.40（主/辅）或 log MAE ≤0.15；fail 其他）
> 成本：**0 采集、训练 1.0 分钟**（GPU 6.75s / 总 ~10s）；今日训练预算 **8.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（训练 42 真步×10 增广=420 样本/24 tasks；held-out 6 tasks/12 真实步；127,984 参数；120 epochs）

| 指标 | Train | **Held-out（真实截图）** | v2（M353）held-out | v1（M349）held-out |
|---|---:|---:|---:|---:|
| log-scale MAE | 0.04157 | **0.03950** | 0.00828 | 0.02209 |
| 分类头 hit±2 / MAE | 0.6905 / — | 0.5833 / 3.417 | 0.5833 / 3.417 | 0.5833 / 3.417 |
| log 头推导 hit±2 | 0.4286 | **0.5000** | 1.0 | 0.6667 |
| 代理闭环 cls / log | 0.458 / — | 1/6 / **0/6** | 1/6 / 6/6 | 1/6 / 5/6 |

- **预注册判定 partial**：主分类头 hit±2=0.5833、log MAE 0.0395（≤0.15）；相对 v2 明显回归（v2 log MAE 0.0083、proxy 6/6）。原因推测：k<1 的缩小+边缘复制填充产生不自然边界/缩放纹理，污染训练；或 120 epochs/更大增广多样性下模型容量/优化未收敛到清晰尺度特征。
- v3 是否改善广角尺度外推（M354 根因）尚未 live 验证——下一 M356 在 C/D extents 上 live 复测 10 tasks（v2 5/10、v1 6/10）；若仍失败，结论为合成增广不足，需次日采集真实多 extent 广角数据（采集额度重置）。
- 保存 `policy_v3.pt` + `m355_pixel_policy_v3.json`；0 采集；训练计数 train 8.0/600、runs 12、capability tracking runs=4。

## 2. 边界

- 离线 held-out 仅 canonical；合成 zoom-out 为缩略+边缘填充近似；v3 canonical 回归；未 live 验证广角；0 采集；不宣称跨 extent 已解决。

## 3. 下一步（`M356`：像素策略 v3 live 复测 C/D extents，10 tasks；0 训练/0 采集）

- 写 M356 预注册：同 M352/M354（C/D extents ×5 targets 0.78–0.97 =10 tasks；策略 `policy_v3.pt` log 头；≤8 步像素-only 闭环；bridge scale ±3%；恢复 canonical 10/10）；判据 strong ≥8/10 & 10/10 恢复、partial 6–7、fail ≤5；与 v1 6/10、v2 5/10 对比。
- 若仍 fail：合成增广路线到此，下一步等 12-20 采集额度重置后设计真实多 extent 广角采集（至少 3 个中心/广角范围 ×5 zoom 档，train/held-out 按 extent 划分）再训练 v4；不再重复合成同配置第三次。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M355：像素策略 v3 扩展 zoom-out+平移增广离线 partial（held-out log MAE 0.0395、log 头 hit±2 0.5、代理闭环 0/6，较 v2 回归）；训练 1.0 分钟、0 采集；下一步 M356 live 复测 C/D extents |
