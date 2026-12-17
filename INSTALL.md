# Installing NovaCAS 9.5 Beta

For the monochrome TI-84 Plus. The hardware tests used TI-OS 2.53.

* **First install** includes 15 files. NVSLOTS starts empty.
* **Upgrade from 9.4 or 9.4.1** updates 14 files. Keep your existing NVSLOTS in RAM to preserve F, G and H.

## Before you start

1. Exit NOVA with MODE and wait for the home screen. Close any USB screen capture tool.
2. Back up your calculator with a transfer utility that supports the monochrome TI-84 Plus, .8xp programs and .8xv AppVars. Check the backup before replacing files. An interrupted assembly program can cause a RAM reset.
3. Check free space. NovaCAS uses 122,660 bytes in Archive and 13,186 bytes in RAM. Launching needs another 8,188 bytes of RAM, plus room for the variable table and temporary data. Leave RAM free for transfers too.

## Transfer the files

Extract the ZIP on your computer. Send the calculator files in this order.

1. Send the 12 AppVars in 01-Archive to Archive. Start with NVPLUS, NVTOOLS, NVPANEL, NVINTS, NVPOLY and NVROOTS. Then send NVCALC, NVOPS, NVEXT1, NVCAS, NVREAL and NVPRO.
2. Send the files in 02-RAM to RAM. On a first install, send NVSLOTS first. Then send NVMATH and finally NOVACAS.

9.5 changes the compressed module format. If a transfer stops, finish the whole set before launching, or restore the complete previous version from your backup.

## Launch

1. From the home screen press 2nd, then 0 to open CATALOG. Select Asm( and press ENTER.
2. Press PRGM. In EXEC, select NOVACAS and press ENTER. Add the closing parenthesis. The line should read `Asm(prgmNOVACAS)`.
3. Press ENTER. The title reads NOVA 9. Press CLEAR, enter `X^0-1` and press ENTER. Look for `Y=0` and `WHERE X<>0`.
4. Disconnect the cable and keep calculating. DEL removes the previous character. APPS opens the command menu or the typeset result. Press MODE once to exit to the home screen.

## Troubleshooting

* CHECK NV MODULES means you should check the version and storage location of the 12 archived modules, NVMATH and NOVACAS.
* CHECK NVSLOTS means you should check NVSLOTS in RAM. Restore your saved copy if necessary. The blank first-install file would overwrite your definitions.
* To roll back, exit and restore all 14 program and module files from the same backup. Keep NVSLOTS. To uninstall, save a copy of NVSLOTS and delete only the 15 NovaCAS variables.

For help, include your model, OS version, expression, key sequence and result at https://github.com/ricolalemon/NovaCAS/issues
