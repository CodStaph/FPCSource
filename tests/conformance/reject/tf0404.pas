{ %REQ=REQ-0304 %EXPECT=fail %DIAG=Incompatible_types %TARGET=x86_64-win64 %OPT= }
program tf0404;
{ S4 negative: static array constructor with wrong element count }
var
  a: array[1..3] of integer;
begin
  a := [1, 2, 3, 4];
end.
