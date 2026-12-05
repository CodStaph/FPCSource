{ %REQ=REQ-0304 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0401;
{ S4: static array constructor (assignment of [..] literal to static array) }
var
  a: array[1..3] of integer;
begin
  a := [1, 2, 3];
  writeln(a[1] + a[2] + a[3]);
end.
