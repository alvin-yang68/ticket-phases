#!/bin/sh
# install.sh: copy ticket-phases into one repository, for one tool.
#
# usage: sh install.sh [--force] <claude|codex> [repository]
# Needs: a POSIX sh, mktemp and git 2.5 or later.
#
# The repository defaults to the current folder. Files go to the top folder of the
# repository, also when you name a sub-folder.
#
#   claude  skills     -> .claude/skills/ticket-*/
#           reviewers  -> .claude/agents/ticket-*-review.md
#   codex   skills     -> .agents/skills/ticket-*/
#           agents     -> .codex/agents/ticket-*-review.toml
#           prompts    -> .ticket-phases/reviewers/
#   both    references -> .ticket-phases/references/
#
# A file that already exists is kept, so your edits are safe. With --force, skills and
# reviewers are replaced by this version. Reference files are yours and are never
# replaced: delete one to get this version's copy again.
# The installed paths are added to .git/info/exclude, so "git status" does not show them.
# A file that git already tracks still shows.

set -eu

die() {
    printf 'install: %s\n' "$*" >&2
    exit 1
}

usage() {
    printf '%s\n' "usage: sh install.sh [--force] <claude|codex> [repository]" >&2
    exit 2
}

force=no
for arg in "$@"; do
    shift
    case $arg in
        --force) force=yes ;;
        *) set -- "$@" "$arg" ;;
    esac
done
[ $# -ge 1 ] && [ $# -le 2 ] || usage

case $1 in
    claude) skills_dir=.claude/skills ;;
    codex) skills_dir=.agents/skills ;;
    *) usage ;;
esac
tool=$1
repository=${2-.}

# Git variables inherited from the caller, such as GIT_DIR in a hook, must not choose
# another repository.
unset $(git rev-parse --local-env-vars 2>/dev/null)

pack=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
[ -d "$repository" ] || die "the folder '$repository' does not exist"
top=$(git -C "$repository" rev-parse --show-toplevel 2>/dev/null) ||
    die "'$repository' is not inside a git repository"
cd "$top"
[ "$(pwd -P)" != "$pack" ] || die "that is the ticket-phases folder itself. Name your own repository."

printf 'Installing ticket-phases for %s into %s\n' "$tool" "$top"

differ=0

# put <pack file> <destination> [mine]: copy one file. An existing file is kept,
# unless --force was given. A file marked "mine" is the user's and is always kept.
put() {
    if [ -e "$2" ] && { [ "$force" = no ] || [ "${3-}" = mine ]; }; then
        if [ "${3-}" != mine ] && ! cmp -s "$1" "$2"; then
            differ=$((differ + 1))
            printf '  kept      %s (differs from this version)\n' "$2"
        else
            printf '  kept      %s\n' "$2"
        fi
        return 0
    fi
    mkdir -p "$(dirname -- "$2")"
    cp "$1" "$2"
    printf '  copied    %s\n' "$2"
}

for file in "$pack"/skills/ticket-*/*; do
    put "$file" "$skills_dir/${file#"$pack"/skills/}"
done

case $tool in
    claude)
        # A reviewer for Claude Code is the tool settings followed by the shared prompt.
        built=$(mktemp "${TMPDIR:-/tmp}/ticket-phases-install.XXXXXX")
        trap 'rm -f "$built"' EXIT
        trap 'exit 1' HUP INT TERM
        for reviewer in ticket-plan-review ticket-diff-review; do
            {
                cat "$pack/reviewers/wrappers/claude-code/$reviewer.frontmatter"
                printf '\n'
                cat "$pack/reviewers/$reviewer.md"
            } >"$built"
            put "$built" ".claude/agents/$reviewer.md"
        done
        ;;
    codex)
        for reviewer in ticket-plan-review ticket-diff-review; do
            put "$pack/reviewers/$reviewer.md" ".ticket-phases/reviewers/$reviewer.md"
            put "$pack/reviewers/wrappers/codex/$reviewer.toml" ".codex/agents/$reviewer.toml"
        done
        ;;
esac

for file in "$pack"/references/*.md; do
    put "$file" ".ticket-phases/references/$(basename -- "$file")" mine
done

# Add one line to .git/info/exclude unless it is already there.
exclude_file=$(git rev-parse --git-path info/exclude)
exclude_line() {
    mkdir -p "$(dirname -- "$exclude_file")"
    [ -e "$exclude_file" ] || : >"$exclude_file"
    if [ -s "$exclude_file" ] && [ -n "$(tail -c 1 "$exclude_file")" ]; then
        printf '\n' >>"$exclude_file"
    fi
    grep -qxF -e "$1" "$exclude_file" || printf '%s\n' "$1" >>"$exclude_file"
}

exclude_line "/.ticket-phases/"
for skill in "$pack"/skills/ticket-*; do
    exclude_line "/$skills_dir/$(basename -- "$skill")/"
done
if [ "$tool" = claude ]; then
    exclude_line "/.claude/agents/ticket-plan-review.md"
    exclude_line "/.claude/agents/ticket-diff-review.md"
else
    exclude_line "/.codex/agents/ticket-plan-review.toml"
    exclude_line "/.codex/agents/ticket-diff-review.toml"
fi

printf '\n'
if [ "$differ" -gt 0 ]; then
    printf '%s\n' "$differ kept file(s) differ from this version of ticket-phases."
    printf '%s\n\n' "To replace them, losing your edits to skills and reviewers, run this again with --force."
fi
if [ ! -f AGENTS.md ]; then
    printf '%s\n' "This repository has no AGENTS.md. The skills read it for your test command and your rules."
    printf '%s\n\n' "To start from the template, copy AGENTS.md from the ticket-phases folder to: $top"
fi

printf 'Next steps:\n'
case $tool in
    claude)
        printf '%s\n' "  1. Start a new Claude Code session in the repository."
        printf '%s\n' '  2. Type /ticket-discovery <ticket id> and paste the ticket text.'
        ;;
    codex)
        printf '%s\n' "  1. Start a new Codex session in the repository."
        printf '%s\n' '  2. Type $ticket-discovery <ticket id> and paste the ticket text.'
        ;;
esac
printf '%s\n' '  For help, see docs/tools.md in the ticket-phases folder.'
