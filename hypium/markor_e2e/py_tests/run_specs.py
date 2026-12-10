"""Markor A2H — Hypium test runner entry point.

This file is what the Hypium interpreter discovers. It bootstraps the
MarkorDriver (Phase 3 injects the real ArkUI driver) and runs every
`spec*_test.py` suite. Per-test cleanup is enforced via `cleanup.per_test_teardown`.

Phase 1 is DEVICE-FREE — running this without Phase 3 wiring raises
NotImplementedError from MarkorDriver, which is the expected signal that the
public self-test contract exists and is awaiting implementation.
"""
import hashlib
import inspect
import json
import os
import sys
import time
import traceback

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
PACKAGE_ROOT = os.path.dirname(THIS_DIR)
TOP_ROOT = os.path.dirname(PACKAGE_ROOT)
TMP_HYPIUM_DIR = os.path.join(THIS_DIR, "tmp_hypium")
os.makedirs(TMP_HYPIUM_DIR, exist_ok=True)

# Make sibling modules importable when Hypium runs this file directly.
for _path in (TOP_ROOT, PACKAGE_ROOT, THIS_DIR):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import labels  # noqa: E402  (ensures module loads + provides debugging aid)
from helpers import (  # noqa: E402
    FakeOracleError,
    InfrastructureError,
    LocatorOrSyncError,
    MarkorDriver,
    ShellContractError,
)
import cleanup  # noqa: E402
from common import result_protocol  # noqa: E402


def _progress(message: str) -> None:
    os.write(1, (f"runner_progress {message}\n").encode("utf-8", errors="replace"))


def _app_hash() -> str:
    hap_path = os.environ.get("MARKOR_HAP", "").strip()
    if not hap_path:
        return ""
    try:
        digest = hashlib.sha256()
        with open(hap_path, "rb") as hap_file:
            for chunk in iter(lambda: hap_file.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()
    except OSError:
        return ""


def _finalize_sidecar(writer, *, run_status: str) -> None:
    writer.finalize(run_status=run_status)
    writer.payload["app_hash"] = _app_hash()
    writer._write()


# Phase 3 wiring: import the concrete Hypium-backed driver and register it.
# Wrapped in try/except so static imports (without the Hypium venv) still work.
_DRIVER_FACTORY = None
try:  # noqa: E402
    import markor_driver_impl  # noqa: E402
    _DRIVER_FACTORY = markor_driver_impl.make_driver
except Exception as _wiring_err:  # pragma: no cover
    _WIRING_ERROR = _wiring_err
else:
    _WIRING_ERROR = None


def set_driver_factory(factory):
    global _DRIVER_FACTORY
    _DRIVER_FACTORY = factory


def _make_driver() -> MarkorDriver:
    if _DRIVER_FACTORY is None:
        raise NotImplementedError(
            "MarkorDriver factory not registered. Phase 3 must call "
            "run_specs.set_driver_factory(...) with a callable returning a "
            "fully-wired MarkorDriver before running the spec suites. "
            f"Wiring error: {_WIRING_ERROR!r}"
        )
    return _DRIVER_FACTORY()


def _canonical_method(module_name: str, spec_id: str, test_name: str) -> str:
    return result_protocol.canonical_method(module_name, spec_id, test_name)



def _point_result(module_name: str, test_name: str, spec_id: str, status: str, *, error: str = "", duration_ms: int | None = None, cid_value: str = "") -> dict:
    return {
        "module": module_name,
        "test": test_name,
        "cid": cid_value or test_name,
        "spec_id": spec_id,
        "method": _canonical_method(module_name, spec_id, test_name),
        "status": status,
        "error": error,
        "duration_ms": duration_ms,
    }



def _infrastructure_result(
    module_name: str,
    test_name: str,
    exc: Exception,
    *,
    spec_id: str | None = None,
) -> dict:
    return _point_result(
        module_name,
        test_name,
        module_name if spec_id is None else spec_id,
        "INFRASTRUCTURE_FAILURE",
        error=f"{type(exc).__name__}: {exc}\n{traceback.format_exc()}",
    )



def _suite_targets(module_name: str, selected_names: list[str], module) -> list[dict]:
    functions = {
        name: fn
        for name, fn in inspect.getmembers(module, inspect.isfunction)
        if name.startswith("test_") and fn.__module__ == module.__name__
    }
    # TEST_TARGETS is both the selected set and canonical point order. Fall
    # back to stable name order only for legacy wrappers without TEST_TARGETS.
    names = selected_names or sorted(functions)
    test_functions = []
    for name in names:
        fn = functions.get(name)
        if fn is None:
            continue
        # Markor TEST_TARGETS use an empty class component.
        spec_id = getattr(fn, "_spec_id", "")
        test_functions.append({
            "name": name,
            "fn": fn,
            "spec_id": spec_id,
            "cid": getattr(fn, "_cid", name),
            "method": _canonical_method(module_name, spec_id, name),
        })
    return test_functions



def _sidecar_for_suite(module_name: str, test_functions: list[dict]) -> result_protocol.SidecarWriter:
    return result_protocol.SidecarWriter([
        {
            "module": module_name,
            "targets": [
                {
                    "module": module_name,
                    "class": str(entry.get("spec_id") or ""),
                    "test": entry["name"],
                }
                for entry in test_functions
            ],
        }
    ])



def run_single_case(module_name: str, test_name: str,
                    driver: "MarkorDriver | None" = None) -> dict:
    """Per-case runner used by the round scheduler.

    Returns a durable result dict for one test invocation. If `driver` is
    provided (R1 contract — shared suite-level driver), it is reused; otherwise
    a fresh driver is constructed (the legacy per-case path). The default
    fixture is seeded and per-test teardown runs even on failure.
    """
    import importlib
    try:
        module = importlib.import_module(module_name)
        fn = getattr(module, test_name, None)
        owns_driver = driver is None
        if owns_driver:
            driver = _make_driver()
    except Exception as exc:
        return _infrastructure_result(module_name, test_name, exc)
    if fn is None or not callable(fn):
        return _point_result(
            module_name,
            test_name,
            "",
            "INFRASTRUCTURE_FAILURE",
            error="runner target was not found",
        )
    cid_value = getattr(fn, "_cid", test_name)
    spec_id = getattr(fn, "_spec_id", "")
    try:
        if module_name == "spec01_startup_nav_test":
            cleanup.prepare_test(driver, require_public_fixture=False)
        else:
            cleanup.prepare_test(driver)
    except ShellContractError as e:
        return _point_result(module_name, test_name, spec_id, "SHELL_CONTRACT_BROKEN", error=str(e), cid_value=cid_value)
    except InfrastructureError as e:
        return _point_result(module_name, test_name, spec_id, "INFRASTRUCTURE_FAILURE", error=str(e), cid_value=cid_value)
    except LocatorOrSyncError as e:
        return _point_result(module_name, test_name, spec_id, "LOCATOR_OR_SYNC_FAILURE", error=str(e), cid_value=cid_value)
    except Exception as exc:
        return _infrastructure_result(
            module_name,
            test_name,
            exc,
            spec_id=spec_id,
        ) | {"cid": cid_value}
    start = time.time()
    try:
        fn(driver)
        return _point_result(
            module_name,
            test_name,
            spec_id,
            "PASS",
            duration_ms=int((time.time() - start) * 1000),
            cid_value=cid_value,
        )
    except FakeOracleError as e:
        return _point_result(
            module_name,
            test_name,
            spec_id,
            "ORACLE_NOT_RECONSTRUCTABLE",
            error=str(e),
            duration_ms=int((time.time() - start) * 1000),
            cid_value=cid_value,
        )
    except LocatorOrSyncError as e:
        return _point_result(
            module_name,
            test_name,
            spec_id,
            "LOCATOR_OR_SYNC_FAILURE",
            error=str(e),
            duration_ms=int((time.time() - start) * 1000),
            cid_value=cid_value,
        )
    except ShellContractError as e:
        return _point_result(
            module_name,
            test_name,
            spec_id,
            "SHELL_CONTRACT_BROKEN",
            error=str(e),
            duration_ms=int((time.time() - start) * 1000),
            cid_value=cid_value,
        )
    except InfrastructureError as e:
        return _point_result(
            module_name,
            test_name,
            spec_id,
            "INFRASTRUCTURE_FAILURE",
            error=str(e),
            duration_ms=int((time.time() - start) * 1000),
            cid_value=cid_value,
        )
    except NotImplementedError as e:
        return _point_result(
            module_name,
            test_name,
            spec_id,
            "INFRASTRUCTURE_FAILURE",
            error=str(e),
            duration_ms=int((time.time() - start) * 1000),
            cid_value=cid_value,
        )
    except AssertionError as e:
        return _point_result(
            module_name,
            test_name,
            spec_id,
            "IMPLEMENTATION_FAILURE",
            error=str(e),
            duration_ms=int((time.time() - start) * 1000),
            cid_value=cid_value,
        )
    except Exception as e:  # pragma: no cover
        return _point_result(
            module_name,
            test_name,
            spec_id,
            "INFRASTRUCTURE_FAILURE",
            error=f"{type(e).__name__}: {e}\n{traceback.format_exc()}",
            duration_ms=int((time.time() - start) * 1000),
            cid_value=cid_value,
        )


def run_suite(module_name: str) -> dict:
    """Discover every `test_*` function in a spec module and run it.

    Returns a summary dict consumed by coverage_matrix.json updates.
    """
    import importlib
    sidecar_writer = result_protocol.SidecarWriter([])
    try:
        module = importlib.import_module(module_name)
        selected_targets = getattr(module, "TEST_TARGETS", None)
        selected_names = []
        if selected_targets:
            for target in selected_targets:
                if isinstance(target, str):
                    selected_names.append(target)
                elif isinstance(target, (list, tuple)) and len(target) >= 3:
                    selected_names.append(target[2])
                elif isinstance(target, (list, tuple)) and len(target) >= 1:
                    selected_names.append(target[-1])
    except Exception as exc:
        result = _infrastructure_result(module_name, "<module_import>", exc)
        sidecar_writer = result_protocol.SidecarWriter([
            {
                "module": module_name,
                "targets": [{"module": module_name, "class": module_name, "test": "<module_import>"}],
            }
        ])
        sidecar_writer.record_result(result["method"], result["status"], duration_ms=None, error=result["error"])
        _finalize_sidecar(sidecar_writer, run_status=result["status"])
        return {
            "module": module_name,
            "results": [result],
        }
    try:
        test_functions = _suite_targets(module_name, selected_names, module)
        if not test_functions:
            raise RuntimeError("wrapper selected zero tests")
        sidecar_writer = _sidecar_for_suite(module_name, test_functions)
    except Exception as exc:
        result = _infrastructure_result(module_name, "<discovery>", exc)
        sidecar_writer = result_protocol.SidecarWriter([
            {
                "module": module_name,
                "targets": [{"module": module_name, "class": module_name, "test": "<discovery>"}],
            }
        ])
        sidecar_writer.record_result(result["method"], result["status"], duration_ms=None, error=result["error"])
        _finalize_sidecar(sidecar_writer, run_status=result["status"])
        return {
            "module": module_name,
            "results": [result],
        }
    results = []
    _progress(f"{module_name}:make_driver:start")
    try:
        driver = _make_driver()
    except Exception as exc:
        result = _infrastructure_result(module_name, "<driver_init>", exc)
        sidecar_writer = result_protocol.SidecarWriter([
            {
                "module": module_name,
                "targets": [{"module": module_name, "class": module_name, "test": "<driver_init>"}],
            }
        ])
        sidecar_writer.record_result(result["method"], result["status"], duration_ms=None, error=result["error"])
        _finalize_sidecar(sidecar_writer, run_status=result["status"])
        return {
            "module": module_name,
            "results": [result],
        }
    _progress(f"{module_name}:make_driver:done")
    common_blocker = ""
    for entry in test_functions:
        name = entry["name"]
        fn = entry["fn"]
        cid = entry["cid"]
        spec_id = entry["spec_id"]
        _progress(f"{module_name}.{name}:start")
        start = time.time()
        if common_blocker:
            result = _point_result(
                module_name,
                name,
                spec_id,
                result_protocol.NOT_REACHED,
                error=f"common startup blocker: {common_blocker}",
                duration_ms=0,
                cid_value=cid,
            )
            results.append(result)
            sidecar_writer.record_result(
                result["method"], result["status"], duration_ms=0,
                error=result["error"],
            )
            continue
        try:
            if module_name == "spec01_startup_nav_test":
                cleanup.prepare_test(driver, require_public_fixture=False)
            else:
                cleanup.prepare_test(driver)
            fn(driver)
            result = _point_result(
                module_name,
                name,
                spec_id,
                "PASS",
                duration_ms=int((time.time() - start) * 1000),
                cid_value=cid,
            )
        except FakeOracleError as e:
            result = _point_result(
                module_name,
                name,
                spec_id,
                "ORACLE_NOT_RECONSTRUCTABLE",
                error=str(e),
                duration_ms=int((time.time() - start) * 1000),
                cid_value=cid,
            )
        except LocatorOrSyncError as e:
            result = _point_result(
                module_name,
                name,
                spec_id,
                "LOCATOR_OR_SYNC_FAILURE",
                error=str(e),
                duration_ms=int((time.time() - start) * 1000),
                cid_value=cid,
            )
        except ShellContractError as e:
            result = _point_result(
                module_name,
                name,
                spec_id,
                "SHELL_CONTRACT_BROKEN",
                error=str(e),
                duration_ms=int((time.time() - start) * 1000),
                cid_value=cid,
            )
        except InfrastructureError as e:
            result = _point_result(
                module_name,
                name,
                spec_id,
                "INFRASTRUCTURE_FAILURE",
                error=str(e),
                duration_ms=int((time.time() - start) * 1000),
                cid_value=cid,
            )
        except NotImplementedError as e:
            result = _point_result(
                module_name,
                name,
                spec_id,
                "INFRASTRUCTURE_FAILURE",
                error=str(e),
                duration_ms=int((time.time() - start) * 1000),
                cid_value=cid,
            )
        except AssertionError as e:
            result = _point_result(
                module_name,
                name,
                spec_id,
                "IMPLEMENTATION_FAILURE",
                error=str(e),
                duration_ms=int((time.time() - start) * 1000),
                cid_value=cid,
            )
        except Exception as e:  # pragma: no cover
            result = _point_result(
                module_name,
                name,
                spec_id,
                "INFRASTRUCTURE_FAILURE",
                error=f"{type(e).__name__}: {e}\n{traceback.format_exc()}",
                duration_ms=int((time.time() - start) * 1000),
                cid_value=cid,
            )
        if (
            result["status"] == result_protocol.IMPLEMENTATION_FAILURE
            and "process terminated before the required public UI appeared" in result.get("error", "")
        ):
            common_blocker = result["error"]
        results.append(result)
        sidecar_writer.record_result(
            result["method"],
            result["status"],
            duration_ms=result.get("duration_ms"),
            error=result.get("error", ""),
        )
        os.write(
            1,
            (
                f"test_result {result['method']} "
                f"{result.get('status', '<unknown>')} "
                f"{result.get('duration_ms', 0) or 0}ms\n"
            ).encode("utf-8", errors="replace"),
        )
    run_status = result_protocol.aggregate_run_status(results, complete=True)
    _finalize_sidecar(sidecar_writer, run_status=run_status)
    return {"module": module_name, "results": results}


def cid(cid_value):
    """Decorator tagging a test with its CID + spec_id for coverage tracking."""
    def deco(fn):
        fn._cid = cid_value
        fn._spec_id = getattr(fn, "__module__", "")
        return fn
    return deco


SUITES = [
    "spec01_startup_nav_test",
    "spec02_notebook_browser_test",
    "spec03_new_file_dialog_test",
    "spec04_editor_core_test",
    "spec05_editor_format_toolbar_test",
    "spec06_todotxt_actions_test",
    "spec07_share_into_test",
    "spec08_settings_test",
    "spec09_more_actionbutton_test",
    "spec10_notebook_bulk_actions_test",
]


def run_all() -> list[dict]:
    return [run_suite(name) for name in SUITES]


def build_payload(suites: list[dict]) -> dict:
    flat_results = [result for suite in suites for result in suite.get("results", [])]
    run_status = result_protocol.aggregate_run_status(flat_results, complete=True)
    payload = result_protocol.build_payload(suites, complete=True, run_status=run_status)
    payload["app_hash"] = _app_hash()
    return payload


if __name__ == "__main__":  # pragma: no cover
    import argparse

    parser = argparse.ArgumentParser(description="Run Markor Hypium spec modules")
    parser.add_argument("specs", nargs="*", help="module names without optional _test suffix")
    args = parser.parse_args()
    if args.specs:
        modules = [name if name.endswith("_test") else name + "_test" for name in args.specs]
        suites = [run_suite(name) for name in modules]
    else:
        suites = run_all()
    payload = build_payload(suites)
    os.write(1, (json.dumps(payload, indent=2, default=str) + "\n").encode("utf-8"))
    os._exit(0 if payload.get("run_status") == result_protocol.PASS else 1)
