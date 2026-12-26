<# :
@echo off
set "MOONFILE=%~f0"
start "" powershell -NoProfile -STA -WindowStyle Hidden -ExecutionPolicy Bypass -Command "iex (Get-Content -LiteralPath $env:MOONFILE -Raw)"
exit /b
#>
# Moon Cat  -  Publisher: Zane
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

Add-Type -TypeDefinition @"
using System;
public static class Luna {
  static double H(int x,int y){ unchecked{ uint h=(uint)(x*374761393+y*668265263); h=(h^(h>>13))*1274126177; return ((h^(h>>16))&1023)/1023.0; } }
  static double N(double x,double y){ int i=(int)Math.Floor(x),j=(int)Math.Floor(y); double a=x-i,b=y-j; a=a*a*(3-2*a); b=b*b*(3-2*b);
    return (H(i,j)*(1-a)+H(i+1,j)*a)*(1-b)+(H(i,j+1)*(1-a)+H(i+1,j+1)*a)*b; }
  static double F(double x,double y){ double s=0,w=.5; for(int k=0;k<5;k++){ s+=w*N(x,y); x*=2.1; y*=2.1; w*=.5; } return s; }
  static double Step(double a,double b,double v){ double t=Math.Max(0,Math.Min(1,(v-a)/(b-a))); return t*t*(3-2*t); }
  static double[] sea={-.38,-.48,.27,.08,-.52,.2, .34,-.28,.19, .48,-.05,.2, .70,-.30,.11, .64,.16,.15, -.62,.00,.3, -.22,.36,.17, -.55,.40,.1, -.02,-.18,.13};
  public static byte[] Render(int n,double frac,double z,double par){
    var px=new byte[n*n*4]; var r=new Random(7); var c=new double[260*3];
    for(int k=0;k<260;k++){ c[k*3]=r.NextDouble()*2-1; c[k*3+1]=r.NextDouble()*2-1; c[k*3+2]=.012+Math.Pow(r.NextDouble(),4)*.11; }
    double zr=z*Math.PI/180, p=par*Math.PI/180, sz=2*frac-1, q=Math.Sqrt(Math.Max(0,1-sz*sz)), sx=-Math.Sin(zr)*q, sy=-Math.Cos(zr)*q;
    for(int j=0;j<n;j++) for(int i=0;i<n;i++){
      double x=(i+.5)*2/n-1, y=(j+.5)*2/n-1, d=Math.Sqrt(x*x+y*y); if(d>1) continue;
      double u=x*Math.Cos(p)+y*Math.Sin(p), v=-x*Math.Sin(p)+y*Math.Cos(p), nz=Math.Sqrt(1-d*d);
      double al=.66+.4*(F(u*5+9,v*5+3)-.5)+.2*(F(u*22,v*22)-.5), m=0, wu=u+.3*(F(u*4+20,v*4)-.5), wv=v+.3*(F(u*4,v*4+40)-.5);
      for(int k=0;k<sea.Length;k+=3){ double a=wu-sea[k], b=wv-sea[k+1]; m=Math.Max(m,1-Step(.65,1.25,Math.Sqrt(a*a+b*b)/sea[k+2])); }
      al-=m*(.33+.18*(F(u*9,v*9)-.5));
      for(int k=0;k<c.Length;k+=3){ double a=u-c[k], b=v-c[k+1], R=c[k+2]; if(Math.Abs(a)>R*1.4||Math.Abs(b)>R*1.4) continue;
        double t=Math.Sqrt(a*a+b*b)/R; if(t<1.4) al+=.055*Math.Exp(-(t-1)*(t-1)*22)*(1-(a+b)/R*.7)-(t<.8?.025:0); }
      double ta=u+.12, tb=v-.70, td=Math.Sqrt(ta*ta+tb*tb);
      al+=.3*Math.Exp(-td*td*500)+.08*Step(.55,.8,N(Math.Atan2(tb,ta)*9,1))*Math.Exp(-td*2.2);
      double lum=x*sx+y*sy+nz*sz, lit=Step(-.04,.16,lum)*Math.Pow(Math.Max(0,lum),.3);
      double val=Math.Max(0,Math.Min(1,al))*(.45+.55*Math.Pow(nz,.35));
      double g=val*(.09+1.08*lit), A=Math.Min(1,(1-d)*n/2);
      int o=(j*n+i)*4;
      px[o]=(byte)(Math.Min(255,g*(232+(1-lit)*60))*A); px[o+1]=(byte)(Math.Min(255,g*248)*A); px[o+2]=(byte)(Math.Min(255,g*255)*A); px[o+3]=(byte)(255*A);
    }
    return px;
  }
}
"@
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
  <Canvas Width='260' Height='260'>
   <Canvas x:Name='sky'>$stars</Canvas>
   <Ellipse x:Name='glow' Canvas.Left='10' Canvas.Top='10' Width='240' Height='240'>
    <Ellipse.Fill><RadialGradientBrush><GradientStop Offset='0.55' Color='#90FFF1CC'/><GradientStop Offset='1' Color='#00FFF1CC'/></RadialGradientBrush></Ellipse.Fill>
   </Ellipse>
   <Canvas x:Name='moon' Canvas.Left='40' Canvas.Top='40' Width='180' Height='180'>
    <Image x:Name='pic' Width='180' Height='180'/>
   
   </Canvas>
   <Canvas x:Name='sun' Canvas.Left='10' Canvas.Top='10' Width='240' Height='240' Visibility='Collapsed'>
    <Ellipse x:Name='halo' Width='240' Height='240'><Ellipse.Fill><RadialGradientBrush><GradientStop Offset='0.5' Color='#C0FFC94D'/><GradientStop Offset='1' Color='#00FFC94D'/></RadialGradientBrush></Ellipse.Fill></Ellipse>
    <Ellipse x:Name='rays' Canvas.Left='14' Canvas.Top='14' Width='212' Height='212' Stroke='#FFD463' StrokeThickness='11' StrokeDashArray='0.25,1.56' RenderTransformOrigin='0.5,0.5'>
     <Ellipse.RenderTransform><RotateTransform x:Name='spin'/></Ellipse.RenderTransform>
     <Ellipse.Triggers><EventTrigger RoutedEvent='FrameworkElement.Loaded'><BeginStoryboard><Storyboard>
      <DoubleAnimation Storyboard.TargetName='spin' Storyboard.TargetProperty='Angle' From='0' To='360' Duration='0:1:0' RepeatBehavior='Forever'/>
     </Storyboard></BeginStoryboard></EventTrigger></Ellipse.Triggers>
    </Ellipse>
    <Ellipse x:Name='disc' Canvas.Left='30' Canvas.Top='30' Width='180' Height='180'><Ellipse.Fill><RadialGradientBrush GradientOrigin='0.38,0.35'><GradientStop Offset='0' Color='#FFFDF0'/><GradientStop x:Name='mid' Offset='0.55' Color='#FFE066'/><GradientStop x:Name='edge' Offset='1' Color='#FF9F1C'/></RadialGradientBrush></Ellipse.Fill></Ellipse>
   </Canvas>
   <Canvas x:Name='cat' Canvas.Left='102' Canvas.Top='-2'>
    <Path Stroke='#14121F' StrokeThickness='7' StrokeStartLineCap='Round' StrokeEndLineCap='Round' Data='M 40,44 C 62,44 62,62 56,74'>
     <Path.RenderTransform><RotateTransform x:Name='swing' CenterX='40' CenterY='44'/></Path.RenderTransform>
     <Path.Triggers><EventTrigger RoutedEvent='FrameworkElement.Loaded'><BeginStoryboard><Storyboard>
      <DoubleAnimation Storyboard.TargetName='swing' Storyboard.TargetProperty='Angle' From='-12' To='16' Duration='0:0:1.8' AutoReverse='True' RepeatBehavior='Forever'/>
     </Storyboard></BeginStoryboard></EventTrigger></Path.Triggers>
    </Path>
    <Path Stroke='#9FB0E8' StrokeThickness='0.7' Data='M 13,48 C 9,39 13,32 19,28 C 14,25 12,19 15,13 L 14,0 C 18,2 22,6 23,8 C 26,7 30,7 33,8 C 34,6 38,2 42,0 L 41,13 C 44,19 42,25 37,28 C 43,32 47,39 43,48 C 36,52 20,52 13,48 Z'>
     <Path.Fill><LinearGradientBrush StartPoint='0,0' EndPoint='1,1'><GradientStop Offset='0' Color='#3A3552'/><GradientStop Offset='0.6' Color='#0E0C18'/></LinearGradientBrush></Path.Fill>
    </Path>
    <Path Fill='#8A5A78' Data='M 16,4 L 21,9 L 16,12 Z M 40,4 L 35,9 L 40,12 Z'/>
    <Path Stroke='#55507A' StrokeThickness='0.8' Data='M 23,50 C 22,44 23,39 26,36 M 33,50 C 34,44 33,39 30,36'/>
    <Path Stroke='#B9C2E8' StrokeThickness='0.45' Data='M 21,25 L 6,22 M 21,26 L 7,28 M 35,25 L 50,22 M 35,26 L 49,28'/>
    <Ellipse x:Name='irisL' Canvas.Left='17.5' Canvas.Top='15.5' Width='9' Height='7' Fill='#7CFFA0'/>
    <Ellipse x:Name='irisR' Canvas.Left='29.5' Canvas.Top='15.5' Width='9' Height='7' Fill='#7CFFA0'/>
    <Ellipse x:Name='eyeL' Canvas.Left='20.5' Canvas.Top='16' Width='3' Height='6' Fill='#07120A'/>
    <Ellipse x:Name='eyeR' Canvas.Left='32.5' Canvas.Top='16' Width='3' Height='6' Fill='#07120A'/>
    <Path Fill='#FF8FB1' Data='M 26,24 L 30,24 L 28,27 Z'/>
       <Path x:Name='shades' Visibility='Collapsed' Fill='#101018' Stroke='#FFD463' StrokeThickness='0.9' Data='M 15,15 L 27,15 C 27,26 16,26 15,15 Z M 29,15 L 41,15 C 40,26 29,26 29,15 Z M 27,16 L 29,16'/>
   </Canvas>
   <Line x:Name='comet' X1='0' Y1='0' X2='34' Y2='-14' Stroke='#FFF6DD' StrokeThickness='1.5' Opacity='0'/>
  </Canvas>
 </Viewbox>
</Window>
"@
$win = [Windows.Markup.XamlReader]::Load((New-Object System.Xml.XmlNodeReader $xaml))
foreach ($n in 'box','glow','moon','pic','eyeL','eyeR','comet','cat','sky','irisL','irisR','sun','moon','halo','disc','mid','edge','shades') { Set-Variable "ui_$n" $win.FindName($n) }

function Update-Sky {
    $day = if ($cfg.mode -eq 'auto') { $script:sunAlt -gt -0.83 } else { $cfg.mode -eq 'sun' }
    $gold = $cfg.mode -eq 'auto' -and $day -and $script:sunAlt -lt 8
    $ui_sun.Visibility = if ($day) { 'Visible' } else { 'Collapsed' }
    $ui_moon.Visibility = if ($day) { 'Collapsed' } else { 'Visible' }
    $ui_shades.Visibility = $ui_sun.Visibility
    $ui_halo.Visibility = if ($cfg.glow) { 'Visible' } else { 'Collapsed' }
    $ui_glow.Visibility = if ($cfg.glow -and -not $day) { 'Visible' } else { 'Collapsed' }
    $mid = if ($gold) { '#FF9A4D' } else { '#FFE066' }
    $rim = if ($gold) { '#E8465F' } else { '#FF9F1C' }
    $ui_mid.Color = [Windows.Media.ColorConverter]::ConvertFromString($mid)
    $ui_edge.Color = [Windows.Media.ColorConverter]::ConvertFromString($rim)
}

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

    $px = [Luna]::Render(360, $frac, ($limb - $par), $par)
    $ui_pic.Source = [Windows.Media.Imaging.BitmapSource]::Create(360, 360, 96, 96, [Windows.Media.PixelFormats]::Pbgra32, $null, $px, 1440)
    $sunHour = $hour + $ra - $sRa
    $script:sunAlt = asind ((sind $lat) * (sind $sDec) + (cosd $lat) * (cosd $sDec) * (cosd $sunHour))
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
    $script:info = "$name - $([int](100 * $frac))% lit  -  $where"
    Update-Sky
}

# settings
$area = [Windows.SystemParameters]::WorkArea
$save = Join-Path $env:APPDATA 'moon_cat.json'
$first = -not (Test-Path $save)
$defaults = @{ size = 180; opacity = 1.0; top = $false; lock = $false; glow = $true; cat = $true
               stars = $false; comet = $false; eyes = '#7CFFA0'; mode = 'auto'; x = ($area.Width - 180) / 2; y = 10 }
$cfg = $defaults.Clone()
if (-not $first) {
    try { (Get-Content $save -Raw | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $cfg[$_.Name] = $_.Value } } catch {}
}
if ($first) { Remove-ItemProperty $run 'MoroccoMoon' -ErrorAction SilentlyContinue; Set-ItemProperty $run 'MoonCat' "`"$file`"" }

function Save-Settings { $cfg.x = $win.Left; $cfg.y = $win.Top; $cfg | ConvertTo-Json | Set-Content $save }
function shown($on) { if ($on) { 'Visible' } else { 'Collapsed' } }
function Apply-Settings {
    $ui_box.Width = $cfg.size; $win.Opacity = $cfg.opacity; $win.Topmost = $cfg.top
    $ui_cat.Visibility = shown $cfg.cat; $ui_sky.Visibility = shown $cfg.stars
    $ui_irisL.Fill = $cfg.eyes; $ui_irisR.Fill = $cfg.eyes
    Update-Sky
}

$menu = New-Object Windows.Controls.ContextMenu
$script:options = @()
function entry($parent, $text) {
    $m = New-Object Windows.Controls.MenuItem
    $m.Header = $text; [void]$parent.Items.Add($m); $m
}
function option($parent, $text, $key, $value) {
    $m = entry $parent $text
    $m.IsCheckable = $true; $m.Tag = @($key, $value); $script:options += $m
    $m.Add_Click({
        $k = $this.Tag[0]
        $cfg[$k] = if ($null -eq $this.Tag[1]) { $this.IsChecked } else { $this.Tag[1] }
        Apply-Settings; Save-Settings
    })
}
$status = entry $menu ''; $status.IsEnabled = $false
[void]$menu.Items.Add((New-Object Windows.Controls.Separator))
$sub = entry $menu 'Sun or moon'
option $sub 'Follow the real sky' 'mode' 'auto'; option $sub 'Always sun' 'mode' 'sun'; option $sub 'Always moon' 'mode' 'moon'
$sub = entry $menu 'Size'
option $sub 'Tiny' 'size' 120; option $sub 'Small' 'size' 180; option $sub 'Medium' 'size' 260; option $sub 'Large' 'size' 380
$sub = entry $menu 'Transparency'
option $sub 'Solid' 'opacity' 1.0; option $sub 'Soft' 'opacity' 0.75; option $sub 'Ghost' 'opacity' 0.45
$sub = entry $menu 'Cat eyes'
option $sub 'Green' 'eyes' '#7CFFA0'; option $sub 'Gold' 'eyes' '#FFD45A'; option $sub 'Blue' 'eyes' '#6FD0FF'; option $sub 'Red' 'eyes' '#FF5A5A'
option $menu 'Show cat' 'cat' $null
option $menu 'Moon glow' 'glow' $null
option $menu 'Twinkling stars' 'stars' $null
option $menu 'Shooting stars' 'comet' $null
option $menu 'Always on top' 'top' $null
option $menu 'Lock position' 'lock' $null
(entry $menu 'Back to top middle').Add_Click({ $win.Left = ($area.Width - $cfg.size) / 2; $win.Top = 10; Save-Settings })
$boot = entry $menu 'Start when PC turns on'
$boot.IsCheckable = $true
$boot.Add_Click({
    if ($this.IsChecked) { Set-ItemProperty $run 'MoonCat' "`"$file`"" } else { Remove-ItemProperty $run 'MoonCat' }
})
(entry $menu 'Close').Add_Click({ $win.Close() })
$menu.Add_Opened({
    $status.Header = $script:info
    foreach ($o in $script:options) {
        $o.IsChecked = if ($null -eq $o.Tag[1]) { [bool]$cfg[$o.Tag[0]] } else { $cfg[$o.Tag[0]] -eq $o.Tag[1] }
    }
    $boot.IsChecked = [bool](Get-ItemProperty $run -Name MoonCat -ErrorAction SilentlyContinue)
})
$win.ContextMenu = $menu
$win.Left = $cfg.x; $win.Top = $cfg.y
Apply-Settings; Save-Settings
$win.Add_MouseLeftButtonDown({ if (-not $cfg.lock) { $win.DragMove(); Save-Settings } })
$win.Add_MouseWheel({
    $step = if ($_.Delta -gt 0) { 20 } else { -20 }
    $cfg.size = [math]::Max(100, [math]::Min(520, $cfg.size + $step)); Apply-Settings; Save-Settings
})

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
    if ($cfg.comet -and $script:tick % 240 -eq 100) { $script:fly = 24 }           # shooting star
    if ($script:fly -gt 0) {
        $script:fly--
        [Windows.Controls.Canvas]::SetLeft($ui_comet, 5 + $script:fly * 7)
        [Windows.Controls.Canvas]::SetTop($ui_comet, 90 - $script:fly * 3)
        $ui_comet.Opacity = $script:fly / 24
    }
})
$life.Start()

Update-Moon
$timer = New-Object Windows.Threading.DispatcherTimer
$timer.Interval = [timespan]::FromSeconds(60)
$timer.Add_Tick({ Update-Moon })
$timer.Start()
[void]$win.ShowDialog()
