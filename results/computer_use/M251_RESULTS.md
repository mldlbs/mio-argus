# M251 结果：fresh-process Notepad 2 步菜单项动作 **3/3 = 100%（strong）**——打开 `文件`→点击 `新建标签*`→TabItem 增加→清理

> 日期：2026-12-17　预注册：`M251_PREREG.md`（3 trials；strong 3/3、partial 2/3、fail ≤1/3；清理 3/3）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **46.7 秒**（计 0.8 训练分钟）；live 脚本 **1.24 分钟**；今日训练预算 **18.3/600 分钟**、采集 **1/2**。

---

## 1. 结果（每 trial 新 Notepad 进程；UIA-only；无输入/无保存）

| Trial | Step1 打开 `文件` | 菜单项 target（UIA 实测文本） | Step2 点击 target | TabItem 基线→后 | pd1 / pd2 | 清理 | 成功 |
|---|---|---|---|---:|---:|---:|---:|
| 1 | `文件` top1、clicked、MenuItem 4→17、pd1 0.4047 | `新建标签…`（唯一匹配，rect `[145,209,222,29]`） | top1 正确、clicked | 1→2 | 0.4047 / 0.2615 | ✅ remaining=[] | **True** |
| 2 | `文件` top1、clicked、MenuItem 4→17、pd1 0.3439 | 同上 | top1 正确、clicked | 2→3 | 0.3439 / 0.1161 | ✅ remaining=[] | **True** |
| 3 | `文件` top1、clicked、MenuItem 4→17、pd1 0.3429 | 同上 | top1 正确、clicked | 3→4 | 0.3429 / 0.1180 | ✅ remaining=[] | **True** |

- **3/3 完整成功 = strong**：Step1 `文件` 菜单打开验证 3/3（MenuItem 4→17、pd>0.34）；打开后 `新建标签*` 菜单项 3/3 唯一找到（enabled=True）；Step2 模型在含 17 个菜单项的 UIA 池中 3/3 选中该精确菜单项并点击；TabItem 数 3/3 增加（1→2、2→3、3→4）；每 trial 仅终止新启动 pid（3/3 cleanup_ok、remaining=[]）；无输入/保存/已有进程未触碰。
- **观察到的边界**：现代 Notepad 会**跨进程恢复上次会话标签**（trial2 基线 TabItem=2、trial3 基线=3，而 trial1=1），所以“fresh process”并非全新空白会话；但每 trial 都相对自身基线成功增加一个标签（1→2、2→3、3→4），未保存任何文件；结束后仅终止了本次进程（不清理应用会话状态，避免触碰用户数据）。此现象记录在结果/后续报告，不外推为全新会话标签数固定。
- 0 采集；未重训 Florence；0 错误点击；已确认无遗留新 Notepad 进程。

## 2. 判定与边界

- 预注册判定 **strong（3/3）**：跨应用（QGIS 之外 Notepad）菜单项动作状态改变闭环成立（菜单打开→菜单项点击→TabItem 增加→清理）；
- 边界：现代 Notepad 会话跨进程恢复导致基线条数漂移（1/2/3），但增量验证每 trial 成立；仅中文 `文件` 菜单的 `新建标签*` 项；仅 3 trials/单应用；精确可访问名（非语义翻译）；无输入/文件保存；0 采集、未重训 Florence。

## 3. 下一步（`M252`：更新 M5 真实 GUI 报告收口 M249–M251）

- 把 M250（Notepad 3 菜单顺序 6/6）与 M251（Notepad 新标签菜单项 3/3，含跨进程会话恢复边界）追加进 `results/paper/M5_REAL_GUI_REPORT.md` 和 `READER_MAP.md` 第 8 节；保持既有数字/边界不夸大；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M251：fresh-process Notepad 2 步菜单项动作 3/3=100% strong（文件菜单 3/3 打开；新建标签* 菜单项 3/3 选中点击；TabItem 1→2/2→3/3→4；清理 3/3 remaining=[]）；记录 Notepad 跨进程会话恢复导致基线漂移边界；0.8 train min，0 collection；下一歩 M252 更新 M5 报告 |
