{ %REQ=REQ-0204 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= %ISSUE=42172 }
program tb42172;
{ #42172: internal error 200706091 on a case label range that starts
  below zero with an unsigned selector (3.2.2 compiles with warning). }
var
  q: QWord;
begin
  q := 5;
  case q of
    -3..0: WriteLn(1);
    2: WriteLn(2);
  end;
end.
