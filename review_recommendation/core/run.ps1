$ErrorActionPreference = "Stop"
Write-Host "Starting Django Server..."
& "..\env\Scripts\python.exe" manage.py runserver
