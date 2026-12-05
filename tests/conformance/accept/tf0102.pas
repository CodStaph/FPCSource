{ %REQ=REQ-0301 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0102;
{ S1: case expression }
{$mode objfpc}{$modeswitch statementexpressions}
var
  s: string;
  i: integer;
begin
  i := 5;
  s := case i of
          0: 'Foo';
          5: 'Bar';
        else
          'Baz'
        end;
  writeln(s);
end.
