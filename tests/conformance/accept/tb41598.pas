{ %REQ=REQ-0212 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= %ISSUE=41598 }
program tb41598;
{ #41598: compiler EAccessViolation in IncRefCount (symtype.pas) when
  combining managed types, generics and nested types referencing the
  parent type. Correct behavior: compiles and prints OK. }
{$MODE OBJFPC}
{$MODESWITCH ADVANCEDRECORDS+}
type
   generic TManagedType <T> = record
      class operator Initialize(var Value: TManagedType);
      function Test(): T;
   end;

class operator TManagedType.Initialize(var Value: TManagedType);
begin
end;

function TManagedType.Test(): T;
begin
   Result := Default(T);
end;

type
   TRecord = record
      type
         TUnusedTypeDef = specialize TManagedType<TRecord>;
      var
         FManagedField: array of Integer; { any managed type }
   end;

begin
  WriteLn('OK');
end.
