{ %REQ=REQ-0208 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= %ISSUE=40403 }
program tb40403;
{ #40403: object context (inherited) not passed correctly into an
  anonymous function: prints 1 instead of 334455. Deterministic
  reduction of the issue repro (address prints removed). }
{$mode objfpc}
{$modeswitch FunctionReferences}
{$modeswitch AnonymousFunctions}
type
  TProc = reference to procedure;

  TMyClass1 = class
  protected
    FTag: Integer;
  public
    constructor Create(const ATag: Integer);
    procedure Execute; virtual;
  end;

  TMyClass2 = class(TMyClass1)
  public
    procedure Execute; override;
  end;

procedure CallProc(const AProc: TProc);
begin
  if Assigned(AProc) then
    AProc();
end;

{ TMyClass1 }

constructor TMyClass1.Create(const ATag: Integer);
begin
  FTag := ATag;
end;

procedure TMyClass1.Execute;
begin
  WriteLn(FTag);
end;

{ TMyClass2 }

procedure TMyClass2.Execute;
begin
  CallProc(
    procedure
    begin
      inherited Execute;
    end);
end;

var
  LMyClass: TMyClass2;
begin
  LMyClass := TMyClass2.Create(334455);
  try
    LMyClass.Execute;
  finally
    LMyClass.Free;
  end;
end.
