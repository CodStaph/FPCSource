# 语料注解格式（spec/annotation.md）

| 项 | 内容 |
|---|---|
| 版本 | v1.1（v1.0→v1.1：DIAG 增补错误文本形式（下划线代空格），适配 M5 特性负例的文本锚；变更走规范 §9.1 一般级流程，随提交留痕并重算冻结指纹） |
| 适用 | `tests/conformance/{reject,accept}` 下全部语料 |
| 校验工具 | `tools/corpus-run.py` |

## 1. 首行注解（单行，键值空格分隔，顺序固定）

```
{ %REQ=<REQ-N> %EXPECT=<pass|fail> %DIAG=<码> %TARGET=<目标> %OPT=<开关> [%ISSUE=<编号>] }
```

| 键 | 取值 | 说明 |
|---|---|---|
| REQ | `REQ-NNNN` | 关联 `spec/registry.md` 登记条目（必须已在册，否则差集非零） |
| EXPECT | `pass` / `fail` | `fail`＝编译必须失败且命中 DIAG；`pass`＝编译必须成功且运行输出与 oracle 逐字节一致 |
| DIAG | FPC 错误号（如 `1234`）/ `IE-<内部错误号>` / 错误文本（下划线代空格，如 `Incompatible_types`）/ `-`（pass 用） | 预期诊断锚；fail 时须在编译器输出中命中：IE 号按数字严格匹配（内部错误会打印号），文本按子串匹配（FPC 常规错误不打印号） |
| TARGET | `x86_64-win64` / `i386-win32` | 编译目标；i386 需 32 位编译器（M3 前补建） |
| OPT | 如 `-O2`、`-O3`，多开关空格分隔，可为空 | 编译开关 |
| ISSUE | 可选 | 上游 GitLab issue 编号（问题带语料必填） |

## 2. 约定（规范性）

1. 一文件一错：reject 语料每文件恰好呈现一个预期错误；
2. accept 语料必须伴随同名 `.out` oracle 文件（逐字节比对，Windows 行尾 CRLF）；
3. 无注解或注解非法的语料不得注册、不得计入通过（corpus-run 拦截）；
4. 语料全集 ↔ 注册列表 ↔ 登记表三方差集必须为 0（规范 §8.4）；
5. oracle 文件以二进制语义入库：`.git/info/attributes` 声明 `tests/conformance/accept/*.out -text`；
6. 语料文件名使用 ASCII（与官方 tbs/tbf 目录一致），避免编码歧义。

## 3. 示例

reject（负例）：

```pascal
{ %REQ=REQ-0201 %EXPECT=fail %DIAG=IE-200204021 %TARGET=i386-win32 %OPT=-O3 %ISSUE=42179 }
program tb42179;
begin
  { 一个文件只测一个错误 }
end.
```

accept（正例，oracle 为同名 .out 文件）：

```pascal
{ %REQ=REQ-0104 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT=-O2 }
program hello;
begin
  writeln('Hello, FPC 3.3.1 bootstrap smoke');
end.
```

> AI生成
