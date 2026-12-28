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
target=both
archive=
while [ "$#" -gt 0 ]; do
    case "$1" in
        --target) target=$2; shift 2 ;;
        --archive) archive=$2; shift 2 ;;
        *) fail "Usage: sh install.sh [--target both|codex|claude] [--archive local.tar.gz]" ;;
    esac
done
case "$target" in both) hosts="codex claude" ;; codex|claude) hosts=$target ;; *) fail "Unknown host: $target" ;; esac
: "${HOME:?HOME must name your home directory}"
store=$HOME/.sdlc
codex=${CODEX_HOME:-"$HOME/.codex"}
claude=$HOME/.claude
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
committing=no
printf 'Installed %s skills per selected host (%s). Framework: %s\n' "$count" "$target" "$root"
echo 'Restart your assistant. Use $sdlc-orch in Codex or /sdlc-orch in Claude Code.'
)
