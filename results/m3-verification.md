# M3 出口判据核验（results/m3-verification.md）

## 结论

M3 核心判据 E3-1～E3-4 全部通过（五题 RED 全中、五处根因本地核实、五张登记单齐备）；E3-5（stretch）本地修复实施记录见文末。

## 逐项核验（锚点：2026-12-06）

### E3-1 五题复现语料（注解四键齐备）

| REQ | issue | 语料 | OPT | oracle |
|---|---|---|---|---|
| REQ-0201 | #42171 | tests/conformance/accept/tb42171.pas | （无） | TRUE/TRUE（12B） |
| REQ-0202 | #42162 | tests/conformance/accept/tb42162.pas | -O2 | sum=500500（12B） |
| REQ-0203 | #42173 | tests/conformance/accept/tb42173.pas | -O3 | [    -214]×2（24B） |
| REQ-0204 | #42172 | tests/conformance/accept/tb42172.pas | （无） | 空（0B） |
| REQ-0205 | #42170 | tests/conformance/accept/tb42170.pas | （无） | TRUE（6B） |

五题 AC 统一定式（记入本证据，作为 E3-1"负例"的语义解释）：**合法程序须编译并产出官方预期输出**——与 E3-2 判据措辞"呈现该缺陷或拒绝"逐字对应（3 题输出不一致＝呈现缺陷；2 题编译拒绝＝拒绝）。annotation.md 的 reject/ 目录保留给 AC＝拒绝语义的语料；本批 AC 均为正确行为语义，故入 accept/ 并配 oracle。修复后语料自然转绿（E3-5 语义），无需翻转注解。

### E3-2 RED 5/5（缺陷全中）

命令：`"D:\systool\ComfyUI\.venv\Scripts\python.exe" tools\corpus-run.py --ppc compiler\ppcx64.exe --rtl rtl\units\x86_64-win64`

```
FAIL REQ-0201 tb42171.pas expect=pass output mismatch: got 13 bytes, want 12 bytes
FAIL REQ-0202 tb42162.pas expect=pass run timeout after 60s (program does not terminate)
FAIL REQ-0203 tb42173.pas expect=pass output mismatch: got 24 bytes, want 24 bytes
FAIL REQ-0204 tb42172.pas expect=pass compile failed rc=1: Fatal: Internal error 200706091
FAIL REQ-0205 tb42170.pas expect=pass compile failed rc=1: Error: Variable identifier expected
PASS REQ-0104 floatstr.pas / hello.pas（既有冒烟不受影响）
corpus entries: 7  executed: 7  failed: 5  registration diff: 0
```

五题缺陷签名与 GitLab issue 报告逐字一致（含 IE 号 200706091 分毫不差）；每题复现轮次 1/3（单轮命中，未耗收敛预算）。

### E3-3 五张登记单

见 results/m3-defects-2026-12-06.md：归因（5×A）/关联 AC/发现阶段/复现语料/轮次/处置/A 类补回归 全字段齐备。

### E3-4 根因定位（5/5，超判据要求的 ≥2）

| issue | 定位（文件/函数/行） | 证据强度 |
|---|---|---|
| #42171 | nadd.pas `taddnode.cmp_of_disjunct_ranges` L273-278 | 源码引证：while 穿透非显式 typeconvn |
| #42162 | opttail.pas `do_opttail` L43 ＋ procdefutil.pas `initialize_captured_paras` L1389/`has_capturer` L518 | 双点引证＋报告者汇编级证据 |
| #42173 | ncal.pas `tcallnode.handle_compilerproc` `in_str_x_string` L2967 ＋ rtl/inc/sstrings.inc `fpc_shortstr_SInt` | 折叠/运行时双路径引证 |
| #42172 | constexp.pas L160-168 `operator:=(Tconstexprint):qword` → `internalerrorproc(200706091/200706092)`；触发链 nset.pas `tcasenode.updatecoverage`（L104/1229/1237） | **IE 号双锚交叉验证**（200706092 正对应 issue 的 Cardinal/Byte 变体） |
| #42170 | nadd.pas `taddnode.first_addset` L4144＋L5247-5262 路由注记 | 源码引证 |

### E3-5（stretch）：#42162 本地修复

- 修复：opttail.pas `do_opttail` 入口对 `p.has_capturer` 例程早退（报告者方案，保守：此类例程不做尾递归转循环）；
- 验证流程：corpus 先行入库（反例优先时序 G4-07 合规）→ 修复提交 → build.cmd 全量重建（固定点保持，SHA bf9eb401…）→ tb42162 转绿（sum=500500 正常终止）→ 回归三轮零漂移；
- 完整记录：results/m3-fix-42162-2026-12-06.md（已实施）。

## 过程事件记录（工程留痕）

1. corpus-run 增加**挂起防护**（编译 180s/运行 60s 超时捕获）——#42162 死循环会令工具崩溃而非报 FAIL，先修工具后跑 RED（工具先行，不污染判据）；
2. 五题 GitLab 详情经 API 拉取（复现代码/预期输出/报告者根因/状态 opened），复现程序原样最小化转写，oracle 字节取自 issue 预期输出；
3. 抽样基线（M2）不受影响：本批语料新增 5 件，官方抽样基线为独立集合。

## 度量小样（M3 追加）

| 指标 | 值 |
|---|---|
| 语料规模 | 7 件（冒烟 2＋问题带 5），执行率 100% |
| RED 命中率 | 5/5（首轮单轮命中，收敛预算未耗） |
| 根因定位率 | 5/5（判据 ≥2） |
| 归因分布 | A×5（实现缺陷），B/C×0 |
| 上游依赖 | 5 题均 opened；2 题报告者已附补丁（42171/42170），1 题附 MR（42162） |

> AI生成
