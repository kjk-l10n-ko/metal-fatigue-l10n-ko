param(
    [Parameter(Mandatory=$true)][string]$GameDir,
    [Parameter(Mandatory=$true)][string]$OutDir
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type @'
using System;
using System.Runtime.InteropServices;
public class K {
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
}
'@
function Key([byte]$vk, [byte]$scan) {
    [K]::keybd_event($vk, $scan, 0, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 60
    [K]::keybd_event($vk, $scan, 2, [UIntPtr]::Zero)
}
function Shot([string]$path) {
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
    $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Write-Output "saved $path $($b.Width)x$($b.Height)"
}
$OutDir = [System.IO.Path]::GetFullPath($OutDir)
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$exe = Join-Path $GameDir 'MFatigue.exe'
$p = Start-Process -FilePath $exe -WorkingDirectory $GameDir -PassThru
try {
    Start-Sleep -Seconds 14
    Key 0x0D 0x1C
    Start-Sleep -Seconds 4
    Shot (Join-Path $OutDir 'faction.png')
    Key 0x1B 0x01
    Start-Sleep -Seconds 1
    Key 0x1B 0x01
    Start-Sleep -Seconds 3
    Shot (Join-Path $OutDir 'quit.png')
} finally {
    if (-not $p.HasExited) { $p.Kill() }
}
