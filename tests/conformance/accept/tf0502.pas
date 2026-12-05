{ %REQ=REQ-0305 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0502;
{ S5: custom attribute with parameter on a class (delphi mode) }
{$mode delphi}
type
  TAttr = class(TCustomAttribute)
  public
    value: integer;
    constructor Create(v: integer);
  end;

  [TAttr(7)]
  TFoo = class
  end;

constructor TAttr.Create(v: integer);
begin
  value := v;
end;

begin
  writeln('OK');
end.
