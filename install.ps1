# One-command per-user install. Compatible with Windows PowerShell 5.1 and PowerShell 7.
[CmdletBinding()]
param(
    [ValidateSet('both','codex','claude')][string]$Target = 'both',
    [string]$Archive,
    [string]$ProfileRoot = $HOME
)

& {
    $ErrorActionPreference = 'Stop'
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    $base = [IO.Path]::GetFullPath($ProfileRoot)
    $store = Join-Path $base '.sdlc'
    $temp = Join-Path ([IO.Path]::GetTempPath()) ('sdlc-' + [guid]::NewGuid().ToString('N'))
    $pending = @()
    $written = @()
    $code = Join-Path $base '.codex'
    if ($ProfileRoot -eq $HOME -and $env:CODEX_HOME) {
        if (![IO.Path]::IsPathRooted($env:CODEX_HOME)) { throw 'CODEX_HOME must be absolute.' }
        $code = [IO.Path]::GetFullPath($env:CODEX_HOME)
    }
    $hostsToUse = [ordered]@{codex=$code; claude=(Join-Path $base '.claude')}
    function Assert-SdlcDirectory([string]$Path) {
        $dir = [IO.DirectoryInfo]::new($Path)
        while ($dir) {
            if ($dir.Exists -and ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                throw "Linked directory refused: $dir"
            }
            $dir = $dir.Parent
        }
    }
    function Get-SdlcHash([string]$File) {
        return (Get-FileHash -LiteralPath $File -Algorithm SHA256).Hash
    }
    function Add-SdlcWrite([string]$Path, [string]$Text) {
        $prior = $null
        if (Test-Path -LiteralPath $Path) {
            if ((Get-Item -Force -LiteralPath $Path).Attributes -band [IO.FileAttributes]::ReparsePoint) {
                throw "Linked file refused: $Path"
            }
            $prior = [IO.File]::ReadAllBytes($Path)
        }
        [pscustomobject]@{Path=$Path; Prior=$prior; Bytes=$utf8.GetBytes($Text)}
    }
    [void][IO.Directory]::CreateDirectory($temp)
    try {
        if (!$Archive) {
            $Archive = Join-Path $temp 'framework.zip'
            $url = 'https://codeload.github.com/fahadTheTechIdea/agentic-sdlc-framework/zip/refs/heads/master'
            Write-Host 'Downloading the Agentic SDLC framework from GitHub...'
            $ProgressPreference = 'SilentlyContinue'
            Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $Archive
        }
        $Archive = (Resolve-Path -LiteralPath $Archive).Path
        $hash = Get-SdlcHash $Archive
        $stage = Join-Path $temp 'source'
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        [IO.Compression.ZipFile]::ExtractToDirectory($Archive, $stage)
        $roots = @(Get-ChildItem -LiteralPath $stage -Directory)
        if ($roots.Count -ne 1) { throw 'Expected one framework folder in the archive.' }
        $src = $roots[0].FullName
        $manifest = [IO.File]::ReadAllText((Join-Path $src 'framework.json')) | ConvertFrom-Json
        if ($manifest.name -ne 'agentic-sdlc-framework' -or $manifest.skills -notcontains 'sdlc-orch') {
            throw 'Unexpected framework manifest.'
        }
        $version = $manifest.version
        if ($manifest.candidate) { $version = $manifest.candidate }
        Assert-SdlcDirectory $store
        $root = Join-Path $store ('framework/' + $hash.Substring(0,16))
        Assert-SdlcDirectory $root
        $location = $root.Replace('\','/')
        foreach ($relative in $manifest.required_files) {
            if ($relative -match '(^|/)\.\.(/|$)|[:\\]|^/' -or ![IO.File]::Exists((Join-Path $src $relative))) {
                throw "Missing or invalid framework file: $relative"
            }
        }
        foreach ($platform in $hostsToUse.Keys) {
            if ($Target -ne 'both' -and $platform -ne $Target) { continue }
            $skillRoot = Join-Path $hostsToUse[$platform] 'skills'
            Assert-SdlcDirectory $skillRoot
            $receipt = Join-Path $store "full-$platform.json"
            $prior = $null
            if (Test-Path -LiteralPath $receipt) {
                $prior = [IO.File]::ReadAllText($receipt) | ConvertFrom-Json
            }
            $checks = [ordered]@{}
            foreach ($name in $manifest.skills) {
                if ($name -notmatch '^sdlc-[a-z0-9-]+$' -or $checks.Contains($name)) { throw "Invalid skill: $name" }
                $source = Join-Path $src "skills/$name/SKILL.md"
                $text = [IO.File]::ReadAllText($source)
                if ($text -notmatch "(?m)^name: $name\s*$") { throw "Invalid metadata: $name" }
                $dir = Join-Path $skillRoot $name
                Assert-SdlcDirectory $dir
                $file = Join-Path $dir 'SKILL.md'
                if (Test-Path -LiteralPath $dir) {
                    if (!$prior -or !$prior.files.$name -or ![IO.File]::Exists($file) -or
                        (Get-SdlcHash $file) -ne $prior.files.$name) {
                        throw "Existing custom or modified skill preserved: $dir"
                    }
                }
                $end = $text.IndexOf("`n---", 3)
                if ($end -lt 0) { throw "Missing skill header: $name" }
                $header = $text.Substring(0,$end).TrimEnd()
                $procedure = $name
                if ($name -eq 'sdlc-orch' -and $manifest.skills -contains 'sdlc-orchestrator') {
                    $procedure = 'sdlc-orchestrator'
                }
                $body = @"
$header
---

Work in the user's active project. Follow its instructions and current scope.
Use the project's pinned .agentic-framework if present. Otherwise use this complete installed framework:
$location
Read skills/$procedure/SKILL.md from that framework root. Resolve all framework procedures, templates and scripts relative to that root. Keep project artifacts in the active project. Do not apply the framework repository's maintenance rules to it.
"@
                $write = Add-SdlcWrite $file $body
                $sha = [Security.Cryptography.SHA256]::Create()
                try { $checks[$name] = [BitConverter]::ToString($sha.ComputeHash($write.Bytes)).Replace('-','') }
                finally { $sha.Dispose() }
                $pending += $write
            }
            $data = [ordered]@{version=$version; framework=$root; archive=$hash; files=$checks}
            $pending += Add-SdlcWrite $receipt ($data | ConvertTo-Json -Depth 4)
        }
        if (!(Test-Path -LiteralPath $root)) {
            [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($root))
            $stageInstall = Join-Path ([IO.Path]::GetDirectoryName($root)) ('stage-' + [guid]::NewGuid().ToString('N'))
            Copy-Item -LiteralPath $src -Destination $stageInstall -Recurse -Force
            [IO.Directory]::Move($stageInstall,$root)
        } else {
            foreach ($sourceFile in Get-ChildItem -LiteralPath $src -Recurse -File -Force) {
                $file = $root + $sourceFile.FullName.Substring($src.Length)
                if (![IO.File]::Exists($file) -or (Get-SdlcHash $file) -ne (Get-SdlcHash $sourceFile.FullName)) {
                    throw "Installed framework was modified: $file"
                }
            }
        }
        foreach ($item in $pending) {
            [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($item.Path))
            if ($null -eq $item.Prior) {
                $stream = [IO.File]::Open($item.Path,'CreateNew','Write')
                $written += $item
                try { $stream.Write($item.Bytes,0,$item.Bytes.Length) } finally { $stream.Dispose() }
            } else {
                if ([Convert]::ToBase64String([IO.File]::ReadAllBytes($item.Path)) -ne [Convert]::ToBase64String($item.Prior)) {
                    throw "File changed during installation: $($item.Path)"
                }
                $written += $item
                [IO.File]::WriteAllBytes($item.Path,$item.Bytes)
            }
        }
        Write-Host "Installed Agentic SDLC $version with $($manifest.skills.Count) skills per selected host ($Target)."
        Write-Host "Framework: $root"
        Write-Host 'Restart your coding assistant. Use $sdlc-orch in Codex or /sdlc-orch in Claude Code.'
    } catch {
        foreach ($item in $written) {
            if ($null -eq $item.Prior) { [IO.File]::Delete($item.Path) }
            else { [IO.File]::WriteAllBytes($item.Path,$item.Prior) }
        }
        throw
    } finally {
        if ((Split-Path -Leaf $temp) -match '^sdlc-[a-f0-9]{32}$' -and (Test-Path -LiteralPath $temp)) {
            Remove-Item -LiteralPath $temp -Recurse -Force
        }
    }
}
