{ %REQ=REQ-0303 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0301;
{ S3: generic constant parameter (array bound) }
{$mode objfpc}
type
  generic TArr<T; const N: integer> = array[1..N] of T;
var
  a: specialize TArr<integer, 3>;
begin
  a[1] := 1; a[2] := 2; a[3] := 3;
  writeln(a[1] + a[2] + a[3], ' ', Length(a));
end.
