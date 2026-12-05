{ %REQ=REQ-0301 %EXPECT=fail %DIAG=Incompatible_types %TARGET=x86_64-win64 %OPT= }
program tf0105;
{ S1 negative: if expression branches with incompatible types }
{$modeswitch statementexpressions}
var
  s: string;
begin
  s := if 0 < 1 then 'Foo' else 32;
end.
