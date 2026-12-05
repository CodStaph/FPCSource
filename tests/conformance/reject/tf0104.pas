{ %REQ=REQ-0301 %EXPECT=fail %DIAG=Illegal_expression %TARGET=x86_64-win64 %OPT= }
program tf0104;
{ S1 negative: if expression WITHOUT modeswitch statementexpressions
  must be rejected (feature-gate sentinel) }
var
  x: integer;
  b: boolean;
begin
  b := true;
  x := if b then 1 else 2;
end.
