{ %REQ=REQ-0104 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT=-O2 }
program floatstr;
var
  s: string;
  x: double;
begin
  x := 3.14159265;
  writeln(x:0:5);
  str(x:0:5, s);
  writeln(s);
end.
