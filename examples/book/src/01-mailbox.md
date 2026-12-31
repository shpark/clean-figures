# One mailbox, two cores

A core takes the lock, writes its message, frees the lock and rings the doorbell. The other core reads only after the doorbell, so it never sees half a message.

{{#include figures/mailbox-send.html}}

<div class="with-note"><p>The order matters. If the doorbell came first, core 1 could read the mailbox while core 0 is still writing.</p><aside><b>Order</b>: on many CPUs a store can pass another one. The code needs a barrier before the doorbell.</aside></div>

```c title="mailbox.c" note="illustrative" mark=7
int mailbox_send(struct mailbox *m, const uint32_t *msg, size_t words)
{
    if (!try_lock(&m->lock))
        return -EBUSY;                 /* the other core writes */

    copy_words(m->data, msg, words);
    store_release(&m->lock, 0);        // all words are visible before this
    ring_doorbell(m);
    return 0;
}
```

> [!IMPORTANT]
> Only the core that holds the lock writes to the mailbox. Only the doorbell says that there is something to read.

<div class="quiz">

Core 0 rings the doorbell and then writes the message. What can core 1 read?

- [ ] Nothing: the lock keeps it out
- [ ] The old message, or a part of the new one
- [ ] Always the new message

<details><summary>Answer</summary>

- [ ] The lock stops a second writer. The reader comes when the doorbell rings.
- [x] Core 1 reads as soon as it is interrupted, and the message may not be there yet.
- [ ] That needs the message to be written before the doorbell.

</details>

</div>
