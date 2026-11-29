# Changelog

## v2026.11.29.1 (2026-11-29)

### Added

- Re-enable redirect scriptlets
- Add youtube, reddit, tiktok scriptlets
- Add Burlesco-based anti-paywall section
- Block ads on Gazeta do Povo and UOL Notícias
- Add cosmetic filters for Adrenaline, TudoCelular, LinkedIn
- Add src tree with migrated rules
- Add build script for dist lists
- Port antipaywall scriptlet to standard ones
- Generate DNS formats from src/network
- Lint source rules against the policy
- Check rules with the adblock-rust parser
- Report rules already in upstream lists
- Validate scriptlet names against uBO
- Warn about blocked domains that are dead
- Generate compatibility doc from yaml

### CI

- Run checks on pull requests and pushes
- Build, tag and release lists from main
- Build dist/ in checks instead of diffing it

### Changed

- Remove personal redirect scriptlets
- Remove local antipaywall scriptlet

### Documentation

- Add root README.md
- Document recommended setup for this list
- Add Portuguese translation to README
- Recommend DNSbench over GRC DNS Benchmark
- Add initial open questions log
- Add phase 0 rule inventory
- Remove outdated adoc readme
- Add content policy
- Rewrite README for FiltroBR
- Record phase 1 decisions and leftovers
- List sites a filter cannot cover
- Record phase 2 results and open checks
- Generate changelog with git-cliff
- Document AdGuard list and DNS generator
- Document quality checks and findings
- Record first CI run and zod alert
- Record release flow and phase 5 findings

### Fixed

- Join multi-line filter rules to one line
- Match UOL fantascope player with contains selector

### Tests

- Check paywall ports and local scriptlets
- Cover DNS format generation
- Cover upstream, dedupe and scriptlet tools
- Cover AGLint config
- Cover dead domain warnings
- Cover compatibility doc generation
