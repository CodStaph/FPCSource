{ %REQ=REQ-0203 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT=-O3 %ISSUE=42173 }
program tb42173;
{ #42173: Str(x:12, s) into string[8] gives another text at -O3 than at
  -O2 when x is a constant (constant folding vs runtime helper order). }
var
  s: string[8];
  x: LongInt;
begin
  { the value is known when compiling }
  Str(-2147483647:12, s);
  WriteLn('[', s, ']');
  { the value is read when the program runs }
  Val('-2147483647', x);
  Str(x:12, s);
  WriteLn('[', s, ']');
end.
