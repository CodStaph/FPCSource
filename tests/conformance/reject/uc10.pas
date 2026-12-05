{ %REQ=REQ-0410 %EXPECT=fail %DIAG=no_valid_name %TARGET=x86_64-win64 %OPT= }
program uc10;
{ 变更10 负例：无名称（无 GUID）的 CORBA/raw 接口不能再用 as 运算符 }
{$mode delphi}{$interfaces corba}
type
  IFoo = interface
    procedure Foo;
  end;

  TFoo = class(TObject, IFoo)
    procedure Foo;
  end;

var
  o: TObject;
  i: IFoo;
begin
  o := TFoo.Create;
  i := o as IFoo;
  o.Free;
end.
