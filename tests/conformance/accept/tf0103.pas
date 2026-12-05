{ %REQ=REQ-0301 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0103;
{ S1: try expression (both paths: success and exception) }
{$mode objfpc}{$modeswitch statementexpressions}
uses
  SysUtils;
var
  a, b: string;
begin
  a := try IntToStr(42) except 'Error' end;
  b := try IntToStr(42 div StrToInt('0')) except 'Error' end;
  writeln(a, ' ', b);
end.
