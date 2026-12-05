{ %REQ=REQ-0302 %EXPECT=fail %DIAG=Syntax_error %TARGET=x86_64-win64 %OPT= }
program tf0205;
{ S2 negative: invalid binary literal (%1012 contains digit 2) }
begin
  writeln(%1012);
end.
