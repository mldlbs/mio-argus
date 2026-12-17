# M238 结果：**6 步双对话框组合闭环 5/5 = 100%（strong）**（先取消对话框 A，再打开并取消对话框 B）

> 日期：2026-12-17　预注册：`M238_PREREG.md`（5 安全 6 步序列；strong ≥4/5、partial 3/5、fail ≤2/5；恢复 100%）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训三次（两次用于修正全步合取字段 bug：45.4s、47.5s；最终干净运行 47.9s；合计约 2.3 训练分钟）；最终 live 脚本 **3.69 分钟**；今日训练预算 **10.1/600 分钟**、采集 **1/2**。

---

## 1. 结果（5 序列 × 6 步，同一 episode 两对话框均 `取消`）

| 指标（5 序列） | 结果 |
|---|---:|
| 完整 6 步闭环成功 | **5/5 = 100%（strong）** |
| Step1 菜单 A 选择 / 打开 | 5/5 / 5/5 |
| Step2 菜单项 A 选择 / 对话框 A 打开 | 5/5 / 5/5 |
| Step3 `取消` 选择 / 对话框 A 关闭 | 5/5 / 5/5（0 fallback） |
| Step4 菜单 B 选择 / 打开 | 5/5 / 5/5 |
| Step5 菜单项 B 选择 / 对话框 B 打开 | 5/5 / 5/5 |
| Step6 `取消` 选择 / 对话框 B 关闭 | 5/5 / 5/5（0 fallback） |
| 恢复（bridge ping ok、无遗留） | **5/5** |

逐序列（两步对话框均成功；最终干净运行）：
1. `Project→Properties…`（Project Properties — CRS）→`取消` → `Settings→Interface Customization…` → `取消`
2. `Layer→Embed Layers and Groups…` →`取消` → `Raster→Raster Calculator…` → `取消`
3. `Settings→Options…` →`取消` → `Mesh→Mesh Calculator…` → `取消`
4. `Settings→Custom Projections…` →`取消` → `Layer→Embed Layers and Groups…` → `取消`
5. `Raster→Raster Calculator…` →`取消` → `Project→Properties…` → `取消`

- 全部对话框作用域候选有 `取消`（enabled=True），点击后 hwnd 消失；step4 重新回主窗后 menubar 过滤打开菜单 B；step5 扩展池打开对话框 B；step6 再 `取消` 关闭；5/5 restored、0 错误点击、0 fallback。
- 调试说明：前两次运行逐步验证其实全为 5/5 正确，但全步合取字段 `step*.performed` 在 `open_menu/open_dialog` 返回 dict 中缺失导致 summary/full6 误报 False；补上 `performed: True` 后第 3 次干净运行得到 5/5 strong（三次重训 CPU 合计 2.3 分钟已计预算）。

## 2. 判定与边界

- 预注册判定 **strong（5/5 = 100%）**；6 个顺序策略动作（主窗→下拉菜单→对话框 A→主窗→下拉菜单→对话框 B→主窗）全部 live 验证成功，支持连续多子任务组合稳定性；
- 累计本日 QGIS 环境反馈闭环：单步 10/10（M220）→ 两步 14/14 strong（M229/M231）→ 三步本地化 14/15 strong（M234-M236）→ 四步 5/5 strong（M237）→ **六步双对话框 5/5 strong（M238）**；仍为 QGIS 单应用、精确可访问名+本地化按钮模板；
- 0 采集、未重训 Florence；hard NL 语义 blockers（M225-M228）仍记录；live 标签未进入训练。

## 3. 下一步（`M239`）

- 6 步双对话框组合 **新 6 个序列泛化**（引入文件对话框 Open/Save As/Add Layer Definition File 作为 A/B 组合，所有任务均实测有 `取消`；同 M238 协议/判据）：
  1. Project→Open… + Layer→Embed Layers and Groups…
  2. Project→Save As… + Mesh→Mesh Calculator…
  3. Layer→Add from Layer Definition File… + Raster→Raster Calculator…
  4. Settings→Interface Customization… + Project→Open…
  5. Mesh→Mesh Calculator… + Settings→Options…
  6. Layer→Embed Layers and Groups… + Project→Save As…
- 判据：完整 6 步 **≥5/6 = strong、4/6 = partial、≤3/6 = fail**；恢复必须 100%；0 采集、live ≤30 分钟、确定性 M220 重训 ~0.7-1 训练分钟；若 ≤1/6 或恢复失败记 blocker；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M238：6 步双对话框组合闭环 5/5=100% strong（每步 5/5、两对话框取消关闭 5/5、恢复 5/5、0 fallback）；脚本 performed 字段缺失 bug 修正后第三次干净运行；共 2.3 训练分钟；下一歩 M239 新 6 组合（含文件对话框）泛化 |
