# wallwatch

Who is knocking on this server, live, in the terminal — like `top` / `iftop`, for incoming attempts.

- Watches NEW incoming attempts (TCP SYN, UDP to non-ephemeral ports, ICMP echo) on every interface.
- Groups them by source and by port; tells what it looks like: port scan, brute force, flood, probe, normal service use.
- Crosses them with what really listens on the machine and what firewalld lets in (zones, rich rules).
- Read only: no firewall rule, no setting changed, nothing sent, nothing written to disk.
- Exact totals from the kernel; per-source detail from a kernel-filtered capture with a fixed CPU budget. Under a
  flood the kernel drops what wallwatch has no time to read and the header shows "detail: 1 packet in N".
- One file, Python 3.6+ standard library, Linux, root.

```
wallwatch                 full screen (1-2 pages, arrows, Enter detail, S sort, / filter, V private, P pause, H help, A about, Q quit)
wallwatch --feed URL|FILE   load an address list: "listed" column and effectiveness rate (also key F)
wallwatch --check         check the requirements and say what is missing
wallwatch --update        replace this file by the latest version (source in /etc/wallwatch/update.conf)
wallwatch --help | --about | --version
wallwatch --once 30       watch 30 s, print the summary
wallwatch --lang fr|en    (default: English)
```

## License

Free edition: [Apache License 2.0](LICENSE). The name "wallwatch" is not covered by the license (see NOTICE).
