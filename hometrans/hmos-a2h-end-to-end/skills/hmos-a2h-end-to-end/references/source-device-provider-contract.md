# Source Device Provider Contract

Contract version: `source-device-provider-v1`

## Scope and maturity

Source-side runtime evidence is collected through an ecosystem adapter with the
fixed lifecycle:

```text
allocate(profile)
  -> install(artifact)
  -> reset(reset_policy, fixture)
  -> launch(app_id, args, env)
  -> observe(options)
  -> act(action) / replay(actions, baseline)
  -> teardown()
```

The iOS adapter includes validator and promotion machinery that has been
implemented and offline-tested only. Its conservative three-part status is:

```text
VALIDATOR_PROMOTION_MACHINERY_IMPLEMENTED_OFFLINE_TESTED_ONLY
GENUINE_APPLE_SMOKE_NOT_VERIFIED
PROVIDER_NOT_PROMOTED
```

Enforcement is fail-closed: absent a valid, durable smoke ledger generated on
genuine Apple hardware and accepted by the validator, the provider remains
unpromoted and real operations are blocked. A configured ledger path, a mocked
response, an offline test PASS, or a captured transcript never promotes that
status. Until genuine-Apple smoke verification succeeds, do not claim I2H ready,
production ready, fully headless, or a functioning remote worker. `windowless`
means the workflow does not depend on a visible `Simulator.app` window; it does
not claim macOS can run Simulator without a logged-in GUI/WindowServer context.

## Controller/worker boundary

The controller may run on Windows. Xcode and Simulator operations belong on a
remote genuine-Apple macOS host. The worker design may use:

- `xcrun simctl` for inventory, boot/status, install/uninstall,
  launch/terminate, leased reset/erase, and screenshot;
- `xcodebuild`, XCTest, and XCUITest for build and source behavior evidence;
- Appium XCUITest Driver and WebDriverAgent for accessibility/actions;
- optional `idb` fallback, which cannot replace required screenshot, raw tree,
  trace, or provenance evidence.

Host, user, SSH executable/keys/config, worker root/executable, runtime/device
profile, bundle paths, service ports, and tunnel ports are mandatory runtime or
private configuration. The repository must not contain real infrastructure
values, credentials, fixed UDIDs, or production paths/ports. Structured request
payloads travel on stdin rather than argv. Public results and errors must redact
credentials, private profile values, raw stderr/stdout, lease IDs, and UDIDs.

Appium, WDA, and optional idb bind only to macOS loopback. Controller access, if
explicitly authorized later, uses loopback SSH forwarding; no service may bind
`0.0.0.0` or a public/LAN address.

## Inventory, lease, and lock safety

Inventory is fail-closed: zero or ambiguous matches do not allocate. Each
Simulator is owned by an atomic lease/lock keyed by its UDID. The worker must
persist lease identity, owner, expiry, worker identity, and recovery status.

Every state-changing or destructive operation, including install, boot,
shutdown, terminate, uninstall, launch, erase, action, replay, and release, is
worker-mediated and bound to the active `lease_id + UDID + lock_generation +
lease_expiry`. The validation and mutation are one worker transaction; a
separate controller-side `assert_lease` followed by mutation is forbidden due to
TOCTOU. The worker response must prove the same lease continuity, atomic
validation, generation, expiry, and explicit PASS. Release additionally proves
the lock is released. The controller must not execute raw `xcrun`, `simctl`,
`xcodebuild`, Appium, WDA, or idb locally. Missing, ambiguous, expired, stale, or
mismatched leases fail closed. Teardown failures retain local recovery state and
produce only a sanitized recovery reference rather than pretending release
succeeded.

## Observation and Behavior/Task IR

`observe()` returns and retains:

- screenshot path under the configured worker evidence root and SHA-256;
- nonempty raw XCUI/Appium accessibility tree;
- normalized Behavior/Task IR tree without erasing source provenance;
- positive viewport dimensions and enumerated orientation;
- fixture fingerprint;
- visible and actionable normalized nodes;
- active lease continuity evidence;
- worker, genuine-Apple hardware attestation, macOS, Xcode, Simulator runtime,
  XCTest/XCUITest, Appium XCUITest Driver, WDA, and optional idb versions.

Source selectors are evidence only. iOS accessibility IDs and XCUI queries must
not be copied into Hypium selectors. The Harmony shell independently binds
CID/testTag and replays the ecosystem-neutral action/outcome contract.

## Genuine-Apple smoke gate

The validator may upgrade capability only after a user explicitly requests a
real smoke and the ledger proves, under one coherent worker/lease provenance:

1. genuine-Apple hardware and macOS/Xcode/runtime inventory;
2. atomic UDID lease and Simulator boot/readiness;
3. `xcodebuild` build of a fixture/pilot app and XCUITest runner;
4. install and launch;
5. screenshot plus raw and normalized tree;
6. at least one real action with an observable state/data outcome;
7. fixture reset and deterministic replay;
8. teardown and verified lock release;
9. hashes, timestamps, tool versions, controller/provider revision, and
   sanitized/private evidence separation.

The validator rejects missing stages, malformed hashes, contradictory lease
identity, non-loopback services, non-Apple provenance, expired evidence, and
provider/worker revision mismatch. The validator and promotion machinery are
implemented and offline-tested only; no genuine-Apple smoke has been verified,
and the provider is not promoted. All incomplete or unverified enforcement
states fail closed. Offline mocked tests verify machinery and safety properties,
not genuine-Apple runtime readiness.
