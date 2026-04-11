# Dangling Memory - Detailed Write-up

## Challenge Summary

- Challenge: `Dangling Memory`
- Category: `Pwn`
- Goal: escalate privileges to admin and retrieve the flag
- Service: `gateway.sanchoi.iahn.hanoi.vn:30037`

This challenge is a heap bug built around two vulnerabilities working together:

1. a **use-after-free** on the `Huffman` object
2. an **out-of-bounds write** in the Huffman editor

The provided hint was the key:

> In the heap, allocations of similar sizes often end up near each other.  
> If you free the Huffman object and then create a Session, the Session may be placed right after or even over the old Huffman object.

That is exactly what happens here.

## Initial Recon

After connecting to the remote service and sending the gateway token, the challenge shows this menu:

```text
--- Miniz-Pro Huffman Manager ---

1. Create Session | 2. Create Huffman | 3. Delete Huffman | 4. Edit Huffman | 5. Check Admin status
Selection:
```

The available actions are:

- `1` Create Session
- `2` Create Huffman
- `3` Delete Huffman
- `4` Edit Huffman
- `5` Check Admin status

### Baseline Behavior

Checking admin immediately gives:

```text
Access Denied: You are currently 'guest'.
```

So the default session is not privileged.

## Heap Address Leak

Two menu actions print heap addresses directly:

### Create Session

```text
[DEBUG] Session created at: 0x1685950
```

### Create Huffman

```text
[DEBUG] Huffman Object created at: 0x32e92950
```

This is extremely useful, because it lets us observe the relative placement of heap chunks.

## Understanding Edit Huffman

If no Huffman object exists:

```text
Error: No object exists.
```

If a Huffman object exists and we choose option `4`, the program asks for:

```text
Enter data index (0-25) and value:
```

Then it accepts input like:

```text
0 1
```

and confirms:

```text
[DEBUG] Value 1 written to index 0
```

So the editor behaves like a write primitive:

- it takes an `index`
- it takes a numeric `value`
- it writes that value into an internal Huffman data array

At this point, the natural assumption is that each element is a 4-byte integer, and that `index` selects which slot is written.

## Use-After-Free Discovery

The first major bug appears when we follow this sequence:

1. create Huffman
2. delete Huffman
3. create Session
4. edit Huffman

The important observation is that even after freeing the Huffman object, the program still allows `Edit Huffman`.

Example sequence:

```text
2  -> create Huffman
3  -> delete Huffman
1  -> create Session
4  -> edit Huffman
```

The program still prints:

```text
Enter data index (0-25) and value:
```

This means the internal pointer to the Huffman object was not cleared after `free()`.

That is a classic **dangling pointer** / **use-after-free**.

## Heap Overlap

The next step is to compare the two leaked heap addresses.

Example:

```text
Huffman Object created at: 0x360a5950
Session created at:        0x360a59b0
```

Difference:

```text
0x360a59b0 - 0x360a5950 = 0x60
```

So the newly created `Session` is placed only `0x60` bytes after the old Huffman chunk.

This confirms the hint:

- free the Huffman object
- allocate a Session
- the Session lands inside or immediately after the old freed region

Now the dangling Huffman pointer can be used to write into memory that belongs to the Session.

## Out-of-Bounds Write

The prompt claims the valid range is `0-25`:

```text
Enter data index (0-25) and value:
```

However, this is only informational. The program does not actually enforce the bounds.

The following inputs are accepted:

```text
-1 1
26 1
27 1
100 1
```

For example:

```text
[DEBUG] Value 1 written to index 26
```

So we have a second bug:

- **out-of-bounds array write**

Combined with the dangling pointer, this becomes:

- write outside the freed Huffman object
- into the overlapping Session object

## Finding the Correct Offset

Because the Session starts `0x60` bytes after the freed Huffman object, we can estimate which Huffman index reaches the Session.

If each Huffman entry is 4 bytes:

```text
0x60 / 4 = 24
```

So:

- index `24` reaches the beginning of the Session
- index `25` reaches the next 4 bytes
- index `26` reaches 8 bytes into the Session

That is exactly where an `is_admin` or similar privilege field might be stored.

### Testing Candidate Indices

I tested several values near that boundary:

- `24 1`
- `25 1`
- `26 1`
- `27 1`
- `28 1`

Only this one worked:

```text
26 1
```

After writing `1` at index `26`, checking admin status immediately succeeds.

## Winning Sequence

The full exploitation flow is:

1. Create a Huffman object.
2. Delete the Huffman object.
3. Create a Session.
4. Edit the freed Huffman object with index `26` and value `1`.
5. Check admin status.

Concrete interaction:

```text
2
3
1
4
26 1
5
```

And the result:

```text
[!!!] EXPLOIT SUCCESSFUL! Opening Administrative Shell...
FLAG: FLAG{UAF_AND_OOB_WRITE_68_77_6c_31_32_73_71_64_66}
sh: calc.exe: not found
```

The `calc.exe` message is irrelevant to the exploit. The important part is that the privilege check was bypassed and the flag was printed.

## Root Cause

This challenge depends on two memory safety issues:

### 1. Dangling Pointer / Use-After-Free

After deleting the Huffman object, the program still lets the user edit it.

That means:

- the object is freed
- but the pointer is still considered valid

This gives the attacker a write primitive into freed heap memory.

### 2. Missing Bounds Check

The program says the valid range is `0-25`, but indexes outside that range are still accepted and written.

That means:

- the attacker is not limited to the intended Huffman array
- memory beyond the object can be modified

### Combined Impact

Once a Session is allocated near the freed Huffman chunk:

- the dangling Huffman pointer references stale memory
- the out-of-bounds index reaches into the Session
- the attacker overwrites a privilege-related field

That flips the Session from `guest` to `admin`.

## Exploit Script

The complete automation script is in:

- [solve.py](/d:/ctf/iahn/Dangling Memory/solve.py)

It performs the following steps:

1. Connect to the challenge service
2. Send the access token
3. Create Huffman
4. Delete Huffman
5. Create Session
6. Use `Edit Huffman` with `26 1`
7. Call `Check Admin status`
8. Extract the flag

## Remediation

To fix this bug properly:

1. Clear pointers after `free()`
   - after deleting the Huffman object, set the pointer to `NULL`
   - all later accesses must verify that the pointer is non-null

2. Enforce strict bounds checks
   - reject negative indices
   - reject indices larger than the array size
   - do not rely on prompt text as a security control

3. Separate object lifetimes clearly
   - do not allow stale references to freed heap objects
   - use safer ownership patterns when possible

4. Avoid exposing heap addresses
   - debug heap leaks make exploitation much easier

## Final Flag

```text
FLAG{UAF_AND_OOB_WRITE_68_77_6c_31_32_73_71_64_66}
```
