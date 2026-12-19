#!/usr/bin/env python3
# Screenshots for the README: run wallwatch's own collection for N seconds on this machine, then render its pages
# as HTML (same layout as the full screen) and turn them into PNG with a headless browser (chromium-shot).
# Anonymised for publication: host name replaced, last byte of every IPv4 address masked, IPv6 shortened; our own
# machines (trusted list, tunnel peers, private addresses) left out, and so are the sources and ports that would reveal
# this server's own services (a listening port outside the common public ones, PUBLIC_OK).
#   tools/screens.py SECONDS OUTDIR [pages]
#   SCREENS_HTML_ONLY=1 tools/screens.py ...   keeps the HTML pages and skips the PNG (render them on another machine)
import html, importlib.machinery, importlib.util, os, re, socket, subprocess, sys, time

secs, out = int(sys.argv[1]), os.path.abspath(sys.argv[2])
only = sys.argv[3].split(',') if len(sys.argv) > 3 else None     # e.g. help,about: redo only those pages
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'wallwatch')
sys.argv = [src]
l = importlib.machinery.SourceFileLoader('ww', src); sp = importlib.util.spec_from_loader('ww', l)
w = importlib.util.module_from_spec(sp); l.exec_module(w)

host = socket.gethostname()
def anon(t):
    # same length after masking, so the columns stay aligned
    t = t.replace(os.path.realpath(src), '/usr/local/bin/wallwatch')
    t = t.replace(host, 'server.example.net'[:len(host)].ljust(len(host)) if len(host) >= 18 else 'server.example.net')
    t = re.sub(r'\b(\d{1,3}\.\d{1,3}\.\d{1,3})\.(\d{1,3})\b', lambda m: m.group(1) + '.x' + ' ' * (len(m.group(2)) - 1), t)
    return re.sub(r'\b([0-9a-f]{1,4}:[0-9a-f]{1,4}):[0-9a-f:]{3,}\b', r'\1:…', t)

sock = w.open_capture(); st = w.State(); w.kstats(sock); w.start_feed(st)
end = time.time() + secs; nxt = time.time() + 1
while time.time() < end:
    w.select.select([sock], [], [], 0.1)
    w.pump(sock, st, time.time() + 0.1 * w.CPU_BUDGET)
    if time.time() >= nxt: w.tick(sock, st); nxt += 1
w.tick(sock, st)

PUBLIC_OK = {('tcp', 22), ('tcp', 25), ('tcp', 80), ('tcp', 443), ('udp', 53), ('tcp', 53), ('udp', 123), ('tcp', 587), ('tcp', 993)}
def reveals(key):   # a port where something listens, or that the firewall lets in, other than the common public services:
    # either says too much about the server
    if key[0] == 'icmp' or key in PUBLIC_OK: return False
    return st.listens(key[0], key[1]) or (st.fw is not None and key in st.fw)
for ip in [ip for ip in st.src if st.trusted.has(ip) or w.private(ip) or ip in st.peers or any(reveals(k) for k in st.src[ip].ports)]:
    src_ = st.src.pop(ip); st.seen -= src_.n
    if w.private(ip): st.seen_priv -= src_.n
    for key, c in src_.ports.items():
        st.port_n[key] -= c; st.port_src.get(key, set()).discard(ip)
        if st.port_n[key] <= 0: del st.port_n[key]; st.port_src.pop(key, None)
st.covcache = None

W, H = 172, 46
COL = {'title': 'color:#5fd7ff;font-weight:bold', 'ok': 'color:#5fd75f', 'warn': 'color:#ffd75f', 'bad': 'color:#ff5f5f;font-weight:bold',
       'dim': 'color:#8a8a8a', 'b': 'font-weight:bold', 'bar': 'color:#5fd7ff', '': ''}
REV = 'background:#d0d0d0;color:#111'

def seg(t, style='', rev=False):
    css = COL.get(style, '') + (';' + REV if rev else '')
    return f'<span style="{css}">{html.escape(anon(t))}</span>'

def frame(page, rows, colhead=None):
    l1, l2 = w.header(st, False)
    nsrc = sum(1 for ip in st.src if not w.private(ip))
    nprt = sum(1 for k, v in st.port_src.items() if any(not w.private(x) for x in v))
    tabs = [f'1 Sources ({nsrc})', f'2 Ports ({nprt})', '3 Malicious IP' + (f' ({w.pct(*w.coverage_attacks(st, False)).strip()})' if st.feed.n else ''), '4 Graph']
    sw = min(30, W - len(l1) - 4)
    lines = [seg(l1.ljust(W - sw - 1), '', True) + seg(w.spark(st.rate, sw).ljust(sw + 1), '', True), seg(l2, 'title')]
    t = ''.join(seg(f' {x} ', '', i == page) if i == page else seg(f' {x} ', 'dim') + ' ' for i, x in enumerate(tabs))
    lines.append(t + seg('  sort: attempts' if page == 0 else '', 'dim'))
    lines.append(seg((colhead or '').ljust(W), 'b'))
    for r in rows[:H - 6]: lines.append(''.join(seg(x, s) for x, s in r))
    while len(lines) < H - 1: lines.append('')
    lines.append(seg(' 1-4 page · ↑↓ select · Enter detail · S sort · / filter · M malicious IPs · V Internet/LAN · P pause · F list · H help · A about · Q quit'.ljust(W), '', True))
    return lines

def page_text(lines_styled):
    return [[(t, s)] for t, s in lines_styled]

frames = {
 'sources': frame(0, w.rows_sources(st, 'n', False, ''), f"{'Source':<40} {'Hits':>7} {'Ports':>5}  {'Last':>6}  {(w.MAL_COL + ' ') if st.feed.n else ''}{'Kind':<17} {'Port':<10} Target"),
 'ports': frame(1, w.rows_ports(st, False, ''), f"{'Port':<12}{'Service':<15}{'Hits':>8} {'Sources':>8}   Target"),
 'list': frame(2, w.rows_feed(st, False)),
 'graph': frame(3, w.rows_graph(st, W, H - 6)),
 'help': frame(0, page_text(w.help_lines())),
 'about': frame(0, page_text(w.about_lines())),
}
os.makedirs(out, exist_ok=True)
for name, lines in frames.items():
    if only and name not in only: continue
    doc = ('<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{margin:0;background:#1c1c1c}'
           'pre{margin:0;padding:14px 16px;font:14px/1.25 "DejaVu Sans Mono",monospace;color:#e4e4e4;white-space:pre}</style></head>'
           '<body><pre>' + '\n'.join(lines) + '</pre></body></html>')
    hp = os.path.join(out, name + '.html'); open(hp, 'w').write(doc)
    if os.environ.get('SCREENS_HTML_ONLY'): continue    # collect on one server, render elsewhere (no browser needed here)
    subprocess.run(['/usr/local/bin/chromium-shot', f'--window-size={W * 85 // 10 + 40},{H * 18 + 30}',
                    '--screenshot=' + os.path.join(out, name + '.png'), 'file://' + hp], check=False,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(hp)
print('done', sorted(os.listdir(out)))
