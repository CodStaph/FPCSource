{ %REQ=REQ-0210 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT=-O2 %ISSUE=40854 }
program tb40854;
{ #40854: -O2 optimization breaks math in anonymous methods on a
  captured local variable (prints 1 instead of 1024). Reconstructed
  from the issue description (attachment not fetchable, 403). }
{$mode objfpc}
{$modeswitch anonymousfunctions}
{$modeswitch functionreferences}
type
  TProc = reference to procedure;

procedure Run;
var
  X: Integer;
  P: TProc;
begin
  X := 1;
  P := procedure
       begin
         X := X * 1024;
       end;
  P;
  WriteLn(X);
end;

begin
  Run;
end.
