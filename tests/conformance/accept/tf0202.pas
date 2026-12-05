{ %REQ=REQ-0302 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0202;
{ S2: digit separators (decimal and binary) }
{$modeswitch underscoreisseparator}
begin
  writeln(1_000_000, ' ', %10_10);
end.
