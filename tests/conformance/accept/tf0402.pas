{ %REQ=REQ-0304 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0402;
{ S4: align modifier on a record ("end align N") + IsConstValue intrinsic }
{$mode objfpc}{$modeswitch advancedrecords}
type
  TRec = record
    a: byte;
    b: longint;
    c: byte;
  end align 8;
var
  x: integer;
begin
  x := 5;
  writeln(sizeof(TRec), ' ', IsConstValue(1), ' ', IsConstValue(x));
end.
