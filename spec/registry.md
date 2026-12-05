# REQ 登记总表（spec/registry.md）

> 维护规则（规范 §4.3）：语料列（正例/负例）由 `tools/corpus-run.py --sync-registry` 半自动生成，禁止纯手写漂移；状态列随任务证据入库的同批提交更新（规范 §8.2/§8.4-4）。
> 字段：`REQ-N ｜ 来源 ｜ 类型 ｜ AC（判定命令/诊断码） ｜ 正例 ｜ 负例 ｜ 承接任务 ｜ 状态`。
> 状态取值：`未开始 / 进行中 / 已完成 / 排除 / 观察池`。
> 类型说明：`设施/基线` 类条目 AC 为判定命令（无语料）；`问题/特性` 类条目适用满射校验（M3/M5 启动时登记 0201+、0301+ 号段）。

| REQ | 来源 | 类型 | AC | 正例 | 负例 | 承接任务 | 状态 |
|---|---|---|---|---|---|---|---|
| REQ-0001 | 计划 §5.2 E0-1 | 设施 | AGENTS.md 五章名 Select-String 全命中 | — | — | M0 | 已完成 |
| REQ-0002 | 计划 §5.2 E0-2 | 设施 | tools/freeze-hash.py --check 退出码 0 | — | — | M0 | 已完成 |
| REQ-0003 | 计划 §5.2 E0-3 | 设施 | tools/corpus-run.py --check-only 退出码 0 且差集=0 | — | — | M0 | 已完成 |
| REQ-0004 | 计划 §5.2 E0-4 | 设施 | 违规提交被 commit-msg 钩子拦截；证据 results/m0-hook-proof.md | — | — | M0 | 已完成 |
| REQ-0005 | 计划 §5.2 E0-5 | 设施 | 分支 sdd/engagement 存在且 git rev-list origin/main..main 计数=0 | — | — | M0 | 已完成 |
| REQ-0101 | 计划 §5.2 E1-1 | 基线 | build.cmd 全程退出码 0（三代编译＋cycle 收口） | — | — | M1 | 已完成 |
| REQ-0102 | 计划 §5.2 E1-2 | 基线 | ppc3.exe 与 ppcx64.exe cmp -i218 无差异；尾部(偏移218起) SHA-256 相等 | — | — | M1 | 已完成 |
| REQ-0103 | 计划 §5.2 E1-3 | 基线 | results/fixedpoint-2026-12-05.md 含命令/输出/指纹 | — | — | M1 | 已完成 |
| REQ-0104 | 计划 §5.2 E1-4 | 基线 | 冒烟语料编译运行输出与 oracle 逐字节一致 | tests/conformance/accept/floatstr.pas, tests/conformance/accept/hello.pas | — | M1 | 已完成 |
| REQ-0201 | GitLab #42171（计划 §4.3 首批） | 问题 | AC 见 spec/issues/42171.md（内联窄化转换比较） | tests/conformance/accept/tb42171.pas | — | M3 | 进行中 |
| REQ-0202 | GitLab #42162（计划 §4.3 首批） | 问题 | AC 见 spec/issues/42162.md（-O2 尾递归×匿名捕获死循环）；本地修复已验证（results/m3-fix-42162-2026-12-06.md） | tests/conformance/accept/tb42162.pas | — | M3.5 | 已完成 |
| REQ-0203 | GitLab #42173（计划 §4.3 首批） | 问题 | AC 见 spec/issues/42173.md（-O3 Str 折叠不一致） | tests/conformance/accept/tb42173.pas | — | M3 | 进行中 |
| REQ-0204 | GitLab #42172（计划 §4.3 首批） | 问题 | AC 见 spec/issues/42172.md（负起点 case IE-200706091） | tests/conformance/accept/tb42172.pas | — | M3 | 进行中 |
| REQ-0205 | GitLab #42170（计划 §4.3 首批） | 问题 | AC 见 spec/issues/42170.md（小集合 [x]+[x..y] 误拒） | tests/conformance/accept/tb42170.pas | — | M3 | 进行中 |
| REQ-0206 | GitLab #41805（M4 选样，2026-12-06 榜拉） | 问题 | AC 见 spec/issues/41805.md（隐式特化字面量错值） | tests/conformance/accept/tb41805.pas | — | M4 | 进行中 |
| REQ-0207 | GitLab #30503（M4 选样） | 问题 | AC 见 spec/issues/30503.md（TArray 嵌套构造解析，未复现） | tests/conformance/accept/tb30503.pas | — | M4 | 观察池 |
| REQ-0208 | GitLab #40403（M4 选样） | 问题 | AC 见 spec/issues/40403.md（匿名函数 inherited 上下文错值） | tests/conformance/accept/tb40403.pas | — | M4 | 进行中 |
| REQ-0209 | GitLab #40806（M4 选样） | 问题 | AC 见 spec/issues/40806.md（嵌套过程捕获对象变量） | tests/conformance/accept/tb40806.pas | — | M4 | 进行中 |
| REQ-0210 | GitLab #40854（M4 选样） | 问题 | AC 见 spec/issues/40854.md（-O2 匿名方法数学破坏） | tests/conformance/accept/tb40854.pas | — | M4 | 进行中 |
| REQ-0211 | GitLab #40357（M4 选样） | 问题 | AC 见 spec/issues/40357.md（Self×开数组，双目标未复现） | tests/conformance/accept/tb40357.pas | — | M4 | 观察池 |
| REQ-0212 | GitLab #41598（M4 选样） | 问题 | AC 见 spec/issues/41598.md（泛型×托管编译器崩溃，未复现） | tests/conformance/accept/tb41598.pas | — | M4 | 观察池 |
| REQ-0213 | GitLab #41219（M4 选样） | 问题 | AC 见 spec/issues/41219.md（泛型前向声明误报未特化） | tests/conformance/accept/tb41219.pas | — | M4 | 进行中 |
| REQ-0301 | 计划 §二.1 S1 | 特性 | 表达式三件套（if/case/try 表达式，modeswitch statementexpressions）；AC 见 spec/features/S1.md | tests/conformance/accept/tf0101.pas, tests/conformance/accept/tf0102.pas, tests/conformance/accept/tf0103.pas | tests/conformance/reject/tf0104.pas, tests/conformance/reject/tf0105.pas | M5 | 已完成 |
| REQ-0302 | 计划 §二.1 S2 | 特性 | 字面量与运算符（二元字面量/分隔符/is not/not in/NameOf）；AC 见 spec/features/S2.md | tests/conformance/accept/tf0201.pas, tests/conformance/accept/tf0202.pas, tests/conformance/accept/tf0203.pas | tests/conformance/reject/tf0204.pas, tests/conformance/reject/tf0205.pas | M5 | 已完成 |
| REQ-0303 | 计划 §二.1 S3 | 特性 | 泛型常量参数＋前向声明（带 M4 勘察阻断项）；AC 见 spec/features/S3.md | tests/conformance/accept/tf0301.pas, tests/conformance/accept/tf0302.pas, tests/conformance/accept/tf0303.pas | tests/conformance/reject/tf0304.pas, tests/conformance/reject/tf0305.pas | M5 | 已完成 |
| REQ-0304 | 计划 §二.1 S4 | 特性 | 静态数组构造器/Align/IsConstValue/type of/Copy 开数组；AC 见 spec/features/S4.md | tests/conformance/accept/tf0401.pas, tests/conformance/accept/tf0402.pas, tests/conformance/accept/tf0403.pas | tests/conformance/reject/tf0404.pas, tests/conformance/reject/tf0405.pas | M5 | 已完成 |
| REQ-0305 | 计划 §二.1 S5 | 特性 | 多 Helper/自定义 Attribute/扩展 RTTI/RTL 抽样；AC 见 spec/features/S5.md | tests/conformance/accept/tf0501.pas, tests/conformance/accept/tf0502.pas, tests/conformance/accept/tf0503.pas | tests/conformance/reject/tf0504.pas, tests/conformance/reject/tf0505.pas | M5 | 已完成 |
| REQ-0501 | 计划 §5.2 E2-1 | 同步 | 连续 2 个同步窗口完整执行；周报 results/sync-window-*.md | — | — | M2 | 已完成 |
| REQ-0502 | 计划 §5.2 E2-2 | 回归 | 基线快照归档（自建语料 100% 执行＋官方 tbs/tbf 抽样 30+30 × x86_64/i386）；证据 results/baseline-tbs-tbf-*.md | — | — | M2 | 已完成 |
| REQ-0503 | 计划 §5.2 E2-3 | 度量 | tools/metrics.py 首份快照含五指标字段；证据 results/metrics-2026-12-06.md | — | — | M2 | 已完成 |
| REQ-0601 | 计划 §1.4 | 排除 | LLVM 后端/asan 本地实测排除，仅跟踪 | — | — | — | 排除 |
| REQ-0602 | 计划 §1.4 | 排除 | WebAssembly 目标排除 | — | — | — | 排除 |
| REQ-0603 | 计划 §1.4 | 排除 | Z80/PS1 嵌入式目标排除 | — | — | — | 排除 |
| REQ-0604 | 计划 §1.4 | 排除 | musl/Alpine 平台验证排除 | — | — | — | 排除 |
| REQ-0605 | 计划 §1.4 | 排除 | OS/2 目标排除 | — | — | — | 排除 |
| REQ-0606 | 计划 §1.4 | 排除 | 上游 PR 提交排除（决策 D3 逐次确认） | — | — | — | 排除 |
| REQ-0607 | 计划 §1.4 | 排除 | 官方全量 testsuite 接入排除（决策 D6 可升级） | — | — | — | 排除 |
| REQ-0608 | 计划 §1.4 | 排除 | Record 组合语法语料化排除（规格未稳定） | — | — | — | 排除 |

> AI生成
