{ %REQ=REQ-0301 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0101;
{ S1: if expression (modeswitch statementexpressions) }
{$mode objfpc}{$modeswitch statementexpressions}
var
  x, y: integer;
  b: boolean;
begin
  b := true;
  x := if b then 1 else 2;
  y := if not b then 10 else 20;
  writeln(x, ' ', y);
end.
