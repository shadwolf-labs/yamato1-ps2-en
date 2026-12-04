@echo off
rem ------------------------------------------------------------------
rem  Applies our function names to the Ghidra project (made by
rem  ghidra_analyze.bat): tools\re\names.tsv (hand-made, with confidence
rem  levels) and out\ghidra\modules.tsv (source-file labels made by
rem  tools\re\modules.py), the script command handlers (Script_Cmd_NNN, from
rem  tools\re\script_commands.py), then re-exports the decompiled code.
rem  Runs in this console only; no other windows.
rem  Option: --no-pause   don't wait for a key press at the end
rem ------------------------------------------------------------------
setlocal
cd /d "%~dp0"
for /d %%J in ("%~dp0devtools\jdk-21*") do set "JAVA_HOME=%%J"
set "GHIDRA=%~dp0devtools\ghidra_12.1.4_PUBLIC"
set "PY=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
if not exist "out\ghidra\headhunter.gpr" (
    echo Run ghidra_analyze.bat first.
    goto fail
)
"%PY%" -I "%~dp0tools\re\modules.py" || goto fail
"%PY%" -I "%~dp0tools\re\script_commands.py" || goto fail
call "%GHIDRA%\support\analyzeHeadless.bat" "%~dp0out\ghidra" headhunter ^
    -process SLUS_204.16 -noanalysis ^
    -scriptPath "%~dp0tools\re\ghidra" ^
    -postScript ApplyNames.java "%~dp0tools\re\names.tsv" "%~dp0out\ghidra\modules.tsv" "%~dp0out\ghidra\script_command_names.tsv" ^
    -log "%~dp0out\ghidra\names.log" || goto fail
call "%~dp0ghidra_export.bat" --no-pause || goto fail
rem  The command signatures need the fresh export:
"%PY%" -I "%~dp0tools\re\script_commands.py" || goto fail
echo.
echo === Done: names applied, export refreshed ===
if /i not "%~1"=="--no-pause" pause
exit /b 0
:fail
echo === FAILED - see out\ghidra\names.log ===
if /i not "%~1"=="--no-pause" pause
exit /b 1
