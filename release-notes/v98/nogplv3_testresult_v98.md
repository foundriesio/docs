# No-GPLv3 Build Test Results for LmP v98

This document records a local build of every CI machine of the scarthgap branch with `DISABLE_GPLV3` enabled. It is a test result for the revisions listed below, not a statement of support for future releases.

## Setup

- `lmp-manifest`: [`ea99437`](https://github.com/foundriesio/lmp-manifest/pull/550), the head of lmp-manifest PR #550. It has the same tree as scarthgap [`73b10c40`](https://github.com/foundriesio/lmp-manifest/commit/73b10c4016a31ed25b65fbb5b2da1f640623c9b9), the merge of that PR and the v98 release.
- Image: `lmp-base-console-image`.
- Container: `hub.foundries.io/lmp-sdk:97`.
- `DISABLE_GPLV3`: the `conf/local.conf` lines that `ci-scripts/lmp/bb-config.sh` adds for `DISABLE_GPLV3=1`:

  ```
  INHERIT += "image-license-checker lmp-disable-gplv3"
  IMAGE_LICENSE_CHECKER_ROOTFS_BLACKLIST = "GPL-3.0 LGPL-3.0 AGPL-3.0"
  IMAGE_LICENSE_CHECKER_NON_ROOTFS_BLACKLIST = "GPL-3.0 LGPL-3.0 AGPL-3.0"
  IMAGE_LICENSE_CHECKER_ROOTFS_DENYLIST = "GPL-3.0-only GPL-3.0-or-later LGPL-3.0* AGPL-3.0*"
  IMAGE_LICENSE_CHECKER_NON_ROOTFS_DENYLIST = "GPL-3.0-only GPL-3.0-or-later LGPL-3.0* AGPL-3.0*"
  ```

- `LICENSE_FLAGS_ACCEPTED:append:rpi = " synaptics-killswitch"`, as the CI sets in `ci-scripts/lmp/bb-config.sh`.
- Shared `DL_DIR` and `SSTATE_DIR`, plus the `v98-sstate-cache` mirror. The builds ran one after the other, so each one reuses the sstate of the previous ones. Each machine reused its build directory from an earlier no-GPLv3 run on Yocto Project 5.0.21 (lmp-manifest `ba7b340`), so most tasks were already current and only the tasks changed since then ran again.

## Layer Revisions

| Layer | Revision |
|---|---|
| lmp-manifest | `ea99437dbaaee6699304bef727cecdd49011b660` |
| bitbake | `d3b32587c2314febf96897f97e0172790b4fc1cf` |
| openembedded-core | `b4f06303e55c7270a8482a610927a1c41d5dbf9c` |
| meta-arm | `a81c19915b5b9e71ed394032e9a50fd06919e1cd` |
| meta-clang | `731488911f55ebfe746068512b426351192f82f2` |
| meta-intel | `6fc37057c7f0293a2345e303588901889df8b937` |
| meta-lmp | `ccb3ffdc030dfce078eb2bbf7025dd07ecfab499` |
| meta-openembedded | `2db6aece32c7f8ebf6015b468e1b4e21de072e3b` |
| meta-raspberrypi | `5240b5c200e594b494a7f1a8f9d81e7c09bc8939` |
| meta-security | `bc865c5276c2ab4031229916e8d7c20148dfbac3` |
| meta-updater | `b275153c9c8ea09e27d41db9f2faba3ebf92d2c2` |
| meta-virtualization | `d75faad37ae3cbbfe31dffaa6432553fc5450838` |
| meta-yocto | `9bb6e6e8b016a0c9dfe290369a6ed91ef4020535` |
| lmp-tools | `068c4566306efbca6cc8749c07decc4a8e9a2625` |

## Results

| Distro | Machine | Build | Duration | Sstate match | Tasks run |
|---|---|---|---|---|---|
| lmp | qemuarm64-secureboot | PASS | 20m | 95% (524 local + 40 mirror of 591; 2549 current) | 97 of 6657 |
| lmp | generic-arm64 | PASS | 29m | 94% (253 local + 398 mirror of 689; 2765 current) | 116 of 7297 |
| lmp | intel-corei7-64 | PASS | 29m | 94% (250 local + 415 mirror of 701; 2824 current) | 113 of 7440 |
| lmp-wayland | intel-corei7-64 | PASS | 23m | 98% (290 local + 508 mirror of 813; 3309 current) | 81 of 8757 |
| lmp-xwayland | intel-corei7-64 | PASS | 23m | 96% (277 local + 576 mirror of 880; 3586 current) | 103 of 9429 |
| lmp | raspberrypi4-64 | PASS | 21m | 94% (229 local + 360 mirror of 622; 2504 current) | 98 of 6569 |
| lmp | raspberrypi5 | PASS | 22m | 94% (229 local + 360 mirror of 622; 2504 current) | 98 of 6569 |
| lmp | beaglebone-yocto | PASS | 21m | 95% (227 local + 350 mirror of 604; 2458 current) | 87 of 6474 |

Sstate match is the bitbake "Sstate summary": tasks restored from the local sstate cache or the mirror, over the tasks wanted; "current" counts the tasks already up to date in the build directory. Tasks run is from the bitbake "Tasks Summary": the tasks that ran, over the tasks attempted.

Total duration: 3h 09m (2026-12-11 13:37 to 16:47 -03).
