{ %REQ=REQ-0401 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program uc01b;
{ 变更1 正例：新规则下显式加括号的形态正确求值 }
{$mode objfpc}
type
  TFoo = class end;
var
  b, x: boolean;
  o: TObject;
begin
  o := TFoo.Create;
  x := true;
  b := x = (o is TFoo);
  writeln(b);
end.
