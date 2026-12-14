# Contributing to wallwatch

Thank you for your interest in wallwatch.

## What is welcome today

- **Bug reports**: open an issue. Say what you ran (`wallwatch --version` gives the version and the build), on which
  Linux distribution, what you expected and what you saw. `wallwatch --check` output helps.
- **Ideas and questions**: open an issue too. Real cases are the most useful: "I saw this line, I did not understand it".
- **Security problems**: never in a public issue. See [SECURITY.md](SECURITY.md).

## Code contributions: not accepted yet

Pull requests are **not accepted for now**. A contributor agreement (CLA) must be in place first, so that every
contribution can be used under clear terms; it is being prepared. Until then, pull requests will be closed without
being merged. Please describe the change you have in mind in an issue instead: it may be taken up by the maintainers.

This page will say when code contributions open, and how.

## What wallwatch will stay

To keep it trustworthy for a tool that runs as root, a few rules will apply to every change, including future
contributions:

- one file, Python standard library only: no added dependency;
- read only: no new network access, no new writing to disk, nothing sent anywhere;
- the screen must stay honest about what is measured and what is estimated.

## Who maintains it

wallwatch is maintained by AIC Ingénierie, as part of the clone-DDOS project. Only the maintainers write to this
repository and publish releases.
