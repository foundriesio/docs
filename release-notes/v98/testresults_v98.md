- [Test Results for LmP v98 Release](#test-results-for-lmp-v98-release)
  - [Unit Tests](#unit-tests)
  - [Component-Specific Tests](#component-specific-tests)
    - [aktualizr-lite Test Results](#aktualizr-lite-test-results)
  - [Integration Tests](#integration-tests)
  - [No-GPLv3 Build](#no-gplv3-build)

# Test Results for LmP v98 Release
This document provides a summary of the test results for the LmP v98 release.

## Unit Tests

_No unit tests were conducted for this release._

## Component-Specific Tests

### aktualizr-lite Test Results
aktualizr-lite has not changed since v97: LmP v98 ships the same revision ([`2362e88f`](https://github.com/foundriesio/aktualizr-lite/commit/2362e88f8b105b32cf871505082bdf3ed242009c), `v97.0.0`), so its test results are the ones published for v97 in the [Aktualizr-lite Testing Plan](../v97/aklite_testresult_v97.md).

## Integration Tests

Integration tests were run on QEMU virtual machines of three machines. `intel-corei7-64` was built with `linux-lmp-rt`, to cover the PREEMPT_RT kernel; the other two machines run `linux-lmp`.

| Scenario | generic-arm64 | intel-corei7-64 (linux-lmp-rt) | qemuarm64-secureboot |
|---|---|---|---|
| OTA-01: end-to-end OTA from the previous build | PASS | PASS | PASS |
| REG-01: device registration | PASS | PASS | PASS |
| REG-02: registration with keys in an HSM | N/A | N/A | PASS |
| RT-01: the device boots the PREEMPT_RT kernel of its image | N/A | PASS | N/A |
| SEC-01: UEFI Secure Boot provisioning | N/A | PASS | N/A |
| TEE-01: OP-TEE regression suite (xtest) | N/A | N/A | PASS |
| TPM-01: TPM token keys keep their own handles after a key pair replacement | N/A | PASS | N/A |

## No-GPLv3 Build

Every CI machine of the release was built with `DISABLE_GPLV3` enabled. See the [No-GPLv3 Build Test Results](nogplv3_testresult_v98.md).
