{ %REQ=REQ-0302 %EXPECT=fail %DIAG=Operator_is_not_overloaded %TARGET=x86_64-win64 %OPT= }
program tf0204;
{ S2 negative: "is not" without modeswitch reorderedoperators must be
  rejected (feature-gate sentinel) }
{$mode objfpc}
type
  TFoo = class end;
var
  o: TObject;
begin
  o := TFoo.Create;
  writeln(o is not TFoo);
  o.Free;
end.
