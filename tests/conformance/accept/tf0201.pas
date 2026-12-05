{ %REQ=REQ-0302 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0201;
{ S2: binary literals }
begin
  writeln(%1010, ' ', %11110000);
end.
