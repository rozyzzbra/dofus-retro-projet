@echo off
rem Ouvre le port 8080 (page d'inscription) aux seuls appareils Tailscale.
net session >nul 2>&1 || (powershell -Command "Start-Process '%~f0' -Verb RunAs" & exit /b)
powershell -NoProfile -Command "Get-NetFirewallRule -DisplayName 'StarLoco Tailscale*' -ErrorAction SilentlyContinue | Remove-NetFirewallRule; New-NetFirewallRule -DisplayName 'StarLoco Tailscale (80,450,5555,8080,8082)' -Direction Inbound -Protocol TCP -LocalPort 80,450,5555,8080,8082 -RemoteAddress 100.64.0.0/10 -Action Allow -Profile Any | Out-Null; Write-Host 'Pare-feu OK'"
pause
