{ %REQ=REQ-0104 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT=-O2 }
program hello;
begin
  writeln('Hello, FPC 3.3.1 bootstrap smoke');
end.
