{ %REQ=REQ-0303 %EXPECT=fail %DIAG=Generics_without_specialization %TARGET=x86_64-win64 %OPT= }
program tf0304;
{ S3 negative: specialize inside a generic procedure type declaration is
  currently rejected -- this is the known defect #41219 (M4 coupling
  survey blocker for forward-decl x specialize combinations). The entry
  documents the limitation and flips when the defect is fixed. }
{$mode objfpc}
type
  generic TMyClass<T> = class;
  generic TMyProc<T> = procedure(c: specialize TMyClass<T>);
  generic TMyClass<T> = class
    proc: specialize TMyProc<T>;
  end;
begin
end.
