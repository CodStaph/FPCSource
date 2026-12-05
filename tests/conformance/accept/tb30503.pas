{ %REQ=REQ-0207 %EXPECT=pass %DIAG=- %TARGET=x86_64-win64 %OPT= %ISSUE=30503 }
program tb30503;
{ #30503: parser fails on TArray<TArray<Double>>.Create (dynamic array
  constructors inside nested generic array types). }
{$MODE DELPHI}
var
  Test: TArray<TArray<Double>>;
begin
  Test := TArray<TArray<Double>>.Create(
    TArray<Double>.Create(0.0),
    TArray<Double>.Create(1.0)
  );
  WriteLn(Length(Test), ' ', Length(Test[0]), ' ', Length(Test[1]));
end.
