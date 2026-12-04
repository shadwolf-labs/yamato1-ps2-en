@echo off
rem ------------------------------------------------------------------
rem  Exports the analysed Ghidra project (made by ghidra_analyze.bat) as
rem  text for searching: every function decompiled to C-like code
rem  (decomp.c), a function list (functions.tsv) and the strings with the
rem  functions that use them (strings.tsv). Output: out\ghidra\export
rem  (ignored by git: it is derived from the game's code).
rem  Runs in this console only; no other windows.
rem  Option: --no-pause   don't wait for a key press at the end
rem ------------------------------------------------------------------
setlocal
cd /d "%~dp0"
for /d %%J in ("%~dp0devtools\jdk-21*") do set "JAVA_HOME=%%J"
set "GHIDRA=%~dp0devtools\ghidra_12.1.4_PUBLIC"
if not exist "out\ghidra\headhunter.gpr" (
    echo Run ghidra_analyze.bat first.
    goto fail
)
call "%GHIDRA%\support\analyzeHeadless.bat" "%~dp0out\ghidra" headhunter ^
    -process SLUS_204.16 -noanalysis -readOnly ^
    -scriptPath "%~dp0tools\re\ghidra" -postScript ExportAll.java "%~dp0out\ghidra\export" ^
    -log "%~dp0out\ghidra\export.log" || goto fail
echo.
echo === Done: out\ghidra\export ===
if /i not "%~1"=="--no-pause" pause
exit /b 0
:fail
echo === FAILED - see out\ghidra\export.log ===
if /i not "%~1"=="--no-pause" pause
exit /b 1
