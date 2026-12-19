# Mode heros : met au premier plan la fenetre du perso dont c'est le tour en combat.
# Le serveur ecrit le nom du perso dans logs\tour.txt a chaque nouveau tour.
$ErrorActionPreference = 'SilentlyContinue'
$fichier = Join-Path $PSScriptRoot '..\logs\tour.txt'

Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class Fenetre {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int n);
    [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
    [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, UIntPtr e);
    public static void Activer(IntPtr h) {
        if (IsIconic(h)) ShowWindow(h, 9);
        keybd_event(0x12, 0, 0, UIntPtr.Zero);      // Alt : autorise le changement de premier plan
        SetForegroundWindow(h);
        keybd_event(0x12, 0, 2, UIntPtr.Zero);
    }
}
"@

Write-Host "Changement de fenetre automatique actif. Ferme cette fenetre pour l'arreter."
$dernier = ''
$date = [datetime]::MinValue
while ($true) {
    Start-Sleep -Milliseconds 300
    if ($Url) {
        $nom = (Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 2).Content
        if ($nom -is [byte[]]) { $nom = [Text.Encoding]::UTF8.GetString($nom) }
        $nom = "$nom".Trim()
        if (-not $nom -or $nom -eq $dernier) { continue }
    } else {
        $info = Get-Item $fichier
        if (-not $info -or $info.LastWriteTime -eq $date) { continue }
        $date = $info.LastWriteTime
        $nom = (Get-Content $fichier -Raw -Encoding UTF8).Trim()
        if (-not $nom) { continue }
    }
    $proc = Get-Process -Name 'Dofus Retro' | Where-Object { $_.MainWindowTitle -like "$nom - *" } | Select-Object -First 1
    if ($proc) {
        [Fenetre]::Activer($proc.MainWindowHandle)
        if ($nom -ne $dernier) { Write-Host "Tour de $nom" ; $dernier = $nom }
    }
}
