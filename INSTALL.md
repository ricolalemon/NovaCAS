# Installing NovaCAS 9.6 Beta

Use a monochrome TI-84 Plus. The TI-84 Plus CE needs different software. [Try the browser simulator](https://ricolalemon.github.io/NovaCAS/NovaCAS.html) if you want to explore the math first.

| Your calculator | Package | What to send |
| --- | --- | --- |
| No previous installation | [First install](https://github.com/ricolalemon/NovaCAS/releases/download/v9.6.0-beta.1/NovaCAS-9.6-Beta-install.zip) | 12 files to Archive and 3 to RAM |
| NovaCAS 9.4, 9.4.1, 9.5 or 9.5.1 | [Upgrade](https://github.com/ricolalemon/NovaCAS/releases/download/v9.6.0-beta.1/NovaCAS-9.6-Beta-upgrade.zip) | 12 files to Archive and 2 to RAM. Keep your existing `NVSLOTS` in RAM. |

**Moving from 9.5.1?** All 14 program and math files changed. The two-file update for 9.5.1 will leave an incompatible mix of modules. The upgrade ZIP omits `NVSLOTS`, where NovaCAS keeps F, G and H.

## Before you start

1. Press MODE to exit NOVA. Wait for the TI home screen and close any screen capture tools. Check that the batteries are good and the cable is secure.
2. Back up the calculator with a transfer utility that supports monochrome TI-84 Plus programs and AppVars. Check that you can open the backup. Keep the complete old set, including NVSLOTS, until you have tested the new version.
3. Press 2nd, +, 2 to check RAM FREE and ARC FREE. A fresh install uses 132,770 bytes in Archive and 13,354 bytes in RAM. Launching needs another 8,188 bytes of RAM. Allow extra space for the variable table and transfers.
4. Coming from 9.5.1, allow at least 10,110 extra bytes in Archive. Installed RAM usage stays the same. TI-OS can still need more space during the transfer, especially if the archive is fragmented. The largest new AppVar is 12,364 bytes. If space is tight, read the recovery section below before sending anything.

## Transfer the files

Unzip the package on your computer. Choose the destination explicitly if your transfer tool asks. Send one folder at a time and check that every file arrived.

1. Send the 12 AppVars in `01-Archive` to **Archive**. The recommended order is NVCALC, NVPLUS, NVCAS, NVOPS, NVTOOLS, NVPANEL, NVPRO, NVPOLY, NVREAL, NVROOTS, NVEXT1, NVINTS.
2. Send `02-RAM` to **RAM**. For a first install, send NVSLOTS first. For an upgrade, leave NVSLOTS alone. In both cases send NVMATH next and NOVACAS last.
3. Verify the 12 archived names and the three RAM names. Wait until the entire set is in place before running the program. Leave NVPOWER alone if you have it.

## Launch

1. On the TI home screen, press 2nd, then 0 to open CATALOG. Select `Asm(` and press ENTER.
2. Press PRGM and select NOVACAS under EXEC. Press ENTER, then add the closing parenthesis. Check that the line reads `Asm(prgmNOVACAS)`.
3. Press ENTER. The title reads NOVA 9. Press CLEAR, type an expression and press ENTER. To check the new integrator, try `INT(SIN(LN(SIN(X))))`. Press APPS, 2 for INT(, then enter the rest. Look for IM, BINC and WHERE SIN(X)>0. The manual explains the notation.
4. Unplug the cable to work offline. DEL erases the preceding character. Use the arrows to scroll through long results. Press MODE once to exit. If the last home-screen command is still `Asm(prgmNOVACAS)`, press ENTER to reopen.

## Troubleshooting and recovery

* **The transfer stops or a large file is refused.** Leave NOVA closed. Check the directory and both free-space figures. If you have a verified backup, you can remove the old NOVACAS and NVMATH from RAM and the 12 old NovaCAS archive modules listed above to make room. Keep NVSLOTS. Let TI-OS finish any garbage collection before continuing. Resend both folders in order. If space is still insufficient, restore the old set.
* **ERR:MEMORY at launch.** Check RAM FREE again. Keep NOVACAS, NVMATH and NVSLOTS in RAM. Back up other variables before moving them out of RAM. The 9.5.1 fix for interrupted keyboard waits is included in 9.6.
* **Done during a USB session.** A file or memory request can return you to the home screen. Wait for the transfer to finish and make sure the installation is complete before relaunching. Unsaved input may be lost.
* **CHECK NV MODULES or an exit on the first key.** Check the versions and destinations of all 14 files. Do not launch a partial update.
* **CHECK NVSLOTS.** Restore your saved NVSLOTS to RAM. The first-install copy is empty and would replace your definitions.
* **Rollback.** Exit NOVA and restore all 14 program and module files together from one backup. Keep your saved NVSLOTS. To uninstall instead, save NVSLOTS and remove only the 15 NovaCAS files listed above.

For help, include the calculator model, OS version, expression, key sequence and screen message in a report at https://github.com/ricolalemon/NovaCAS/issues
