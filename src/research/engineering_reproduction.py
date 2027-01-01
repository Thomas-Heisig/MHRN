"""Source-tag-bound, noncanonical engineering reproduction preflight.

One optional, explicitly confirmed native engineering reproduction uses a
disposable released checkout and external scratch; its manifest is deliberately
not eligible for canonical scientific evidence.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any, Callable, cast
from uuid import uuid4

from src.ci_provenance import OPTIONAL_SKIP_JOB, REQUIRED_JOBS
from src.research.engineering_supervisor import supervise_cpu_child

REPOSITORY = "Thomas-Heisig/MHRN"
REMOTE = f"https://github.com/{REPOSITORY}.git"
TAG = "v0.6.0-alpha.9"
# Immutable observed publication identity; a moved tag or substituted receipt
# must be reviewed as a new release, not silently trusted by this adapter.
RELEASE_COMMIT = "cd2f242636b85256c2de35467c7a684fa70f7309"
SOURCE_FREEZE = "cfa75d5150309a6ddc82463ab3d9275d1241f11e"
TREE_DIGEST = "b675c18d706e3c19efaa1b75ac9bf8df746dc35d6d0443acae873b2c366f3262"
MAIN_CI_RUN = 52749540271
DEVELOP_CI_RUN = 52743454679
REFRESH_RUN = 52745612768
SCOPE = "ENGINEERING_REPRODUCTION_NOT_EVIDENCE"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def as_object(value: object, message: str = "Expected JSON object") -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(message)
    return cast(dict[str, Any], value)


def as_text(value: object, message: str) -> str:
    if not isinstance(value, str):
        raise ValueError(message)
    return value


def read_json(path: Path) -> dict[str, Any]:
    value: object = json.loads(path.read_text(encoding="utf-8"))
    return as_object(value, "Expected a JSON record")


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", *args], cwd=root, text=True, timeout=30
    ).strip()


def gh_api(path: str) -> dict[str, Any]:
    require(path.startswith(f"/repos/{REPOSITORY}/"), "Unexpected GitHub repository")
    value: object = json.loads(
        subprocess.check_output(
            ["gh", "api", "--method", "GET", path], text=True, timeout=45
        )
    )
    return as_object(value, "Unexpected GitHub response")


def check_published_release(
    release: dict[str, Any], commit: str, ref_listing: str
) -> None:
    """Compare actual public release metadata and peeled trusted remote tag."""
    require(re.fullmatch(r"[0-9a-f]{40}", commit) is not None, "Invalid release commit")
    require(
        release.get("tag_name") == TAG
        and release.get("draft") is False
        and isinstance(release.get("published_at"), str)
        and bool(release["published_at"]),
        "Actual published Alpha.9 GitHub release required",
    )
    require(
        release.get("html_url")
        == f"https://github.com/{REPOSITORY}/releases/tag/{TAG}",
        "Unexpected release repository/identity",
    )
    tags: dict[str, str] = {}
    for line in ref_listing.splitlines():
        fields = line.split()
        require(len(fields) == 2 and fields[1] not in tags, "Ambiguous remote tag")
        tags[fields[1]] = fields[0]
    ref = f"refs/tags/{TAG}"
    require(
        ref in tags and set(tags) <= {ref, ref + "^{}"}, "Remote release tag not found"
    )
    require(
        tags.get(ref + "^{}", tags[ref]) == commit,
        "Remote release tag and checkout differ",
    )


def check_actual_git_ref(commit: str) -> None:
    result = gh_api(f"/repos/{REPOSITORY}/git/ref/tags/{TAG}")
    require(result.get("ref") == f"refs/tags/{TAG}", "Unexpected GitHub ref")
    target = as_object(result.get("object"), "Invalid GitHub tag object")
    seen: set[str] = set()
    for _ in range(4):
        oid = as_text(target.get("sha"), "Invalid GitHub tag object")
        require(
            re.fullmatch(r"[0-9a-f]{40}", oid) is not None, "Invalid GitHub tag object"
        )
        require(oid not in seen, "Cyclic GitHub tag object")
        seen.add(oid)
        if target.get("type") == "commit":
            require(
                oid == commit, "Actual GitHub release ref differs from local checkout"
            )
            return
        require(target.get("type") == "tag", "Release ref does not identify a commit")
        tag = gh_api(f"/repos/{REPOSITORY}/git/tags/{oid}")
        require(tag.get("sha") == oid, "GitHub annotated tag identity mismatch")
        target = as_object(tag.get("object"), "Invalid GitHub tag object")
    raise ValueError("Too many annotated tag indirections")


def verify_published_scoped_receipts(
    get_json: Callable[[str], dict[str, Any]],
) -> dict[str, Any]:
    """Independently verify the exact published Main and scientific-refresh jobs."""
    base = f"/repos/{REPOSITORY}"
    proofs: dict[str, Any] = {}
    contracts = (
        (
            "main_ci",
            MAIN_CI_RUN,
            RELEASE_COMMIT,
            "main",
            "push",
            "Continuous Integration",
            "ci.yml",
            REQUIRED_JOBS,
            OPTIONAL_SKIP_JOB,
        ),
        (
            "verification_refresh",
            REFRESH_RUN,
            SOURCE_FREEZE,
            "develop",
            "workflow_dispatch",
            "Verification Refresh",
            "verification-refresh.yml",
            frozenset({"resolve", "refresh"}),
            None,
        ),
    )
    for (
        key,
        run_id,
        commit,
        branch,
        event,
        name,
        workflow_file,
        required_jobs,
        optional_skip,
    ) in contracts:
        run_path = f"{base}/actions/runs/{run_id}"
        run = get_json(run_path)
        workflow_path = f".github/workflows/{workflow_file}"
        workflow = get_json(f"{base}/actions/workflows/{workflow_file}")
        require(
            run.get("id") == run_id
            and run.get("head_sha") == commit
            and run.get("head_branch") == branch
            and run.get("event") == event
            and run.get("name") == name
            and run.get("path") == workflow_path
            and run.get("workflow_id") == workflow.get("id")
            and workflow.get("name") == name
            and workflow.get("path") == workflow_path
            and as_object(run.get("repository")).get("full_name") == REPOSITORY
            and as_object(run.get("head_repository")).get("full_name") == REPOSITORY
            and run.get("status") == "completed"
            and run.get("conclusion") == "success"
            and type(run.get("run_attempt")) is int
            and run["run_attempt"] > 0,
            f"Actual {key} GitHub run does not match exact scoped release",
        )
        attempt = run["run_attempt"]
        listing = get_json(f"{run_path}/attempts/{attempt}/jobs?per_page=100&page=1")
        raw = listing.get("jobs")
        if not isinstance(raw, list):
            raise ValueError(f"{key} job listing unavailable")
        jobs = [as_object(item) for item in cast(list[object], raw)]
        require(
            len(jobs) == listing.get("total_count") and bool(jobs),
            "Incomplete actual GitHub job listing",
        )
        seen: set[str] = set()
        job_ids: set[int] = set()
        validated: list[dict[str, Any]] = []
        for job in jobs:
            job_name = as_text(job.get("name"), "Missing GitHub job name")
            ident = job.get("id")
            require(
                type(ident) is int
                and ident > 0
                and ident not in job_ids
                and job_name not in seen
                and job.get("run_id") == run_id
                and job.get("run_attempt") == attempt
                and job.get("head_sha") == commit
                and job.get("status") == "completed"
                and (
                    job.get("conclusion") == "success"
                    or (
                        job_name == optional_skip and job.get("conclusion") == "skipped"
                    )
                ),
                f"Actual {key} job failed or mismatches verified source: {job_name}",
            )
            seen.add(job_name)
            job_ids.add(cast(int, ident))
            validated.append(
                {"name": job_name, "id": ident, "conclusion": job["conclusion"]}
            )
        require(required_jobs.issubset(seen), f"Actual {key} required jobs missing")
        require(
            get_json(run_path) == run, f"Actual {key} run changed while being checked"
        )
        proofs[key] = {
            "run_id": run_id,
            "head_sha": commit,
            "workflow": workflow_path,
            "run_attempt": attempt,
            "jobs": sorted(validated, key=lambda item: str(item["name"])),
        }
    return proofs


def check_pinned_source_proof(proof: dict[str, Any]) -> None:
    require(
        proof.get("source_commit") == SOURCE_FREEZE
        and proof.get("tree_digest") == TREE_DIGEST
        and proof.get("ci_run") == DEVELOP_CI_RUN
        and proof.get("refresh_run") == REFRESH_RUN
        and proof.get("gate_counts") == {"gate_a": 22, "gate_b": 24, "gate_c": 17}
        and proof.get("global_release_authorized") is False
        and proof.get("scope") == SCOPE,
        "Actual published Alpha.9 source-bound scoped proof does not match immutable release",
    )


def check_native_receipt(
    receipt: dict[str, Any], build_dir: Path, before_wheel_sha: str
) -> dict[str, Any]:
    expected = {
        "backport": "13.0.0+mhrn.cve2026137940.1",
        "advisory": "CVE-2026-137940",
        "python_abi": "cp313",
        "native_abi_version": "13.0.0",
        "official_source_sha256": "cdcd1ba258178f7356d74170c9a81ba4eab6a5d55748bc402a5a2a6fe6be3510",
        "upstream_commit": "f1d7ae17507a9131ee5f7599dd045a6ef4d40e08",
        "upstream_patch_sha256": "53975af1d4e10057ac91a745343b91dc259d60ce4ee101f68459c107fedce035",
        "native_rebuild_byte_identical": True,
        "wheel_rebuild_byte_identical": True,
        "official_release": False,
        "global_release_authorized": False,
        "actual_native_regression": "passed",
        "installed_wheel_and_record": "verified",
        "decision": "LOCAL_BACKPORT_VERIFIED_ONLY",
        "unmitigated_other_vulnerabilities": 0,
        "skipped_packages": 0,
    }
    require(
        all(receipt.get(key) == value for key, value in expected.items()),
        "Native calibration receipt failed exact checks",
    )
    name = as_text(receipt.get("wheel_name"), "Unexpected native wheel name/scope")
    require(
        re.fullmatch(
            r"pillow-13\.0\.0\+mhrn\.cve2026137940\.1-cp313-cp313-(?:win_amd64|linux_x86_64)\.whl",
            name,
        )
        is not None,
        "Unexpected native wheel name/scope",
    )
    wheel = build_dir / name
    require(
        wheel.is_file()
        and not wheel.is_symlink()
        and wheel.resolve().is_relative_to(build_dir),
        "Native wheel is absent or unsafe",
    )
    actual_sha = sha(wheel)
    require(
        actual_sha == before_wheel_sha == receipt.get("wheel_sha256"),
        "Independent calibration changed or failed to verify wheel",
    )
    require(
        re.fullmatch(r"[0-9a-f]{64}", str(receipt.get("patched_extension_sha256", "")))
        is not None,
        "Missing actual native-extension digest",
    )
    return {
        "wheel_sha256": actual_sha,
        "extension_sha256": receipt["patched_extension_sha256"],
        "wheel_name": name,
        "python_version": receipt["python_version"],
    }


# The actual gate code is imported only from the independently identified
# released checkout, never from this unmerged orchestration candidate.
GATE_CHILD = """
import json,sys,subprocess
from pathlib import Path
root=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(root))
from scripts.security.pillow_backport.check_release_profile import check
from src.dashboard.gate_status import GateStatusBuilder
from src.dashboard.verification import compute_source_tree_digest
from src.ci_provenance import valid_ci_receipt
from scripts.resolve_verification_ci import verify_completed_ci
check(root, True)
artifact=json.loads((root/'research/generated/verification/phase_b_gate_status.json').read_text(encoding='utf-8'))
freeze=artifact['source_freeze']; receipt=artifact['continuous_integration']; source=freeze['commit']
digest=compute_source_tree_digest(root)
if artifact.get('schema_version')!=2 or not digest or freeze['tested_tree_digest']!=digest or not valid_ci_receipt(receipt,source):
    raise ValueError('Stale source-bound CI receipt')
subprocess.run(['git','merge-base','--is-ancestor',source,'HEAD'],cwd=root,check=True,timeout=30)
status=GateStatusBuilder(repo_root=root).build()
scientific=status['scientific_gate']
if scientific['overall']!='passed' or status['ci_status']['status']!='passed':
    raise ValueError('Scientific gate A/B/C or source-bound CI not passed')
if any(not scientific[k]['items'] or any(item['status']!='passed' for item in scientific[k]['items']) for k in ('gate_a','gate_b','gate_c')):
    raise ValueError('One or more actual scientific gate items not passed')
def get_json(path):
    if not path.startswith('/repos/Thomas-Heisig/MHRN/'):
        raise ValueError('Unexpected API request')
    return json.loads(subprocess.check_output(['gh','api','--method','GET',path],text=True,timeout=45))
actual=verify_completed_ci(get_json,receipt['run_id'],source)
if actual!=receipt:
    raise ValueError('Actual GitHub completed CI differs from embedded receipt')
print(json.dumps({'source_commit':source,'tree_digest':digest,'ci_run':receipt['run_id'],
 'gate_counts':{k:len(scientific[k]['items']) for k in ('gate_a','gate_b','gate_c')},
 'actual_ci_receipt':actual,'refresh_run':artifact.get('verification_refresh',{}).get('run_id'),'global_release_authorized':False,'scope':'ENGINEERING_REPRODUCTION_NOT_EVIDENCE'}))
"""


RUNTIME_CHILD = """
import hashlib,sys,json
from pathlib import Path
from importlib.metadata import distribution
from urllib.parse import urlparse
from urllib.request import url2pathname
root=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(root))
from scripts.security.pillow_backport import calibrate
wheel=Path(sys.argv[2]).resolve(); expected=sys.argv[3]; extension_hash=sys.argv[4]
digest=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
if digest(wheel)!=expected: raise ValueError('Native wheel changed')
d=distribution('Pillow')
if d.version!=calibrate.LOCAL: raise ValueError('Pillow distribution changed')
location=Path(d.locate_file('')).resolve()
files=calibrate.read_wheel(wheel.read_bytes())
calibrate.verify_payload(location,files)
direct=json.loads(d.read_text('direct_url.json'))
url=urlparse(direct['url'])
if url.scheme!='file' or url.netloc or Path(url2pathname(url.path)).resolve()!=wheel or direct.get('archive_info',{}).get('hashes',{}).get('sha256')!=expected:
    raise ValueError('Installed native origin changed')
import PIL
from PIL import _imagingmath
ext=Path(_imagingmath.__file__).resolve()
if not ext.is_relative_to(location) or digest(ext)!=extension_hash or PIL.__version__!=calibrate.BASE:
    raise ValueError('Actual native extension changed')
print(json.dumps({'wheel_sha256':expected,'extension_sha256':extension_hash,'installed_payload':'verified','python_sha256':digest(Path(sys.executable))}))
"""


def recheck_runtime(
    checkout: Path, python: Path, build_dir: Path, native: dict[str, Any]
) -> dict[str, Any]:
    raw = subprocess.check_output(
        [
            str(python),
            "-I",
            "-B",
            "-c",
            RUNTIME_CHILD,
            str(checkout),
            str(build_dir / native["wheel_name"]),
            native["wheel_sha256"],
            native["extension_sha256"],
        ],
        cwd=checkout,
        text=True,
        timeout=60,
        env=_worker_environment(),
    )
    result = as_object(json.loads(raw), "Invalid runtime recheck result")
    require(
        result.get("installed_payload") == "verified"
        and result.get("wheel_sha256") == native["wheel_sha256"]
        and result.get("extension_sha256") == native["extension_sha256"]
        and result.get("python_sha256") == sha(python),
        "Actual worker runtime changed",
    )
    return result


def _clean(root: Path) -> str:
    require(
        git(root, "rev-parse", "--show-toplevel").replace("\\", "/").lower()
        == str(root).replace("\\", "/").lower(),
        "Released checkout must be its actual top-level root",
    )
    require(
        git(root, "rev-parse", "--abbrev-ref", "HEAD") == "HEAD",
        "Detached release checkout required",
    )
    require(
        not git(root, "status", "--porcelain", "--untracked-files=all"),
        "Released checkout is dirty",
    )
    return git(root, "rev-parse", "HEAD")


def _check_campaign_layout(
    checkout: Path, campaign: Path, python: Path, build_dir: Path
) -> None:
    require(
        campaign.is_dir()
        and campaign != campaign.parent
        and checkout == campaign / "release"
        and checkout.is_dir()
        and build_dir == campaign / "native-build"
        and build_dir.is_dir()
        and python.is_relative_to(campaign / "runtime")
        and python.is_file(),
        "Use dedicated campaign/release, campaign/native-build and campaign/runtime paths",
    )
    require(
        not (campaign / "release").is_symlink()
        and not (campaign / "native-build").is_symlink()
        and not (campaign / "runtime").is_symlink(),
        "Campaign resources cannot be symlinks",
    )


def preflight(
    checkout: Path, campaign: Path, python: Path, build_dir: Path
) -> dict[str, Any]:
    """Independently verify public release, actual source gates and native runtime."""
    checkout, campaign, python, build_dir = (
        p.resolve() for p in (checkout, campaign, python, build_dir)
    )
    _check_campaign_layout(checkout, campaign, python, build_dir)
    commit = _clean(checkout)
    require(
        commit == RELEASE_COMMIT,
        "Exact published Alpha.9 release commit required; moved tag forbidden",
    )
    release = gh_api(f"/repos/{REPOSITORY}/releases/tags/{TAG}")
    refs = git(
        checkout, "ls-remote", REMOTE, f"refs/tags/{TAG}", f"refs/tags/{TAG}^{{}}"
    )
    check_published_release(release, commit, refs)
    check_actual_git_ref(commit)
    actual_scoped_receipts = verify_published_scoped_receipts(gh_api)
    require(
        git(checkout, "rev-parse", f"refs/tags/{TAG}^{{commit}}") == commit,
        "Local release tag differs",
    )
    # Use the verified tag's own code to recompute source-bound gate evidence and
    # compare the embedded receipt against actual GitHub jobs, not caller JSON.
    raw = subprocess.check_output(
        [str(python), "-I", "-B", "-c", GATE_CHILD, str(checkout)],
        cwd=checkout,
        text=True,
        timeout=180,
    )
    proof = as_object(json.loads(raw), "Invalid released source gate proof")
    check_pinned_source_proof(proof)
    wheels = list(
        build_dir.glob("pillow-13.0.0+mhrn.cve2026137940.1-cp313-cp313-*.whl")
    )
    require(
        len(wheels) == 1 and wheels[0].is_file() and not wheels[0].is_symlink(),
        "Exactly one local native artifact required",
    )
    before = sha(wheels[0])
    receipt_path = build_dir / "local-audit-receipt.json"
    # Preserve the old receipt separately, never trust it as fresh proof.
    if receipt_path.exists():
        require(
            receipt_path.is_file() and not receipt_path.is_symlink(),
            "Unsafe previous receipt",
        )
        backup = build_dir / ("previous-audit-" + sha(receipt_path) + ".json")
        if not backup.exists():
            with backup.open("xb") as output:
                output.write(receipt_path.read_bytes())
        receipt_path.unlink()
    log = campaign / "native-preflight.log"
    # Exact released calibrator performs an independent native rebuild, actual
    # installed payload/RECORD, import/native result and unfiltered dependency audit.
    result = supervise_cpu_child(
        [
            str(python),
            "-I",
            "-B",
            str(checkout / "scripts/security/pillow_backport/calibrate.py"),
            "verify",
            "--output",
            str(build_dir),
        ],
        cwd=checkout,
        log_path=log,
        environment=_worker_environment(),
        timeout_seconds=900,
        max_rss_bytes=12 * 1024**3,
        min_free_ram_bytes=4 * 1024**3,
        min_free_disk_bytes=20 * 1024**3,
        cancelled=lambda: (campaign / "cancel").is_file(),
    )
    require(
        result["status"] == "completed" and receipt_path.is_file(),
        "Independent native runtime calibration did not succeed",
    )
    native = check_native_receipt(read_json(receipt_path), build_dir, before)
    loaded_runtime = recheck_runtime(checkout, python, build_dir, native)
    require(_clean(checkout) == commit, "Released checkout changed during preflight")
    check_published_release(
        gh_api(f"/repos/{REPOSITORY}/releases/tags/{TAG}"),
        commit,
        git(checkout, "ls-remote", REMOTE, f"refs/tags/{TAG}", f"refs/tags/{TAG}^{{}}"),
    )
    check_actual_git_ref(commit)
    require(
        verify_published_scoped_receipts(gh_api) == actual_scoped_receipts,
        "Scoped GitHub proof changed during calibration",
    )
    return {
        "scope": SCOPE,
        "release_tag": TAG,
        "release_commit": commit,
        "gate_proof": proof,
        "actual_scoped_release_receipts": actual_scoped_receipts,
        "native_runtime": native,
        "loaded_runtime": loaded_runtime,
        "runtime_receipt_sha256": sha(receipt_path),
        "supervisor": result,
        "scientific_evidence": False,
        "global_release_authorized": False,
        "status": "preflight_verified_no_execution_yet",
        "execution_authorized": False,
    }


PLAN_CHILD = """
import json,sys,hashlib
from pathlib import Path
root=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(root))
from src.dashboard.experiment_workflow import ExperimentWorkflowService
from src.research.protocol_registry import protocol_catalog,validate_operational_protocol
from src.research.cognition_governance import guard_cognition_launch
from src.research.connectome_governance import guard_connectome_launch
research=root/'research'
matches=[p for p in protocol_catalog(research) if p['id']==sys.argv[2]]
if len(matches)!=1: raise ValueError('Exactly one registered native protocol required')
p=matches[0]; q=p['research_question']; h=p['hypothesis']
guard_cognition_launch(research,q,p['id'])
guard_connectome_launch(research,q,h,p['id'])
seeds=ExperimentWorkflowService._parse_seeds(p['default_seed_expression'])
ticks=p.get('default_ticks') or 1000
prereg=validate_operational_protocol(research,question_id=q,hypothesis_id=h,protocol_id=p['id'],seed_count=len(seeds))
f=(research/p['preregistration']).resolve()
if not f.is_relative_to(research) or not f.is_file(): raise ValueError('Unsafe preregistration')
if p.get('execution_kind') in {'conceptual_audit','boundary_audit'}:
    raise ValueError('First engineering pilot requires a native functional protocol, not an audit')
if type(ticks) is not int or ticks<1 or ticks*len(seeds)>250000:
    raise ValueError('Registered pilot exceeds conservative resource envelope')
print(json.dumps({'protocol':p['id'],'question_id':q,'hypothesis_id':h,'seeds':list(seeds),'ticks':ticks,
 'tick_aware':p.get('tick_aware',False),'preregistration':p['preregistration'],
 'preregistration_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'original_design_mode':prereg.get('mode')}))
"""


RUN_CHILD = """
import json,sys
from pathlib import Path
root=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(root))
from src.dashboard.experiment_workflow import ExperimentWorkflowService
research=Path(sys.argv[2]).resolve()
if research.is_relative_to(root): raise ValueError('Canonical path forbidden')
plan=json.loads(Path(sys.argv[3]).read_text(encoding='utf-8'))['plan']
body={k:plan[k] for k in ('protocol','question_id','hypothesis_id','seeds','ticks','experiment_id')}
body.update({'title':'Noncanonical engineering reproduction','conditions':'Registered protocol conditions','notes':'Engineering-only reproduction; no scientific evidence.'})
result=ExperimentWorkflowService(research,ai_backend=None).run_science(body)
print(json.dumps(result,default=str))
"""


def _copy_frozen_tree(source: Path, destination: Path) -> None:
    """Copy only verified tracked input directories, no historical DATA/EVID."""
    paths = git(
        source,
        "ls-files",
        "-z",
        "--",
        "configs",
        "research/registry",
        "research/protocols",
        "research/preregistrations",
        "research/ethics",
    ).split("\0")
    for item in paths:
        if not item or item.startswith("research/registry/evidence/"):
            continue
        rel = Path(item)
        original = source / rel
        require(
            original.is_file()
            and not original.is_symlink()
            and original.resolve().is_relative_to(source),
            "Unsafe frozen input",
        )
        target = destination / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as writer:
            writer.write(original.read_bytes())
        require(sha(target) == sha(original), "Frozen input copy mismatch")


def _historical_lineage(checkout: Path, relative: str, protocol: str) -> dict[str, Any]:
    path = Path(relative)
    require(
        not path.is_absolute()
        and ".." not in path.parts
        and path.name == "manifest.json"
        and path.parts[:2] == ("research", "experiments"),
        "Specify exact historical manifest path, not embedded ID",
    )
    original = checkout / path
    require(
        original.is_file()
        and not original.is_symlink()
        and original.resolve().is_relative_to(checkout / "research/experiments"),
        "Historical manifest absent or unsafe",
    )
    require(
        git(checkout, "ls-files", "--", path.as_posix()) == path.as_posix(),
        "Historical manifest must be tracked",
    )
    record = read_json(original)
    simulation = record.get("simulation", {})
    recorded = (
        cast(dict[str, Any], simulation).get("protocol")
        if isinstance(simulation, dict)
        else None
    )
    if recorded is None and isinstance(record.get("results"), dict):
        recorded = as_object(record["results"]).get("protocol")
    require(
        recorded == protocol,
        "Historical manifest is not this exact registered protocol",
    )
    index = read_json(checkout / "research/archive/experiment_index.json")
    entries = as_object(index.get("experiments", {}))
    matches = [
        cast(dict[str, Any], item)
        for item in entries.values()
        if isinstance(item, dict)
        and cast(dict[str, Any], item).get("original_path")
        == path.parent.relative_to("research").as_posix()
    ]
    require(len(matches) <= 1, "Ambiguous historical archive path")
    archive = matches[0].get("manifest_sha256") if matches else None
    return {
        "original_path": path.as_posix(),
        "original_sha256": sha(original),
        "archived_recorded_sha256": archive,
        "embedded_experiment_id": record.get("experiment_id"),
        "original_status": record.get("experiment_status"),
        "relationship": "new engineering observation; immutable original",
    }


def _worker_environment() -> dict[str, str]:
    safe = {
        "PATH",
        "SYSTEMROOT",
        "WINDIR",
        "COMSPEC",
        "TEMP",
        "TMP",
        "PATHEXT",
        "LANG",
        "LC_ALL",
        "USERPROFILE",
        "HOME",
        "PROGRAMFILES",
        "PROGRAMFILES(X86)",
        "PROGRAMDATA",
        "LOCALAPPDATA",
        "APPDATA",
        "HOMEDRIVE",
        "HOMEPATH",
        "NUMBER_OF_PROCESSORS",
        "PROCESSOR_ARCHITECTURE",
    }
    return {k: v for k, v in os.environ.items() if k.upper() in safe}


def verify_native_artifacts(
    root: Path, native: dict[str, Any], plan: dict[str, Any]
) -> dict[str, str]:
    """Recompute all digest-bound native DATA bytes, not just filenames."""

    def permitted(relative: str) -> Path:
        p = Path(relative)
        require(
            not p.is_absolute() and ".." not in p.parts,
            "Unsafe observation artifact path",
        )
        f = root / p
        require(
            f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(root),
            "Missing or unsafe observation artifact",
        )
        return f

    artifacts = as_object(native.get("artifacts", {}), "Missing native artifact map")
    expected = [
        "DATA/runs_compact.json",
        "DATA/runs_index.json",
        "analysis/ai_packet.json",
        "analysis/ai_packet_digest.json",
    ]
    index = read_json(permitted("DATA/runs_index.json"))
    entries_raw = index.get("runs")
    if not isinstance(entries_raw, list):
        raise ValueError("Missing actual raw-run index records")
    entries = [as_object(item) for item in cast(list[object], entries_raw)]
    require(
        bool(entries) and index.get("run_count") == len(entries),
        "Missing actual raw-run index records",
    )
    require(
        set(e["seed"] for e in entries) == set(plan["seeds"]),
        "Observed seeds differ from preregistered pilot",
    )
    for entry in entries:
        relative = as_text(entry.get("path"), "Raw run path not text")
        path = permitted(relative)
        require(
            path.stat().st_size == entry["size_bytes"] and sha(path) == entry["sha256"],
            "Raw run size or SHA-256 mismatch",
        )
        expected.append(relative)
    if artifacts.get("gateway_state"):
        expected.append(
            as_text(artifacts["gateway_state"], "Gateway state path not text")
        )
    require(len(set(expected)) == len(expected), "Duplicate native DATA path")
    digest = hashlib.sha256()
    hashes: dict[str, str] = {}
    for relative in sorted(expected):
        path = permitted(relative)
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                digest.update(chunk)
        digest.update(b"\0")
        hashes[relative] = sha(path)
    require(
        digest.hexdigest() == native.get("provenance_digests", {}).get("data"),
        "Native DATA digest mismatch",
    )
    for relative in ("workflow.json", "report.md", "analysis/statistics.json"):
        hashes[relative] = sha(permitted(relative))
    contract = native.get("execution_contract", {})
    tick = contract.get("tick_validation", {})
    require(
        contract.get("protocol") == plan["protocol"]
        and contract.get("ticks_requested") == plan["ticks"]
        and tick.get("status")
        == ("SATISFIED" if plan["tick_aware"] else "NOT_APPLICABLE"),
        "Native protocol/tick contract mismatch",
    )
    return hashes


def run_one(
    checkout: Path,
    campaign: Path,
    python: Path,
    build_dir: Path,
    protocol: str,
    historical_path: str,
    *,
    confirm: bool = False,
) -> dict[str, Any]:
    """Independently verify and launch exactly one scoped CPU engineering observation."""
    require(
        confirm,
        "Explicit confirmation of exactly one noncanonical reproduction required",
    )
    checkout, campaign, python, build_dir = (
        p.resolve() for p in (checkout, campaign, python, build_dir)
    )
    # Exclusive one-campaign lock prevents two concurrent runs or reusing an output.
    _check_campaign_layout(checkout, campaign, python, build_dir)
    lock = campaign / "engineering-campaign.lock"
    with lock.open("x", encoding="utf-8") as writer:
        writer.write("One engineering reproduction only; never resume automatically.")
    proof = preflight(checkout, campaign, python, build_dir)
    require(
        proof.get("status") == "preflight_verified_no_execution_yet",
        "Fresh scoped preflight required",
    )
    output = campaign / "observation"
    output.mkdir(exist_ok=False)
    plan = json.loads(
        subprocess.check_output(
            [str(python), "-I", "-B", "-c", PLAN_CHILD, str(checkout), protocol],
            cwd=checkout,
            text=True,
            timeout=60,
            env=_worker_environment(),
        )
    )
    lineage = _historical_lineage(checkout, historical_path, protocol)
    plan["experiment_id"] = "EXP-ENG-" + uuid4().hex[:24]
    plan["lineage"] = lineage
    plan["scope"] = SCOPE
    plan["source_commit"] = proof["release_commit"]
    with (output / "plan.json").open("x", encoding="utf-8") as writer:
        json.dump({"plan": plan, "verification": proof}, writer, indent=2)
    _copy_frozen_tree(checkout, output)
    research = output / "research"
    fresh = research / "experiments" / plan["experiment_id"]
    # Recheck source, public tag and historical digest immediately before launch.
    require(
        _clean(checkout) == proof["release_commit"],
        "Released checkout changed before execution",
    )
    check_actual_git_ref(proof["release_commit"])
    require(
        verify_published_scoped_receipts(gh_api)
        == proof["actual_scoped_release_receipts"],
        "Scoped release CI proof changed",
    )
    require(
        _historical_lineage(checkout, historical_path, protocol) == lineage,
        "Historical record changed",
    )
    require(
        recheck_runtime(checkout, python, build_dir, proof["native_runtime"])
        == proof["loaded_runtime"],
        "Installed worker runtime changed before execution",
    )
    environment = _worker_environment()
    environment["MHRN_ISOLATED_EXPERIMENT"] = "1"
    environment["MHRN_SOURCE_FREEZE_COMMIT"] = proof["release_commit"]
    supervised: dict[str, Any]
    error = None
    try:
        supervised = supervise_cpu_child(
            [
                str(python),
                "-I",
                "-B",
                "-c",
                RUN_CHILD,
                str(checkout),
                str(research),
                str(output / "plan.json"),
            ],
            cwd=checkout,
            log_path=output / "worker.log",
            environment=environment,
            timeout_seconds=900,
            max_rss_bytes=12 * 1024**3,
            min_free_ram_bytes=4 * 1024**3,
            min_free_disk_bytes=20 * 1024**3,
            cancelled=lambda: (campaign / "cancel").is_file(),
        )
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        supervised = {"status": "failed", "reason": type(exc).__name__}
        error = str(exc)
    fresh.mkdir(parents=True, exist_ok=True)
    require(fresh.resolve().is_relative_to(output), "Unsafe child output")
    native_path = fresh / "manifest.json"
    native = None
    native_sha = None
    if native_path.is_file() and not native_path.is_symlink():
        native_sha = sha(native_path)
        try:
            native = read_json(native_path)
        except (ValueError, OSError) as exc:
            error = str(exc)
        native_path.rename(fresh / "native-observation-manifest.json")
    try:
        unchanged = (
            _clean(checkout) == proof["release_commit"]
            and _historical_lineage(checkout, historical_path, protocol) == lineage
        )
        check_actual_git_ref(proof["release_commit"])
        unchanged = (
            unchanged
            and verify_published_scoped_receipts(gh_api)
            == proof["actual_scoped_release_receipts"]
        )
        unchanged = (
            unchanged
            and recheck_runtime(checkout, python, build_dir, proof["native_runtime"])
            == proof["loaded_runtime"]
        )
    except (ValueError, OSError, subprocess.SubprocessError):
        unchanged = False
    actual_valid = bool(
        native
        and isinstance(native.get("validity"), dict)
        and isinstance(native.get("git"), dict)
        and native.get("experiment_status") == "completed"
        and native.get("validity", {}).get("valid") is True
        and native.get("experiment_id") == plan["experiment_id"]
        and native.get("git", {}).get("commit") == proof["release_commit"]
        and native.get("git", {}).get("dirty") is False
        and isinstance(native.get("artifacts"), dict)
        and native["artifacts"].get("data")
    )
    artifact_hashes: dict[str, str] = {}
    if native is not None and actual_valid:
        try:
            artifact_hashes = verify_native_artifacts(fresh, native, plan)
            provenance = native.get("provenance_digests", {})
            require(
                provenance.get("config")
                == sha(output / "configs/learning_experiment.yaml")
                and provenance.get("code")
                == sha(checkout / "src/research/experiment_suite.py")
                and provenance.get("prompt")
                == hashlib.sha256(b"NO_PROMPT").hexdigest(),
                "Actual released code/config/no-prompt provenance digest mismatch",
            )
        except (ValueError, OSError, KeyError, TypeError) as exc:
            error = str(exc)
            actual_valid = False
    completed = (
        supervised.get("status") == "completed"
        and actual_valid
        and unchanged
        and error is None
    )
    # Deliberately noncanonical status/validity: even if copied by mistake,
    # this wrapper does not claim canonical validity or satisfy EvidenceEngine.
    manifest = {
        "experiment_id": plan["experiment_id"],
        "experiment_status": "engineering_completed" if completed else "failed",
        "scope": SCOPE,
        "engineering_observation_valid": completed,
        "validity": {
            "valid": False,
            "reason": "Noncanonical engineering reproduction; not scientific evidence",
        },
        "scientific_evidence": False,
        "automatic_evidence_promotion": False,
        "human_review_required": True,
        "registered_design_mode": plan["original_design_mode"],
        "source_commit": proof["release_commit"],
        "lineage": lineage,
        "native_observation_sha256": native_sha,
        "native_artifact_sha256": artifact_hashes,
        "plan_sha256": sha(output / "plan.json"),
        "native_supervisor": supervised,
        "source_and_history_unchanged": unchanged,
        "worker_log_sha256": (
            sha(output / "worker.log") if (output / "worker.log").is_file() else None
        ),
        "error": error,
    }
    with native_path.open("x", encoding="utf-8") as writer:
        json.dump(manifest, writer, indent=2)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "campaign", "python", "build-dir"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument(
        "--run-one",
        action="store_true",
        help="Run exactly one verified registered engineering reproduction.",
    )
    parser.add_argument(
        "--confirm-one",
        action="store_true",
        help="Explicit noncanonical approval; not scientific evidence.",
    )
    parser.add_argument("--protocol")
    parser.add_argument("--historical-manifest")
    args = parser.parse_args()
    try:
        if args.run_one:
            require(
                bool(args.protocol) and bool(args.historical_manifest),
                "Exact protocol and historical manifest path required",
            )
            result = run_one(
                args.checkout,
                args.campaign,
                args.python,
                args.build_dir,
                args.protocol,
                args.historical_manifest,
                confirm=args.confirm_one,
            )
        else:
            result = preflight(
                args.checkout, args.campaign, args.python, args.build_dir
            )
        print(json.dumps(result, indent=2, ensure_ascii=True))
        return (
            0
            if not args.run_one or result.get("engineering_observation_valid") is True
            else 1
        )
    except (ValueError, OSError, KeyError, subprocess.SubprocessError) as exc:
        print(
            json.dumps(
                {
                    "scope": SCOPE,
                    "status": "blocked",
                    "execution_authorized": False,
                    "scientific_evidence": False,
                    "reason": str(exc),
                }
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
