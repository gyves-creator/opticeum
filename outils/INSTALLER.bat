@echo off
chcp 65001 >nul
title Opticeum - installation du fichier du Bureau
echo.
echo  Installation de la mise a jour automatique de opticeum_en_cours.txt
echo  ------------------------------------------------------------------
set "DOSSIER=%LOCALAPPDATA%\opticeum"
if not exist "%DOSSIER%" mkdir "%DOSSIER%"
copy /Y "%~dp0opticeum_en_cours.ps1" "%DOSSIER%\opticeum_en_cours.ps1" >nul
if errorlevel 1 (
  echo  ERREUR : le fichier opticeum_en_cours.ps1 doit etre dans le meme dossier que INSTALLER.bat.
  pause
  exit /b 1
)
schtasks /Create /F /TN "Opticeum - articles en cours" /SC MINUTE /MO 30 /TR "powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File \"%DOSSIER%\opticeum_en_cours.ps1\"" >nul
if errorlevel 1 (
  echo  ERREUR : la tache planifiee n'a pas pu etre creee.
  pause
  exit /b 1
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%DOSSIER%\opticeum_en_cours.ps1"
echo.
echo  C'est fait. Le fichier opticeum_en_cours.txt est sur votre Bureau.
echo  Il se met a jour tout seul toutes les 30 minutes.
echo  (Tant que le site n'est pas en ligne, le fichier peut rester vide ou ne pas apparaitre.)
echo.
pause
