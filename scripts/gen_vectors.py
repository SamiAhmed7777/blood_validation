#!/usr/bin/env python3
"""Independent reference implementation and vector generator for blood_validation.

Run: python3 scripts/gen_vectors.py
It recomputes every vector used in validation_tests.blood with separate Python
code (no shared code with the Blood library) and asserts the expected results.
"""
import json

def is_digit(c): return '0' <= c <= '9'
def is_alpha(c): return ('a' <= c <= 'z') or ('A' <= c <= 'Z')
def is_alnum(c): return is_digit(c) or is_alpha(c)

def valid_email(s):
    if not (1 <= len(s) <= 254): return False
    if s.count('@') != 1: return False
    local, domain = s.split('@')
    if not (1 <= len(local) <= 64): return False
    if local[0] == '.' or local[-1] == '.' or '..' in local: return False
    for c in local:
        if not (is_alnum(c) or c in '._%+-'): return False
    if not (1 <= len(domain) <= 253): return False
    labels = domain.split('.')
    if len(labels) < 2: return False
    for lab in labels:
        if not (1 <= len(lab) <= 63): return False
        if not is_alnum(lab[0]) or not is_alnum(lab[-1]): return False
        for c in lab:
            if not (is_alnum(c) or c == '-'): return False
    tld = labels[-1]
    if len(tld) < 2 or not all(is_alpha(c) for c in tld): return False
    return True

def validate_url(s):
    if not s or len(s) > 2048: return False
    for c in s:
        if ord(c) < 33 or ord(c) > 126: return False
    i = s.find('://')
    if i <= 0: return False
    if s[:i].lower() not in ('http', 'https', 'ftp'): return False
    rest = s[i+3:]
    if not rest: return False
    j = len(rest)
    for k, c in enumerate(rest):
        if c in '/?#':
            j = k; break
    hostport, tail = rest[:j], rest[j:]
    if not hostport: return False
    if hostport.startswith('['):
        e = hostport.find(']')
        if e < 0: return False
        host, after = hostport[1:e], hostport[e+1:]
        if len(host) < 2: return False
        for c in host:
            if not (is_digit(c) or (is_alpha(c) and c.lower() in 'abcdef') or c in ':.'): return False
        if after:
            if not after.startswith(':'): return False
            port = after[1:]
        else:
            port = None
    else:
        if hostport.count(':') > 1: return False
        host, port = hostport.split(':') if ':' in hostport else (hostport, None)
        if not host or len(host) > 253: return False
        for lab in host.split('.'):
            if not (1 <= len(lab) <= 63): return False
            if not is_alnum(lab[0]) or not is_alnum(lab[-1]): return False
            for c in lab:
                if not (is_alnum(c) or c == '-'): return False
    if port is not None:
        if not (1 <= len(port) <= 5) or not all(is_digit(c) for c in port): return False
        if not (1 <= int(port) <= 65535): return False
    for c in tail:
        if ord(c) < 33 or ord(c) > 126: return False
    return True

def slugify(s):
    out, pending = [], False
    for c in s:
        if is_alnum(c):
            if pending and out: out.append('-')
            pending = False
            out.append(c.lower())
        else:
            pending = True
    return ''.join(out)

def luhn_valid(s):
    digits = []
    for c in s:
        if is_digit(c): digits.append(c)
        elif c in ' -': continue
        else: return False
    if not (12 <= len(digits) <= 19): return False
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9: d -= 9
        total += d
    return total % 10 == 0

def card_type(s):
    d = ''.join(c for c in s if is_digit(c))
    n = len(d)
    if n == 0: return 'Unknown'
    if n == 15 and (d.startswith('34') or d.startswith('37')): return 'Amex'
    if n == 16 and (51 <= int(d[:2]) <= 55 or 2221 <= int(d[:4]) <= 2720): return 'Mastercard'
    if d.startswith('4') and n in (13, 16, 19): return 'Visa'
    if n in (16, 19) and (d.startswith('6011') or d.startswith('65') or 644 <= int(d[:3]) <= 649): return 'Discover'
    return 'Unknown'

EMAILS = [("a@b.co", True), ("user@example.com", True), ("first.last+tag@sub.example.org", True),
 ("user_name%x@ex-ample.io", True), ("A@B.CO", True), ("user@localhost", False), ("a@b", False),
 ("plainaddress", False), ("@example.com", False), ("user@", False), ("a..b@example.com", False),
 (".a@example.com", False), ("a.@example.com", False), ('"quoted"@example.com', False),
 ("user name@example.com", False), ("user@@example.com", False), ("user@exa..mple.com", False),
 ("user@-example.com", False), ("user@example-.com", False), ("user@example.c", False),
 ("user@example.c0m", False), ("user@exam_ple.com", False),
 ("a"*65 + "@example.com", False), ("a"*64 + "@example.com", True),
 ("user@sub.domain.example.com", True), ("user@[127.0.0.1]", False), ("user@example.123", False)]
URLS = [("http://example.com", True), ("https://example.com/path?q=1#frag", True),
 ("ftp://files.example.org/pub/file.txt", True), ("HTTP://EXAMPLE.COM", True),
 ("https://sub.example.co.uk:8443/a/b", True), ("http://localhost:8080", True),
 ("http://127.0.0.1", True), ("http://[::1]:8080/x", True), ("example.com", False),
 ("mailto:a@b.com", False), ("javascript:alert(1)", False), ("http://", False),
 ("http://example.com:99999", False), ("http://example.com:0", False), ("http://exa mple.com", False),
 ("http://example.com/a b", False), ("ftp://", False), ("https://-bad.com", False),
 ("https://bad-.com", False), ("https://exa..mple.com", False), ("https://example.com:abc", False),
 ("http://user@example.com", False), ("gopher://example.com", False),
 ("https://example.com/a?x=1&y=2", True)]
SLUGS = [("Hello, World!", "hello-world"), ("  Multiple   Spaces  ", "multiple-spaces"),
 ("foo_bar.baz", "foo-bar-baz"), ("ALREADY-SLUGGED", "already-slugged"), ("Café au lait", "caf-au-lait"),
 ("--a--b--", "a-b"), ("", ""), ("!!!", ""), ("Blood 0.0.27 packages", "blood-0-0-27-packages")]
LUHNS = [("4532015112830366", True), ("5555555555554444", True), ("378282246310005", True),
 ("6011111111111117", True), ("4111 1111 1111 1111", True), ("4532015112830367", False),
 ("5555555555554443", False), ("378282246310006", False), ("4111111111111112", False),
 ("1234567812345670", True), ("1234567812345678", False), ("4111-1111-1111-1111", True),
 ("4111-1111-1111-111A", False), ("41111111111", False), ("0000000000000000000000", False)]
CARDS = [("4532015112830366", "Visa"), ("4111111111111111", "Visa"), ("4222222222222", "Visa"),
 ("5555555555554444", "Mastercard"), ("5105105105105100", "Mastercard"),
 ("2221000000000009", "Mastercard"), ("2720990000000006", "Mastercard"),
 ("378282246310005", "Amex"), ("371449635398431", "Amex"), ("6011111111111117", "Discover"),
 ("6011000990139424", "Discover"), ("6445644564456445", "Discover"), ("6500000000000002", "Discover"),
 ("3530111333300000", "Unknown"), ("1234567890123456", "Unknown"),
 ("4111111111111111112", "Visa"), ("", "Unknown"), ("4111 1111 1111 1111", "Visa")]

def main():
    for s, e in EMAILS: assert valid_email(s) == e, (s, e)
    for s, e in URLS: assert validate_url(s) == e, (s, e)
    for s, e in SLUGS: assert slugify(s) == e, (s, e)
    for s, e in LUHNS: assert luhn_valid(s) == e, (s, e)
    for s, e in CARDS: assert card_type(s) == e, (s, e)
    print(json.dumps({"email": len(EMAILS), "url": len(URLS), "slug": len(SLUGS),
                      "luhn": len(LUHNS), "card": len(CARDS), "all_match": True}))

if __name__ == "__main__":
    main()
