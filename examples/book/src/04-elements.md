# All elements

Every element once, with the Markdown that makes it. This chapter is the one to compare when the style changes.

## Callouts

> [!NOTE]
> What the reader needs to read the next part correctly.

The Markdown is the one of GitHub, so the source reads well there too:

```text title="chapter.md"
> [!NOTE]
> What the reader needs to read the next part correctly.
```

> [!WARNING]
> What goes wrong, and what to do instead:
>
> - save the log first
> - then restart the core

Text between two callouts keeps them apart.

> [!CAUTION]
> Harm that cannot be undone, such as erasing the only copy.

A key point stands once on a page.

> [!IMPORTANT]
> The result or the decision.

## Code

A box with a name, line numbers and a marked line:

```python title="limit.py" note="release 1.2" first=41 mark=3
def limit(longest_us, factor=2):
    """Microseconds to wait for the lock."""
    if longest_us <= 0:
        raise ValueError(f"no such time: {longest_us}")

    return factor * longest_us      # see chapter 3
```

A box without a name:

```sh
make -j8 firmware.bin && flash-tool write firmware.bin
```

In a console, the button copies only the commands:

```console title="Console" note="board A"
$ flash-tool erase --from 0x10000 \
    --size 64K
erased 16 sectors in 0.8 s
$ flash-tool verify
ok
```

Tabs, for the same thing in several languages:

```c title="Take the lock" tab="C"
while (atomic_exchange(&lock, 1))
    cpu_relax();
```

```rust title="Take the lock" tab="Rust"
while LOCK.swap(true, Ordering::Acquire) {
    core::hint::spin_loop();
}
```

```asm title="Take the lock" tab="Arm assembly"
1:  ldaxr w1, [x0]
    cbnz  w1, 1b
    stxr  w2, w3, [x0]
    cbnz  w2, 1b
```

## Tables

A Markdown table has horizontal lines only. For values in pairs, use the table of the figures:

<div class="scroll"><table class="data">
<caption>Time to send a message, in µs. Grey: with the lock. Illustrative values.</caption>
<thead><tr><th>Words</th><th class="text">Lock</th><th>Median</th><th>99%</th></tr></thead>
<tbody>
<tr class="group"><th rowspan="2">4<small>one line</small></th><td class="text">off</td><td>1.1</td><td>48.0</td></tr>
<tr class="alt"><td class="text">on</td><td>1.3</td><td>2.5</td></tr>
<tr class="group"><th rowspan="2">64<small>16 lines</small></th><td class="text">off</td><td>3.1</td><td>51.2</td></tr>
<tr class="alt"><td class="text">on</td><td>3.2</td><td>4.8</td></tr>
</tbody>
</table></div>

## Figures side by side

<div class="side-by-side" style="--column:440px;--max:1100px">

{{#include figures/ring-before.html}}

{{#include figures/ring-after.html}}

</div>

## Text to open

<details><summary>Boards measured</summary>

Board A, board B and board C, one run each.

</details>
