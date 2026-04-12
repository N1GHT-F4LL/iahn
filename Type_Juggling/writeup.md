# Type_Juggling Write-up

## Challenge Information

- Challenge name: `VIBE VAULT: THE SCIENTIFIC SEAL`
- Category: Web
- Goal: bypass the MD5-based authentication check without knowing the original employee code
- Flag: `FLAG{type_juggling_magic_hash_0e_1337}`

## Vulnerability Overview

This challenge is based on PHP type juggling caused by loose comparison.

The intended bug is that the application compares MD5 hashes using `==` instead of `===`. In PHP, strings that look like scientific notation, such as `0e12345`, may be interpreted as numeric zero during loose comparison.

That means two different MD5 hashes of the form:

```text
0e<digits only>
```

can be treated as equal, because PHP effectively compares them as:

```text
0 == 0
```

This is the classic `magic hash` issue.

## Step 1. Reading the Challenge Clues

The challenge hint already points very strongly to the vulnerability:

- "In the world of looseness, everything sometimes returns to the number 0."
- `Magic Hash`

That immediately suggests:

- loose comparison
- scientific notation
- MD5 magic hashes such as `0e...`

## Step 2. Understanding the PHP Behavior

The dangerous pattern in PHP looks like this:

```php
if (md5($_POST['hash']) == $stored_hash) {
    // authenticated
}
```

The problem is the use of:

```php
==
```

instead of:

```php
===
```

If both strings look numeric to PHP, the comparison is performed numerically instead of as raw strings.

For example:

```php
"0e12345" == "0e99999"
```

evaluates to:

```php
true
```

because both are interpreted as numeric zero.

## Step 3. Using a Known MD5 Magic Hash

A well-known MD5 magic hash input is:

```text
QNKCDZO
```

Its MD5 digest is:

```text
0e830400451993494058024219903391
```

This matches the required pattern:

- starts with `0e`
- followed only by digits

If the application compares our MD5 value loosely against another magic-hash-like value, the check succeeds even though the inputs are different.

## Step 4. Exploitation Flow

The practical steps were:

1. open the vulnerable login or verification form
2. identify the input field, typically named `hash`
3. submit a known magic hash input such as:

```text
QNKCDZO
```

4. let the server compute:

```php
md5("QNKCDZO")
```

5. rely on PHP loose comparison to treat both values as numeric zero

As a result, the authentication check is bypassed and access is granted.

## Step 5. Why the Attack Works

The trick does not require finding the real secret input.

It only requires that:

1. the server uses MD5
2. the comparison is loose (`==`)
3. the stored comparison value is also interpreted as a magic hash or otherwise coerces to zero in the same comparison path

In that case, the hash check becomes a numeric comparison instead of a string comparison.

## Step 6. Known MD5 Magic Hashes

Useful MD5 magic-hash inputs include:

- `QNKCDZO`
- `240610708`
- `s155964671a`
- `0e215962017`

These all produce MD5 hashes of the form:

```text
0e<digits>
```

## Step 7. Solve Script

The helper script is available here:

- [solve.py](</d:/ctf/iahn/Type_Juggling/solve.py>)

It prints several known MD5 magic-hash candidates together with their digests so you can quickly choose a working payload.

Run it with:

```powershell
cd "d:\ctf\iahn\Type_Juggling"
python solve.py
```

## Step 8. Root Cause

The root cause is using loose comparison for security-sensitive hash validation.

An unsafe implementation looks like:

```php
if (md5($input) == $stored_hash) {
    // success
}
```

Because PHP performs type coercion during loose comparison, attacker-controlled hashes can be treated as numbers rather than strings.

## Step 9. How to Fix It

The correct fix is:

1. never use loose comparison for hash checks
2. use strict comparison
3. prefer modern password hashing instead of plain MD5

For example:

```php
if (md5($input) === $stored_hash) {
    // success
}
```

Even better, use:

- `password_hash()`
- `password_verify()`

instead of building authentication around raw MD5 values.

## Conclusion

This was a classic PHP type-juggling challenge built around MD5 magic hashes.

The exploitation flow was:

1. recognize the `magic hash` hint
2. identify loose comparison behavior
3. submit a known MD5 magic hash such as `QNKCDZO`
4. let PHP coerce both values to numeric zero
5. bypass authentication and recover the flag

Final flag:

```text
FLAG{type_juggling_magic_hash_0e_1337}
```
