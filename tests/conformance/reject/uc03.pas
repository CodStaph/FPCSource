{ %REQ=REQ-0403 %EXPECT=fail %DIAG=Incompatible_types %TARGET=x86_64-win64 %OPT= }
program uc03;
{ 变更3 负例：常规数组不再隐式转换为动态数组（赋值语境；
  实参语境同拒——补记：modeswitch arraytodynarray 于两种语境均未
  恢复，实测见 results/m6-verification.md 过程事件） }
{$mode objfpc}
var
  d: array of integer;
  s: array[1..3] of integer;
begin
  s[1] := 1;
  d := s;
  writeln(Length(d));
end.
