{ %REQ=REQ-0303 %EXPECT=fail %DIAG=Type_identifier_expected %TARGET=x86_64-win64 %OPT= }
program tf0305;
{ S3 negative: non-constant value passed to a generic const parameter }
{$mode objfpc}
type
  generic TArr<T; const N: integer> = array[1..N] of T;
var
  v: integer;
  a: specialize TArr<integer, v>;
begin
end.
