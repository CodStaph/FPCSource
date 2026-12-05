{ %REQ=REQ-0305 %EXPECT=fail %DIAG=Forward_declaration_not_solved %TARGET=x86_64-win64 %OPT= }
program tf0504;
{ S5 negative: two helpers for the same type WITHOUT modeswitch
  multihelpers must be rejected (feature-gate sentinel) }
{$mode objfpc}{$modeswitch typehelpers}
type
  TH1 = type helper for LongInt function Twice: integer; end;
  TH2 = type helper for LongInt function Thrice: integer; end;
begin
end.
