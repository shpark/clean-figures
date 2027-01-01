# When a write is blocked

If the lock is taken, nothing is written. The core must notice this and try again, or the message is lost without a trace.

{{#include figures/mailbox-blocked.html}}

The log of core 1 shows the attempt that failed:

```log title="log of core 1" note="board A, illustrative" mark=2 bad="error -16"
[   12.480113] mailbox: send 4 words to core 0
[   12.480125] mailbox: write failed: error -16, the lock was held by core 0 for longer than the driver was ready to wait
...
[   12.501877] mailbox: send 4 words to core 0
[   12.501890] mailbox: done
```

> [!WARNING]
> A loop without a limit stops core 1 for good when core 0 crashes with the lock in its hand. Set a limit, and report the error.

```diff title="mailbox.c" note="wait with a limit" lang="c"
 int wait_for_lock(struct mailbox *m)
 {
-    while (!try_lock(&m->lock))
-        cpu_relax();
-    return 0;
+    return wait_until(try_lock(&m->lock), LIMIT_US);
 }
```

The same wait in three languages. Pick a tab:

```c title="Wait with a limit" tab="C" mark=6,7
int wait_for_lock(struct mailbox *m)
{
    uint64_t end = now_us() + LIMIT_US;

    while (!try_lock(&m->lock)) {
        if (now_us() >= end)
            return -ETIMEDOUT;         /* core 0 never freed it */
        cpu_relax();
    }
    return 0;
}
```

```rust title="Wait with a limit" tab="Rust" mark=5,6,7
fn wait_for_lock(m: &Mailbox) -> Result<(), Timeout> {
    let end = now_us() + LIMIT_US;

    while !m.try_lock() {
        if now_us() >= end {
            return Err(Timeout);       // core 0 never freed it
        }
        core::hint::spin_loop();
    }
    Ok(())
}
```

```python title="Wait with a limit" tab="Python" mark=5,6
def wait_for_lock(mailbox):
    end = time.monotonic() + LIMIT_S

    while not mailbox.try_lock():
        if time.monotonic() >= end:
            raise TimeoutError("core 0 never freed the lock")
        time.sleep(0)                  # let others run
```

The same state, as text and as JSON:

```console title="Output" tab="Text"
$ mailbox status
lock    taken by core 0
waiting core 1, 9 us
```

```console title="Output" tab="JSON"
$ mailbox status --json
{
  "lock": { "taken": true, "owner": 0 },
  "waiting": [ { "core": 1, "us": 9 } ]
}
```

<div class="quiz all">

Which of these leave core 1 waiting forever, if it waits without a limit? Select all that are true.

- [ ] Core 0 crashes while it holds the lock
- [ ] Core 0 writes a long message
- [ ] Core 0 returns from an error path without freeing the lock

<details><summary>Answer</summary>

- [x] Nobody is left to free the lock.
- [ ] Core 1 waits longer, but the lock becomes free in the end.
- [x] For core 1 this looks the same as a crash.

</details>

</div>
