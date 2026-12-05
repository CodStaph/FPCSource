# 官方语料抽样基线：x86_64-win64（results/）

> 产出者：tools/baseline-run.py（计划 M2/E2-2）。抽样确定性：排序后文件表＋种子 20261205；tbs 须编译成功、tbf 须编译失败（官方 {%FAIL} 语义，仅编译不运行）。

| 项 | 值 |
|---|---|
| 日期 | 2026-12-06 |
| 目标 | x86_64-win64 |
| 编译器 | compiler/ppcx64.exe |
| RTL | rtl/units/x86_64-win64 |
| 编译开关 | -O3 |
| 抽样量 | tbs 30 / tbf 30 |
| 判定 | tbs 25/30 通过；tbf 25/30 如期拒绝；意外 10 |
| 对照基线 | 漂移 1 件 |

## 逐件判定（机器可读 VERDICT 行在文末）

| 类 | 文件 | rc | 判定 | 首错误行 |
|---|---|---|---|---|
| tbs | tests/tbs/tb0015.pp | 0 | OK | - |
| tbs | tests/tbs/tb0020.pp | 0 | OK | - |
| tbs | tests/tbs/tb0024.pp | 0 | OK | - |
| tbs | tests/tbs/tb0027.pp | 0 | OK | - |
| tbs | tests/tbs/tb0079.pp | 0 | OK | - |
| tbs | tests/tbs/tb0110.pp | 0 | OK | - |
| tbs | tests/tbs/tb0148.pp | 1 | FAIL | tb0148.pp(39,3) Error: GOTO and LABEL are not supported (use switch -Sg) |
| tbs | tests/tbs/tb0192.pp | 0 | OK | - |
| tbs | tests/tbs/tb0239.pp | 1 | FAIL | tb0239.pp(7,3) Fatal: Can't find unit erroru used by AnsiTest |
| tbs | tests/tbs/tb0272.pp | 0 | OK | - |
| tbs | tests/tbs/tb0351.pp | 0 | OK | - |
| tbs | tests/tbs/tb0412.pp | 1 | FAIL | tb0412.pp(24,12) Error: Range check error while evaluating constants (-1 must be between 0 and 18446 |
| tbs | tests/tbs/tb0414.pp | 1 | FAIL | tb0414.pp(3,2) Error: User defined: obsolete test, because we do support both HW and softFPU now on  |
| tbs | tests/tbs/tb0423.pp | 0 | OK | - |
| tbs | tests/tbs/tb0429.pp | 0 | OK | - |
| tbs | tests/tbs/tb0437.pp | 0 | OK | - |
| tbs | tests/tbs/tb0457.pp | 0 | OK | - |
| tbs | tests/tbs/tb0464.pp | 0 | OK | - |
| tbs | tests/tbs/tb0542.pp | 0 | OK | - |
| tbs | tests/tbs/tb0570.pp | 0 | OK | - |
| tbs | tests/tbs/tb0572.pp | 0 | OK | - |
| tbs | tests/tbs/tb0582.pp | 0 | OK | - |
| tbs | tests/tbs/tb0638.pp | 0 | OK | - |
| tbs | tests/tbs/tb0641.pp | 0 | OK | - |
| tbs | tests/tbs/tb0650.pp | 0 | OK | - |
| tbs | tests/tbs/tb0664.pp | 1 | FAIL | tb0664.pp(7,6) Fatal: Can't find unit Generics.Defaults used by tb0664 |
| tbs | tests/tbs/tb0689.pp | 0 | OK | - |
| tbs | tests/tbs/tb0693.pp | 0 | OK | - |
| tbs | tests/tbs/tb0732.pp | 0 | OK | - |
| tbs | tests/tbs/ub0426.pp | 0 | OK | - |
| tbf | tests/tbf/tb0009.pp | 1 | OK | tb0009.pp(6,10) Error: Identifier not found "l" |
| tbf | tests/tbf/tb0011.pp | 1 | OK | tb0011.pp(16,8) Error: Pointer type expected, but got "tobj" |
| tbf | tests/tbf/tb0013.pp | 1 | OK | tb0013.pp(6,9) Error: Identifier not found "x" |
| tbf | tests/tbf/tb0015.pp | 1 | OK | tb0015.pp(16,18) Error: Duplicate identifier "p" |
| tbf | tests/tbf/tb0024.pp | 1 | OK | tb0024.pp(5,10) Error: Illegal unit name: test (expecting PROGRAM) |
| tbf | tests/tbf/tb0040.pp | 1 | OK | tb0040.pp(14,33) Error: Incompatible types: got "Boolean" expected "Comp" |
| tbf | tests/tbf/tb0051.pp | 1 | OK | tb0051.pp(14,11) Error: Illegal counter variable |
| tbf | tests/tbf/tb0056.pp | 1 | OK | tb0056.pp(9,5) Error: Variable identifier expected |
| tbf | tests/tbf/tb0076.pp | 1 | OK | tb0076.pp(7,9) Fatal: You need ObjFpc (-S2) or Delphi (-Sd) mode to compile this module |
| tbf | tests/tbf/tb0098.pp | 1 | OK | tb0098.pp(16,20) Error: Duplicate identifier "fondisplay" |
| tbf | tests/tbf/tb0100.pp | 1 | OK | tb0100.pp(12,16) Error: Incompatible types: got "Set Of enum1" expected "Set Of enum2" |
| tbf | tests/tbf/tb0123.pp | 0 | FAIL | - |
| tbf | tests/tbf/tb0140.pp | 1 | OK | tb0140.pp(8,64) Error: Type identifier expected |
| tbf | tests/tbf/tb0149.pp | 0 | FAIL | - |
| tbf | tests/tbf/tb0174c.pp | 1 | OK | tb0174c.pp(37,6) Error: Identifier idents no member "spriv" |
| tbf | tests/tbf/tb0177.pp | 1 | OK | tb0177.pp(7,12) Error: Duplicate identifier "e1" |
| tbf | tests/tbf/tb0203.pp | 1 | OK | tb0203.pp(11,16) Error: Illegal type conversion: "Int64" to "dummyrec" |
| tbf | tests/tbf/tb0204.pp | 1 | OK | tb0204.pp(11,18) Error: Cannot use multiple relocatable symbols |
| tbf | tests/tbf/tb0207.pp | 0 | FAIL | - |
| tbf | tests/tbf/tb0210.pp | 1 | OK | tb0210.pp(16,8) Error: Illegal type conversion: "TEnum" to "TObject" |
| tbf | tests/tbf/tb0213.pp | 1 | OK | tb0213.pp(12,19) Error: Only class methods, class properties and class variables can be referred wit |
| tbf | tests/tbf/tb0217.pp | 1 | OK | tb0217.pp(16,9) Error: String types have to match exactly in $V+ mode |
| tbf | tests/tbf/tb0220.pp | 1 | OK | tb0220.pp(6,11) Error: type identifier not allowed here |
| tbf | tests/tbf/tb0257a.pp | 1 | OK | tb0257a.pp(12,5) Fatal: Syntax error, "identifier" expected but "PROCEDURE" found |
| tbf | tests/tbf/tb0270.pp | 1 | OK | tb0270.pp(7,37) Error: Impossible operator overload |
| tbf | tests/tbf/tb0271.pp | 1 | OK | tb0271.pp(5,5) Error: Asm: RIP cannot be used as index register or with another register in a refere |
| tbf | tests/tbf/tb0277.pp | 1 | OK | tb0277.pp(6,8) Error: $ENDIF directive found without a matching $IF(N)DEF directive |
| tbf | tests/tbf/tw40342.pp | 1 | OK | tw40342.pp(12,1) Error: VarArgs directive (or '...' in MacPas) without CDecl/CPPDecl/MWPascal/StdCal |
| tbf | tests/tbf/ub0115.pp | 0 | FAIL | - |
| tbf | tests/tbf/ub0234.ub0234.pp | 0 | FAIL | - |

## 机器标记

```
BASELINE-TARGET: x86_64-win64
BASELINE-TBS: 25/30
BASELINE-TBF: 25/30
BASELINE-UNEXPECTED: 10
BASELINE-DRIFT: 1
VERDICT tests/tbs/tb0015.pp OK
VERDICT tests/tbs/tb0020.pp OK
VERDICT tests/tbs/tb0024.pp OK
VERDICT tests/tbs/tb0027.pp OK
VERDICT tests/tbs/tb0079.pp OK
VERDICT tests/tbs/tb0110.pp OK
VERDICT tests/tbs/tb0148.pp FAIL
VERDICT tests/tbs/tb0192.pp OK
VERDICT tests/tbs/tb0239.pp FAIL
VERDICT tests/tbs/tb0272.pp OK
VERDICT tests/tbs/tb0351.pp OK
VERDICT tests/tbs/tb0412.pp FAIL
VERDICT tests/tbs/tb0414.pp FAIL
VERDICT tests/tbs/tb0423.pp OK
VERDICT tests/tbs/tb0429.pp OK
VERDICT tests/tbs/tb0437.pp OK
VERDICT tests/tbs/tb0457.pp OK
VERDICT tests/tbs/tb0464.pp OK
VERDICT tests/tbs/tb0542.pp OK
VERDICT tests/tbs/tb0570.pp OK
VERDICT tests/tbs/tb0572.pp OK
VERDICT tests/tbs/tb0582.pp OK
VERDICT tests/tbs/tb0638.pp OK
VERDICT tests/tbs/tb0641.pp OK
VERDICT tests/tbs/tb0650.pp OK
VERDICT tests/tbs/tb0664.pp FAIL
VERDICT tests/tbs/tb0689.pp OK
VERDICT tests/tbs/tb0693.pp OK
VERDICT tests/tbs/tb0732.pp OK
VERDICT tests/tbs/ub0426.pp OK
VERDICT tests/tbf/tb0009.pp OK
VERDICT tests/tbf/tb0011.pp OK
VERDICT tests/tbf/tb0013.pp OK
VERDICT tests/tbf/tb0015.pp OK
VERDICT tests/tbf/tb0024.pp OK
VERDICT tests/tbf/tb0040.pp OK
VERDICT tests/tbf/tb0051.pp OK
VERDICT tests/tbf/tb0056.pp OK
VERDICT tests/tbf/tb0076.pp OK
VERDICT tests/tbf/tb0098.pp OK
VERDICT tests/tbf/tb0100.pp OK
VERDICT tests/tbf/tb0123.pp FAIL
VERDICT tests/tbf/tb0140.pp OK
VERDICT tests/tbf/tb0149.pp FAIL
VERDICT tests/tbf/tb0174c.pp OK
VERDICT tests/tbf/tb0177.pp OK
VERDICT tests/tbf/tb0203.pp OK
VERDICT tests/tbf/tb0204.pp OK
VERDICT tests/tbf/tb0207.pp FAIL
VERDICT tests/tbf/tb0210.pp OK
VERDICT tests/tbf/tb0213.pp OK
VERDICT tests/tbf/tb0217.pp OK
VERDICT tests/tbf/tb0220.pp OK
VERDICT tests/tbf/tb0257a.pp OK
VERDICT tests/tbf/tb0270.pp OK
VERDICT tests/tbf/tb0271.pp OK
VERDICT tests/tbf/tb0277.pp OK
VERDICT tests/tbf/tw40342.pp OK
VERDICT tests/tbf/ub0115.pp FAIL
VERDICT tests/tbf/ub0234.ub0234.pp FAIL
```

> AI生成
