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
        --profile-root) profile_root=$2; [ -n "$profile_root" ] || fail "Empty profile root refused"; shift 2 ;;
        --archive) archive=$2; [ -n "$archive" ] || fail "Empty archive path refused"; shift 2 ;;
        *) fail "Usage: sh install.sh [--managed] [--target both|codex|claude] [--archive local.tar.gz] [--profile-root /absolute/path]" ;;
    esac
done
platform=$(uname -s)
if [ "$scope" = managed ]; then
    [ "$target" != claude ] && [ -z "$profile_root" ] || fail "Managed mode requires Codex and the current profile"
    case "$platform" in Linux|Darwin) ;; *) fail "Use install.ps1 on Windows" ;; esac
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
    codex=$HOME/.codex
    claude=$HOME/.claude
    if [ "$target" != claude ]; then codex=${CODEX_HOME:-"$codex"}; fi
    if [ "$target" != codex ]; then claude=${CLAUDE_CONFIG_DIR:-"$claude"}; fi
fi
native_path() {
    # MSYS skips implicit conversion for some quoted paths, including apostrophes.
    case "$platform" in
        MINGW*|MSYS*) cygpath -am "$1" ;;
        *) printf '%s' "$1" ;;
    esac
}
host_path() {
    case "$1" in codex) printf '%s' "$codex" ;; claude) printf '%s' "$claude" ;; esac
}
for host in $hosts; do
    directory "$(host_path "$host")"
done
directory "$store"
directory "$store/framework"
directory "$store/managed"
mkdir -p "$store/framework" "$store/managed"
work=$(mktemp -d "$store/.install.XXXXXXXX")
lock="$store/.install-lock"
locked=no
committing=no
profile_update() {
    "${SDLC_PYTHON:-python3}" -I -S -B "$native_src/scripts/profile_install.py" "$1" "$native_work" "$target" "$native_codex" "$native_claude"
}
cleanup() {
    status=$?
    trap - 0 INT TERM HUP
    set +e
    if [ "$committing" = yes ] && ! profile_update rollback; then
        printf 'Backups retained in %s. Inspect the conflicting files before retrying.\n' "$work" >&2
        status=1
    else
        case "$work" in "$store"/.install.????????) rm -rf "$work" || status=1 ;; esac
    fi
    if [ "$locked" = yes ]; then rmdir "$lock" || status=1; fi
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
location="framework/$(printf '%.16s' "$hash")"
root="$store/$location"
directory "$root"
src="$work/source"
native_work=$(native_path "$work")
native_root=$(native_path "$root")
native_src="$native_work/source"
native_codex=$(native_path "$codex")
native_claude=$(native_path "$claude")
mkdir "$src"
tar -xzf "$archive" --strip-components=1 -C "$src"
[ -z "$(find "$src" -type l -print)" ] || fail "Archive contains unexpected links"
[ -f "$src/framework.json" ] && [ -f "$src/core/ENGINEERING_CONSTITUTION.md" ] &&
    [ -f "$src/scripts/project_wizard.py" ] && [ -f "$src/scripts/profile_install.py" ] || fail "Incomplete framework archive"
for part in project_map.py parsers/CSharpMap.cs parsers/script_map.cjs parsers/vendor/babel-parser.cjs parsers/vendor/BABEL-LICENSE.txt; do
    [ -s "$src/scripts/$part" ] || fail "Incomplete map engine: $part"
done
if [ "$scope" = managed ]; then
    machine_python=$("$machine_python" -I -S -B "$src/scripts/managed_hooks.py" runtime --python "$machine_python")
    "$machine_python" -I -S -B -c 'import sys; sys.exit(sys.version_info < (3, 11))' || fail "Machine Python 3.11+ required"
    SDLC_PYTHON=$machine_python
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
Use the project's pinned .agentic-framework if present. Otherwise resolve the following release relative to the installation directory (~/.sdlc, or .sdlc under the selected profile root):
$location
Read skills/$procedure/SKILL.md from that framework root. Resolve framework resources there. Keep project artifacts in the active project. Do not import repository maintenance rules.
EOF
done
for host in $hosts; do
    base=$(host_path "$host")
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
    "${SDLC_PYTHON:-python3}" -I -S -B "$native_src/scripts/configure_hooks.py" "$host" "$native_root" "$native_work/old/$host/config" "$native_work/$host-hooks" --scope "$scope"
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
        if [ -e "$receipt" ]; then
            [ -f "$receipt" ] && grep -qx "name: $name" "$receipt" || fail "Invalid skill receipt: $receipt"
            cp "$receipt" "$work/old/$host/receipt-$name"
        fi
        if [ -e "$file" ]; then
            [ -f "$file" ] && [ -f "$receipt" ] || fail "Incomplete skill or receipt: $dir"
            cp "$file" "$work/old/$host/$name"
            cmp -s "$work/old/$host/$name" "$work/old/$host/receipt-$name" || fail "Existing custom or modified skill preserved: $dir"
        fi
    done
done
set -- check-profile --installed "$native_root"
if [ "$target" = both ]; then set -- "$@" --host-roots "$native_codex" "$native_claude"; fi
"${SDLC_PYTHON:-python3}" -I -S -B "$native_src/scripts/managed_hooks.py" "$@"
if [ ! -d "$root" ]; then
    mv "$src" "$root"
    native_src=$native_root
fi
committing=yes
profile_update commit
if [ "$scope" = managed ]; then
    /usr/bin/sudo -- "$machine_python" -I -S -B -c "$bootstrap" "$archive" "$hash"
fi
committing=no
if [ "$scope" = managed ]; then
    set -- verify
    if [ "$target" = both ]; then set -- "$@" --claude-settings "$claude/settings.json"; fi
    "${SDLC_PYTHON:-python3}" -I -S -B "$root/scripts/managed_hooks.py" "$@" || fail "Installed, but hook activation could not be verified. Inspect /hooks."
fi
printf 'Installed %s skills per selected host (%s). Framework: %s\n' "$count" "$target" "$native_root"
echo 'Automatic maps included. C# uses the .NET SDK 8+, JS/TS uses Node.js 18+, Python uses the installed Python runtime.'
echo 'Restart the assistant. Check /hooks for policy restrictions. Only user hooks require individual trust.'
)
