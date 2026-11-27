"""Polite HTTP fetching for public institutional sites: robots.txt respected, generic user agent,
1 request per second per run, timeouts. No personal data is ever sent."""
import time
import urllib.parse
import urllib.robotparser

import requests
import urllib3
from bs4 import BeautifulSoup

UA = "afi-hackathon-datapool/0.1 (public institutional pages)"
# Hosts fetched WITHOUT certificate verification. Only ONMP: its certificate expired on 16 Nov 2026 and the site
# has no other address. Approved by the team for this one host (read-only public pages, nothing is sent).
# Remove it as soon as ONMP renews its certificate.
NO_TLS_CHECK = {"www.marchespublics.gov.tn"}


# Hosts whose server sends an incomplete certificate chain: verification stays ON, with the missing (public)
# intermediate certificate added from pipelines/core/certs/. TUNEPS omits Sectigo's "DV R36" intermediate.
EXTRA_CA = {"www.tuneps.tn": "sectigo-public-server-auth-ca-dv-r36.pem"}
_bundles = {}


def ca_bundle(host):
    """certifi's CA list + the intermediate certificate this host forgets to send."""
    if host not in _bundles:
        import pathlib
        import tempfile

        import certifi
        extra = (pathlib.Path(__file__).parent / "certs" / EXTRA_CA[host]).read_text()
        f = tempfile.NamedTemporaryFile("w", suffix=".pem", delete=False)
        f.write(pathlib.Path(certifi.where()).read_text() + "\n" + extra)
        f.close()
        _bundles[host] = f.name
    return _bundles[host]


def _verify(url):
    if urllib.parse.urlparse(url).hostname in NO_TLS_CHECK:
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        return False
    host = urllib.parse.urlparse(url).hostname
    return ca_bundle(host) if host in EXTRA_CA else True
_robots = {}
_last = [0.0]


def allowed(url):
    p = urllib.parse.urlparse(url)
    base = f"{p.scheme}://{p.netloc}"
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser(base + "/robots.txt")
        try:
            r = requests.get(base + "/robots.txt", headers={"User-Agent": UA}, timeout=10, verify=_verify(base))
            rp.parse(r.text.splitlines() if r.status_code == 200 else [])
        except requests.RequestException:
            rp.parse([])
        _robots[base] = rp
    return _robots[base].can_fetch(UA, url)


def verify_for(url):
    return _verify(url)


def get(url, timeout=20):
    if not allowed(url):
        raise PermissionError(f"robots.txt disallows {url}")
    wait = 1.0 - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.time()
    r = requests.get(url, headers={"User-Agent": UA}, timeout=timeout, verify=_verify(url))
    r.raise_for_status()
    ctype = r.headers.get("Content-Type", "")
    if ctype and not any(t in ctype for t in ("html", "xml", "text/plain")):
        raise ValueError(f"not a web page ({ctype.split(';')[0]}): {url}")   # PDF, image, archive behind a link
    r.encoding = r.apparent_encoding or r.encoding
    return r.text.replace("\x00", "")                                        # PostgreSQL text cannot hold NUL


def get_json(url, timeout=30):
    """Public JSON feed (same politeness rules as get: robots.txt, 1 request/s, our User-Agent)."""
    if not allowed(url):
        raise PermissionError(f"robots.txt disallows {url}")
    wait = 1.0 - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.time()
    r = requests.get(url, headers={"User-Agent": UA, "Accept": "application/json"}, timeout=timeout, verify=_verify(url))
    r.raise_for_status()
    if "json" not in r.headers.get("Content-Type", ""):
        raise ValueError(f"not a JSON feed ({r.headers.get('Content-Type', '?')}): {url}")
    return r.json()


def page_text(html):
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "noscript", "nav", "footer", "header", "form"]):
        t.decompose()
    title = (soup.title.string or "").strip() if soup.title and soup.title.string else ""
    main = soup.find("main") or soup.find("article") or soup.body or soup
    text = "\n".join(l.strip() for l in main.get_text("\n").splitlines() if l.strip())
    lang = (soup.html.get("lang") or "")[:2] if soup.html else ""
    return title, text, lang


def links(html, base, same_host=True):
    soup = BeautifulSoup(html, "html.parser")
    host = urllib.parse.urlparse(base).netloc
    out = []
    for a in soup.find_all("a", href=True):
        u = urllib.parse.urljoin(base, a["href"]).split("#")[0]
        if not u.startswith("http") or any(u.lower().endswith(x) for x in (".jpg", ".jpeg", ".png", ".gif", ".zip", ".rar", ".doc", ".docx", ".xls", ".xlsx", ".pdf", ".mp4")):
            continue
        if same_host and urllib.parse.urlparse(u).netloc != host:
            continue
        out.append((u, " ".join(a.get_text(" ").split())))
    return list(dict.fromkeys(out))
