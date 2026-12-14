# How wallwatch works

## What is counted

An **attempt** is the first packet of a new conversation coming *into* the machine:

| Protocol | Counted | Not counted |
|---|---|---|
| TCP | SYN without ACK (a new connection) | everything after: replies, data, established traffic |
| UDP | packets to a port below the ephemeral range (`/proc/sys/net/ipv4/ip_local_port_range`), i.e. to a service port | replies to the machine's own requests: anything to an ephemeral port, and packets from a server port (DNS 53, NTP 123, QUIC 443, STUN 3478, mDNS 5353, SSDP 1900) to a port ≥ 1024 — resolvers such as unbound pick source ports below the ephemeral range too |
| ICMP / ICMPv6 | echo request (ping) | other ICMP |

On a NAT router, the answers to the LAN's UDP requests arrive addressed to the router, on any port: they are
recognised from the kernel's connection tracking (`/proc/net/nf_conntrack`) and not counted.

Only packets addressed to one of the machine's own addresses count; outgoing packets and packets just passing
through (router, bridge) are ignored. Sources that are the machine itself are ignored.

The selection is done **in the kernel** by a small BPF filter attached to the capture socket: wallwatch only ever
receives the packets it counts.

## Exact totals and sampling

- Totals in the header (incoming packets per second, attempts) come from kernel counters
  (`PACKET_STATISTICS`, `/proc/net/dev`, `/proc/net/snmp`, `/proc/net/netstat`): they are exact.
- The per-source detail comes from reading the packets. wallwatch gives itself **25 % of one CPU core** for that
  (`--max-cpu N` to choose). If the server is already busy at start (CPU above 90 %), it takes only 10 % and says so
  on screen and in the summaries: it never refuses to start, since a flood is when it is most needed.
  If more packets arrive than it can read in that time, the kernel drops the excess from wallwatch's queue (never
  from the server's traffic) and the header shows **"detail: 1 packet in N"**: per-source counts are then multiplied
  by N, and should be read as an estimate.
- SYN cookies sent and listen queue drops are shown when the kernel reports them: they are the signs of a SYN flood
  on the server itself.

## Two views: Internet and LAN

The screen shows one of two exclusive views, switched with `V`:

- **Internet** (default): connections from public addresses — the attacks the firewall faces.
- **LAN**: only connections from private addresses — the local network, tunnels and VPNs — that reach this server.
  Useful to spot a machine of the internal network scanning or probing the server.

A service listening only on a private address is "service reachable" in the LAN view and "no service" in the Internet
view. Address lists concern Internet sources only: the list rate and the Malicious IP page are for the Internet view.

## Kinds of source

Decided in this order, for each source (counts corrected by the sampling factor):

| Kind | Rule |
|---|---|
| trusted | the address is in `/etc/wallwatch/trusted` |
| tunnel peer | the address is the other end of one of the machine's WireGuard tunnels (`wg show all endpoints`) |
| flood | ≥ 100 attempts/s over the last 10 s |
| port scan | ≥ 10 different ports tried |
| service use | at most 4 ports, all of them a service that listens, open to everyone, and not a login port |
| brute force | ≥ 10 attempts on a login port (SSH, RDP, mail, databases… list `AUTH_PORTS` in the code) |
| repeated | ≥ 20 attempts |
| probe | anything else (a few attempts) |

"Service use", "tunnel peer" and "trusted" are not attacks: they are left out of the attack figures and of the list rate.

## Target status

For the port, what happens on this machine:

| Status | Meaning |
|---|---|
| service reachable | something listens and the firewall lets everyone in (shown in yellow when attacked) |
| open to some sources | something listens, the firewall lets only some sources in (firewalld source zones, rich rules) |
| closed by firewall | something listens, the firewall does not let it in |
| no service | nothing listens |
| no service, closed by firewall | nothing listens and the firewall closes it anyway |

Listening ports come from `/proc/net/tcp`, `tcp6`, `udp`, `udp6`, with the address each program is bound to: a
service bound only to private addresses (tunnel, LAN) or to loopback is "no service" for a public source. The firewall view comes from `firewall-cmd`
(active zones, services, ports, rich rules), read once at start, in the background (firewall-cmd is slow). Every
10 seconds a fingerprint of `nft -t list ruleset` is compared with the one taken at start (set contents, counters
and single-address bans left out): if the rules changed, the screen says "FIREWALL RULES CHANGED: restart wallwatch".
Without firewalld, only
"service reachable" / "no service" are shown.

## Address list

- At start wallwatch loads the **current list of the machine** (the local copy kept by a clone-DDOS client, when
  there is one, or the `cddos_feed` ipset set loaded by a router client), or the list given with `--feed` (a file, or a URL for third-party lists). `F` reloads it.
- A list is plain text: one address or network (`1.2.3.4`, `1.2.3.0/24`, IPv6) per line, `#` and `;` comments.
- Single addresses are kept in a set, networks are merged and searched by bisection: a lookup costs microseconds,
  even with hundreds of thousands of entries.
- **Rate** = attacking sources (not service use, not trusted) found in the list / all attacking sources, over the
  session. The Graph page gives the same over a sliding window: every 5 s, the attacking sources of the last
  60 s (24 hours kept in memory).
- From a URL: at most one download every 60 s. clone-DDOS lists are not downloaded by wallwatch: they are obtained
  by request from a registered machine (see DESIGN).

## Limits

- **Not for a volumetric attack.** wallwatch keeps its CPU budget and samples; the totals stay exact but a flood of
  several Gbit/s saturates the link before any tool on the server can help.
- **Amplification and reflection** (DNS, NTP…) below the flood threshold look like service use.
- **Only firewalld is read** for the target status.
- **Application attacks** (web scanners, SQL injection, credential stuffing over HTTPS) are invisible at this level:
  a web scanner on port 443 is "service use". Web server logs are the place for those.
- Memory: up to 50 000 sources are kept (the least recent are forgotten beyond that).
