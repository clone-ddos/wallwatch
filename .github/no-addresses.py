#!/usr/bin/env python3
"""Fail if a tracked file holds an IPv4 address, an internal host name or an e-mail address.

This is a public repository: examples must use documentation addresses only
(192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24, or the 1.2.3.x examples already used).
"""
import re
import subprocess
import sys

ALLOWED_IP = re.compile(r"^(0\.0\.0\.0|127\.0\.0\.1|1\.2\.3\.[0-9]+|192\.0\.2\.[0-9]+|198\.51\.100\.[0-9]+|203\.0\.113\.[0-9]+)$")
IPV4 = re.compile(r"(?<![\w.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![\w.])")
HOST = re.compile(r"\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:lan|home|internal|intranet|corp|home\.arpa)\b", re.I)
MAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")

files = subprocess.run(["git", "ls-files"], stdout=subprocess.PIPE, check=True).stdout.decode().split("\n")
found = 0
for name in files:
    if not name or name.endswith((".png", ".jpg", ".gif")):
        continue
    try:
        text = open(name, encoding="utf-8").read()
    except (UnicodeDecodeError, IsADirectoryError):
        continue
    for num, line in enumerate(text.splitlines(), 1):
        hits = [ip for ip in IPV4.findall(line) if not ALLOWED_IP.match(ip)]
        hits += HOST.findall(line)
        hits += MAIL.findall(line)
        for hit in hits:
            print("%s:%d: %s" % (name, num, hit))
            found += 1
if found:
    print("%d address(es) or name(s) found: use documentation addresses only." % found)
    sys.exit(1)
print("No address, internal host name or e-mail address found.")
