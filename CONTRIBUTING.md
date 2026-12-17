# Contributing to NovaCAS

For a calculation issue, include the full input, any definitions of F, G or H, the keys used and the displayed result, including conditions. A second expression that reproduces the same behavior helps narrow down the rule involved.

For a code change, start with the [build instructions](README.md#build-from-source). Add a regression test for the underlying rule and at least one nearby case where the answer should differ. Run the affected tests and check the build size. Use `make browser` for UI changes.

The calculator build runs on a Z80 with limited RAM. Keep the compressed modules and their loader in sync. The files in `hardware/` record specific builds and screens. Keep those historical fixtures intact when testing a new build.

Use `preview/` to change the web interface. Rebuild the simulator before regenerating the files in `docs/`.
