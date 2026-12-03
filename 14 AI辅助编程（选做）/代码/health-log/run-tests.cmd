@echo off
chcp 65001 >nul
C:\Python314\python.exe -m unittest discover -s tests -v 2>&1
