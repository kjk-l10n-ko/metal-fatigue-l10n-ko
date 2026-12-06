param(
    [Parameter(Mandatory=$true)][string]$GameDir,
    [Parameter(Mandatory=$true)][string]$OutDir,
    [string]$Steps = "wait:10000;shot:start",
    [int]$AttachPid = 0,
    [switch]$Keep
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type @'
using System;
using System.Runtime.InteropServices;
public class Input {
    [StructLayout(LayoutKind.Sequential)] public struct MOUSEINPUT { public int dx,dy; public uint mouseData, dwFlags, time; public IntPtr extra; }
    [StructLayout(LayoutKind.Sequential)] public struct KEYBDINPUT { public ushort wVk, wScan; public uint dwFlags, time; public IntPtr extra; }
    [StructLayout(LayoutKind.Explicit)] public struct INPUT { [FieldOffset(0)] public uint type; [FieldOffset(4)] public MOUSEINPUT mi; [FieldOffset(4)] public KEYBDINPUT ki; }
    [DllImport("user32.dll", SetLastError=true)] public static extern uint SendInput(uint n, INPUT[] inputs, int size);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
    [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] public static extern bool GetCursorPos(out POINT p);
    [DllImport("user32.dll")] public static extern void mouse_event(uint flags, int dx, int dy, uint data, UIntPtr extra);
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint msg, IntPtr w, IntPtr l);
    public struct POINT { public int X,Y; }
    public struct RECT { public int L,T,R,B; }
    public static int VW = 1024, VH = 768;
    public static void SetScreen(int w, int h) { VW = w; VH = h; }
    public static void Key(ushort vk, ushort scan) {
        INPUT[] a = new INPUT[2];
        a[0].type = 1; a[0].ki.wVk = vk; a[0].ki.wScan = scan; a[0].ki.dwFlags = 0;
        a[1].type = 1; a[1].ki.wVk = vk; a[1].ki.wScan = scan; a[1].ki.dwFlags = 2;
        SendInput(2, a, Marshal.SizeOf(typeof(INPUT)));
    }
    public static void MouseAbs(int x, int y, uint flags) {
        INPUT[] a = new INPUT[1];
        a[0].type = 0;
        a[0].mi.dx = (int)((long)x * 65535 / (VW - 1));
        a[0].mi.dy = (int)((long)y * 65535 / (VH - 1));
        a[0].mi.dwFlags = 0xC001 | flags; // ABSOLUTE | VIRTUALDESK | move | flags
        SendInput(1, a, Marshal.SizeOf(typeof(INPUT)));
    }
}
'@
[Input]::SetProcessDPIAware() | Out-Null
$vs0 = [System.Windows.Forms.SystemInformation]::VirtualScreen
[Input]::SetScreen($vs0.Width, $vs0.Height)
function Get-ClientRect([IntPtr]$h) {
    $r = New-Object Input+RECT
    [Input]::GetClientRect($h, [ref]$r) | Out-Null
    $o = New-Object Input+POINT
    $o.X = 0; $o.Y = 0
    [Input]::ClientToScreen($h, [ref]$o) | Out-Null
    return @{ X = $o.X; Y = $o.Y; W = $r.R - $r.L; H = $r.B - $r.T }
}
function Focus-Game {
    $p.Refresh()
    if ($p.HasExited) { return }
    $h = $p.MainWindowHandle
    if ($h -eq 0) { return }
    [Input]::ShowWindow($h, 9) | Out-Null   # SW_RESTORE
    Start-Sleep -Milliseconds 120
    [Input]::SetForegroundWindow($h) | Out-Null
}
$OutDir = [System.IO.Path]::GetFullPath($OutDir)
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$done = $false
if ($AttachPid -gt 0) {
    $p = Get-Process -Id $AttachPid
    $done = $true   # never kill an attached instance
} else {
    $exe = Join-Path $GameDir 'MFatigue.exe'
    $p = Start-Process -FilePath $exe -WorkingDirectory $GameDir -PassThru
}
try {
    if ($AttachPid -eq 0) { Start-Sleep -Milliseconds 1200 }
    $p.Refresh()
    if (-not $p.HasExited -and $p.MainWindowHandle -ne 0) {
        [Input]::ShowWindow($p.MainWindowHandle, 5) | Out-Null
        [Input]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
    }
    foreach ($step in ($Steps -split ';')) {
        if ([string]::IsNullOrWhiteSpace($step)) { continue }
        $kv = $step -split ':', 2
        $verb = $kv[0].Trim().ToLower()
        $arg = if ($kv.Count -gt 1) { $kv[1].Trim() } else { '' }
        switch ($verb) {
            'wait' { Start-Sleep -Milliseconds ([int]$arg) }
            'fg' { Focus-Game }
            'key' {
                Focus-Game
                $parts = $arg -split ','
                $vk = [Convert]::ToUInt16($parts[0], 16)
                $scan = if ($parts.Count -gt 1) { [Convert]::ToUInt16($parts[1], 16) } else { 0 }
                [Input]::Key($vk, $scan)
            }
            'move' {
                $xy = $arg -split ','
                [Input]::SetCursorPos([int]$xy[0], [int]$xy[1]) | Out-Null
            }
            'click' {
                Focus-Game
                $xy = $arg -split ','
                [Input]::MouseAbs([int]$xy[0], [int]$xy[1], 0x0000)
                Start-Sleep -Milliseconds 80
                [Input]::MouseAbs([int]$xy[0], [int]$xy[1], 0x0002)
                Start-Sleep -Milliseconds 180
                [Input]::MouseAbs([int]$xy[0], [int]$xy[1], 0x0004)
                $cur = New-Object Input+POINT; [Input]::GetCursorPos([ref]$cur) | Out-Null
                Write-Output ("cursor now=$($cur.X),$($cur.Y)")
            }
            'shot' {
                Focus-Game
                $vs = [System.Windows.Forms.SystemInformation]::VirtualScreen
                $bmp = New-Object System.Drawing.Bitmap $vs.Width, $vs.Height
                $g = [System.Drawing.Graphics]::FromImage($bmp)
                $g.CopyFromScreen($vs.X, $vs.Y, 0, 0, $vs.Size)
                $path = Join-Path $OutDir ($arg + '.png')
                $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
                $g.Dispose(); $bmp.Dispose()
                $p.Refresh()
                Write-Output ("shot {0} exited={1} hwnd={2} rect={3}" -f $path, $p.HasExited, $p.MainWindowHandle, $(if(-not $p.HasExited){$r=New-Object Input+RECT; [Input]::GetWindowRect($p.MainWindowHandle,[ref]$r)|Out-Null; "$($r.L),$($r.T),$($r.R),$($r.B)"}else{"-"}))
            }
            'altenter' {
                Focus-Game
                [Input]::Key(0x12, 0x38)
                Start-Sleep -Milliseconds 120
                [Input]::Key(0x0D, 0x1C)
                Start-Sleep -Milliseconds 120
                $p.Refresh()
                Write-Output ("altenter hwnd=" + $p.MainWindowHandle + " rect=" + $(if(-not $p.HasExited){$rr=New-Object Input+RECT;[Input]::GetWindowRect($p.MainWindowHandle,[ref]$rr)|Out-Null;"$($rr.L),$($rr.T),$($rr.R),$($rr.B)"}else{"-"}))
            }
            'wclick' {
                Focus-Game
                $xy = $arg -split ','
                $p.Refresh()
                $c = Get-ClientRect $p.MainWindowHandle
                $sx = $c.X + [int]$xy[0]; $sy = $c.Y + [int]$xy[1]
                [Input]::SetCursorPos($sx, $sy) | Out-Null
                Start-Sleep -Milliseconds 120
                [Input]::mouse_event(0x0002, 0, 0, 0, [UIntPtr]::Zero)
                Start-Sleep -Milliseconds 180
                [Input]::mouse_event(0x0004, 0, 0, 0, [UIntPtr]::Zero)
                $cur = New-Object Input+POINT; [Input]::GetCursorPos([ref]$cur) | Out-Null
                Write-Output ("cursor now=$($cur.X),$($cur.Y)")
                Write-Output ("wclick client=$($xy[0]),$($xy[1]) screen=$sx,$sy clientOrigin=$($c.X),$($c.Y) size=$($c.W)x$($c.H)")
            }
            'rmove' {
                Focus-Game
                $xy = $arg -split ','
                [Input]::mouse_event(0x0001, [int]$xy[0], [int]$xy[1], 0, [UIntPtr]::Zero)
                Start-Sleep -Milliseconds 120
                Write-Output "rmove $($xy[0]),$($xy[1])"
            }
            'rclick' {
                Focus-Game
                [Input]::mouse_event(0x0002, 0, 0, 0, [UIntPtr]::Zero)
                Start-Sleep -Milliseconds 160
                [Input]::mouse_event(0x0004, 0, 0, 0, [UIntPtr]::Zero)
                Write-Output "rclick"
            }
            'pclick' {
                Focus-Game
                $xy = $arg -split ','
                $x = [int]$xy[0]; $y = [int]$xy[1]
                $lp = [IntPtr](($y -shl 16) -bor ($x -band 0xFFFF))
                $p.Refresh()
                [Input]::PostMessage($p.MainWindowHandle, 0x0200, [IntPtr]::Zero, $lp) | Out-Null
                Start-Sleep -Milliseconds 100
                [Input]::PostMessage($p.MainWindowHandle, 0x0201, [IntPtr]1, $lp) | Out-Null
                Start-Sleep -Milliseconds 150
                [Input]::PostMessage($p.MainWindowHandle, 0x0202, [IntPtr]::Zero, $lp) | Out-Null
                Write-Output "pclick $x,$y"
            }
            'wshot' {
                Focus-Game
                $p.Refresh()
                $c = Get-ClientRect $p.MainWindowHandle
                $bmp = New-Object System.Drawing.Bitmap $c.W, $c.H
                $g = [System.Drawing.Graphics]::FromImage($bmp)
                $g.CopyFromScreen($c.X, $c.Y, 0, 0, (New-Object System.Drawing.Size $c.W, $c.H))
                $path = Join-Path $OutDir ($arg + '.png')
                $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
                $g.Dispose(); $bmp.Dispose()
                Write-Output ("wshot {0} client={1}x{2} at {3},{4}" -f $path, $c.W, $c.H, $c.X, $c.Y)
            }
            'kill' { $done = $true }
            default { Write-Output "unknown step: $step" }
        }
    }
}
finally {
    if (-not $done -and -not $Keep) {
        Start-Sleep -Milliseconds 200
        $p.Refresh()
        if (-not $p.HasExited) { $p.Kill() }
    }
}
