# M1 出口判据核验（results/m1-verification.md）

## 结论

M1 全部出口判据 E1-1～E1-4 通过；同批完成的登记面更新见 spec/registry.md（REQ-0101～0104 → 已完成）。

## 逐项核验（锚点：2026-12-05）

### E1-1 三代编译退出码 0

- 命令：`build.cmd`（后台 job-20261205-141911-b8e02cd6）
- 退出码：`__AGENT_BACKGROUND_EXIT_CODE__=0`
- 三代 pp.pas 编译行见 results/fixedpoint-2026-12-05.md（日志 L1393/L2641/L2728）；
- cycle 尾部收口完整：`$(addsuffix _all,$(TARGET_DIRS))` 以新编译器构建 compiler/utils 十件工具（fpc.exe/ppudump.exe/ppumove.exe 等，22:21:16–20 时间戳），echetime 正常；
- 受跟踪上游文件零改动（`git status` 仅显示本任务有意变更：registry、corpus-run.py、新增文件）。

### E1-2 固定点

- 官方判定 `cmp -i218 ppc3.exe ppcx64.exe` 通过；fc /b 无差异；三产物全文件 SHA-256 一致（详见 fixedpoint-2026-12-05.md）。

### E1-3 证据落盘

- results/fixedpoint-2026-12-05.md 已入库（本文件为其判据核验附件）。

### E1-4 冒烟语料

- 命令：`"D:\systool\ComfyUI\.venv\Scripts\python.exe" tools\corpus-run.py --ppc compiler\ppcx64.exe --rtl rtl\units\x86_64-win64`
- 输出：
  ```
  PASS REQ-0104 floatstr.pas expect=pass output matches oracle (18 bytes)
  PASS REQ-0104 hello.pas expect=pass output matches oracle (34 bytes)
  corpus entries: 2 (reject=0 accept=2)  executed: 2  failed: 0
  registration diff: 0   RESULT: OK
  ```
- 语料经新编译器（3.3.1）＋当日重建的 trunk RTL 编译运行，输出与 oracle 逐字节一致。

## 过程事件记录（工程留痕）

1. **首轮构建失败与根因**（job-20261205-141537-11ddd224，退出码 1）：stage1 编译命令 `-o/d/systool/FPCSource/compiler/ppc1.exe` 报 `Path "\d\..." does not exist`。根因：Makefile 以 `pwd.exe` 输出计算 BASEDIR（L77 `BASEDIR:=$(subst \,/,$(shell $(PWD)))`），Git\usr\bin 的 **msys pwd 输出 POSIX 风格 `/d/...`**，框架仅转换 cygwin `/cygdrive/` 前缀，原生 ppcx64 将 `/d/...` 解析为当前盘根 `\d\...`。修复：以 bootstrap 现场编译原生 `tools/gnu/pwd.exe`（输出 `D:/...`）并置于 PATH 最前——即 FPC 官方 "GNU utils package" 的原生语义；修复已固化进 build.cmd（按需自动重建该助手）。
2. **差集门禁拦截工具自身缺陷**：corpus-run.py 首跑报 `annotation invalid or missing`×2——注解正则（`^\{%…%\}`）与 spec/annotation.md 定义的官方 tbf 风格（`{ %REQ=… }`）不一致；修正正则与规范对齐（规范文档已冻结、本就正确，属纯工具缺陷）。该事件即 §8.4 差集机制设计目标的实证。
3. **编译参数连写约束**：ppcx64 的 `-o` 以分离参数传递被判 `Illegal parameter: -o`（FPC 文件类选项须连写，`-Fu/-FE` 同理）；corpus-run.py 已改为连写并附注释。

## 度量小样（首份）

| 指标 | 值 |
|---|---|
| 语料执行率 | 2/2 = 100% |
| 固定点通过率 | 1/1 = 100% |
| Gate 一次通过率（本轮 M0+M1） | M0 门禁 5/5 一次过；M1 两轮构建（第 1 轮环境根因失败） |
| 回归收敛轮次 | 1（单轮全绿） |
| 归因分布 | 环境类 1（msys pwd）；工具类 2（正则、参数）；无产品代码缺陷 |

> AI生成
