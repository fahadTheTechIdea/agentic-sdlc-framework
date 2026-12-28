#!/bin/sh
# Install the full framework for the current user. Runs with POSIX sh on Linux and macOS.
(
set -eu
umask 077
fail() { printf '%s\n' "$*" >&2; exit 1; }
directory() {
    case "$1" in /*) ;; *) fail "Expected an absolute directory: $1" ;; esac
    [ ! -L "$1" ] || fail "Linked directory refused: $1"
    [ ! -e "$1" ] || [ -d "$1" ] || fail "Expected a directory: $1"
}
scope=auto
target=both
archive=
profile_root=
while [ "$#" -gt 0 ]; do
    case "$1" in
        --managed) scope=managed; shift ;;
        --target) target=$2; shift 2 ;;
        --profile-root) profile_root=$2; shift 2 ;;
        --archive) archive=$2; shift 2 ;;
        *) fail "Usage: sh install.sh [--managed] [--target both|codex|claude] [--archive local.tar.gz] [--profile-root /absolute/path]" ;;
    esac
done
if [ "$scope" = managed ]; then
    [ "$target" != claude ] && [ -z "$profile_root" ] || fail "Managed mode requires Codex and the current profile"
    case "$(uname -s)" in Linux|Darwin) ;; *) fail "Use install.ps1 on Windows" ;; esac
    machine_python=${SDLC_MACHINE_PYTHON:-/usr/bin/python3}
    case "$machine_python" in /usr/bin/python3|/usr/local/bin/python3|/Library/Frameworks/Python.framework/Versions/*/bin/python3) ;; *) fail "Select an admin-owned system Python" ;; esac
    [ -x "$machine_python" ] || fail "Machine Python is missing"
elif [ -n "$profile_root" ]; then
    scope=user
fi
case "$target" in both) hosts="codex claude" ;; codex|claude) hosts=$target ;; *) fail "Unknown host: $target" ;; esac
: "${HOME:?HOME must name your home directory}"
if [ -n "$profile_root" ]; then
    directory "$profile_root"
    store=$profile_root/.sdlc
    codex=$profile_root/.codex
    claude=$profile_root/.claude
else
    store=$HOME/.sdlc
    codex=${CODEX_HOME:-"$HOME/.codex"}
    claude=${CLAUDE_CONFIG_DIR:-"$HOME/.claude"}
fi
host_path() {
    case "$1" in codex) printf '%s' "$codex" ;; claude) printf '%s' "$claude" ;; esac
}
directory "$store"
directory "$store/framework"
directory "$store/managed"
mkdir -p "$store/framework" "$store/managed"
work=$(mktemp -d "$store/.install.XXXXXXXX")
lock="$store/.install-lock"
locked=no
committing=no
cleanup() {
    status=$?
    trap - 0 INT TERM HUP
    set +e
    if [ "$committing" = yes ]; then
        for host in $hosts; do
            dest=$(host_path "$host")/skills
            if [ -f "$work/done/$host/guide" ]; then
                guide=$(host_path "$host")/$(cat "$work/done/$host/guide")
                if [ -f "$work/old/$host/guide" ]; then
                    cp "$work/old/$host/guide" "$guide"
                else
                    rm -f "$guide"
                fi
            fi
            if [ -f "$work/done/$host/hooks" ]; then
                config=$(host_path "$host")/$(cat "$work/done/$host/hooks")
                if [ -f "$work/old/$host/config" ]; then
                    cp "$work/old/$host/config" "$config"
                else
                    rm -f "$config"
                fi
            fi
            for marker in "$work/done/$host"/sdlc-*; do
                [ -f "$marker" ] || continue
                name=${marker##*/}
                file="$dest/$name/SKILL.md"
                receipt="$store/managed/$host/$name"
                if [ -f "$work/old/$host/$name" ]; then
                    cp "$work/old/$host/$name" "$file"
                    cp "$work/old/$host/$name" "$receipt"
                else
                    rm -f "$file" "$receipt"
                    rmdir "$dest/$name" 2>/dev/null
                fi
            done
        done
    fi
    if [ "$locked" = yes ]; then rmdir "$lock"; fi
    case "$work" in "$store"/.install.????????) rm -rf "$work" ;; esac
    exit "$status"
}
trap cleanup 0
trap 'exit 1' INT TERM HUP
mkdir "$lock" 2>/dev/null || fail "Check for a running installation or stale lock: $lock"
locked=yes
if [ -z "$archive" ]; then
    archive="$work/master.tar.gz"
    echo "Downloading Agentic SDLC from GitHub..."
    curl -fsSL https://codeload.github.com/fahadTheTechIdea/agentic-sdlc-framework/tar.gz/refs/heads/master -o "$archive"
fi
if command -v sha256sum >/dev/null 2>&1; then
    hash=$(sha256sum < "$archive")
else
    hash=$(shasum -a 256 < "$archive")
fi
hash=${hash%% *}
case "$hash" in *[!0-9a-fA-F]*|'') fail "Invalid archive checksum" ;; esac
[ "${#hash}" -eq 64 ] || fail "Invalid archive checksum"
root="$store/framework/$(printf '%.16s' "$hash")"
directory "$root"
src="$work/source"
mkdir "$src"
tar -xzf "$archive" --strip-components=1 -C "$src"
[ -z "$(find "$src" -type l -print)" ] || fail "Archive contains unexpected links"
[ -f "$src/framework.json" ] && [ -f "$src/core/ENGINEERING_CONSTITUTION.md" ] &&
    [ -f "$src/scripts/project_wizard.py" ] || fail "Incomplete framework archive"
for part in project_map.py parsers/CSharpMap.cs parsers/script_map.cjs parsers/vendor/babel-parser.cjs parsers/vendor/BABEL-LICENSE.txt; do
    [ -s "$src/scripts/$part" ] || fail "Incomplete map engine: $part"
done
if [ "$scope" = managed ]; then
    machine_python=$("${SDLC_PYTHON:-python3}" -I -S -B "$src/scripts/managed_hooks.py" runtime --python "$machine_python")
    "$machine_python" -I -S -B -c 'import sys; sys.exit(sys.version_info < (3, 11))' || fail "Machine Python 3.11+ required"
    bootstrap=$(cat "$src/scripts/managed_bootstrap.py")
fi
# Read the manifest's one-entry-per-line skill list, then match the actual directories.
skills=$(awk '/"skills"[[:space:]]*:[[:space:]]*\[/ {list=1;next}
    list && /\]/ {exit}
    list {gsub(/[",[:space:]]/,""); print}' "$src/framework.json")
set -- "$src"/skills/sdlc-*/SKILL.md
count=$#
set -f
set -- $skills
set +f
[ "$#" -eq "$count" ] && [ -f "$src/skills/sdlc-orch/SKILL.md" ] &&
    [ -f "$src/skills/sdlc-orchestrator/SKILL.md" ] || fail "Incomplete skill set"
mkdir "$work/new"
for name in $skills; do
    case "$name" in *[!a-z0-9-]*) fail "Invalid skill name" ;; sdlc-*) ;; *) fail "Invalid skill name" ;; esac
    file="$src/skills/$name/SKILL.md"
    [ ! -e "$work/new/$name" ] && grep -qx "name: $name" "$file" || fail "Invalid skill: $name"
    procedure=$name
    if [ "$name" = sdlc-orch ]; then procedure=sdlc-orchestrator; fi
    awk 'NR==1 && $0!="---" {exit 1} {print} NR>1 && $0=="---" {ok=1;exit} END {if(!ok) exit 1}' "$file" > "$work/new/$name"
    cat >> "$work/new/$name" <<EOF

Work in the user's active project. Follow its instructions and current scope.
Use the project's pinned .agentic-framework if present. Otherwise use this complete installed framework:
$root
Read skills/$procedure/SKILL.md from that framework root. Resolve framework resources there. Keep project artifacts in the active project. Do not import repository maintenance rules.
EOF
done
for host in $hosts; do
    base=$(host_path "$host")
    directory "$base"
    directory "$base/skills"
    directory "$store/managed/$host"
    mkdir -p "$work/done/$host" "$work/old/$host"
    config=settings.json
    if [ "$host" = codex ]; then config=hooks.json; fi
    file=$base/$config
    [ ! -L "$file" ] || fail "Linked hook settings refused"
    if [ -e "$file" ]; then
        [ -f "$file" ] || fail "Expected a JSON settings file"
        cp "$file" "$work/old/$host/config"
    fi
    printf '%s\n' "$config" > "$work/$host-hook-name"
    "${SDLC_PYTHON:-python3}" -I -S -B "$src/scripts/configure_hooks.py" "$host" "$root" "$work/old/$host/config" "$work/$host-hooks" --scope "$scope"
    guide=CLAUDE.md
    if [ "$host" = codex ]; then
        guide=AGENTS.md
        override=$base/AGENTS.override.md
        [ ! -L "$override" ] || fail "Linked instructions refused"
        if [ -f "$override" ] && grep -q '[^[:space:]]' "$override"; then guide=AGENTS.override.md; fi
    fi
    file=$base/$guide
    [ ! -L "$file" ] || fail "Linked instructions refused: $file"
    if [ -e "$file" ]; then
        [ -f "$file" ] || fail "Expected instructions file"
        cp "$file" "$work/old/$host/guide"
    fi
    block=$src/core/AUTO_START.md
    [ -s "$block" ] || fail "Missing automatic routing instructions"
    if [ -f "$file" ] && grep -q '<!-- agentic-sdlc:' "$file"; then
        sed -n '/<!-- agentic-sdlc:begin -->/,/<!-- agentic-sdlc:end -->/p' "$file" | tr -d '\r' > "$work/block"
        [ "$(grep -c '<!-- agentic-sdlc:' "$file")" = 2 ] && cmp -s "$work/block" "$block" ||
            fail "Modified automatic routing block preserved: $file"
    else
        printf '%s\n' "$guide" > "$work/$host-guide"
        if [ -s "$file" ]; then
            cat "$file" > "$work/$host-content"
            printf '\n\n' >> "$work/$host-content"
        fi
        cat "$block" >> "$work/$host-content"
    fi
    for name in $skills; do
        dir="$base/skills/$name"
        directory "$dir"
        file="$dir/SKILL.md"
        receipt="$store/managed/$host/$name"
        [ ! -L "$receipt" ] && [ ! -L "$file" ] || fail "Linked file refused: $file"
        if [ -d "$dir" ]; then
            [ -f "$file" ] && [ -f "$receipt" ] && cmp -s "$file" "$receipt" ||
                fail "Existing custom or modified skill preserved: $dir"
            cp "$file" "$work/old/$host/$name"
        fi
    done
done
if [ -d "$root" ]; then
    (cd "$src" && find . -type f -print) > "$work/list"
    while IFS= read -r relative; do
        cmp -s "$src/$relative" "$root/$relative" || fail "Modified framework preserved: $root/$relative"
    done < "$work/list"
else
    mv "$src" "$root"
fi
committing=yes
for host in $hosts; do
    dest=$(host_path "$host")/skills
    mkdir -p "$dest" "$store/managed/$host"
    config=$(host_path "$host")/$(cat "$work/$host-hook-name")
    [ ! -L "$config" ] || fail "Linked hook settings refused"
    if [ -f "$work/old/$host/config" ]; then
        cmp -s "$config" "$work/old/$host/config" || fail "Concurrent settings edit"
    else
        (set -C; : > "$config") || fail "Concurrent settings creation"
    fi
    cp "$work/$host-hook-name" "$work/done/$host/hooks"
    cp "$work/$host-hooks" "$config"
    if [ -f "$work/$host-guide" ]; then
        file=$(host_path "$host")/$(cat "$work/$host-guide")
        [ ! -L "$file" ] || fail "Linked instructions refused"
        if [ -f "$work/old/$host/guide" ]; then
            cmp -s "$file" "$work/old/$host/guide" || fail "Concurrent edit: $file"
        else
            (set -C; : > "$file") || fail "Concurrent creation: $file"
        fi
        cp "$work/$host-guide" "$work/done/$host/guide"
        cp "$work/$host-content" "$file"
    fi
    for name in $skills; do
        file="$dest/$name/SKILL.md"
        if [ -f "$work/old/$host/$name" ]; then
            cmp -s "$file" "$work/old/$host/$name" || fail "Concurrent edit: $file"
        else
            mkdir "$dest/$name"
        fi
        : > "$work/done/$host/$name"
        cp "$work/new/$name" "$file"
        cp "$work/new/$name" "$store/managed/$host/$name"
    done
done
if [ "$scope" = managed ]; then
    /usr/bin/sudo -- "$machine_python" -I -S -B -c "$bootstrap" "$archive" "$hash"
fi
committing=no
if [ "$scope" = managed ]; then
    "${SDLC_PYTHON:-python3}" -I -S -B "$root/scripts/managed_hooks.py" verify || fail "Installed, but Codex activation could not be verified. Inspect /hooks."
fi
printf 'Installed %s skills per selected host (%s). Framework: %s\n' "$count" "$target" "$root"
echo 'Automatic maps included. C# uses the .NET SDK 8+, JS/TS uses Node.js 18+, Python uses the installed Python runtime.'
echo 'Restart the assistant. Check /hooks for policy restrictions. Only user hooks require individual trust.'
)
