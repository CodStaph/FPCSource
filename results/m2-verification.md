# M2 出口判据核验（results/m2-verification.md）

## 结论

M2 全部出口判据 E2-1～E2-3 通过；同步节奏引擎、双目标回归基线、度量体系建成，i386 交叉维度落地。

## 逐项核验（锚点：2026-12-05/06）

### E2-1 连续 2 个同步窗口完整执行

| 窗口 | 报告 | fetch | 分类 | merge | 重建 | 固定点 | 语料 | 结果 |
|---|---|---|---|---|---|---|---|---|
| 1 | results/sync-window-2026-12-06-1.md | 快进，0 新提交（上游静默） | 0 件路由 | 无漂移 | 全量 | OK | 2/2 | OK |
| 2 | results/sync-window-2026-12-06-2.md | 快进，0 新提交 | 0 件路由 | 无漂移 | 全量 | OK | 2/2 | OK |

- 窗口管道：`sync.cmd`（fetch refspec 快进 main → engagement `--no-ff` 合并 → `build.cmd` 重建 → `corpus-run` → `sync-report.py` 周报）；
- **确定性证明**：窗口 1 与窗口 2 两次独立全量重建（中间隔一次交叉构建扰动），`compiler\ppcx64.exe` SHA-256 **完全一致**：
  `50609098773da3ba2011ba2957cd23eb71c3067ec9abb796418d66bdde5d4125`（同源同日，跨窗口可复现）；
- 前置门禁实证：窗口 1 第 1 轮与窗口 2 第 1 轮均因工作树不洁被 sync.cmd 前置检查拒绝（拦截记录见周报与提交 e77c84a9/msg9 叙述），证明"洁净树才开窗"的门禁有效。

### E2-2 回归基线快照归档（双目标）

1. **自建语料**：2/2 执行率 100%（两窗口各复验一次，输出与 oracle 逐字节一致）；
2. **官方抽样**（tools/baseline-run.py，排序文件表＋种子 20261205，各 30+30，`-O2`，仅编译）：

| 目标 | 编译器 | RTL | tbs 通过 | tbf 如期拒绝 | 意外 |
|---|---|---|---|---|---|
| x86_64-win64 | compiler\ppcx64.exe | rtl\units\x86_64-win64 | 26/30 | 25/30 | 9 |
| i386-win32 | compiler\ppcross386.exe | rtl\units\i386-win32 | 26/30 | 25/30 | 9 |

- 报告：results/baseline-tbs-tbf-{x86_64-win64,i386-win32}-2026-12-06.md（含逐件 VERDICT 机器可读行，供 `--check` 漂移比对）；
- 意外 9 件两目标集合完全一致，全部为环境底噪（需 `-Sg` 开关、需未构建的 fcl 单元 erroru/Generics.Defaults、面向其他目标条件的 {%FAIL} 测试如 tb0123/tb0149/tb0207/ub0115）——基线语义即"现状指纹"，漂移=判定变化；
3. **i386 交叉维度**（E2-2 的 i386 支撑设施）：
   - `compiler\ppcross386.exe`（7,505,593 字节，宿主 x86_64-win64 二进制，目标 i386-win32，自报版本 3.3.1）；
   - `rtl\units\i386-win32`（system.ppu 等全套，由 ppcross386 构建）；
   - i386 冒烟：hello.pas 编译为 32 位 PE，WOW64 运行，输出与 oracle **逐字节一致（34 字节）**。

### E2-3 度量首份快照

- results/metrics-2026-12-06.md：含全部指标字段（语料执行率/注册差集/固定点通过率/同步窗口执行率/基线漂移/Gate 一次通过率/收敛轮次/归因分布），自动采集＋结转标记块齐备。

## 过程事件记录（工程留痕）

1. **win64 宿主无法原生交叉编译 i386**（FPC 硬约束）：compiler/fpcdefs.inc L438——宿主无 80 位 extended 时禁止交叉到 i386；compiler/Makefile L5556 同时将 i386 从 win64 宿主的 FULL_TARGETS 排除。**修复**：`LOCALOPT=-dFPC_SOFT_FPUX80` 启用 sfpux80 软件仿真（构建体系预留的官方逃生门），ppcross386 构建成功。此发现为 M3 决策 D2（ARM 交叉）提供先例参照。
2. **NoNativeBinaries 副作用**：该参数在保护固定点原生编译器的同时触发 `CROSSINSTALL=1`（Makefile L388），致 cycle 跳过 stage-3 交叉 RTL 构建。**修复**：cycle 后显式经 `rtl` 目标补建 i386-win32 RTL（等价 stage-3，语义一致）。
3. **cmd 批处理两处经典陷阱**：echo 文本圆括号在 if 块内提前闭合致"此时不应有 not"（crossbuild.cmd 已去括号）；PowerShell 5.1 `Set-Content -Encoding UTF8` 带 BOM 致提交消息首行失配被钩子拦截（msg 改由无 BOM 写入）。
4. **sync.cmd 自我删除**：`git switch main` 会把仅存在于 engagement 的运行中脚本移出工作树。**修复**：`git fetch origin main:main` 于非检出分支快进（非快进被 git 拒绝，保护语义不变）。
5. **平台水印钩子**：会话结束后向 freeze-manifest.md 追加 `> AI生成` 行（曾被解析为死锚）。**修复**：freeze-hash 容忍 `>` 起始尾注行，水印保留入库。

## 度量小样（M2 追加）

| 指标 | 值 |
|---|---|
| 同步窗口执行率 | 2/2 = 100%（5 次管道执行，2 次被前置门禁拦截后修正） |
| 固定点通过率 | 2/2 = 100%（另获跨窗口确定性证明 1 次） |
| 语料执行率 | 2/2 = 100% |
| 官方基线 | 双目标各 60 件入册，意外 9（环境底噪，稳定指纹） |
| 归因分布 | 环境类 2；工具/脚本类 5；产品代码 0 |

> AI生成
