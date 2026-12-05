{ %REQ=REQ-0304 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0403;
{ S4: "type of" inquiry + Copy on open array parameter }
{$mode objfpc}
procedure P(const a: array of integer);
var
  b: array of integer;
begin
  b := Copy(a);
  writeln(Length(b));
end;

var
  g: integer;
  c: array of integer;
begin
  g := 42;
  SetLength(c, 3);
  P(c);
  writeln(sizeof(type of g));
end.
