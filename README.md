# blood_validation

Practical input validation for Blood: hand-written char scanners, no regex engine and no
locale tables. All checks are byte-oriented ASCII rules, so they are fast and deterministic.

Tested against the 0.0.27 toolchain. Pre-alpha, unaudited.

## Install

```sh
blood pkg add github:SamiAhmed7777/blood_validation@v0.1.0
```

Use it through the package namespace:

```blood
assert blood_validation.is_valid_email("a@b.co")
assert blood_validation.slugify("Hello, World!") == "hello-world"
```

## API

```blood
pub fn is_valid_email(s: str) -> bool
pub fn validate_url(s: str) -> bool
pub fn url_scheme(s: str) -> Option<str>
pub fn slugify(s: str) -> str

pub struct UsernameRules {
    min_len: u64            // default 3
    max_len: u64            // default 32
    allow_dot: bool         // default true
    allow_underscore: bool  // default true
    allow_hyphen: bool      // default true
    require_letter_start: bool // default true
}
pub fn UsernameRules.new() -> UsernameRules
pub fn valid_username(s: str, rules: UsernameRules) -> bool

pub fn password_score(pw: str) -> u64        // 0..4
pub fn is_common_password(pw: str) -> bool

pub fn normalize_digits(s: str) -> str       // "" when a non-digit/space/hyphen appears
pub fn luhn_valid(s: str) -> bool
pub fn card_type(s: str) -> CardType
pub fn card_type_name(t: CardType) -> str

pub enum CardType { Visa, Mastercard, Amex, Discover, Unknown }
```

### Rules

- **Email** (`is_valid_email`): exactly one `@`; local part 1..64 bytes from
  `a-z A-Z 0-9 . _ % + -`, no leading/trailing dot and no `..`; domain 1..253 bytes, 2+ labels,
  each 1..63 bytes `a-z A-Z 0-9 -` starting and ending alphanumeric; TLD at least 2 letters;
  whole address at most 254 bytes. Quoted local parts and bracketed IP literals are rejected.
- **URL** (`validate_url`): printable ASCII only (no spaces), scheme exactly `http`, `https` or
  `ftp` (case-insensitive), `://`, non-empty host (labels `a-z A-Z 0-9 -`, or a bracketed IPv6
  literal), optional port 1..65535, optional path/query/fragment. Userinfo (`user@host`) is
  rejected.
- **slugify**: ASCII lowercase, every run of non-alphanumeric bytes becomes one `-`, leading and
  trailing `-` dropped. Non-ASCII bytes are separators, not transliterated.
- **username**: length within the rules, allowed charset `a-z A-Z 0-9` plus the enabled
  punctuation, no two punctuation bytes in a row, no trailing punctuation, optional letter start.
- **password_score**: 0 for empty, under 8 bytes, or a common password; otherwise 1 for 8-11
  bytes, 2 for 12-15, 3 for 16+, plus 1 when 3+ character classes are present and 1 more for all
  four classes at 12+ bytes, clamped at 4. Classes are lowercase, uppercase, digit, other.
- **is_common_password**: case-insensitive match against a built-in list of 117 common
  passwords.
- **luhn_valid**: 12..19 digits after dropping spaces and hyphens; standard Luhn checksum.
- **card_type**: Amex (`34`/`37`, 15 digits); Mastercard (`51`-`55` or `2221`-`2720`, 16);
  Visa (`4`, 13/16/19); Discover (`6011`, `65`, `644`-`649`, 16/19); otherwise Unknown.

## Honest scope

- Email is practical, **not RFC 5322 exhaustive**: quoted local parts, comments, IP literals,
  IDN/UTF-8 domains and single-label domains such as `user@localhost` are rejected by design.
- URL validation is syntactic only: it does not resolve DNS, check TLS, or reject private
  addresses. It rejects userinfo. It does not percent-decode or validate query semantics.
- slugify does not transliterate (`Café` -> `caf`, not `cafe`); non-ASCII is dropped.
- password_score is a heuristic, not an entropy estimate or a breach-database lookup; the
  common list is a small built-in set, not a dictionary.
- Luhn proves the check digit only; it does not prove the card exists. card_type is prefix+length
  detection, not BIN lookup or issuer verification.
- No Luhn generation/check-digit append helper, no phone/postal/code validation, no regex.
