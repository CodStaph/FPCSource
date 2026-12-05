{ %REQ=REQ-0305 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0501;
{ S5: multiple active helpers for the same type (modeswitch multihelpers) }
{$mode objfpc}{$modeswitch typehelpers}{$modeswitch multihelpers+}
type
  TH1 = type helper for LongInt function Twice: integer; end;
  TH2 = type helper for LongInt function Thrice: integer; end;

function TH1.Twice: integer;
begin
  result := self * 2;
end;

function TH2.Thrice: integer;
begin
  result := self * 3;
end;

var
  x: integer;
begin
  x := 5;
  writeln(x.Twice, ' ', x.Thrice);
end.
