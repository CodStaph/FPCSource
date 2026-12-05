{ %REQ=REQ-0303 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0302;
{ S3: multiple generic constant parameters (low and high array bounds) }
{$mode objfpc}
type
  generic TBounded<T; const Lo, Hi: integer> = array[Lo..Hi] of T;
var
  a: specialize TBounded<integer, 1, 3>;
begin
  a[1] := 1; a[2] := 2; a[3] := 3;
  writeln(a[1] + a[2] + a[3], ' ', Length(a));
end.
