param([string]$ime)
# Sprema sliku iz clipboarda (kopiranu iz ChatGPT-a) u lib\ai_slike\<ime>.png
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$dir = Join-Path $PSScriptRoot '..\lib\ai_slike'
New-Item -ItemType Directory -Force $dir | Out-Null
$img = [System.Windows.Forms.Clipboard]::GetImage()
if ($null -eq $img) { Write-Output 'NEMA SLIKE U CLIPBOARDU'; exit 1 }
$out = Join-Path (Resolve-Path $dir) ($ime + '.png')
$img.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
Write-Output ("{0}  {1}x{2}" -f $out, $img.Width, $img.Height)
