# How long to wait

A limit that is too short reports errors in normal work. One that is too long hides a crash. Twice the longest normal time is a good start.

{{#include figures/mailbox-wide.html}}

The figure above is wider than the text. With the side bar open, it takes the room that is left.

{{#include figures/mailbox-success.html}}

| Limit | Sends that succeed at 10 µs mean hold time | At 20 µs | What the user sees | When to use it |
|---|--:|--:|---|---|
| 20 µs | 86.5% | 63.2% | frequent errors without a cause | never for messages |
| 40 µs | 98.2% | 86.5% | rare errors under load | when the caller can try again |
| 80 µs | 100.0% | 98.2% | errors only after a crash | the usual choice |

> [!NOTE]
> The table is calculated for hold times that vary at random (exponential distribution). Measure your own before you choose.

<details><summary>How the numbers are calculated</summary>

The share of sends that succeed within the limit *t*, for a mean hold time *T*, is 1 − e<sup>−t/T</sup>.

</details>
