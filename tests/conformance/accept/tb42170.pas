{ %REQ=REQ-0205 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= %ISSUE=42170 }
program tb42170;
{ #42170: "Variable identifier expected" on [x] + [x..y] for a set of
  32 elements or less (small set in register rejected by const param). }
type
  TE = (ea, eb, ec, ed);
var
  s: set of TE;
  x, y: TE;
begin
  x := ea;
  y := ec;
  s := [x] + [x..y];
  WriteLn(ec in s);    { TRUE }
end.
