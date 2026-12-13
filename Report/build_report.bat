@echo off
cd /d "%~dp0"
xelatex -interaction=nonstopmode -halt-on-error Lab5_PreReport_Shamsaei.tex
if errorlevel 1 exit /b 1
xelatex -interaction=nonstopmode -halt-on-error Lab5_PreReport_Shamsaei.tex
pause
