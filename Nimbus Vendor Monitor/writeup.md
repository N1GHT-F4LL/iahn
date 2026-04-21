# Nimbus Vendor Monitor Write-up

## Challenge Information

- Challenge name: `Nimbus Vendor Monitor`
- Category: Web
- Goal: reach the internal admin service and recover the flag
- Flag: `FCTF{...}`

## Vulnerability Overview

This challenge is vulnerable to local SSRF.

The application allows users to submit an absolute URL to the backend fetcher through:

- `GET /monitor/check?url=<absolute-http-url>`
- `GET /monitor/raw?url=<absolute-http-url>`

At the same time, the application exposes a protected internal endpoint:

- `GET /internal/admin`

Direct external access to `/internal/admin` returns:

```text
internal endpoint: local requests only
```

The intended weakness is that the SSRF filter blocks only obvious loopback values such as `127.0.0.1` and `localhost`, but it does not properly normalize alternative loopback representations like `127.1`.

Since `127.1` still points to localhost, we can use it to scan and access local services from the backend.

## Step 1. Enumerating the Functionality

From the challenge statement and the web interface, the main endpoints are:

- `GET /`
- `GET /monitor/check?url=<absolute-http-url>`
- `GET /monitor/raw?url=<absolute-http-url>`
- `GET /internal/admin`

Basic testing shows:

- `/monitor/check` and `/monitor/raw` both perform server-side fetches
- `/internal/admin` is reachable only from a local request source

That already suggests an SSRF challenge where the goal is to turn the fetcher into a localhost client.

## Step 2. Understanding the Gateway

The challenge instance is fronted by a gateway URL containing `fctftoken`:

```text
gateway.sanchoi.iahn.hanoi.vn:30038?fctftoken=...
```

At first this looks important, but in practice the token is only used by the outer gateway to route the request to the correct challenge pod.

Once the application receives our request and performs the SSRF fetch, it is the backend itself making the outbound request. In other words:

- the gateway token matters for reaching the challenge instance
- the real exploit path is still local SSRF from the backend

## Step 3. Testing the Localhost Filter

Obvious localhost forms are blocked:

```text
http://127.0.0.1/
http://localhost/
```

However, the following payload is accepted:

```text
http://127.1/
```

This is the key observation.

`127.1` is just another loopback representation, so if the filter accepts it, we can use it to probe services bound to localhost.

## Step 4. Scanning Local Ports with Burp Intruder

The most effective way to solve the challenge was to scan localhost through the SSRF primitive using Burp Intruder.

The request template was:

```text
/monitor/check?url=http://127.1:PORT
```

I ran a port scan from `1` to `10000` and then sorted the Intruder results by response length.

Most ports returned the same short response, corresponding to a failed fetch. But one result had a clearly larger response than the rest:

```text
127.1:8082
```

This was the signal that a real local web service was listening on port `8082`.

This was the turning point of the challenge. Instead of trying to overcomplicate the setup with internal hostnames, the correct move was simply:

1. use `127.1` as the loopback bypass
2. scan local ports
3. identify the outlier by response length

## Step 5. Accessing the Internal Admin Service

After identifying the live local service, the next request was:

```text
/monitor/check?url=http://127.1:8082/internal/admin
```

Because this request is performed by the backend itself, the target sees it as a local request and allows access to the internal admin endpoint.

The response contains the flag:

```text
FCTF{...}
```

## Step 6. Why This Works

The application tries to defend against SSRF by blocking a few hardcoded localhost strings.

That protection fails because:

1. it does not canonicalize the target host
2. it does not recognize that `127.1` is still loopback
3. it trusts the backend fetcher to request arbitrary absolute URLs

Once the backend is tricked into fetching `http://127.1:8082/internal/admin`, the local-only restriction is satisfied naturally.

## Root Cause

The root cause is incomplete SSRF destination validation.

The server checks only obvious literal values such as:

- `localhost`
- `127.0.0.1`

but does not normalize equivalent loopback representations before making the request.

As a result, the filter can be bypassed with `127.1`, which still resolves to the local interface.

## How to Fix It

The correct defense is to validate the final resolved destination rather than relying on a small blacklist.

A secure implementation should:

1. normalize and parse the hostname before validation
2. resolve DNS and canonicalize the destination IP
3. reject loopback, private, link-local, and internal-only addresses
4. re-check the actual connection target at request time

In particular, blocking only `localhost` and `127.0.0.1` is not sufficient. Variants such as `127.1`, integer-encoded IPs, IPv6 loopback forms, and DNS aliases must also be denied.

## Conclusion

This challenge looked more complicated than it really was because of the gateway token and the internal routing setup. But the exploit path was very direct:

1. identify the SSRF entry point
2. notice that `127.1` bypasses the localhost filter
3. scan `127.1:1-10000` with Burp Intruder
4. sort the results by response length
5. spot the outlier on port `8082`
6. request `/internal/admin` through `http://127.1:8082`
7. retrieve the flag

Final flag:

```text
FCTF{ssrf_decimal_loopback_bypass_4of5}
```
