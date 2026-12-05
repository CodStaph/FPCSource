{ %REQ=REQ-0305 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= }
program tf0503;
{ S5: extended RTTI (explicit published property visibility) queried at
  runtime via TypInfo (RTL sample, variant-free API) }
{$mode objfpc}{$M+}
uses
  TypInfo;
type
  {$RTTI EXPLICIT PROPERTIES([vcPublished])}
  TFoo = class
  private
    Fv: integer;
  published
    property pub: integer read Fv write Fv;
  end;
var
  o: TFoo;
  pi: PPropInfo;
begin
  o := TFoo.Create;
  o.pub := 42;
  pi := GetPropInfo(o, 'pub');
  writeln(GetInt64Prop(o, pi));
  o.Free;
end.
