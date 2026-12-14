# LmP v98 Release Notes

**Quick Links:**
- [v98 Test Results](v98/testresults_v98.md)
- [changelog_v98.md](v98/changelog_v98.md)

**Table of Contents**
- [LmP v98 Release Notes](#lmp-v98-release-notes)
  - [Important Migration Notes](#important-migration-notes)
  - [Foundries Updated Platform Components](#foundries-updated-platform-components)
    - [fioconfig Updates](#fioconfig-updates)
    - [Factory Build Updates](#factory-build-updates)
    - [Linux Kernel Updates](#linux-kernel-updates)
    - [Other Bug Fixes](#other-bug-fixes)
  - [Yocto Project Versions - Scarthgap 5.0.21](#yocto-project-versions---scarthgap-5021)
    - [Yocto Project Security Updates](#yocto-project-security-updates)
  - [Deprecations](#deprecations)
  - [Plans for the Future](#plans-for-the-future)
  - [Known Issues](#known-issues)

## Important Migration Notes

_No migration actions are required for this release._

## Foundries Updated Platform Components

This release includes updates to the following Foundries-developed components:

| Component           | Version | Recipe Link |
|---------------------|---------|-------------|
| aktualizr-lite      | `v97` (same as v97) | [aktualizr\_%.bbappend](https://github.com/foundriesio/meta-lmp/blob/ccb3ffdc030dfce078eb2bbf7025dd07ecfab499/meta-lmp-base/recipes-sota/aktualizr/aktualizr_%.bbappend) |
| composectl          | `lmp-97` (same as v97) | [composectl\_git.bb](https://github.com/foundriesio/meta-lmp/blob/ccb3ffdc030dfce078eb2bbf7025dd07ecfab499/meta-lmp-base/recipes-containers/composeapp/composectl_git.bb) |
| fio-diag            | `1.2` (same as v97) | [fio-diag\_1.2.bb](https://github.com/foundriesio/meta-lmp/blob/ccb3ffdc030dfce078eb2bbf7025dd07ecfab499/meta-lmp-base/recipes-support/fio-diag/fio-diag_1.2.bb) |
| fioconfig           | `b1e31a7475f526bf0f7fa68f0b935e880906250c` | [fioconfig\_git.bb](https://github.com/foundriesio/meta-lmp/blob/ccb3ffdc030dfce078eb2bbf7025dd07ecfab499/meta-lmp-base/recipes-support/fioconfig/fioconfig_git.bb) |
| lmp-device-register | `2557b25bedd47315dec47a01f09d27b979e84569` (same as v97) | [lmp-device-register\_git.bb](https://github.com/foundriesio/meta-lmp/blob/ccb3ffdc030dfce078eb2bbf7025dd07ecfab499/meta-lmp-base/recipes-sota/lmp-device-register/lmp-device-register_git.bb) |
| optee-fiovb         | `d65977034839e01fc69c9577071059b84ea08f1d` (same as v97) | [optee-fiovb\_git.bb](https://github.com/foundriesio/meta-lmp/blob/ccb3ffdc030dfce078eb2bbf7025dd07ecfab499/meta-lmp-base/recipes-security/optee/optee-fiovb_git.bb) |

### fioconfig Updates

[View full changelog on GitHub](https://github.com/foundriesio/fioconfig/compare/638424812372cc60fea7f548712bfb92ed0275e2...b1e31a7475f526bf0f7fa68f0b935e880906250c)

**New Features:**
- **Abort a Stuck Certificate Rotation:** `fioconfig abort-rotation` stops a rotation that can never complete, such as one with a wrong EST URL. It keeps the state file as `cert-rotation.state.failed` instead of deleting it, since it may hold the only copy of the new private key; a rotation that already got past its first step needs `--force`

**Improvements:**
- **aktualizr-lite Configuration Changes:** The aktualizr-lite TOML handler can make fioconfig restart, so it reads its configuration again after the change, and aktualizr-lite is restarted only when its TOML file actually changes
- **Import TLS Paths:** Relative `tls_cacert_path`, `tls_clientcert_path` and `tls_pkey_path` entries in the `[import]` section are resolved against `base_path`
- **fioconfig-oneshot:** An invalid action now fails with an error message instead of failing silently

**Bug Fixes:**
- **Writable Working Directory:** `fioconfig.service` and `fioconfig-extract.service` now run in `/run/fioconfig` (systemd `RuntimeDirectory`) instead of the read-only `/`, so helpers that create temporary files in the current directory, such as `fioconfig-oneshot`, no longer fail
- **Certificate Rotation:** A failed rotation no longer blocks the daemon: it checks in first and retries the rotation on each interval, so a corrected configuration can still reach the device. Rotation attempts are serialized, a rotation whose state file cannot be read is no longer resumed, the completion event reports the real outcome instead of always reporting success, services are not restarted when completing the rotation fails, and malformed data now returns an error instead of a panic

### Factory Build Updates

- **garage-sign with TLS 1.3:** Factory image builds now let garage-sign negotiate TLS 1.3, so `do_image_garagesign` no longer fails with `Received fatal alert: protocol_version` against an API endpoint that accepts TLS 1.3 only. TLS 1.2 stays as a fallback, and a Factory can still set its own `JAVA_OPTS`

### Linux Kernel Updates

| Kernel    | Version  | Recipe Link |
|-----------|----------|-------------|
| linux-lmp | `6.6.164` | [linux-lmp\_6.6.bb](https://github.com/foundriesio/meta-lmp/blob/ccb3ffdc030dfce078eb2bbf7025dd07ecfab499/meta-lmp-base/recipes-kernel/linux/linux-lmp_6.6.bb) |
| linux-lmp-rt | `6.6.164-rt86-rc1` | [linux-lmp-rt\_6.6.bb](https://github.com/foundriesio/meta-lmp/blob/ccb3ffdc030dfce078eb2bbf7025dd07ecfab499/meta-lmp-base/recipes-kernel/linux/linux-lmp-rt_6.6.bb) |

[View full changelog on GitHub](https://github.com/foundriesio/linux/compare/41c95641970d32c0269d7855f33c1ca06d0c18ac...01410616e9bed7ebe4cf07ce75b90502db798d83)

- **linux-lmp:** Updated from the v6.6.102 to the v6.6.164 stable release
- **linux-lmp-rt:** Updated from the v6.6.87-rt54 to the v6.6.164-rt86-rc1 release ([changelog](https://github.com/foundriesio/linux/compare/a4080334...a98fdbdd56b13bc0e9cd4eda95478f6df15317fb))
- **EFI Runtime Services with linux-lmp-rt:** On `intel-corei7-64`, `linux-lmp-rt` now boots with EFI runtime services enabled. `PREEMPT_RT` turned them off by default, so `/boot` was not mounted and an OTA to an image with `linux-lmp-rt` rolled back. This was not new in this release; it affected the previous `linux-lmp-rt` too. The kernel configuration of `linux-lmp` does not change

### Other Bug Fixes

- **tpm2-pkcs11 Object Handles:** Backports the fix from [tpm2-software/tpm2-pkcs11#937](https://github.com/tpm2-software/tpm2-pkcs11/pull/937) to tpm2-pkcs11 1.9.0. After objects were deleted from a token, a new object could take the handle of an existing one. On a device with a TPM, a second fioconfig certificate rotation could then leave the device with mismatched keys, and the device could no longer connect

## Yocto Project Versions - Scarthgap 5.0.21

This release is based on OpenEmbedded/Yocto Project 5.0.21 (**Scarthgap**) and includes the following updated components:

| Package        | Version | Layer               | Recipe Link |
|----------------|---------|---------------------|-------------|
| bitbake        | 2.8.1   | bitbake             | [\_\_init\_\_.py](https://github.com/lmp-mirrors/bitbake/blob/d3b32587c2314febf96897f97e0172790b4fc1cf/lib/bb/__init__.py) |
| docker         | 25.0.3  | meta-virtualization | [docker-moby\_git.bb](https://github.com/lmp-mirrors/meta-virtualization/blob/d75faad37ae3cbbfe31dffaa6432553fc5450838/recipes-containers/docker/docker-moby_git.bb) |
| go             | 1.22.12 | openembedded-core   | [go\_1.22.12.bb](https://github.com/lmp-mirrors/openembedded-core/blob/b4f06303e55c7270a8482a610927a1c41d5dbf9c/meta/recipes-devtools/go/go_1.22.12.bb) |
| networkmanager | 1.46.6  | meta-openembedded   | [networkmanager\_1.46.6.bb](https://github.com/lmp-mirrors/meta-openembedded/blob/2db6aece32c7f8ebf6015b468e1b4e21de072e3b/meta-networking/recipes-connectivity/networkmanager/networkmanager_1.46.6.bb) |
| openssl        | 3.5.8   | openembedded-core   | [openssl\_3.5.8.bb](https://github.com/lmp-mirrors/openembedded-core/blob/b4f06303e55c7270a8482a610927a1c41d5dbf9c/meta/recipes-connectivity/openssl/openssl_3.5.8.bb) |
| ostree         | 2024.5  | meta-openembedded   | [ostree\_2024.5.bb](https://github.com/lmp-mirrors/meta-openembedded/blob/2db6aece32c7f8ebf6015b468e1b4e21de072e3b/meta-oe/recipes-extended/ostree/ostree_2024.5.bb) |
| rust           | 1.75.0  | openembedded-core   | [rust\_1.75.0.bb](https://github.com/lmp-mirrors/openembedded-core/blob/b4f06303e55c7270a8482a610927a1c41d5dbf9c/meta/recipes-devtools/rust/rust_1.75.0.bb) |
| systemd        | 255.22  | openembedded-core   | [systemd\_255.22.bb](https://github.com/lmp-mirrors/openembedded-core/blob/b4f06303e55c7270a8482a610927a1c41d5dbf9c/meta/recipes-core/systemd/systemd_255.22.bb) |

### Yocto Project Security Updates

For detailed CVE fixes included in this release, refer to the Yocto Project release notes:
- [Yocto Project 5.0.21](https://docs.yoctoproject.org/next/migration-guides/release-notes-5.0.21.html)
- [Yocto Project 5.0.20](https://docs.yoctoproject.org/next/migration-guides/release-notes-5.0.20.html)
- [Yocto Project 5.0.19](https://docs.yoctoproject.org/next/migration-guides/release-notes-5.0.19.html)
- [Yocto Project 5.0.18](https://docs.yoctoproject.org/next/migration-guides/release-notes-5.0.18.html)

## Deprecations

- **Last LmP release on Scarthgap:** v98 is the last LmP release based on Yocto Project Scarthgap, as the next LmP release will be based on Yocto Project **Wrynose**.
- **beaglebone-yocto:** Support for the `beaglebone-yocto` machine will be removed in the Wrynose-based LmP release.

## Plans for the Future

We are working on the transition to [`meta-foundries`](https://github.com/foundriesio/meta-foundries) and the Update Server.

## Known Issues

_No known issues for this release._
