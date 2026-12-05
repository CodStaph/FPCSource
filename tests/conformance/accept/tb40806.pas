{ %REQ=REQ-0209 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= %ISSUE=40806 }
program tb40806;
{ #40806: object variables not captured correctly in nested procedures
  inside an anonymous method (AV or wrong value; correct run prints OK). }
{$mode delphi}
type
  TMyCapture = reference to procedure;

  TMyObj = class(TObject)
  private
    fValue: Integer;
  public
    procedure Test;
  end;

{ TMyObj }

procedure TMyObj.Test;
var
  LProc: TMyCapture;
begin
  fValue := 50;

  LProc :=
    procedure
      procedure _Sub;
      begin
        if fValue <> 50 then
          Halt(1);
      end;
    begin
      _Sub;
    end;

  LProc();
end;

var
  O: TMyObj;
begin
  O := TMyObj.Create;
  O.Test;
  O.Free;
  WriteLn('OK');
end.
