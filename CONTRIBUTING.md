# Contributing to wallwatch

Thank you for your interest in wallwatch (test 2).

Everyone taking part (issues, pull requests, comments) follows the [code of conduct](CODE_OF_CONDUCT.md).

## What is welcome today

- **Bug reports**: open an issue. Say what you ran (`wallwatch --version` gives the version and the build), on which
  Linux distribution, what you expected and what you saw. `wallwatch --check` output helps.
- **Ideas and questions**: open an issue too. Real cases are the most useful: "I saw this line, I did not understand it".
- **Security problems**: never in a public issue. See [SECURITY.md](SECURITY.md).

## Code contributions

Pull requests are welcome, under the [contributor agreement](CLA.md) (CLA). You keep the ownership of your work and give
AIC Ingénierie a license to use it, including in other editions of wallwatch.

1. For anything more than a small fix, open an issue first and describe the change: it saves work on both sides.
2. Open your pull request. A check named **cla** tells you whether every author has signed.
3. If not, read [CLA.md](CLA.md), then post this comment on the pull request, exactly:

       I have read the wallwatch CLA and I agree to it.

   You sign once, for all your contributions. Every commit must be linked to a GitHub account (commit e-mail address
   added to the account), and every author of the commits signs.
4. A maintainer reviews the pull request. Changes that break the rules below are not merged.

## What wallwatch will stay

To keep it trustworthy for a tool that runs as root, a few rules will apply to every change, including future
contributions:

- one file, Python standard library only: no added dependency;
- read only: no new network access, no new writing to disk, nothing sent anywhere;
- the screen must stay honest about what is measured and what is estimated.

## Who maintains it

wallwatch is maintained by AIC Ingénierie, as part of the clone-DDOS project. Only the maintainers write to this
repository and publish releases.
