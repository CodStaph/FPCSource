{ %REQ=REQ-0305 %EXPECT=fail %DIAG=Syntax_error %TARGET=x86_64-win64 %OPT= }
program tf0505;
{ S5 negative: prefixed attribute syntax [TAttr] in objfpc mode without
  modeswitch prefixedattributes must be rejected (feature-gate sentinel) }
{$mode objfpc}
type
  TAttr = class(TCustomAttribute) end;
  [TAttr]
  TFoo = class end;
begin
end.
