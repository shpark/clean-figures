"""Code with its words marked. The HTML has only class="language-...": finish.py does the rest when build.py writes the page."""
from html import escape

CODE = [
    ("C: read the identity of a flash chip", "c", r'''
#include <stdint.h>
#define CMD_READ_ID  0x9Fu

/* Returns 0, or -EIO if no chip answers. */
int nor_read_id(struct spi *bus, uint8_t id[3])
{
    const uint8_t cmd = CMD_READ_ID;

    if (spi_transfer(bus, &cmd, 1, id, 3) < 0)
        return -EIO;
    log_info("chip %02x", id[0]);
    return id[0] == 0xFF ? -EIO : 0;   // all ones: nothing is connected
}'''),
    ("Rust: a counter that an interrupt also changes", "rust", r'''
use core::sync::atomic::{AtomicU32, Ordering};

static TICKS: AtomicU32 = AtomicU32::new(0);

/// Called by the timer, 1000 times in a second.
#[no_mangle]
pub extern "C" fn timer_tick() {
    TICKS.fetch_add(1, Ordering::Relaxed);
}

pub fn elapsed(since: u32) -> u32 {
    TICKS.load(Ordering::Relaxed).wrapping_sub(since)   // right after a wrap too
}'''),
    ("Python: the voltage lost in a cable", "python", r'''
COPPER = 0.0172   # resistivity, ohm mm2 / m

def lost(metres, area, amps):
    """Voltage lost in a cable. The current flows there and back."""
    if area <= 0:
        raise ValueError(f"no such wire: {area} mm2")
    return amps * COPPER * 2 * metres / area

for amps in (1, 4, 10):
    print(f"{amps} A: {lost(20, 0.75, amps):.1f} V")'''),
    ("Shell: flash a board", "sh", r'''
#!/bin/sh
# Build, flash, and read the first lines of the log.
set -eu
PORT=${1:-/dev/ttyUSB0}

if [ ! -e "$PORT" ]; then
    echo "no board on $PORT" >&2
    exit 1
fi
make -j8 firmware.bin
esptool --port "$PORT" write_flash 0x10000 firmware.bin
timeout 5 cat "$PORT" | head -n 20'''),
    ("SystemVerilog: two flip-flops against an undecided value", "systemverilog", r'''
module synchronizer (
    input  logic clk, rst_n,
    input  logic d,          // from another clock domain
    output logic q
);
    logic first;             // may be undecided for a moment

    always_ff @(posedge clk or negedge rst_n)
        if (!rst_n) {q, first} <= 2'b00;
        else        {q, first} <= {first, d};
endmodule'''),
    ("Device tree: a flash chip on a bus", "dts", r'''
&spi0 {
    status = "okay";

    flash@0 {
        compatible = "jedec,spi-nor";
        reg = <0>;                        /* chip select 0 */
        spi-max-frequency = <50000000>;
    };
};'''),
]
# title, HTML
LISTINGS = [(title, f'<pre tabindex="0"><code class="language-{language}">{escape(code.strip(), quote=False)}</code></pre>\n') for title, language, code in CODE]
