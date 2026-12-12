# Why wallwatch is built this way

**One file, Python standard library.** It installs by copying one file, runs on any distribution of the last
years without a package manager, and a security team can read the whole program before running it as root.

**Kernel filter and a fixed CPU budget.** A monitoring tool must never make an attack worse. The BPF filter makes
the kernel keep only new incoming attempts; wallwatch reads them for at most 25 % of one core. Under a flood it
samples, says so in the header ("1 packet in N"), and keeps exact totals from kernel counters. It never pretends to
see everything, and it never slows the server down.

**Read only, nothing on disk.** No rule changed, no setting, no log file, no history. What it shows exists only in
memory and disappears on exit (the closing statistics are printed, not saved). It can be run on a customer's server
without leaving a trace or taking a risk.

**Attempts, not traffic.** Counting bytes says little about attacks; counting *new* connection attempts and
crossing them with what listens and what the firewall allows answers the useful question: is this server exposed?

**"Service use" is not an attack.** Visitors of a web site, DNS clients, your own monitoring: counting them as
attacks would drown the real ones and make any list rate meaningless.

**Address lists by hand, by request.** wallwatch loads a list at start and when asked (key `F`), never on its own.
clone-DDOS lists are never fetched by pasting an address: a list is obtained by request, from a registered machine,
through a protocol the server controls (to come). Until then wallwatch reads the local copy kept by an enrolled
clone-DDOS client. Automatically updated lists will be for registered users.

**Build fingerprint rather than version numbers.** The header shows the start of the file's SHA-256. Two copies show
the same fingerprint only if they are identical: no doubt about which version runs on a given server.

**English by default, French available** (`--lang fr`).
