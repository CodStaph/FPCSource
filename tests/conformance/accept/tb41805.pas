{ %REQ=REQ-0206 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= %ISSUE=41805 }
program tb41805;
{ #41805: implicit function specialization with literal values computes
  wrong results (LHS literal not handled: -56 instead of 200). }
{$mode objfpc}{$modeswitch implicitfunctionspecialization}
generic function Add<T>(a, b: T): T;
begin
  Result := a + b;
end;
var
  i: byte = 100;
begin
  writeln(Add(100, 100));       { fails: should be 200 }
  writeln(Add(100, byte(100))); { fails: should be 200 }
  writeln(Add(byte(100), i));   { passes }
  writeln(Add(i, 100));         { passes }
  writeln(Add(i, i));           { passes }
  writeln;
  writeln(specialize Add<byte>(100, 100));
  writeln(specialize Add<byte>(100, byte(100)));
  writeln(specialize Add<byte>(byte(100), i));
  writeln(specialize Add<byte>(i, 100));
  writeln(specialize Add<byte>(i, i));
end.
