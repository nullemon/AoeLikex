# A very small web server for playing Legends of India from this folder when Python is not installed (Windows).
param([int]$Port = 8000)
$root = Split-Path -Parent $PSScriptRoot
$types = @{ '.html'='text/html; charset=utf-8'; '.js'='text/javascript; charset=utf-8'; '.mjs'='text/javascript; charset=utf-8'; '.css'='text/css; charset=utf-8'; '.json'='application/json'; '.png'='image/png'; '.jpg'='image/jpeg'; '.webp'='image/webp'; '.svg'='image/svg+xml'; '.mp3'='audio/mpeg'; '.ogg'='audio/ogg'; '.wav'='audio/wav'; '.mp4'='video/mp4'; '.webm'='video/webm'; '.woff2'='font/woff2'; '.ico'='image/x-icon' }
$l = New-Object System.Net.HttpListener
$l.Prefixes.Add("http://localhost:$Port/")
$l.Start()
Write-Host "Legends of India is running at http://localhost:$Port/  (close this window to stop)"
while ($l.IsListening) {
  $c = $l.GetContext(); $q = $c.Request; $r = $c.Response
  try {
    $p = [Uri]::UnescapeDataString($q.Url.AbsolutePath).TrimStart('/')
    if ($p -eq '') { $p = 'index.html' }
    $f = [IO.Path]::GetFullPath((Join-Path $root $p))
    if (-not $f.StartsWith($root) -or -not (Test-Path $f -PathType Leaf)) { $r.StatusCode = 404 }
    else {
      $e = [IO.Path]::GetExtension($f).ToLower()
      if ($types.ContainsKey($e)) { $r.ContentType = $types[$e] } else { $r.ContentType = 'application/octet-stream' }
      $s = [IO.File]::OpenRead($f)
      try {
        $len = $s.Length; $from = 0; $to = $len - 1
        $h = $q.Headers['Range']
        if ($h -and $h -match 'bytes=(\d*)-(\d*)') {
          if ($matches[1] -ne '') { $from = [long]$matches[1] }
          if ($matches[2] -ne '') { $to = [Math]::Min([long]$matches[2], $len - 1) }
          $r.StatusCode = 206; $r.AddHeader('Content-Range', "bytes $from-$to/$len")
        }
        $r.AddHeader('Accept-Ranges', 'bytes'); $n = $to - $from + 1; $r.ContentLength64 = $n
        if ($q.HttpMethod -ne 'HEAD') {
          [void]$s.Seek($from, 'Begin'); $buf = New-Object byte[] 65536
          while ($n -gt 0) { $k = $s.Read($buf, 0, [Math]::Min($buf.Length, $n)); if ($k -le 0) { break }; $r.OutputStream.Write($buf, 0, $k); $n -= $k }
        }
      } finally { $s.Close() }
    }
  } catch { } finally { try { $r.Close() } catch { } }
}
