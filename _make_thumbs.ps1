# 生成缩略图：images/** -> thumbs/**（长边 480，JPEG 质量 82）
Add-Type -AssemblyName System.Drawing
$root = 'D:\学习\一年级'
$src  = Join-Path $root 'images'
$dst  = Join-Path $root 'thumbs'
$maxEdge = 480
$quality = 82L

$codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$encParams = New-Object System.Drawing.Imaging.EncoderParameters 1
$encParams.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), $quality

$files = Get-ChildItem -LiteralPath $src -Recurse -File -Filter *.jpg
$done = 0; $skip = 0; $fail = @()

foreach($f in $files){
    $rel = $f.FullName.Substring($src.Length).TrimStart('\')
    $outPath = Join-Path $dst $rel
    $outDir = Split-Path $outPath -Parent
    if(-not (Test-Path -LiteralPath $outDir)){ New-Item -ItemType Directory -Path $outDir -Force | Out-Null }
    if((Test-Path -LiteralPath $outPath) -and ((Get-Item -LiteralPath $outPath).LastWriteTime -gt $f.LastWriteTime)){ $skip++; continue }

    $im = $null; $bmp = $null; $g = $null
    try{
        $im = [System.Drawing.Image]::FromFile($f.FullName)

        # EXIF 方向 5-8 需要先旋转像素
        $ori = 1
        foreach($p in $im.PropertyItems){ if($p.Id -eq 274){ $ori = [int]$p.Value[0] } }

        $w = $im.Width; $h = $im.Height
        $scale = [Math]::Min($maxEdge / $w, $maxEdge / $h)
        if($scale -gt 1){ $scale = 1 }
        $nw = [int][Math]::Round($w * $scale); $nh = [int][Math]::Round($h * $scale)

        $bmp = New-Object System.Drawing.Bitmap $nw, $nh
        $bmp.SetResolution(96, 96)
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
        $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
        $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
        $g.DrawImage($im, (New-Object System.Drawing.Rectangle 0, 0, $nw, $nh))
        $g.Dispose(); $g = $null
        $im.Dispose(); $im = $null

        switch($ori){
            3 { $bmp.RotateFlip([System.Drawing.RotateFlipType]::Rotate180FlipNone) }
            5 { $bmp.RotateFlip([System.Drawing.RotateFlipType]::Rotate90FlipX) }
            6 { $bmp.RotateFlip([System.Drawing.RotateFlipType]::Rotate90FlipNone) }
            7 { $bmp.RotateFlip([System.Drawing.RotateFlipType]::Rotate270FlipX) }
            8 { $bmp.RotateFlip([System.Drawing.RotateFlipType]::Rotate270FlipNone) }
        }

        $bmp.Save($outPath, $codec, $encParams)
        $bmp.Dispose(); $bmp = $null
        $done++
    }
    catch{
        $fail += ($f.Name + ' :: ' + $_.Exception.Message)
    }
    finally{
        if($g){ $g.Dispose() }
        if($bmp){ $bmp.Dispose() }
        if($im){ $im.Dispose() }
    }
}

"生成: $done  跳过: $skip  失败: $($fail.Count)"
if($fail.Count){ $fail | Select-Object -First 10 }

$t = Get-ChildItem -LiteralPath $dst -Recurse -File
"缩略图数: $($t.Count)  总计: $([math]::Round(($t | Measure-Object Length -Sum).Sum/1MB,1)) MB  平均: $([math]::Round(($t | Measure-Object Length -Average).Average/1KB,0)) KB"
