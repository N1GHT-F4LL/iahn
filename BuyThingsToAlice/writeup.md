# BuyThingsToAlice Write-up

## Challenge Summary

- Challenge: `Buy Things to Alice`
- Category: Business Logic
- Goal: abuse the shopping / rewards workflow to reach a total gift card value of `100,000đ`
- Final flag: `SecAthon2026{Hope_you_already_have_fun}`

## Initial Situation

The challenge provides a valid customer account:

- Username: `player1`
- Password: `Player1@2026`

The rules shown in the challenge description are important:

- starting balance: `50,000đ`
- reward rate: `1 point / 1,000đ spent`
- refund limit: `1 time / 10 seconds`
- points redemption limit: `1 time / 10 seconds`
- win condition: total gift card value reaches `100,000đ`

The challenge hint also points directly at refunds:

- observe what happens to reward points when a refund is requested
- does the system really revoke all previously granted benefits?

That suggests a business-logic bug rather than a memory corruption or injection issue.

## Step 1. Explore the Application Flow

After logging in, the frontend reveals the main APIs used by the application:

- `POST /api/auth/login`
- `GET /api/wallet/balance`
- `GET /api/products/`
- `POST /api/orders/create`
- `GET /api/orders/`
- `POST /api/orders/{id}/refund`
- `GET /api/rewards/balance`
- `GET /api/rewards/history`
- `POST /api/rewards/redeem`
- `GET /api/giftcards/`
- `GET /result`
- `POST /api/reset`

From `/api/products/`, product `id=10` is the most useful one:

```json
{
  "id": 10,
  "price": 49000,
  "pointsPerUnit": 49
}
```

This is ideal because:

- it fits within the starting balance of `50,000đ`
- it gives the maximum points per purchase

## Step 2. Verify How Purchases Work

Buying product `10` with balance:

```json
POST /api/orders/create
{
  "product_id": 10,
  "quantity": 1,
  "payment": "balance"
}
```

returns something like:

```json
{
  "success": true,
  "pointsEarned": 49,
  "newPoints": 49,
  "newBalance": 1000,
  "order": {
    "id": "ORD-...",
    "totalAmount": 49000,
    "pointsEarned": 49,
    "status": "completed"
  }
}
```

So far, everything is normal:

- money is deducted
- points are granted immediately

## Step 3. Test the Refund Behavior

Refunding the order:

```text
POST /api/orders/<orderId>/refund
```

returns:

```json
{
  "success": true,
  "newBalance": 50000,
  "refundedAmount": 49000
}
```

After that:

- wallet balance goes back to `50,000đ`
- the order status becomes `refunded`

However, the important part is what does **not** happen:

- reward points are **not** removed
- reward history does **not** contain a negative entry

Example state after buying once and refunding once:

```json
wallet:  {"balance": 50000, "points": 49}
rewards: {"points": 49}
history: [{"points": 49, "reason": "purchase"}]
```

This is the core business-logic flaw:

> the application refunds the money, but does not claw back the points.

## Step 4. Turn the Refund Bug into Infinite Value

Because points are permanent but money is restored, the attacker can loop:

1. buy product `10` for `49,000đ`
2. gain `49` points
3. refund the order
4. recover the `49,000đ`
5. keep the `49` points
6. repeat

The only practical limitation is the refund rate limit:

- `1 refund / 10 seconds`

## Step 5. Calculate the Required Number of Cycles

Redeeming points shows the exchange rate:

- `100 points -> 10,000đ gift card`

Therefore:

- `1000 points -> 100,000đ gift card`

Each purchase of product `10` grants `49` points, so we need:

```text
ceil(1000 / 49) = 21 purchases
```

To preserve money:

- refund the first `20` purchases
- keep the final purchase unrefunded

This works because:

- after each of the first 20 buys, balance drops to `1,000đ`
- refund restores it to `50,000đ`
- after the 21st buy, we still have `1,000đ` balance and `1029` points total

## Step 6. Redeem the Points

Once the account reaches more than `1000` points:

```json
POST /api/rewards/redeem
{
  "points_amount": 1000
}
```

The server returns:

```json
{
  "success": true,
  "giftCardValue": 100000,
  "remainingPoints": 29,
  "giftCard": {
    "code": "...",
    "value": 100000
  }
}
```

At this point the account has reached the challenge win condition:

- total gift card value = `100,000đ`

## Step 7. Retrieve the Flag

Opening:

```text
GET /result
```

now returns the success page with the flag:

```text
SecAthon2026{Hope_you_already_have_fun}
```

## Why the Exploit Works

This is a pure business-logic vulnerability.

The application treats these actions inconsistently:

- purchase:
  - deducts money
  - grants reward points

- refund:
  - restores money
  - **does not revoke reward points**

Because of that mismatch, the player can repeatedly convert the same money into permanent points.

This is effectively a value duplication bug.

## Practical Exploit Plan

The verified winning flow was:

1. reset the game
2. buy product `10`
3. refund it
4. repeat until reaching at least `1000` points
5. perform one final purchase without refund
6. redeem `1000` points
7. open `/result`

In the successful run:

- 21 purchases were made
- 20 refunds were made
- total points reached `1029`
- redeeming `1000` points created a `100,000đ` gift card

## Exploit Script

A step-by-step exploit script is included here:

- [solve.py](</d:/ctf/iahn/BuyThingsToAlice/solve.py>)

Run it with:

```powershell
cd "d:\ctf\iahn\BuyThingsToAlice"
python solve.py
```

Notes:

- the script respects the refund timing by waiting about `10.3` seconds between refund cycles
- total runtime is roughly 3.5 minutes

## Remediation

To fix the issue, the application must make refunds symmetric with purchases.

When an order is refunded, the system should:

1. restore the refunded amount
2. revoke the previously granted reward points
3. add a negative points log entry
4. ensure gift card redemption cannot rely on points earned from refunded orders

Safer designs include:

- granting points only after a non-refundable completion state
- locking points until the refund window expires
- recalculating effective points from net completed purchases instead of appending irreversible point credits

## Final Flag

```text
SecAthon2026{Hope_you_already_have_fun}
```
