{ %REQ=REQ-0213 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= %ISSUE=41219 }
program tb41219;
{ #41219: specialized generic (via generic forward declaration) reports
  that it is not specialized: "Generics without specialization cannot be
  used as a type for a variable". Correct behavior: compiles, prints OK. }
{$mode objfpc}

type
  generic TMyClass<T> = class;

  generic TMyProc<T> = procedure(c: specialize TMyClass<T>); { <<< }

  generic TMyClass<T> = class
    proc: specialize TMyProc<T>;
  end;

begin
  WriteLn('OK');
end.
