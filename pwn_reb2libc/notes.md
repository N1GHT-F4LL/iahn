# pwn_reb2libc Notes

## Challenge Info

- Service: `gateway.sanchoi.iahn.hanoi.vn:30037`
- Access token used during testing:
  - `eyJleHAiOjE3NzU4ODU2MDcsInJvdXRlIjoidGVhbS0xMC01LXB3bnJlYjJsaWJjLTE3NzU4ODM4MDAifQ.8gFC5T09Flb384xd7vGPVEuWm7gAZT_EawTwTVaTALs`
- No local challenge files were provided.
- No `ELF`, no `libc.so.6`, no source code found in the workspace.

## Initial Banner

After connecting and sending the gateway token, the service responds with:

```text
--- CTF AUTHENTICATION ---
Please enter your token (Timeout 10s):
Access Granted! Connecting to challenge...
=======================================
     VIBE SECURE TERMINAL (NX ENABLED)
=======================================
[DEBUG] He thong dang chay voi puts() tai: 0x7fd08ad60e50

[CONNECTING...] Connection established from unknown sector.
[REQUIREMENT] Vui long cung cap ma thong bao (Auth Token):
>
```

Observations:

- The challenge leaks the runtime address of `puts()`.
- The banner explicitly mentions `NX ENABLED`.
- There is a second prompt for an internal `Auth Token`.

## Basic Behavior

Normal short input such as:

- `hello`
- the gateway token again
- `puts`
- `/bin/sh`
- `admin`

always produces:

```text
[!] Token '...' bi tu choi. Ngat ket noi.
```

There is no obvious easy bypass through normal strings.

## Format String Check

Tested payloads:

- `%p.%p.%p`
- `%lx.%lx.%lx`
- `%7$p.%8$p.%9$p`
- `%s`
- `AAAA%pBBBB`

Result:

- The service prints them back literally inside the rejection message.
- No format string expansion was observed.

Conclusion:

- The reject path is not a format string bug.

## Length Boundary

This was the most important finding.

### Confirmed Threshold

- Length `2015` bytes: still prints the rejection message.
- Length `2016` bytes: connection closes immediately with no output.
- Length `2017+` bytes: same behavior as `2016`.

### Precise Sweep

Checked `1998` through `2016`:

- `1998` to `2015`: all return the full reject response.
- `2016`: zero response, socket closes.

Example:

```text
2015 -> "[!] Token 'AAAA....' bi tu choi. Ngat ket noi."
2016 -> <no response, connection closes>
```

### Additional Checks

These all still die immediately once total length reaches `2016+`:

- `b"A" * 2015 + b"B"`
- `b"A" * 2015 + b"\\x00"`
- `b"A" * 2014 + b"BC"`
- `b"A" * 2016 + b"\\x01"`
- `b"A" * 2016 + b"BBBBBBBB"`

Conclusion:

- There is a hard corruption boundary at `2016`.
- The exact content of the first overflow bytes did not produce a different visible branch.

## Connection State After 2016 Bytes

Checked whether the program crashes or silently hands off execution elsewhere.

Test:

- Send `2016` bytes.
- Then try sending `id`, `whoami`, `cat flag*`.

Result:

- The socket is already gone.
- On the client side, this appears as a closed or aborted connection.

Conclusion:

- This does not look like a clean shell handoff.
- More likely the process crashes or aborts immediately.

## Current Hypotheses

### Hypothesis 1: Off-by-One / Saved Frame Corruption

Because `2015` works and `2016` kills the process, one plausible explanation is:

- local buffer size is around `2016`
- writing the next byte corrupts a control field
- examples:
  - saved `RBP`
  - saved `RIP`
  - a function pointer
  - a pointer used in post-check logic

This matches the challenge title `reb2libc` and the deliberate `puts()` leak.

### Hypothesis 2: Adjacent Pointer / Auth State Corruption

Another possibility:

- the overflow does not immediately hit `RIP`
- it first corrupts a nearby pointer or auth-related variable
- but the resulting invalid pointer causes an immediate crash before any success path is printed

This would explain:

- why all `2016+` payloads die equally fast
- why changing the first few overflow bytes did not show an alternate branch

## Black-Box Exploit Attempts Already Tried

### 1. ret2libc With Guessed libc Offsets

Tried using common libc candidates based on the leaked `puts` ending in `e50`.

Candidate offsets considered:

- Ubuntu-style guess:
  - `puts = 0x80e50`
  - `system = 0x50d70`
  - `"/bin/sh" = 0x1d8678`
  - `pop rdi ; ret = 0x2a3e5`
  - `ret = 0x29139`
- Other candidates from `libc.rip` with `puts` ending in `0x70e50` or `0x72e50`

Approach:

- calculate libc base from leaked `puts`
- build a 2016-byte payload
- spray `ret` values
- place `pop rdi ; ret`, `"/bin/sh"`, `system` near the end
- send commands like `id; cat flag*`

Result:

- no output
- no shell behavior

Conclusion:

- either the libc guess is wrong
- or the corruption is not a straight RIP overwrite
- or the pivot model is wrong

### 2. Overwrite Nearby Pointer With Known libc Address

Idea:

- if the qword after the buffer is a pointer used by auth logic, maybe point it at a known valid string or function inside libc

Tried:

- overwrite with leaked `puts`
- overwrite with guessed `system`
- overwrite with guessed `"/bin/sh"` pointer
- place these at offsets:
  - `2016`
  - `2024`
  - `2032`
  - `2040`

Result:

- still immediate disconnect
- no alternate response

Conclusion:

- nothing obvious was recovered via simple pointer replacement

### 3. Non-PIE Win Function Guessing

Idea:

- maybe the qword after the buffer is a function pointer into a non-PIE binary
- scan a thin range like `0x401000` to `0x402000`

Result:

- no interesting output
- no sign of a hidden `win()` being reached

Conclusion:

- no evidence for an easy fixed-address function-pointer win path

## Useful Inference From libc.rip

Using `libc.rip` with only a `puts` offset is too ambiguous.

Examples of candidates returned for `puts` ending in `...e50`:

- `puts = 0x70e50`
- `puts = 0x72e50`
- `puts = 0x80e50`

Therefore:

- one leak alone is not enough to identify libc confidently
- a blind ret2libc is unreliable without more symbols or the actual libc file

## What Is Still Missing

To solve this cleanly, the missing pieces are:

- the challenge binary
- the libc used by the remote service
- or another memory leak besides `puts`

Without them, the main blockers are:

- exact stack layout
- whether PIE is enabled
- exact overwrite target after byte `2015`
- exact gadgets available
- correct libc offsets

## Most Likely Next Steps Later

If returning to this challenge, the best paths are:

1. Obtain the binary and libc from challenge files if possible.
2. If files still cannot be obtained, keep doing black-box differential probing:
   - vary overflow length around `2016`
   - vary alignment and structured qwords after the buffer
   - look for any delayed crash or alternate message
3. Try to derive a second leak if there is any hidden post-auth path or alternate input mode.
4. If a new instance is deployed, repeat the same baseline checks first:
   - banner
   - `puts` leak
   - threshold at `2015/2016`

## Practical Takeaway

This challenge is definitely not solved yet.

What is solid:

- there is a real memory corruption boundary at `2016`
- the service intentionally leaks `puts()`
- the problem likely points toward ret2libc or a nearby control-pointer overwrite

What is not yet proven:

- exact vulnerability class
- exact overwrite target
- correct libc
- working exploit chain
