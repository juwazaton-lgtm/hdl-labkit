# HDL LabKit project rules

## Scope and trust

- Build a local-first runner with mature open-source simulators, Python 3.10+, minimal dependencies and no required API key. Prioritize tested, reproducible releases.
- Use original teaching material or clearly licensed, attributed sources. Never copy proprietary coursework, exams, solutions or websites.
- Run only trusted local HDL unless isolated. Validate paths, avoid shell interpolation and protect existing files.
- Preserve the documented CLI, JSON v1 and exit codes. Leave unrelated RTL and tests untouched.

## HDL conventions

- Use .v for Verilog and .sv for SystemVerilog. Prefer snake_case for modules, signals and directories, UPPER_SNAKE_CASE for parameters.
- Default to posedge clk and synchronous active-high reset for sequential labs. Document intentional exceptions.
- Use tb as the test top. Fail mismatches with $fatal and print LABKIT_PASS on its own line only after all checks pass.

## Review and release

- Use focused commits, a GitHub no-reply address and small reviewed PRs from separate branches. Keep secrets, personal details, private paths and generated dumps out of public work.
- Test affected behavior. Report failures, skips and cancellations accurately. Verify the exact release candidate against CI and privacy requirements. Never invent feature claims, usage or GitHub activity.
- Require owner approval for hosted runners, AI services, paid dependencies, direct main pushes, merges, tags, changes to historical release assets or publication (including Releases and PyPI).
