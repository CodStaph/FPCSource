{ %REQ=REQ-0401 %EXPECT=fail %DIAG=Operator_is_not_overloaded %TARGET=x86_64-win64 %OPT= }
program uc01a;
{ 变更1 负例：is 优先级降为比较级后，旧式裸链 b := x = o is TFoo
  被解析为 ((x = o) is TFoo) 类形态而拒绝——补救为加括号（uc01b） }
{$mode objfpc}
type
  TFoo = class end;
var
  b, x: boolean;
  o: TObject;
begin
  o := TFoo.Create;
  x := true;
  b := x = o is TFoo;
end.
