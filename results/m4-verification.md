# M4 出口判据核验（results/m4-verification.md）

## 结论

M4 判据 E4-1～E4-3 全部通过：8 题语料＋登记＋归因（含耦合勘察报告）、根因定位 3 题（判据要求 ≥3）、观察池更新（3 题入池＋榜上未选项留痕）。RED 编成 5 题（1 题编译拒绝、4 题运行期错值/错行）、绿色回归哨兵 3 题（当前 HEAD 不可复现，疑上游已修）。

## 逐项核验（锚点：2026-12-06，GitLab API 三标签榜）

### E4-1 八题语料＋登记＋归因＋耦合勘察

- 语料：tests/conformance/accept/tb{41805,30503,40403,40806,40854,40357,41598,41219}.pas＋同名 .out（CRLF 字节精确）；注解四键齐备；
- 登记：spec/issues/ 同名八份规格行（已冻结，指纹清单累计 15 条目 --check 通过）；登记表 REQ-0206～0213 开账（语料列经 --sync-registry 填入）；
- 归因：A×5、待核对×3（详见 results/m4-defects-2026-12-06.md，三必填齐备）；
- 耦合勘察：results/m4-coupling-survey-2026-12-06.md（两个强耦合点＋一个系统性风险，M5-S3 就绪度预置阻断项）。

### RED 机器复核（corpus-run 全量 15 件）

```
FAIL REQ-0206 tb41805.pas  output mismatch: got 52 bytes, want 52 bytes（-56 vs 200）
FAIL REQ-0208 tb40403.pas  output mismatch: got 3 bytes, want 8 bytes（1 vs 334455）
FAIL REQ-0209 tb40806.pas  output mismatch: got 0 bytes, want 4 bytes（Halt(1)）
FAIL REQ-0210 tb40854.pas  output mismatch: got 3 bytes, want 6 bytes（1 vs 1024，-O2）
FAIL REQ-0213 tb41219.pas  compile failed: Generics without specialization cannot be used as a type for a variable（逐字命中）
PASS REQ-0207/0211/0212（哨兵三题，现干全绿）
M3 带域不变：4 RED＋tb42162 绿＋冒烟 2 绿；registration diff: 0
```

### E4-2 根因定位（3/5 RED 题，判据 ≥3）

| issue | 定位（文件/函数/行） | 证据 |
|---|---|---|
| #41219 | ptype.pas 泛型哑元守卫（errore.msg:1275 `parser_e_no_generics_as_types`=03236；抛出点 ninl.pas:633/pexpr.pas:3881/ptype.pas:215/482/1403/1494；本 repro 走 ptype L475-482/L1487-1494） | 错误号反查＋守卫逻辑引证：`resolve_generic_dummysym` 后仍带 `sp_generic_dummy` 即拒——延迟特化形态未获识别 |
| #41805 | pgenutil.pas `try_implicit_specialization`（L63/L763）＋`tgeneric_param_nodes`（L98）＋字面量→常量符号（L202-205） | 机制引证：字面量按值建型、左侧推导胜出、值域收窄致 200→-56 回绕 |
| #40854 | 机制级：nld.pas L412-423（捕获注册 `add_captured_sym`）×**优化器全套捕获盲区** | grep 证据：opt*.pas 中 'captur' 仅命中 M3 修复注释；捕获字段访问按普通内存缓存，跨匿名函数调用不失效 |
| （另两题 RAD 方向） | #40403：捕获者 Self 上下文（ncal.pas:4773 路径）；#40806：嵌套过程×捕获编址 | 登记单留痕，后续轮次深化 |

### E4-3 观察池更新（含收敛轮次）

- 入池 3 题：#30503（轮 1/3）、#40357（轮 2/3，x86_64＋i386 双目标验证）、#41598（轮 2/3，忠实转写＋指令序变体，后者探针脚本转义损坏如实记录为无效轮）——全部语料保留为回归哨兵（现干全绿；上游回归即转 RED）；
- 榜上未选项留痕（分数与不选理由）：#41777(8)/#40819(8)/#41088(8)/#40600(8)/#40484(8)/#39840(8)/#41382(8)/#41612(8)/#41800(3)/#40926(5)/#40925(5)；#35922/#41568 为功能请求（非缺陷，转特性线参考）。

## 过程事件（工程留痕）

1. 选样遵循计划 §4.3 规则：三标签 updated_at 降序榜拉取（generics 前 10、anonymous functions 前 10、function references 前 5）＋四维评分，锚点写入本文件与缺陷单；
2. #40854 附件下载 403，按 issue 描述重建复现（首轮即中，重建保真度经结果形态验证：1 vs 1024）；
3. 三个未复现题的处置遵循收敛纪律（≤3 轮）与「语料保留为哨兵」原则——E4-3 的观察池即为此机制；
4. 本里程碑无工具变更（M2/M3 设施直接复用，零 ci 提交）。

> AI生成
