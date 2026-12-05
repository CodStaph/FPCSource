{ %REQ=REQ-0406 %EXPECT=fail %DIAG=Enumeration_symbols %TARGET=x86_64-win64 %OPT= }
program uc06;
{ 变更6 负例：枚举显式值限定 low(longint)..high(longint)，
  超界值（3000000000 > 2147483647）被拒绝 }
type
  TEnum = (e1 = 3000000000);
begin
end.
