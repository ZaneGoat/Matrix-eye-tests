<# :
@echo off
set "MOONFILE=%~f0"
start "" powershell -NoProfile -STA -WindowStyle Hidden -ExecutionPolicy Bypass -Command "iex (Get-Content -LiteralPath $env:MOONFILE -Raw)"
exit /b
#>
# Live moon over Settat, Morocco. Drag to move, scroll to resize, right-click for menu.
Add-Type -AssemblyName PresentationFramework, PresentationCore, WindowsBase

$lat = 33.00; $lon = -7.62          # change these for another city
$file = $env:MOONFILE
$save = Join-Path $env:APPDATA 'moon_cat.txt'
$run = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'
$rad = [math]::PI / 180

function sind($a) { [math]::Sin($a * $rad) }
function cosd($a) { [math]::Cos($a * $rad) }
function atan2d($a, $b) { [math]::Atan2($a, $b) / $rad }
function asind($a) { [math]::Asin($a) / $rad }

# grey "seas" and craters of the real near side: x, y, width, height
$seas = @(@(48,38,46,36), @(96,36,36,34), @(112,62,40,34), @(138,78,24,34), @(128,56,18,14),
          @(30,62,38,66), @(56,98,34,28), @(82,108,22,22), @(70,66,28,22), @(146,54,16,20),
          @(72,146,9,9), @(52,80,8,8), @(108,132,6,6), @(120,120,5,5))
function surface($base, $sea) {
    $x = "<Ellipse Width='180' Height='180' Fill='$base'/>"
    foreach ($s in $seas) {
        $x += "<Ellipse Canvas.Left='$($s[0])' Canvas.Top='$($s[1])' Width='$($s[2])' Height='$($s[3])' Fill='$sea'><Ellipse.Effect><BlurEffect Radius='7'/></Ellipse.Effect></Ellipse>"
    }
    "$x<Ellipse Width='180' Height='180'><Ellipse.Fill><RadialGradientBrush><GradientStop Offset='0.6' Color='#00000000'/><GradientStop Offset='1' Color='#55000018'/></RadialGradientBrush></Ellipse.Fill></Ellipse>"
}
$stars = ''
foreach ($p in @(@(22,40),@(232,52),@(245,170),@(18,190),@(60,14),@(205,16),@(36,232),@(224,226))) {
    $i = $p[0] % 5 + 2
    $stars += "<Ellipse Canvas.Left='$($p[0])' Canvas.Top='$($p[1])' Width='2.5' Height='2.5' Fill='#FFF6DD'><Ellipse.Triggers><EventTrigger RoutedEvent='FrameworkElement.Loaded'><BeginStoryboard><Storyboard><DoubleAnimation Storyboard.TargetProperty='Opacity' From='1' To='0.15' Duration='0:0:$i' AutoReverse='True' RepeatBehavior='Forever'/></Storyboard></BeginStoryboard></EventTrigger></Ellipse.Triggers></Ellipse>"
}

[xml]$xaml = @"
<Window xmlns='http://schemas.microsoft.com/winfx/2006/xaml/presentation'
        xmlns:x='http://schemas.microsoft.com/winfx/2006/xaml'
        WindowStyle='None' AllowsTransparency='True' Background='Transparent'
        SizeToContent='WidthAndHeight' ShowInTaskbar='False' ResizeMode='NoResize'>
 <Viewbox x:Name='box' Width='180'>
  <Canvas Width='260' Height='320'>
   $stars
   <Ellipse x:Name='glow' Canvas.Left='10' Canvas.Top='10' Width='240' Height='240'>
    <Ellipse.Fill><RadialGradientBrush><GradientStop Offset='0.55' Color='#90FFF1CC'/><GradientStop Offset='1' Color='#00FFF1CC'/></RadialGradientBrush></Ellipse.Fill>
   </Ellipse>
   <Canvas x:Name='moon' Canvas.Left='40' Canvas.Top='40' Width='180' Height='180'>
    <Canvas x:Name='dark' Width='180' Height='180' RenderTransformOrigin='0.5,0.5'>$(surface '#2A2F45' '#22263A')</Canvas>
    <Canvas x:Name='lit' Width='180' Height='180'>
     <Canvas x:Name='face' Width='180' Height='180' RenderTransformOrigin='0.5,0.5'>$(surface '#F3EEDC' '#B9B6AE')</Canvas>
    </Canvas>
   </Canvas>
   <Canvas x:Name='cat' Canvas.Left='102' Canvas.Top='0'>
    <Path Stroke='#14121F' StrokeThickness='7' StrokeStartLineCap='Round' StrokeEndLineCap='Round' Data='M 40,44 C 62,44 62,62 56,74'>
     <Path.RenderTransform><RotateTransform x:Name='swing' CenterX='40' CenterY='44'/></Path.RenderTransform>
     <Path.Triggers><EventTrigger RoutedEvent='FrameworkElement.Loaded'><BeginStoryboard><Storyboard>
      <DoubleAnimation Storyboard.TargetName='swing' Storyboard.TargetProperty='Angle' From='-12' To='16' Duration='0:0:1.8' AutoReverse='True' RepeatBehavior='Forever'/>
     </Storyboard></BeginStoryboard></EventTrigger></Path.Triggers>
    </Path>
    <Path Fill='#14121F' Stroke='#8FA0D8' StrokeThickness='0.8' Data='M 12,48 C 8,30 16,24 18,22 L 13,3 L 24,11 Q 28,10 32,11 L 43,3 L 38,22 C 42,26 48,34 44,48 Q 28,53 12,48 Z'/>
    <Ellipse Canvas.Left='18' Canvas.Top='15' Width='8' Height='8' Fill='#4DFF88'/>
    <Ellipse Canvas.Left='30' Canvas.Top='15' Width='8' Height='8' Fill='#4DFF88'/>
    <Ellipse x:Name='eyeL' Canvas.Left='20.5' Canvas.Top='16' Width='3' Height='6' Fill='#07120A'/>
    <Ellipse x:Name='eyeR' Canvas.Left='32.5' Canvas.Top='16' Width='3' Height='6' Fill='#07120A'/>
    <Path Fill='#FF8FB1' Data='M 26,24 L 30,24 L 28,27 Z'/>
   </Canvas>
   <Line x:Name='comet' X1='0' Y1='0' X2='34' Y2='-14' Stroke='#FFF6DD' StrokeThickness='1.5' Opacity='0'/>
   <Border Canvas.Left='25' Canvas.Top='256' Width='210' CornerRadius='14' Background='#B0141830' Padding='6'>
    <TextBlock x:Name='info' Foreground='#F6EFD9' FontFamily='Segoe UI' FontSize='13' TextAlignment='Center'/>
   </Border>
  </Canvas>
 </Viewbox>
</Window>
"@
$win = [Windows.Markup.XamlReader]::Load((New-Object System.Xml.XmlNodeReader $xaml))
foreach ($n in 'box','glow','moon','dark','lit','face','info','eyeL','eyeR','comet','cat') { Set-Variable "ui_$n" $win.FindName($n) }

function Update-Moon {
    $days = ([datetime]::UtcNow - (New-Object datetime 2000,1,1,12,0,0)).TotalDays
    $sunG = 357.529 + 0.98560028 * $days
    $sunLon = 280.459 + 0.98564736 * $days + 1.915 * (sind $sunG) + 0.020 * (sind (2 * $sunG))
    $tilt = 23.439
    $mean = 218.316 + 13.176396 * $days
    $anom = 134.963 + 13.064993 * $days
    $node = 93.272 + 13.229350 * $days
    $elong = 297.850 + 12.190749 * $days
    $mLon = $mean + 6.289 * (sind $anom) + 1.274 * (sind (2*$elong - $anom)) + 0.658 * (sind (2*$elong)) +
            0.214 * (sind (2*$anom)) - 0.186 * (sind $sunG) - 0.114 * (sind (2*$node))
    $mLat = 5.128 * (sind $node) + 0.281 * (sind ($anom + $node)) + 0.278 * (sind ($anom - $node)) + 0.173 * (sind (2*$elong - $node))

    $ra = atan2d ((sind $mLon) * (cosd $tilt) - (sind $mLat) / (cosd $mLat) * (sind $tilt)) (cosd $mLon)
    $dec = asind ((sind $mLat) * (cosd $tilt) + (cosd $mLat) * (sind $tilt) * (sind $mLon))
    $sRa = atan2d ((sind $sunLon) * (cosd $tilt)) (cosd $sunLon)
    $sDec = asind ((sind $tilt) * (sind $sunLon))
    $hour = 280.46061837 + 360.98564736629 * $days + $lon - $ra

    $alt = asind ((sind $lat) * (sind $dec) + (cosd $lat) * (cosd $dec) * (cosd $hour))
    $az = (atan2d (-(sind $hour) * (cosd $dec)) ((sind $dec) * (cosd $lat) - (cosd $dec) * (cosd $hour) * (sind $lat)) ) % 360
    if ($az -lt 0) { $az += 360 }
    $cosSep = (sind $sDec) * (sind $dec) + (cosd $sDec) * (cosd $dec) * (cosd ($sRa - $ra))
    $frac = (1 - $cosSep) / 2
    $limb = atan2d ((cosd $sDec) * (sind ($sRa - $ra))) ((sind $sDec) * (cosd $dec) - (cosd $sDec) * (sind $dec) * (cosd ($sRa - $ra)))
    $par = atan2d (sind $hour) ((sind $lat) / (cosd $lat) * (cosd $dec) - (sind $dec) * (cosd $hour))

    # lit shape, drawn with the sun on the right and then turned to match the sky
    $pts = @()
    for ($t = -90; $t -le 90; $t += 5) { $pts += [Windows.Point]::new(90 + 90 * (cosd $t), 90 + 90 * (sind $t)) }
    for ($t = 90; $t -ge -90; $t -= 5) { $pts += [Windows.Point]::new(90 + (1 - 2*$frac) * 90 * (cosd $t), 90 + 90 * (sind $t)) }
    $fig = New-Object Windows.Media.PathFigure
    $fig.StartPoint = $pts[0]; $fig.IsClosed = $true
    foreach ($pt in $pts) { $fig.Segments.Add((New-Object Windows.Media.LineSegment $pt, $true)) }
    $geo = New-Object Windows.Media.PathGeometry
    $geo.Figures.Add($fig)
    $geo.Transform = New-Object Windows.Media.RotateTransform (-90 - ($limb - $par)), 90, 90
    $ui_lit.Clip = $geo
    $ui_face.RenderTransform = New-Object Windows.Media.RotateTransform $par
    $ui_dark.RenderTransform = New-Object Windows.Media.RotateTransform $par
    $ui_glow.Opacity = 0.15 + 0.85 * $frac

    $waxing = (sind ($mLon - $sunLon)) -gt 0
    $side = if ($waxing) { 'Waxing' } else { 'Waning' }
    $name = if ($frac -lt 0.02) { 'New moon' } elseif ($frac -gt 0.98) { 'Full moon' }
            elseif ([math]::Abs($frac - 0.5) -lt 0.04) { if ($waxing) { 'First quarter' } else { 'Last quarter' } }
            elseif ($frac -lt 0.5) { "$side crescent" } else { "$side gibbous" }
    $dirs = 'north','northeast','east','southeast','south','southwest','west','northwest'
    $where = if ($alt -gt 0) { "Up in the $($dirs[[int][math]::Round($az / 45) % 8]), $([int]$alt)$([char]176) high" }
             else { 'Below the horizon now' }
    $ui_moon.Opacity = if ($alt -gt 0) { 1 } else { 0.6 }
    $ui_info.Text = "$name - $([int](100 * $frac))% lit`n$where"
}

# position, menu, start with PC
$area = [Windows.SystemParameters]::WorkArea
$win.Left = ($area.Width - 180) / 2; $win.Top = 10
if (Test-Path $save) {
    $v = (Get-Content $save) -split ';'
    if ($v.Count -eq 3) { $win.Left = [int]$v[0]; $win.Top = [int]$v[1]; $ui_box.Width = [int]$v[2] }
} else { Remove-ItemProperty $run 'MoroccoMoon' -ErrorAction SilentlyContinue; Set-ItemProperty $run 'MoonCat' "`"$file`""; Set-Content $save 'new' }
function Save-Spot { Set-Content $save "$([int]$win.Left);$([int]$win.Top);$([int]$ui_box.Width)" }

$menu = New-Object Windows.Controls.ContextMenu
function item($text, $checked, $action) {
    $m = New-Object Windows.Controls.MenuItem
    $m.Header = $text; $m.IsCheckable = $checked -ne $null; if ($checked) { $m.IsChecked = $true }
    $m.Add_Click($action); [void]$menu.Items.Add($m)
}
item 'Start when PC turns on' ([bool](Get-ItemProperty $run -Name MoonCat -ErrorAction SilentlyContinue)) {
    if ($this.IsChecked) { Set-ItemProperty $run 'MoonCat' "`"$file`"" } else { Remove-ItemProperty $run 'MoonCat' }
}
item 'Always on top' $false { $win.Topmost = $this.IsChecked }
item 'Close' $null { $win.Close() }
$win.ContextMenu = $menu
$lines = 'Meow!', 'Hi Zane!', 'Purrr...', 'Follow the white rabbit.', 'There is no spoon.', 'Drink some water.'
$win.Add_MouseLeftButtonDown({
    $x0 = $win.Left; $y0 = $win.Top; $win.DragMove()
    if ([math]::Abs($win.Left - $x0) + [math]::Abs($win.Top - $y0) -lt 4) {
        $ui_info.Text = $lines | Get-Random; $script:quiet = 60
    } else { Save-Spot }
})
$win.Add_MouseWheel({ $step = if ($_.Delta -gt 0) { 20 } else { -20 }
    $ui_box.Width = [math]::Max(140, [math]::Min(520, $ui_box.Width + $step)); Save-Spot })

Add-Type -AssemblyName System.Windows.Forms
$script:quiet = 0; $script:tick = 0; $script:fly = 0
$life = New-Object Windows.Threading.DispatcherTimer
$life.Interval = [timespan]::FromMilliseconds(50)
$life.Add_Tick({
    $script:tick++
    $m = [System.Windows.Forms.Cursor]::Position
    $p = $ui_cat.PointFromScreen([Windows.Point]::new($m.X, $m.Y))
    $dx = $p.X - 28; $dy = $p.Y - 19
    $far = [math]::Max(60, [math]::Sqrt($dx*$dx + $dy*$dy))
    $open = if ($script:tick % 90 -lt 3) { 1 } else { 6 }          # blink
    foreach ($eye in @(@($ui_eyeL, 20.5), @($ui_eyeR, 32.5))) {
        $eye[0].Height = $open
        [Windows.Controls.Canvas]::SetLeft($eye[0], $eye[1] + 2 * $dx / $far)
        [Windows.Controls.Canvas]::SetTop($eye[0], 19 - $open / 2 + $dy / $far)
    }
    if ($script:tick % 240 -eq 100) { $script:fly = 24 }           # shooting star
    if ($script:fly -gt 0) {
        $script:fly--
        [Windows.Controls.Canvas]::SetLeft($ui_comet, 5 + $script:fly * 7)
        [Windows.Controls.Canvas]::SetTop($ui_comet, 90 - $script:fly * 3)
        $ui_comet.Opacity = $script:fly / 24
    }
    if ($script:quiet -gt 0) { $script:quiet--; if ($script:quiet -eq 0) { Update-Moon } }
})
$life.Start()

Update-Moon
$timer = New-Object Windows.Threading.DispatcherTimer
$timer.Interval = [timespan]::FromSeconds(60)
$timer.Add_Tick({ Update-Moon })
$timer.Start()
[void]$win.ShowDialog()
