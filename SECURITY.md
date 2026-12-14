# Security policy

## Reporting a vulnerability

Please do **not** open a public issue for a security problem.

Use the repository's private vulnerability reporting instead (GitHub: *Security* tab → *Report a vulnerability*).
Say what you found, on which version (`wallwatch --version` gives the version and the build), and how to reproduce it.

You will get an answer within a few working days. A fix is released as soon as it is ready, and the report is
credited unless you prefer otherwise.

## Scope

wallwatch runs as root (packet capture). Things we want to hear about:

- anything that a remote sender could trigger through the packets wallwatch reads (crash, excessive CPU or memory,
  terminal escape sequences reaching the screen…);
- `--update` accepting a file that is not a genuine wallwatch, or writing outside its own file;
- an address list (`F`, `--feed`) that could make wallwatch do anything beyond reading it.

wallwatch only reads and displays: it never blocks, writes no file (except its own file with `--update`) and sends
nothing, except the downloads you ask for (address list by URL, `--update`).

## Supported versions

Only the latest release is supported.
