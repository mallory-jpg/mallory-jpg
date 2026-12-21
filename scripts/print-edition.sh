#!/usr/bin/env bash
# Prints today's edition: rewrites the DATELINE and WIRE blocks in README.md.
# Needs: gh (authenticated, or GH_TOKEN set), perl. Run from anywhere.
#   GH_USER   profile to report on (default: the authenticated gh user)
set -euo pipefail

cd "$(dirname "$0")/.."
readme=README.md
user="${GH_USER:-$(gh api user --jq .login)}"

# The paper keeps Houston time.
export TZ=America/Chicago

roman() {
  local n=$1 out="" i
  local values=(1000 900 500 400 100 90 50 40 10 9 5 4 1)
  local glyphs=(M CM D CD C XC L XL X IX V IV I)
  for i in "${!values[@]}"; do
    while (( n >= values[i] )); do
      out+=${glyphs[i]}
      (( n -= values[i] ))
    done
  done
  printf '%s' "$out"
}

# Volume I is the year the account opened; the number is the day of the year.
founded=$(gh api "users/$user" --jq '.created_at[0:4]')
volume=$(roman $(( $(date +%Y) - founded + 1 )))
number=$(( 10#$(date +%j) ))
DATELINE="Vol. $volume, No. $number &nbsp;|&nbsp; Houston, Texas — $(date '+%A, %B %-d, %Y') &nbsp;|&nbsp; Price: one star"

# Five most recently pushed public repos, skipping forks and the profile repo itself.
WIRE=$(gh api "users/$user/repos?sort=pushed&per_page=50" --jq '
  [.[] | select(.fork | not) | select(.name != .owner.login)][0:5][]
  | "- **[\(.name)](\(.html_url))**"
    + (if (.description // "") != "" then " — \(.description)" else "" end)
    + " · filed \(.pushed_at | fromdate | strftime("%d %b %Y"))"
')
[[ -n "$WIRE" ]] || WIRE="- No dispatches at press time."

export DATELINE WIRE
perl -0pi -e '
  s/(<!--DATELINE-->).*?(<!--\/DATELINE-->)/$1$ENV{DATELINE}$2/s or die "DATELINE block missing\n";
  s/(<!--WIRE-->\n).*?(<!--\/WIRE-->)/$1$ENV{WIRE}\n$2/s or die "WIRE block missing\n";
' "$readme"
