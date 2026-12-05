{ %REQ=REQ-0211 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= %ISSUE=40357 }
program tb40357;
{ #40357: compiler fails to resolve Self in an anonymous function for
  an "array of xxx" parameter (access violation at runtime; correct
  run prints 11 three times). }
{$mode objfpc}
{$ModeSwitch anonymousfunctions}
{$ModeSwitch functionreferences}

type
  TIntArray = array of Integer;
  TMyProc = reference to procedure;

  TMyObj = class
  public
    procedure DoInt(const aProc: TMyProc);
    function GetIntArray: TIntArray; virtual;
    procedure Test;
  end;

{ TMyObj }

procedure TMyObj.DoInt(const aProc: TMyProc);
begin
  aProc;
end;

function TMyObj.GetIntArray: TIntArray;
begin
  Result := [11];
end;

procedure WriteToConsole(const aArray: array of Integer);
var
  I: Integer;
begin
  for I in aArray do
    Writeln(I);
end;

procedure TMyObj.Test;
begin
  WriteToConsole(GetIntArray); { this works }

  DoInt(
    procedure
    var
      S: TMyObj;
    begin
      S := Self;
      WriteToConsole(S.GetIntArray); { this works }
      WriteToConsole(GetIntArray); { ERROR: compiler fails to resolve Self correctly }
    end);
end;

var
  O: TMyObj;
begin
  O := TMyObj.Create;
  O.Test;
  O.Free;
end.
