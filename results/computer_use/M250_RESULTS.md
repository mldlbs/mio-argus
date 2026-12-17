# M250 结果：fresh-process Notepad **3 菜单顺序打开/Esc/UIA 恢复** **6/6 = 100%（strong）**，2/2 sequence 清理成功

> 日期：2026-12-17　预注册：`M250_PREREG.md`（2 sequences ×3 menus=6 menu steps；strong ≥5/6 且清理 2/2）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **30.0 秒**（计 0.5 训练分钟）；live 脚本 **1.06 分钟**；今日训练预算 **17.5/600 分钟**、采集 **1/2**。

---

## 1. 结果（2 个全新 Notepad 进程，每进程顺序 `文件`→`编辑`→`查看`；UIA-only；仅终止新 pid）

| Sequence | 菜单步骤（top1 / rect / MenuItem 4→开→回4 / pd_after） | 清理 | seq 成功 |
|---|---|---|---:|
| seq1 | 文件 `文件` `[140,172,48,32]` 4→17→4 pd 0.4033；编辑 `编辑` `[196,172,48,32]` 4→19→4 pd 0.4087；查看 `查看` `[252,172,48,32]` 4→8→4 pd 0.1700 | ✅ remaining=[] | **3/3** |
| seq2 | 文件 4→17→4 pd 0.4037；编辑 4→19→4 pd 0.4092；查看 4→8→4 pd 0.1690 | ✅ remaining=[] | **3/3** |
| **合计** | **6/6 menu steps（每步 top1 精确中文可访问名、clicked、菜单打开、Esc 1 次 UIA 恢复）** | **2/2** | **2/2** |

- 每步 `esc_attempts=1`；UIA MenuItem 数 after 增加且 Esc 后回基线 4；菜单弹出/恢复验证全部通过；
- 观测约 ~? ms（Notepad small UIA tree）评分 ~? ms（记录在结果 JSON）；0 错误点击、无输入/保存；2 次新进程均清理（remaining=[]），无已有 Notepad 被触碰；0 采集；未重训 Florence。
- 预注册判定 **strong（6/6 且清理 2/2）**；M247 跨 trial 像素漂移通过 fresh-process + UIA 计数恢复标准消除；跨应用顺序菜单状态切换成立。

## 2. 边界

- 现代 Notepad 中文 UI/3 菜单/2 fresh-process sequences；任务仅打开菜单→Esc→UIA 计数恢复，不选菜单项/不输入/不保存；精确中文可访问名（非跨语言语义）；0 采集、未重训 Florence；不外推菜单项操作或通用 GUI。

## 3. 下一步（`M251`：Notepad fresh-process **菜单项动作** 2 步）

- 在同一 Notepad fresh-process 协议上扩展到 2 步动作：打开 `文件` 菜单 → 在打开的菜单项候选池中点击安全状态改变项（如 `新建标签页`/`New tab`，需先由 UIA 观察确认实际文本）→ 验证 TabItem 数增加（预期 1→2）→ 终止新进程清理；3 trials；
- 判据：选择/点击/状态改变/清理完整 ≥2/3 = partial、3/3 = strong？按 n=3 定义 strong 3/3、partial 2/3、fail ≤1/3；清理必须 3/3；0 采集、live ≤30 分钟、确定性 M220 重训 ~0.5 分钟；若 ≤1/3 或清理失败记 blocker；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M250：fresh-process Notepad 2 sequences ×3 菜单顺序打开/Esc/UIA 恢复 6/6=100% strong（文件/编辑/查看；MenuItem 4→17/19/8→4；Esc 1 次/步；2/2 清理 remaining=[]）；0.5 train min，0 collection；下一步 M251 Notepad 菜单项动作状态改变 |
