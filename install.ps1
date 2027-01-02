# One-command per-user install. Compatible with Windows PowerShell 5.1 and PowerShell 7.
[CmdletBinding()]
param(
    [ValidateSet('both','codex','claude')][string]$Target = 'both',
    [string]$Archive,
    [switch]$Managed,
    [string]$RuntimeArchive,
    [string]$ProfileRoot = $HOME
)

$isolatedProfile = $PSBoundParameters.ContainsKey('ProfileRoot')
& {
    $ErrorActionPreference = 'Stop'
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    function Resolve-SdlcProfilePath([string]$Path, [string]$Label) {
        # Windows PowerShell 5.1 lacks Path.IsPathFullyQualified.
        if ([IO.Path]::DirectorySeparatorChar -eq '\') {
            $native = $Path.Replace('/', '\') -replace '^\\\\\?\\UNC\\', '\\' -replace '^\\\\\?\\(?=[A-Za-z]:\\)', ''
            if ($native -notmatch '^(?:[A-Za-z]:\\|\\\\[^\\?.][^\\]*\\[^\\]+(?:\\|$))') {
                throw "$Label must be absolute."
            }
        } elseif (![IO.Path]::IsPathRooted($Path)) {
            throw "$Label must be absolute."
        }
        return [IO.Path]::GetFullPath($Path)
    }
    $base = Resolve-SdlcProfilePath $ProfileRoot 'ProfileRoot'
    $scope = if ($isolatedProfile) { 'user' } else { 'auto' }
    if ($Managed) {
        if ($scope -eq 'user' -or $Target -eq 'claude' -or $env:OS -ne 'Windows_NT') {
            throw 'Managed mode requires Windows, the current profile and a Codex target.'
        }
        $scope = 'managed'
    } elseif ($RuntimeArchive) {
        throw 'RuntimeArchive is for managed installations.'
    }
    $runtimeTools = {
        # Windows managed installation only. No registry, PATH or app interpreter lookup.
        function Get-SdlcBytesHash([byte[]]$bytes) {
            $sha = [Security.Cryptography.SHA256]::Create()
            try { return [BitConverter]::ToString($sha.ComputeHash($bytes)).Replace('-','') }
            finally { $sha.Dispose() }
        }

        function Get-SdlcRuntimePackage {
            $arch = [System.Runtime.InteropServices.RuntimeInformation]::OSArchitecture.ToString()
            $packages = @{
                X64   = @('amd64','a93abe456ab01bd96d7a085b3cdb6566b3063f4241360d114142fbdb07f0a310')
                Arm64 = @('arm64','155be84ccb57c6331cf0e39001c78a1dfac3be62f403f3ff5f2e29b80dda7ebe')
                X86   = @('win32','ff153f0044abf190d6483c02d5ade7d9666d6220fc0e2828a5e90e99be047c4c')
            }
            if (!$packages.ContainsKey($arch) -or ![Environment]::Is64BitProcess -and [Environment]::Is64BitOperatingSystem) {
                throw 'Use native PowerShell for the operating system architecture.'
            }
            $suffix = $packages[$arch][0]
            $name = "python-3.14.8-embed-$suffix.zip"
            [pscustomobject]@{
                Name = $name
                Url = "https://www.python.org/ftp/python/3.14.8/$name"
                Digest = $packages[$arch][1]
                Directory = Join-Path ([Environment]::GetFolderPath('ProgramFiles')) "AgenticSDLC-Python-3.14.8-$suffix"
            }
        }

        function Assert-SdlcRuntimeAccess([string]$Path) {
            $acl = Get-Acl -LiteralPath $Path
            # Same privileged principals as managed_hooks.protect, including Windows TrustedInstaller.
            $owners = 'S-1-5-18','S-1-5-32-544','S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464'
            if ($acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -notin $owners) {
                throw "Unexpected runtime owner: $Path"
            }
            foreach ($entry in $acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier])) {
                if ($entry.AccessControlType -eq 'Allow' -and $entry.IdentityReference.Value -notin $owners -and
                    $entry.IdentityReference.Value -ne 'S-1-3-0' -and ([int]$entry.FileSystemRights -band 0x500d0156)) {
                    throw "Unsafe runtime permissions: $Path"
                }
            }
        }

        function Install-SdlcRuntime([string]$Zip, [string]$Destination) {
            $package = Get-SdlcRuntimePackage
            $machine = $Destination -eq $package.Directory
            $bytes = [IO.File]::ReadAllBytes($Zip)
            $digest = Get-SdlcBytesHash $bytes
            if ($digest -ne $package.Digest) { throw "Runtime checksum mismatch. Expected $($package.Name)." }
            Add-Type -AssemblyName System.IO.Compression.FileSystem
            $parent = [IO.Path]::GetDirectoryName($Destination)
            $stage = Join-Path $parent ('sdlc-runtime-' + [guid]::NewGuid().ToString('N'))
            [void][IO.Directory]::CreateDirectory($stage)
            try {
                $zipPath = Join-Path $stage 'verified.zip'
                [IO.File]::WriteAllBytes($zipPath,$bytes)
                $fresh = Join-Path $stage 'runtime'
                [IO.Compression.ZipFile]::ExtractToDirectory($zipPath,$fresh)
                if (![IO.Directory]::Exists($Destination)) {
                    [IO.Directory]::Move($fresh,$Destination)
                } else {
                    $root = Get-Item -LiteralPath $Destination -Force
                    if ($root.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Linked runtime refused.' }
                    $files = @(Get-ChildItem -LiteralPath $Destination -Force)
                    if ($files.Count -ne @(Get-ChildItem -LiteralPath $fresh -Force).Count) { throw 'Unexpected runtime contents.' }
                    foreach ($item in $files) {
                        if ($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                            throw 'Unexpected runtime entry.'
                        }
                        $expected = Join-Path $fresh $item.Name
                        if ((Get-FileHash -LiteralPath $expected).Hash -ne (Get-FileHash -LiteralPath $item.FullName).Hash) {
                            throw "Modified runtime file: $($item.Name)"
                        }
                    }
                }
                if ($machine) {
                    Assert-SdlcRuntimeAccess $Destination
                    foreach ($item in Get-ChildItem -LiteralPath $Destination -Force) {
                        Assert-SdlcRuntimeAccess $item.FullName
                    }
                }
                return Join-Path $Destination 'python.exe'
            } finally {
                if ([IO.Path]::GetDirectoryName([IO.Path]::GetFullPath($stage)) -eq $parent -and
                    (Split-Path -Leaf $stage) -match '^sdlc-runtime-[a-f0-9]{32}$') {
                    Remove-Item -LiteralPath $stage -Recurse -Force
                }
            }
        }

        function Invoke-SdlcMachineInstall([string]$Archive, [string]$Hash, [string]$RuntimeZip) {
            $ErrorActionPreference = 'Stop'
            $package = Get-SdlcRuntimePackage
            $bytes = [IO.File]::ReadAllBytes($Archive)
            $digest = Get-SdlcBytesHash $bytes
            if ($digest -ne $Hash) { throw 'Framework changed during authorization.' }
            $python = Install-SdlcRuntime $RuntimeZip $package.Directory
            $bundle = [IO.Compression.ZipArchive]::new([IO.MemoryStream]::new($bytes))
            try {
                $entry = @($bundle.Entries | Where-Object { $_.FullName -match '^[^/]+/scripts/managed_bootstrap\.py$' })
                if ($entry.Count -ne 1) { throw 'Expected one machine bootstrap.' }
                $reader = [IO.StreamReader]::new($entry[0].Open())
                try { $bootstrap = $reader.ReadToEnd() } finally { $reader.Dispose() }
            } finally { $bundle.Dispose() }
            if ($bootstrap.Contains('"')) { throw 'Invalid machine bootstrap quoting.' }
            & $python -I -S -B -c $bootstrap $Archive $Hash
            if ($LASTEXITCODE -ne 0) { throw 'Machine policy installation failed.' }
        }
    }
    $python = 'python'
    . $runtimeTools
    $runtimeArgs = @()
    $store = Join-Path $base '.sdlc'
    $temp = Join-Path ([IO.Path]::GetTempPath()) ('sdlc-' + [guid]::NewGuid().ToString('N'))
    $pending = @()
    $written = @()
    $createdSkills = @()
    $profileLock = $null
    $code = Join-Path $base '.codex'
    if (!$isolatedProfile -and $Target -ne 'claude' -and $env:CODEX_HOME) {
        $code = Resolve-SdlcProfilePath $env:CODEX_HOME 'CODEX_HOME'
    }
    $claude = Join-Path $base '.claude'
    if (!$isolatedProfile -and $Target -ne 'codex' -and $env:CLAUDE_CONFIG_DIR) {
        $claude = Resolve-SdlcProfilePath $env:CLAUDE_CONFIG_DIR 'CLAUDE_CONFIG_DIR'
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
    function Set-SdlcProfileFile([string]$Path, [byte[]]$Expected, [byte[]]$Content) {
        $parent = [IO.Path]::GetDirectoryName($Path)
        Assert-SdlcDirectory $parent
        $scratch = Join-Path $parent ('.sdlc-' + [guid]::NewGuid().ToString('N') + '.tmp')
        $owned = $false
        try {
            if ($null -ne $Content) {
                $stream = [IO.File]::Open($scratch,'CreateNew','Write')
                $owned = $true
                try { $stream.Write($Content,0,$Content.Length) } finally { $stream.Dispose() }
            }
            if ($null -eq $Expected) {
                [IO.File]::Move($scratch,$Path)
            } else {
                $file = Get-Item -LiteralPath $Path -Force
                if (($file.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
                    (Get-SdlcHash $Path) -ne (Get-SdlcBytesHash $Expected)) {
                    throw "File changed during installation. Preserved: $Path"
                }
                if ($null -eq $Content) {
                    [IO.File]::Delete($Path)
                } else {
                    [IO.File]::Replace($scratch,$Path,[NullString]::Value)
                }
            }
            $owned = $false
        } finally {
            if ($owned) { [IO.File]::Delete($scratch) }
        }
    }
    [void][IO.Directory]::CreateDirectory($temp)
    try {
        $online = !$Archive
        if ($online) {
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
            $package = Get-SdlcRuntimePackage
            if (!$RuntimeArchive) {
                if (!$online) { throw "Supply -RuntimeArchive with $($package.Name) for offline managed setup." }
                $RuntimeArchive = Join-Path $temp $package.Name
                Write-Host "Downloading $($package.Name) from Python.org..."
                Invoke-WebRequest -UseBasicParsing -Uri $package.Url -OutFile $RuntimeArchive
            }
            $RuntimeArchive = (Resolve-Path -LiteralPath $RuntimeArchive).Path
            $python = Install-SdlcRuntime $RuntimeArchive (Join-Path $temp 'python')
            $machinePython = Join-Path $package.Directory 'python.exe'
            $runtimeArgs = @('--user-runtime', $machinePython)
        }
        Assert-SdlcDirectory $store
        [void][IO.Directory]::CreateDirectory($store)
        $lockPath = Join-Path $store '.install-lock'
        try {
            $profileLock = [IO.FileStream]::new($lockPath, [IO.FileMode]::CreateNew,
                [IO.FileAccess]::ReadWrite, [IO.FileShare]::None, 4096, [IO.FileOptions]::DeleteOnClose)
        } catch [IO.IOException] {
            throw "Cannot lock profile. Check for another installation or a stale lock at $lockPath. $($_.Exception.Message)"
        }
        $location = 'framework/' + $hash.Substring(0,16)
        $root = Join-Path $store $location
        Assert-SdlcDirectory $root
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
            & $python -I -S -B (Join-Path $src 'scripts/configure_hooks.py') $platform $root $sourceSettings $newSettings --scope $scope @runtimeArgs
            if ($LASTEXITCODE -ne 0) { throw "Python 3.11+ and valid, unmodified hook settings required: $hookPath" }
            $hook.Bytes = [IO.File]::ReadAllBytes($newSettings)
            $pending += $hook
            $receipt = Add-SdlcWrite (Join-Path $store "full-$platform.json") ''
            $prior = $null
            if ($null -ne $receipt.Prior) {
                $prior = $utf8.GetString($receipt.Prior).TrimStart([char]0xFEFF) | ConvertFrom-Json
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
                $write = Add-SdlcWrite $file ''
                if (Test-Path -LiteralPath $dir) {
                    # Older interrupted installs could leave an empty folder with no receipt.
                    $unclaimed = (!$prior -or !$prior.files.$name) -and
                        [IO.Directory]::GetFileSystemEntries($dir).Length -eq 0
                    if (!$unclaimed -and (!$prior -or !$prior.files.$name -or $null -eq $write.Prior -or
                        (Get-SdlcBytesHash $write.Prior) -ne $prior.files.$name)) {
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
Use the project's pinned .agentic-framework if present. Otherwise resolve the following release relative to the installation directory (~/.sdlc, or .sdlc under the selected profile root):
$location
Read skills/$procedure/SKILL.md from that framework root. Resolve all framework procedures, templates and scripts relative to that root. Keep project artifacts in the active project. Do not apply the framework repository's maintenance rules to it.
"@
                $write.Bytes = $utf8.GetBytes($body)
                $checks[$name] = Get-SdlcBytesHash $write.Bytes
                $pending += $write
            }
            $data = [ordered]@{version=$version; framework=$location; archive=$hash; files=$checks}
            $receipt.Bytes = $utf8.GetBytes(($data | ConvertTo-Json -Depth 4))
            $pending += $receipt
        }
        $profileArgs = @()
        if ($Target -eq 'both') { $profileArgs = @('--host-roots', $code, $claude) }
        & $python -I -S -B (Join-Path $src 'scripts/managed_hooks.py') check-profile --installed $root @profileArgs
        if ($LASTEXITCODE -ne 0) { throw "Framework validation failed. Existing profile preserved: $root" }
        if (!(Test-Path -LiteralPath $root)) {
            [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($root))
            $stageInstall = Join-Path ([IO.Path]::GetDirectoryName($root)) ('stage-' + [guid]::NewGuid().ToString('N'))
            Copy-Item -LiteralPath $src -Destination $stageInstall -Recurse -Force
            [IO.Directory]::Move($stageInstall,$root)
        }
        foreach ($item in $pending) {
            $parent = [IO.Path]::GetDirectoryName($item.Path)
            $newSkill = [IO.Path]::GetFileName($item.Path) -eq 'SKILL.md' -and ![IO.Directory]::Exists($parent)
            [void][IO.Directory]::CreateDirectory($parent)
            if ($newSkill) { $createdSkills += $parent }
            Set-SdlcProfileFile $item.Path $item.Prior $item.Bytes
            $written += $item
        }
        if ($Managed) {
            # Only the verified helper and runtime may run with administrative rights.
            $launch = @'
& {
    param($archive, $hash, $runtime)
    $ErrorActionPreference = 'Stop'
    $env:PSModulePath = $PSHOME + '\Modules'
    {runtimeTools}
    Invoke-SdlcMachineInstall ([Uri]::UnescapeDataString($archive)) $hash ([Uri]::UnescapeDataString($runtime))
}
'@
            $values = foreach ($value in @($Archive, $hash, $RuntimeArchive)) {
                "'" + [Uri]::EscapeDataString($value) + "'"
            }
            $launch = $launch.Replace('{runtimeTools}', $runtimeTools.ToString()).Replace('"','\"')
            $arguments = '-NoProfile -NonInteractive -Command "' + $launch.TrimEnd() + ' ' + ($values -join ' ') + '"'
            $shell = Join-Path ([Environment]::SystemDirectory) 'WindowsPowerShell\v1.0\powershell.exe'
            $process = Start-Process -FilePath $shell -Verb RunAs -Wait -PassThru -WindowStyle Hidden -WorkingDirectory ([Environment]::SystemDirectory) -ArgumentList $arguments
            if ($process.ExitCode -ne 0) { throw 'Machine deployment failed. Check administrative permissions, Python and existing system hooks.' }
            $written = @()  # System and user settings are committed together.
            $createdSkills = @()
            Write-Host 'Verified all five Codex system hook registrations.'
            $verifyArgs = @()
            if ($Target -eq 'both') { $verifyArgs = @('--claude-settings', (Join-Path $claude 'settings.json')) }
            & $machinePython -I -S -B (Join-Path $root 'scripts/managed_hooks.py') verify @verifyArgs
            if ($LASTEXITCODE -ne 0) { throw 'Installed, but hook activation could not be verified. Inspect /hooks.' }
        }
        Write-Host "Installed Agentic SDLC $version with $($manifest.skills.Count) skills per selected host ($Target)."
        Write-Host "Framework: $root"
        Write-Host 'Automatic maps included. C# uses the .NET SDK 8+, JS/TS uses Node.js 18+, Python uses the installed Python runtime.'
        Write-Host 'Restart the assistant. Check /hooks for policy restrictions. Only user hooks require individual trust.'
    } catch {
        $failure = $_
        $problems = @()
        [array]::Reverse($written)
        foreach ($item in $written) {
            try { Set-SdlcProfileFile $item.Path $item.Bytes $item.Prior }
            catch { $problems += $_.Exception.Message }
        }
        foreach ($dir in $createdSkills) {
            try {
                Assert-SdlcDirectory $dir
                if ([IO.Directory]::Exists($dir) -and [IO.Directory]::GetFileSystemEntries($dir).Length -eq 0) {
                    [IO.Directory]::Delete($dir, $false)
                }
            } catch { $problems += $_.Exception.Message }
        }
        if ($problems.Count) { throw "$($failure.Exception.Message) Rollback incomplete. $($problems -join ' ')" }
        throw $failure
    } finally {
        if ($null -ne $profileLock) { $profileLock.Dispose() }
        if ((Split-Path -Leaf $temp) -match '^sdlc-[a-f0-9]{32}$' -and (Test-Path -LiteralPath $temp)) {
            Remove-Item -LiteralPath $temp -Recurse -Force
        }
    }
}
