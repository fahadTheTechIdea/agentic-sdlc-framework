# One-command per-user install. Compatible with Windows PowerShell 5.1 and PowerShell 7.
[CmdletBinding()]
param(
    [ValidateSet('both','codex','claude')][string]$Target = 'both',
    [string]$Archive,
    [switch]$Managed,
    [string]$ProfileRoot = $HOME
)

& {
    $ErrorActionPreference = 'Stop'
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    $base = [IO.Path]::GetFullPath($ProfileRoot)
    $scope = if ($base -eq $HOME) { 'auto' } else { 'user' }
    if ($Managed) {
        if ($scope -eq 'user' -or $Target -eq 'claude' -or $env:OS -ne 'Windows_NT') {
            throw 'Managed mode requires Windows, the current profile and a Codex target.'
        }
        $scope = 'managed'
        $machinePython = if ($env:SDLC_MACHINE_PYTHON) {
            (Get-Item -LiteralPath $env:SDLC_MACHINE_PYTHON -ErrorAction Stop).FullName
        } else {
            (Get-Command python.exe -CommandType Application).Source
        }
        $programs = [Environment]::GetFolderPath('ProgramFiles') + '\'
        if (!$machinePython.StartsWith($programs,[StringComparison]::OrdinalIgnoreCase) -or
            [IO.Path]::GetFileName($machinePython) -ne 'python.exe') {
            throw 'Managed mode requires an all-users Python 3.11+ under Program Files. Set SDLC_MACHINE_PYTHON to its python.exe path.'
        }
    }
    $store = Join-Path $base '.sdlc'
    $temp = Join-Path ([IO.Path]::GetTempPath()) ('sdlc-' + [guid]::NewGuid().ToString('N'))
    $pending = @()
    $written = @()
    $code = Join-Path $base '.codex'
    if ($ProfileRoot -eq $HOME -and $env:CODEX_HOME) {
        if (![IO.Path]::IsPathRooted($env:CODEX_HOME)) { throw 'CODEX_HOME must be absolute.' }
        $code = [IO.Path]::GetFullPath($env:CODEX_HOME)
    }
    $claude = Join-Path $base '.claude'
    if ($ProfileRoot -eq $HOME -and $env:CLAUDE_CONFIG_DIR) {
        if (![IO.Path]::IsPathRooted($env:CLAUDE_CONFIG_DIR)) { throw 'CLAUDE_CONFIG_DIR must be absolute.' }
        $claude = [IO.Path]::GetFullPath($env:CLAUDE_CONFIG_DIR)
    }
    $hostsToUse = [ordered]@{codex=$code; claude=$claude}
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
        foreach ($part in @('project_map.py','parsers/CSharpMap.cs','parsers/script_map.cjs','parsers/vendor/babel-parser.cjs','parsers/vendor/BABEL-LICENSE.txt')) {
            if (![IO.File]::Exists((Join-Path $src "scripts/$part"))) { throw "Incomplete map engine: $part" }
        }
        $version = $manifest.version
        if ($manifest.candidate) { $version = $manifest.candidate }
        if ($Managed) {
            Assert-SdlcDirectory ([IO.Path]::GetDirectoryName($machinePython))
            if ((Get-Item -LiteralPath $machinePython).Attributes -band [IO.FileAttributes]::ReparsePoint) {
                throw 'Linked machine Python refused.'
            }
        }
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
            $guideName = if ($platform -eq 'codex') { 'AGENTS.md' } else { 'CLAUDE.md' }
            if ($platform -eq 'codex') {
                $override = Join-Path $code 'AGENTS.override.md'
                if (Test-Path -LiteralPath $override) {
                    Assert-SdlcDirectory $override
                    if (![string]::IsNullOrWhiteSpace([IO.File]::ReadAllText($override))) { $guideName = 'AGENTS.override.md' }
                }
            }
            $guide = Join-Path $hostsToUse[$platform] $guideName
            $block = [IO.File]::ReadAllText((Join-Path $src 'core/AUTO_START.md')).TrimEnd()
            $item = Add-SdlcWrite $guide ''
            $previous = ''
            if ($null -ne $item.Prior) {
                $previous = [Text.UTF8Encoding]::new($false,$true).GetString($item.Prior)
                if ($previous.Contains([char]0)) { throw "Expected UTF-8 instructions: $guide" }
            }
            if ($previous.Contains('<!-- agentic-sdlc:')) {
                $normalized = $previous.Replace("`r`n","`n")
                if (!$normalized.Contains($block.Replace("`r`n","`n")) -or
                    [regex]::Matches($previous,'<!-- agentic-sdlc:').Count -ne 2) {
                    throw "Modified automatic routing block preserved: $guide"
                }
            } else {
                $separator = if ($previous.Length) { "`n`n" } else { '' }
                $item.Bytes = $utf8.GetBytes($previous + $separator + $block + "`n")
                $pending += $item
            }
            $hookName = if ($platform -eq 'codex') { 'hooks.json' } else { 'settings.json' }
            $hookPath = Join-Path $hostsToUse[$platform] $hookName
            $hook = Add-SdlcWrite $hookPath ''
            $sourceSettings = Join-Path $temp "$platform-original.json"
            $newSettings = Join-Path $temp "$platform-new.json"
            if ($null -ne $hook.Prior) { [IO.File]::WriteAllBytes($sourceSettings,$hook.Prior) }
            & python -I -S -B (Join-Path $src 'scripts/configure_hooks.py') $platform $root $sourceSettings $newSettings --scope $scope
            if ($LASTEXITCODE -ne 0) { throw "Python 3.11+ and valid, unmodified hook settings required: $hookPath" }
            $hook.Bytes = [IO.File]::ReadAllBytes($newSettings)
            $pending += $hook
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
        if ($Managed) {
            $bootstrap = [IO.File]::ReadAllText((Join-Path $src 'scripts\managed_bootstrap.py'))
            if ($bootstrap.Contains('"')) { throw 'Invalid machine bootstrap quoting.' }
            $arguments = '-I -S -B -c "' + $bootstrap + '" "' + $Archive + '" ' + $hash
            $process = Start-Process -FilePath $machinePython -Verb RunAs -Wait -PassThru -WindowStyle Hidden -WorkingDirectory $programs -ArgumentList $arguments
            if ($process.ExitCode -ne 0) { throw 'Machine deployment failed. Check administrative permissions, Python and existing system hooks.' }
            $written = @()  # System and user settings are committed together.
            Write-Host 'Verified all five Codex system hook registrations.'
            & python -I -S -B (Join-Path $root 'scripts/managed_hooks.py') verify
            if ($LASTEXITCODE -ne 0) { throw 'Installed, but live Codex activation could not be verified. Inspect /hooks.' }
        }
        Write-Host "Installed Agentic SDLC $version with $($manifest.skills.Count) skills per selected host ($Target)."
        Write-Host "Framework: $root"
        Write-Host 'Automatic maps included. C# uses the .NET SDK 8+, JS/TS uses Node.js 18+, Python uses the installed Python runtime.'
        Write-Host 'Restart the assistant. Check /hooks for policy restrictions. Only user hooks require individual trust.'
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
