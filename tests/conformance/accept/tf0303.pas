{ %REQ=REQ-0303 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0303;
{ S3: generic forward declaration (basic form: class forward + later
  full declaration + specialization as field type) }
{$mode objfpc}
type
  generic TFwd<T> = class;

  generic TUse<T> = class
    f: specialize TFwd<T>;
  end;

  generic TFwd<T> = class
    v: T;
  end;

var
  x: specialize TUse<integer>;
begin
  x := specialize TUse<integer>.Create;
  x.f := specialize TFwd<integer>.Create;
  x.f.v := 7;
  writeln(x.f.v);
  x.f.Free;
  x.Free;
end.
