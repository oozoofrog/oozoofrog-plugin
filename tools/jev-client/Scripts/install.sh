#!/bin/sh
# Build jev-client in release mode and install it as ~/.local/bin/jev-client,
# and link the repository's openai-decisions command next to it.
# Build caches go to JEV_CLIENT_BUILD_DIR (default /Volumes/InternalFast/build/jev-client/release).
set -eu
package_dir=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
if [ -z "${JEV_CLIENT_BUILD_DIR:-}" ] && [ ! -d /Volumes/InternalFast/build ]; then
    printf '%s\n' "/Volumes/InternalFast/build is missing (volume not mounted?). Mount it or set JEV_CLIENT_BUILD_DIR." >&2
    exit 1
fi
build_dir=${JEV_CLIENT_BUILD_DIR:-/Volumes/InternalFast/build/jev-client/release}
install_dir=${JEV_CLIENT_INSTALL_DIR:-$HOME/.local/bin}
swift build -c release --package-path "$package_dir" --scratch-path "$build_dir"
mkdir -p "$install_dir"
install -m 0755 "$build_dir/release/jev-client" "$install_dir/jev-client"
codesign --force --sign - --identifier local.jev-client "$install_dir/jev-client"
printf '%s\n' "$install_dir/jev-client"

decisions="$package_dir/../../plugins/decisions/skills/decisions/scripts/openai-decisions"
link="$install_dir/openai-decisions"
if [ -x "$decisions" ]; then
    if [ -e "$link" ] && [ ! -L "$link" ]; then
        printf '%s\n' "kept $link: it is a regular file, not a link" >&2
    else
        ln -sfn "$(CDPATH= cd -- "$(dirname -- "$decisions")" && pwd)/openai-decisions" "$link"
        printf '%s\n' "$link"
    fi
fi
