# Consumer verification for blood_validation

Throwaway consumer at /tmp/consumer-blood_validation/consumer, created with `blood new consumer --lib`,
then `blood pkg add github:SamiAhmed7777/blood_validation@v0.1.0`.

## package.blood after add
```blood
Package {
    name: "consumer"
    version: "0.1.0"
    deps: [Dep { name: "blood_validation", source: .Git { url: "https://github.com/SamiAhmed7777/blood_validation.git", tag: "v0.1.0" } }]
}
```

## consumer test source (lib.blood)
```blood
namespace consumer

pub fn greet() -> str {
    "hello from consumer\n"
}

test "consumer calls blood_validation through its namespace" {
    assert blood_validation.is_valid_email("a@b.co")
    assert !blood_validation.is_valid_email("user@localhost")
    assert blood_validation.validate_url("https://example.com:8443/a?b=1")
    assert !blood_validation.validate_url("javascript:alert(1)")
    assert blood_validation.slugify("Hello, World!") == "hello-world"
    assert blood_validation.valid_username("alice_99", blood_validation.UsernameRules.new())
    assert blood_validation.password_score("Xy9!abcdefgh") == 4
    assert blood_validation.password_score("password") == 0
    assert blood_validation.luhn_valid("4532015112830366")
    assert !blood_validation.luhn_valid("4532015112830367")
    assert blood_validation.card_type_name(blood_validation.card_type("378282246310005")) == "amex"
    assert blood_validation.card_type("5555555555554444") == blood_validation.CardType.Mastercard
}
```

## blood test output
```text
ok listed=0 picked=1 executed=0 passed=1 failed=0 skipped=0 refused=0 cached=1
```
