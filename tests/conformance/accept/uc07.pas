{ %REQ=REQ-0407 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program uc07;
{ 变更7 正例：comp 成为 Int64 的类型改名（而非别名）——判别性测试：
  comp 与 int64 形参可区分重载（若为别名则同参列表冲突被拒）。
  重载决议按实参类型选择。 }
{$mode objfpc}
procedure Q(x: comp); overload;
begin
  writeln('comp');
end;

procedure Q(x: int64); overload;
begin
  writeln('int64');
end;

begin
  Q(comp(1));
  Q(int64(2));
end.
