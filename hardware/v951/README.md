# NovaCAS 9.5.1 Beta · interrupted keyboard waits

December 20, 2026 · One monochrome TI-84 Plus running TI-OS 2.53

The calculator can return to Home when a computer asks for memory information or the variable directory while the program is in GetKey. On the old path that return skipped the code that normally hands the execution copy back to TI-OS. The 9.5.1 fix gives the memory back **before** handing control to GetKey. It requires no computer after installation.

## What reproduced it

An 80-byte diagnostic program used the same GetKey call and displayed the allocation size that TI-OS reported on entry. It printed a second message only if GetKey returned normally. Screenshots left it waiting. A normal MODE returned through the program and printed [RETURN 78](control.png). A status request brought up [Done](takeover.png) without the second message.

For the following controls the same installed program was started by pressing ENTER from Home. These figures come from settled home screens. Memory figures returned *during* the request include temporary transfer storage.

| Test in order | Free bytes before | Free bytes after | Change |
| --- | ---: | ---: | ---: |
| Small diagnostic, ordinary MODE | 8,376 | 8,376 | 0 |
| Same program, read only RAM parameter 14 | 8,376 | 8,298 | −78 |
| Same program, read the directory | 8,298 | 8,220 | −78 |
| Prototype, return a key and exit with MODE | 8,304 | 8,304 | 0 |
| Prototype, read RAM parameter 14 | 8,304 | 8,304 | 0 |
| Prototype, read the directory | 8,304 | 8,304 | 0 |
| NovaCAS 9.5.1, [read RAM](ram.png) | 8,335 | 8,335 | 0 |
| NovaCAS 9.5.1, [read the directory](directory.png) | 8,335 | 8,335 | 0 |
| [Reopen](reopened.png), [solve](polynomial.png), [check the domain](domain.png), exit with MODE | 8,335 | 8,335 | 0 |

Three diagnostic images, including the earlier status test, were matched in memory and removed before installing the prototype. The temporary diagnostic program was removed. The 9.5.1 installation used 168 more bytes than 9.5, leaving 8,379 bytes. The first direct USB execution and return left 8,335 bytes. The subsequent tests above used Home ENTER to avoid conflating direct execution overhead with a leak.

The earlier 9.5 repair matched 8,184 code bytes. The full allocation for the program is 8,186 bytes, including the marker. A conservative launch budget based on the whole variable is 8,188 bytes, plus system overhead. These quantities measure different things.

## How the fix works

1. The normal fast editor keeps the running program between consecutive physical keypresses. Before a blocking wait, [the resident code](../../src/ui.inc) validates a descriptor and CRC for a 168-byte routine in NVMATH. It copies that routine into display rows that will be redrawn, immediately after the parked history.
2. [The wait routine](../../src/idle.asm) checks the startup and current allocation lengths, releases only its own allocation at userMem and clears the size field. GetKey can now leave the program without stranding an execution image.
3. On a normal key it looks up the RAM source again, checks its length, marker and address, checks available space and inserts the exact allocation. It accounts for the source moving during insertion. Missing source or insufficient space returns to the system. No background hook, memory scan or orphan collector is installed.
4. [The independent readback](verified.json) covers all 15 files and NVPOWER. The calculator directory reported ten applications. The installed NVSLOTS bytes matched the original. The two sample calculations matched the emulator on every recorded frame both before and after interruption.

[TI’s GetKey reference](https://education.ti.com/html/eguides/discontinued/computer-software/EN/SDK-TI-83-System-Routines_EN.pdf#page=209) describes the handling of link activity and power events. [WikiTI](https://wikiti.brandonw.net/index.php?title=83Plus:BCALLs:4972) describes the different handling of screen capture, remote keys and silent transfers. The RAM measurements above are specific to this calculator.

The OS may still take over, lose unsaved input and re-enumerate USB. This test establishes one reproducible cause. It cannot tell which event caused an older session to end. Physical battery removal, natural automatic power-down and arbitrary interruptions in the middle of calculations were not tested on hardware. The first key after an idle wait incurs a reload. The measured fast-key path stayed below 80,000 emulated T-states. OS calls and physical keyboard timing are excluded.

Run `python tests/idle951.py` after building to reproduce the simulated interruption checks. The [hardware readback test](../../tests/readback951.py) checks the packaged binaries and captured frames separately.
