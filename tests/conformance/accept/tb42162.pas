{ %REQ=REQ-0202 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT=-O2 %ISSUE=42162 }
program tb42162;
{ #42162: -O2 tail recursion elimination breaks a recursive routine whose
  parameters are captured by an anonymous function (endless loop). }
{$mode objfpc}{$modeswitch anonymousfunctions}{$modeswitch functionreferences}
type
  TProc = reference to procedure;
var
  Keep: TProc;
  Total, N: Integer;

function Val(i: Integer): Integer;
begin
  Result := i;
end;

procedure Rec(i, s: Integer);
var
  v: Integer;
begin
  if i > N then begin Total := s; exit; end;
  v := Val(i);
  if v > 0 then
    Rec(i + 1, s + v)                                  { tail call }
  else
    Keep := procedure begin Rec(i + 1, s + v) end;     { captures i and s; never run }
end;

begin
  N := 1000;
  Rec(1, 0);
  writeln('sum=', Total);
end.
