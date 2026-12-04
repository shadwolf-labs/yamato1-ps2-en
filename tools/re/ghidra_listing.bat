@echo off
rem ------------------------------------------------------------------
rem  Writes the disassembly of address ranges to a text file.
rem  Usage: ghidra_listing.bat OUT.txt START END [START END ...]  (hex)
rem  Runs in this console only; output belongs in out\ (ignored by git).
rem ------------------------------------------------------------------
setlocal
cd /d "%~dp0"
for /d %%J in ("%~dp0devtools\jdk-21*") do set "JAVA_HOME=%%J"
set "GHIDRA=%~dp0devtools\ghidra_12.1.4_PUBLIC"
call "%GHIDRA%\support\analyzeHeadless.bat" "%~dp0out\ghidra" headhunter ^
    -process SLUS_204.16 -noanalysis -readOnly ^
    -scriptPath "%~dp0tools\re\ghidra" -postScript DumpListing.java %* ^
    -log "%~dp0out\ghidra\listing.log"
