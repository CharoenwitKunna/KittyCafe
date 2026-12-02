$src = Split-Path -Parent $MyInvocation.MyCommand.Path
$dst = Join-Path $src 'dist'

New-Item -ItemType Directory -Force -Path (Join-Path $dst 'images'), (Join-Path $dst 'vendor\lenis') | Out-Null

Copy-Item (Join-Path $src 'smooth-scroll.js') (Join-Path $dst 'smooth-scroll.js') -Force
Copy-Item (Join-Path $src 'vendor\lenis\*') (Join-Path $dst 'vendor\lenis') -Force

foreach ($name in @('favicon.svg', 'paw-click.svg', 'paw-cursor.svg', 'paw-pointer.svg', 'paw-text.svg')) {
  Copy-Item (Join-Path $src "images\$name") (Join-Path $dst "images\$name") -Force
}

$assets = [ordered]@{
  'images/cafe-hero.webp'     = 'images/cafe-hero-opt.webp'
  'images/cat-gallop.png'     = 'images/cat-gallop.webp'
  'images/cat-explosion.webp' = 'images/cat-explosion-opt.webp'
  'images/heart.gif'          = 'images/heart.webp'
  'images/menu-cat.jpg'       = 'images/menu-cat.webp'
  'images/us.jpg'             = 'images/us.webp'
}

foreach ($file in (Get-ChildItem $src -File | Where-Object { $_.Extension -in '.html', '.css' })) {
  $text = [IO.File]::ReadAllText($file.FullName, [Text.Encoding]::UTF8)
  foreach ($key in $assets.Keys) { $text = $text.Replace($key, $assets[$key]) }
  [IO.File]::WriteAllText((Join-Path $dst $file.Name), $text, (New-Object Text.UTF8Encoding($false)))
}

py (Join-Path $src 'minify-dist.py')

Write-Output ("dist rebuilt and minified: {0} html/css files" -f (Get-ChildItem $dst -File | Where-Object { $_.Extension -in '.html', '.css' }).Count)
