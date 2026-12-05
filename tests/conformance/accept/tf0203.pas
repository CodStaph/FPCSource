{ %REQ=REQ-0302 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0203;
{ S2: is not / not in operators and NameOf }
{$mode objfpc}{$modeswitch reorderedoperators}
type
  TFoo = class end;
var
  o: TObject;
  s: set of byte;
begin
  o := TFoo.Create;
  s := [1, 2];
  writeln(o is not TFoo);
  writeln(3 not in s);
  writeln(NameOf(s));
  o.Free;
end.
