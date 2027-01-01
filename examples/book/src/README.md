# Introduction

Two cores of a chip pass messages to each other through one small piece of shared memory, the **mailbox**. This book explains why it needs a lock, what happens when the lock is taken, and how long a core should wait.

It is a dummy: it exists to show figures, code, callouts, tabs, tables and quizzes in an mdBook. All values are illustrative.

<dl class="terms"><dt>Mailbox</dt><dd>A few words of memory that both cores can read and write.</dd><dt>Lock</dt><dd>One word beside the mailbox: 1 while a core uses it, 0 when it is free.</dd><dt>Doorbell</dt><dd>A register. A write to it interrupts the other core.</dd></dl>

{{#include figures/mailbox-parts.html}}

## Where to start

| You want to know | Read |
|---|---|
| how a message gets across | [One mailbox, two cores](01-mailbox.md) |
| why a write did not arrive | [When a write is blocked](02-blocked.md) |
| one function in C, Rust and Python | [When a write is blocked](02-blocked.md) |
| which limit to set | [How long to wait](03-waiting.md) |
| how an element looks | [All elements](04-elements.md) |
