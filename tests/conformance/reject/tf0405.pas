{ %REQ=REQ-0304 %EXPECT=fail %DIAG=Incompatible_types %TARGET=x86_64-win64 %OPT= }
program tf0405;
{ S4 negative: static array constructor with string element in an
  integer array }
var
  a: array[1..3] of integer;
begin
  a := [1, 2, 'abc'];
end.
