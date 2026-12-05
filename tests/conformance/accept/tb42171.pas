{ %REQ=REQ-0201 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= %ISSUE=42171 }
program tb42171;
{ #42171: inlined function comparison ignores narrowing conversion of
  the argument to the parameter type (miscompile at every -O level). }
{$mode objfpc}
function negative(right: LongInt): Boolean; inline;
begin
  Result := right < 0;
end;

procedure test;
var
  q: QWord;
begin
  q := 3577872107;          { LongInt(q) = -717095189 }
  WriteLn(negative(q));     { TRUE expected }
  WriteLn(LongInt(q) < 0);  { TRUE }
end;

begin
  test;
end.
