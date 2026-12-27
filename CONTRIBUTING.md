# Contributing

For voluntary first-run reports, use the [private feedback form](docs/FEEDBACK.md).

For reproducible bugs, use [the issue tracker](https://github.com/juwazaton-lgtm/hdl-labkit/issues)
if you have access. Otherwise report privately to the person who supplied the build.
Redact local usernames, paths and logs. Never post credentials or sensitive security details.

Include your OS, Python version, simulator version, expected result and actual result. Do not attach private classroom work or personal information.

Create a branch, make a focused change, and run:
```sh
python -m pip install -e .
python -m unittest discover -s tests -v
```

Install Icarus to run the end-to-end test. If it is unavailable, disclose the skipped test. Prefer an original minimal reproducer and include regression tests. Do not submit proprietary material.

The repository owner must approve a public release before external contributions are accepted. Contributions are under the MIT License.
