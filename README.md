# wallwatch

**Who is knocking on this server, live, in the terminal.** Like `top` or `iftop`, but for incoming connection
attempts: who tries, on which port, what it looks like, and whether the firewall really stops it.

**It shows the traffic your server really receives, so you can diagnose its exposure and make the corrections it calls
for**: close a port left open by mistake, restrict a service to the addresses that need it, check that a firewall change
did what was intended.

*Network and firewall diagnostic tool for Linux servers.*
Keywords: `firewall` · `firewall-audit` · `network-monitoring` · `security` · `intrusion-detection` · `port-scan` ·
`brute-force` · `tui` · `sysadmin` · `linux`

![Sources page](docs/screenshots/sources.png)

## What it is

wallwatch is a small command-line tool that watches the **new connections coming into a Linux server** and shows them
live, grouped by source and by port. For each source it tells what the traffic looks like (port scan, brute force,
flood, probe, normal use of a service) and, for each port, what really happens: a service answers, the firewall
closes it, or nothing listens.

It is **read only**: it changes no firewall rule, no setting, sends nothing anywhere and writes nothing to disk.

## What it is for

- **See what the firewall is facing**, right now, without parsing logs or installing an agent.
- **Check the protection**: a port that is attacked *and* reachable shows up in yellow; an attacked port closed by
  the firewall shows up as such. Useful after a firewall change, or to explain to a customer what their server faces.
- **Tell attacks from normal traffic**: visitors of a web site or DNS clients are "service use", not attacks;
  your own machines can be declared "trusted".
- **Measure an address list** (blocklist, reputation list): what share of the sources attacking this server are
  already in it, minute by minute.

It is made for **anyone who runs a Linux server** — owner, administrator, hosting customer — and wants to make sure
it is configured as intended: only the expected ports reachable, the firewall doing its job, no service exposed by
mistake.

For **security providers and SOC teams**, it helps diagnose a customer's server quickly: one file copied by SSH, a
live view of what the server really faces, and the corrections to make — before deciding anything.

## What it does — and what it cannot do

| It lets you | It does not let you |
|---|---|
| **Check that the firewall leaves no port open by mistake**: every port someone tries is shown with what happens there — a service answers, the firewall closes it, nothing listens | **Analyse the server's traffic**: no bandwidth per flow, no protocol breakdown, no content — only the *first packet* of each new incoming attempt is looked at |
| See **who** tries to get in, **on which port**, **how often**, and what it looks like (scan, brute force, flood, probe) | See what happens **after** a connection is accepted: logins that succeed or fail, web requests, application attacks (SQL injection, web scanners on 443…) |
| Tell **attacks** from **normal use** of the services the server offers | Watch **outgoing** traffic or traffic that only **passes through** (router, bridge) |
| Spot a port that is **attacked and reachable** (yellow) — the one to look at first | **Block** anything: it is read only; blocking stays the firewall's job |
| Measure how much of the attacking sources an **address list** already knows | Keep a **history**: everything is in memory, gone on exit |
| Keep a readable view **under load**: exact totals, sampled detail, fixed CPU budget | Withstand or measure a **volumetric attack** that saturates the link |
| Read the **firewalld** rules to explain why a port is closed or open to some sources | Read other firewalls' rules (nftables, iptables, ufw, appliances): attempts are still counted, without the firewall column |

## What it is not — and the tools for that

wallwatch is not a scanner, not a sniffer and not an intrusion detection system. It answers one question — *who
tries to get in, where, and does the firewall stop it* — from inside the server, passively. Other tools answer
other questions and work well alongside it:

| Tool | What it does | Difference with wallwatch |
|---|---|---|
| **nmap** | Scans a machine *from outside*, actively, to find open ports | wallwatch is passive and sees the *real* attempts made by others; nmap shows what *could* be reached, wallwatch what *is* being tried |
| **Wireshark**, **tcpdump** | Capture and decode every packet, full protocol analysis | wallwatch looks only at the first packet of each new incoming attempt and summarises it; no capture file, no decoding |
| **iftop**, **nethogs**, **ntopng**, **vnstat** | Bandwidth and traffic per flow, host or process | wallwatch does not measure traffic volume; it counts attempts and classifies them |
| **ss**, **netstat**, **lsof** | List the ports open on the machine | wallwatch uses the same information, crossed with what is actually attacked and with the firewall rules |
| **fail2ban**, **CrowdSec** | Read service logs and block offending addresses | wallwatch blocks nothing and needs no log; it sees attempts the services never log (closed ports, firewall drops) |
| **psad**, **fwlogwatch** | Detect scans from firewall log lines | Closest in spirit; wallwatch needs no firewall logging and works live, with or without a firewall |
| **Suricata**, **Snort**, **Zeek** | Network IDS: signatures, protocol analysis, alerts | wallwatch has no signature and no alerting; it is an instant view, not a sensor |

## Where it runs

- Any **Linux** server or virtual machine with **Python 3.6+** (standard library only, nothing to install) and the
  `ip` command; it runs as **root** (packet capture).
- Works with or without a firewall. With **firewalld**, it also reads the zones and rich rules to tell
  "closed by firewall" and "open to some sources". Other firewalls (nftables, iptables, ufw) are not read: the
  tool still counts and classifies, without that column.
- Works on servers behind NAT, with several addresses, IPv4 and IPv6.
- Not for appliance firewalls (no shell, no Python), and not a replacement for an IDS: see
  [limits](docs/HOW-IT-WORKS.md#limits).

`wallwatch --check` lists the requirements found on the machine and says what a missing one changes.

## Install

It is one file. Download the latest release on the server, then:

```
curl -fsSLo wallwatch https://github.com/clone-ddos/wallwatch/releases/latest/download/wallwatch
curl -fsSLo SHA256SUMS https://github.com/clone-ddos/wallwatch/releases/latest/download/SHA256SUMS
sha256sum -c SHA256SUMS    # must print "wallwatch: OK"; the first 7 characters are the build
install -m 755 wallwatch /usr/local/bin/wallwatch
wallwatch --check
wallwatch
```

Every version is listed on the [releases page](https://github.com/clone-ddos/wallwatch/releases), with its build.

To update later: download the file again; or put `URL=` (and, for a private copy of the repository, `USER=` or
`TOKEN=`) in `/etc/wallwatch/update.conf` and run `wallwatch --update`.
The header shows a build fingerprint (start of the file's SHA-256): two copies show the same one only if they are
identical, so you always know which version runs.

## How to use it

```
wallwatch                    full screen
wallwatch --once 30          watch 30 s, then print a summary (scripts, reports)
wallwatch --max-cpu 10       take at most 10 % of one core (default 25 %; 10 % by itself if the server is busy at start)
wallwatch --feed URL|FILE    use this address list instead of the machine's current one
wallwatch --no-feed          no address list
wallwatch --check            requirements, and what a missing one changes
wallwatch --lang fr          in French (English by default)
wallwatch --help | --about | --version | --update
```

Keys in full screen:

| Key | Action |
|---|---|
| `1` `2` `3` `4`, `Tab`, `←` `→` | pages: Sources, Ports, Malicious IP, Graph |
| `↑` `↓`, `Enter` | select a line, open its detail |
| `S` / `/` | change the sort / filter the lines |
| `V` | switch between the Internet view and the LAN view (only connections from the local network: private addresses, tunnels, VPN) |
| `M` | pages 1 and 2: all → known malicious IPs only → not known to the list only (what the list misses) |
| `P` or `Space` | pause the screen (counting goes on) |
| `F` | load or reload an address list (URL or file); automatic download of the up-to-date list requires registration |
| `H`, `?`, `F1` / `A` | help / about |
| `Q` | quit (asks for confirmation: `Y` or `Q` again), and print the statistics of the session |

Optional files: `/etc/wallwatch/trusted` (your own addresses or networks, one per line: never counted as attacks)
and `/etc/wallwatch/update.conf` (for `--update`). Nothing else is read or written.

## What it shows

**1 — Sources.** One line per source address: attempts, ports tried, last seen, whether it is in the address list,
its kind, the port it hits most and what happens there. `Enter` opens the detail of every port it tried.
The header gives exact totals from the kernel, the incoming rate, a sparkline of the last minute, and warns when
the detail is sampled.

**2 — Ports.** One line per port targeted: attempts, number of sources, and the target status (service reachable,
closed by firewall, open to some sources, no service). A port hit by many sources is marked "distributed".

![Ports page](docs/screenshots/ports.png)

**3 — Malicious IP.** When an address list is loaded: how many sources of each kind are in it, the overall rate for
attacking sources, the attacks *not* in the list (what the list misses) and the known sources that only used a
service (to check).

![Malicious IP page](docs/screenshots/list.png)

**4 — Graph.** Attacking sources of the last minute, one point every 5 seconds (sliding window): red = known malicious IP, yellow = unknown. It shows whether the list
keeps up over time.

![Graph page](docs/screenshots/graph.png)

**When quitting (`Q`)**, wallwatch prints a summary of the session: period, totals, peak, kinds, list coverage, most
active sources and ports. It is printed only, never saved.

![Session statistics](docs/screenshots/summary.png)

Help (`H`) and about (`A`) screens:

![Help](docs/screenshots/help.png)

Screenshots: real traffic on a public server, anonymised (host name replaced, last byte of addresses masked, own
machines removed) by `tools/screens.py`.

## More

- [How it works](docs/HOW-IT-WORKS.md): what is counted, how kinds and targets are decided, the address list, limits.
- [Design](docs/DESIGN.md): why it is built this way.
- [Contributing](CONTRIBUTING.md): bug reports, ideas and pull requests welcome; pull requests need the [contributor agreement](CLA.md).
- [Security](SECURITY.md): how to report a vulnerability privately.
- [Code of conduct](CODE_OF_CONDUCT.md): Contributor Covenant 2.1; problems are reported privately.
- Website: https://tools.clone-ddos.org/wallwatch/ (what each screen means, and what to do about it).

## Origin

wallwatch comes from the clone-DDOS project (clone-ddos.org), a collaborative, open project on Internet abuse:
network probes located on 3 continents watch the attacks that hit them, and what they see is published as
shared lists of abusive addresses.
wallwatch brings the same view to your own server. It works on its own, without an account, and sends nothing.

## License

Free edition: [Apache License 2.0](LICENSE). The name "wallwatch" is not covered by the license (see NOTICE).
