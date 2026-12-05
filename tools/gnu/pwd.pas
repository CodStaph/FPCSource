{ native pwd helper for FPC makefiles (tools/gnu/pwd.pas)
  Rationale: BASEDIR in the generated Makefiles is computed from the output of
  pwd.exe found in PATH. The msys pwd (Git for Windows usr\bin) prints POSIX
  style paths (/d/...), which native ppcx64 cannot consume; the framework only
  converts /cygdrive/ prefixes. This native helper prints the Windows current
  directory with forward slashes (D:/...), which all sides accept.
  Built on demand by build.cmd with the bootstrap FPC 3.2.2. }
program pwd;
var
  d: string;
  i: integer;
begin
  GetDir(0, d);
  for i := 1 to Length(d) do
    if d[i] = '\' then
      d[i] := '/';
  writeln(d);
end.
