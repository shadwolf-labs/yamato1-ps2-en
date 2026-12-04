@echo off
rem ------------------------------------------------------------------
rem  Loads Headhunter's PS2 program (SLUS_204.16, copied off the disc into
rem  out\extracted\headhunter\_disc by tools\ps2\disc_extract.py) into a
rem  Ghidra project and lets Ghidra analyse it (find functions and the
rem  links between them), then prints a short summary.
rem
rem  Uses the portable Ghidra 12.1.4 + Java 21 in devtools\, with the
rem  "Emotion Engine: Reloaded" add-on (PS2 processor support) installed in
rem  that copy only. $gp is set to 0x58E5F0 first (tools\re\ghidra\SetGp.java),
rem  so gp-relative accesses show real addresses. Result: Ghidra project out\ghidra\headhunter.gpr
rem  (ignored by git). Runs in this console only; no other windows.
rem  Option: --no-pause   don't wait for a key press at the end
rem ------------------------------------------------------------------
setlocal
cd /d "%~dp0"
for /d %%J in ("%~dp0devtools\jdk-21*") do set "JAVA_HOME=%%J"
set "GHIDRA=%~dp0devtools\ghidra_12.1.4_PUBLIC"
set "PROGRAM=%~dp0out\extracted\headhunter\_disc\SLUS_204.16"
if not defined JAVA_HOME goto missing
if not exist "%GHIDRA%\support\analyzeHeadless.bat" goto missing
if not exist "%PROGRAM%" (
    echo %PROGRAM% not found - copy it off the disc first:
    echo   python -I tools\ps2\disc_extract.py IMAGE out\extracted\headhunter\_disc SLUS_204.16
    goto fail
)
if not exist "out\ghidra" mkdir "out\ghidra"
call "%GHIDRA%\support\analyzeHeadless.bat" "%~dp0out\ghidra" headhunter ^
    -import "%PROGRAM%" -overwrite -processor r5900:LE:32:default ^
    -scriptPath "%~dp0tools\re\ghidra" -preScript SetGp.java 0x58E5F0 ^
    -postScript ProgramStats.java ^
    -log "%~dp0out\ghidra\import.log" || goto fail
echo.
echo === Done. Ghidra project: out\ghidra\headhunter.gpr ===
if /i not "%~1"=="--no-pause" pause
exit /b 0
:missing
echo Ghidra or Java not found in devtools\.
:fail
echo.
echo === FAILED - see the messages above (log: out\ghidra\import.log) ===
if /i not "%~1"=="--no-pause" pause
exit /b 1
