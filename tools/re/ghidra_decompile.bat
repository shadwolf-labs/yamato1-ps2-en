@echo off
rem  Decompile functions by address (creating them if analysis missed them) into out\ghidra\fn\ADDR.c
rem  usage: tools\re\ghidra_decompile.bat 001012e0 0010bbd0 ...
setlocal
cd /d "%~dp0..\.."
for /d %%J in ("%CD%\devtools\jdk-21*") do set "JAVA_HOME=%%J"
set "GHIDRA=%CD%\devtools\ghidra_12.1.4_PUBLIC"
call "%GHIDRA%\support\analyzeHeadless.bat" "%CD%\out\ghidra" yamato ^
    -process SLPS_250.80 -noanalysis ^
    -scriptPath "%CD%\tools\re\ghidra" -postScript DecompileList.java "%CD%\out\ghidra\fn" %* ^
    -log "%CD%\out\ghidra\decompile.log" || exit /b 1
exit /b 0
