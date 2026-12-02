$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName PresentationFramework, PresentationCore, WindowsBase
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class TwoDesktop {
    [DllImport("user32.dll")] public static extern int GetWindowLong(IntPtr h, int index);
    [DllImport("user32.dll")] public static extern int SetWindowLong(IntPtr h, int index, int style);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int w, int height, uint flags);
    public static bool Place(IntPtr h) {
        const int Transparent = 0x20, ToolWindow = 0x80, NoActivate = 0x08000000;
        const int AppWindow = 0x00040000;
        SetWindowLong(h, -20, (GetWindowLong(h, -20) | Transparent | ToolWindow | NoActivate) & ~AppWindow);
        return SetWindowPos(h, new IntPtr(1), 0, 0, 0, 0, 0x33);
    }
}
"@

$mutex = [Threading.Mutex]::new($false, 'Local\WorkObliteratorTwoDesktop')
if (!$mutex.WaitOne(0)) { $mutex.Dispose(); return }
try {
    $data = Join-Path $PSScriptRoot 'tablero.json'
    $window = [Windows.Window]::new()
    $window.Title = 'TWO · Pendientes del escritorio'
    $window.WindowStyle = 'None'
    $window.ResizeMode = 'NoResize'
    $window.AllowsTransparency = $true
    $window.Background = [Windows.Media.Brushes]::Transparent
    $window.ShowActivated = $false
    $window.ShowInTaskbar = $false
    $window.Focusable = $false
    $window.IsHitTestVisible = $false
    $window.SizeToContent = 'Height'
    $window.Width = 448
    $window.UseLayoutRounding = $true

    function Brush($Color) { [Windows.Media.BrushConverter]::new().ConvertFromString($Color) }
    function Label($Text, $Size, $Color, $Weight = 'Normal') {
        $element = [Windows.Controls.TextBlock]::new()
        $element.Text = $Text
        $element.FontFamily = 'Segoe UI'
        $element.FontSize = $Size
        $element.FontWeight = $Weight
        $element.Foreground = Brush $Color
        $shade = [Windows.Media.Effects.DropShadowEffect]::new()
        $shade.Color = [Windows.Media.Colors]::Black
        $shade.ShadowDepth = 1
        $shade.BlurRadius = 11
        $shade.Opacity = 1
        $element.Effect = $shade
        $element.TextTrimming = 'CharacterEllipsis'
        $element
    }

    $panel = [Windows.Controls.Border]::new()
    $panel.Background = [Windows.Media.Brushes]::Transparent
    $panel.BorderBrush = [Windows.Media.Brushes]::Transparent
    $panel.BorderThickness = [Windows.Thickness]::new(0)
    $panel.CornerRadius = [Windows.CornerRadius]::new(14)
    $panel.Padding = [Windows.Thickness]::new(14,12,14,10)
    $stack = [Windows.Controls.StackPanel]::new()
    $panel.Child = $stack
    $window.Content = $panel
    $script:lastPayload = $null
    $script:handle = [IntPtr]::Zero

    function Refresh-Panel {
        $work = [Windows.SystemParameters]::WorkArea
        $window.Left = $work.Right - $window.Width - 20
        $window.Top = $work.Top + 20
        try {
            $raw = Get-Content -LiteralPath $data -Raw -Encoding UTF8
            if ($raw -eq $script:lastPayload) { return }
            $all = ConvertFrom-Json -InputObject $raw
        } catch { return }
        $pending = @($all | Where-Object status -eq 'focus') + @($all | Where-Object status -eq 'todo')
        $stack.Children.Clear()
        $header = [Windows.Controls.DockPanel]::new()
        $header.Margin = [Windows.Thickness]::new(0,0,0,10)
        $count = Label ([string]$pending.Count) 17 '#A8D9EE' 'SemiBold'
        [Windows.Controls.DockPanel]::SetDock($count, 'Right')
        [void]$header.Children.Add($count)
        [void]$header.Children.Add((Label 'TWO  /  Pendientes' 23 '#F6F5F7' 'SemiBold'))
        [void]$stack.Children.Add($header)
        foreach ($task in ($pending | Select-Object -First 8)) {
            $row = [Windows.Controls.Border]::new()
            $row.Padding = [Windows.Thickness]::new(9,6,9,6)
            $row.Margin = [Windows.Thickness]::new(0,0,0,5)
            $row.CornerRadius = [Windows.CornerRadius]::new(7)
            $row.Background = [Windows.Media.Brushes]::Transparent
            $body = [Windows.Controls.StackPanel]::new()
            $accent = if ($task.status -eq 'focus') {'#FFC4E9'} else {'#F3F4F7'}
            [void]$body.Children.Add((Label $task.title 18 $accent 'SemiBold'))
            $meta = [string]$task.area
            if ($task.due) {
                $date = [datetime]::ParseExact($task.due, 'yyyy-MM-dd', [Globalization.CultureInfo]::InvariantCulture)
                $meta += '  ·  ' + $date.ToString('dd/MM')
                if ($task.time) { $meta += '  ' + $task.time }
            }
            if ($meta.Trim()) { [void]$body.Children.Add((Label $meta 14 '#BDBDC7')) }
            $row.Child = $body
            [void]$stack.Children.Add($row)
        }
        if ($pending.Count -eq 0) { [void]$stack.Children.Add((Label 'Sin tareas pendientes' 12 '#BDBDC7')) }
        if ($pending.Count -gt 8) { [void]$stack.Children.Add((Label ("+"+($pending.Count - 8)+" en el tablero") 11 '#BDBDC7')) }
        $script:lastPayload = $raw
    }

    $window.Add_SourceInitialized({
        $script:handle = [Windows.Interop.WindowInteropHelper]::new($window).Handle
        [void][TwoDesktop]::Place($script:handle)
    })
    Refresh-Panel
    $app = [Windows.Application]::new()
    $timer = [Windows.Threading.DispatcherTimer]::new()
    $timer.Interval = [TimeSpan]::FromSeconds(1)
    $timer.Add_Tick({
        Refresh-Panel
        if ($script:handle -ne [IntPtr]::Zero) { [void][TwoDesktop]::Place($script:handle) }
    })
    $window.Add_ContentRendered({ [void][TwoDesktop]::Place($script:handle) })
    $timer.Start()
    [void]$app.Run($window)
} catch {
    $_ | Out-String | Set-Content -LiteralPath (Join-Path $env:TEMP 'two-widget-error.log') -Encoding UTF8
    throw
} finally {
    $mutex.ReleaseMutex()
    $mutex.Dispose()
}
