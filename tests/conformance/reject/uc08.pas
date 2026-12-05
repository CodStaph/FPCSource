{ %REQ=REQ-0408 %EXPECT=fail %DIAG=Overloaded_functions %TARGET=x86_64-win64 %OPT= }
program uc08;
{ 变更8 负例：仅结果类型不同的例程不再视为可重载 }
{$mode objfpc}
function F(x: integer): integer; overload;
begin
  result := x;
end;

function F(x: integer): string; overload;
begin
  result := 'x';
end;

begin
  writeln(F(1));
end.
