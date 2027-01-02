"""Guarded FLUT004 CPU reference, never a native SNN or evidence promotion."""
import argparse, dataclasses, datetime, gzip, hashlib, json, pathlib, runpy, socket, subprocess, sys, time
from xml.etree import ElementTree as ET
import psutil
from src.playground.fuzzy_lut_hierarchy import FuzzyHierarchy

HERE = pathlib.Path(__file__).resolve().parent
P = runpy.run_path(str(HERE / "flut004-reference-plan-DRAFT-20270102.py"))
PLAN = P["protocol"]()
HEAD = P["SOURCE_COMMIT"]
SHA = lambda b: hashlib.sha256(b).hexdigest()
CANON = lambda x: json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
PLAN_SHA = "f911da157e7b548402ccdf81e3df4bb64d92b0a29741458300b6bee721686639"
SEED_SHA = "301a68d348b94ed599bfe0d5ce883d59127b9e38d3f4c4521dd452f64488188c"
SOURCE_HASHES = {
    "src/playground/fuzzy_lut_hierarchy.py": "b5617ca1fc8812c6d3f8e25736308660faeee5d811e5ca7ec61ded0b5512a1e0",
    "src/playground/fuzzy_lut_config.py": "39cc2e381b673f9f0bd6f64b4b8a3186a3309d0854cdc7fb5d30d4d262ac3b69",
    "tests/test_flut004_reversible_credit.py": "9f21e43522154986c30c77d1f87015a9f375a788cc36e9b88d53c7f5f0535055",
}


def write_new(path, payload):
    with path.open("xb") as f:
        f.write(CANON(payload) + b"\n")


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], stderr=subprocess.PIPE)


def source(repo):
    assert socket.gethostname().casefold() == "thomas-pc"
    assert git(repo, "rev-parse", "HEAD").decode().strip() == HEAD
    assert not git(repo, "status", "--porcelain").strip()
    assert SHA(CANON(PLAN)) == PLAN_SHA
    observed = {k: SHA((repo / k).read_bytes()) for k in SOURCE_HASHES}
    assert observed == SOURCE_HASHES
    return {"commit": HEAD, "runtime_source_sha256": observed,
            "plan_file_sha256": SHA((HERE / "flut004-reference-plan-DRAFT-20270102.py").read_bytes()),
            "runner_sha256": SHA(pathlib.Path(__file__).read_bytes()),
            "independent_checker_sha256": SHA((HERE / "flut004-independent-recount-DRAFT-20270102.py").read_bytes())}


def verify_junit(junit):
    doc = ET.parse(junit).getroot()
    nodes = doc.findall(".//testcase")
    count = {k: sum(x.find(k) is not None for x in nodes) for k in ("failure", "error", "skipped")}
    assert len(nodes) == 3113 and count == {"failure": 0, "error": 0, "skipped": 75}, (len(nodes), count)
    scoped = [x for x in nodes if x.get("classname") in ("tests.test_flut004_reversible_credit", "tests.test_fuzzy_lut_config", "tests.test_fuzzy_lut_hierarchy")]
    assert len(scoped) == 19 and all(x.find(k) is None for x in scoped for k in ("failure", "error", "skipped"))
    return {"junit_sha256": SHA(junit.read_bytes()), "passed": len(nodes)-count["skipped"], "skipped": count["skipped"], "scoped": len(scoped)}


def reserve(out):
    assert psutil.virtual_memory().available >= PLAN["budget"]["ram_reserve_bytes"]
    assert psutil.disk_usage(str(out.parent)).free >= PLAN["budget"]["disk_reserve_bytes"]


def freeze(repo, packet, junit, seed_receipt, queue_receipt):
    stamp = source(repo)
    j = verify_junit(junit)
    assert SHA(seed_receipt.read_bytes()) == SEED_SHA
    seeds = json.loads(seed_receipt.read_bytes())
    assert seeds["seeds"] == list(P["SEEDS"]) and not seeds["invalid"] and not seeds["collisions"]
    qa = json.loads(queue_receipt.read_bytes())
    assert qa["source_commit"] == HEAD and qa["junit_sha256"] == j["junit_sha256"]
    assert qa["all_passed"] is True and qa["checks"] == ["pytest", "black", "ruff", "mypy", "pyright", "publication", "governance"]
    write_new(packet, {"protocol": PLAN, "protocol_sha256": PLAN_SHA, "source": stamp, "qa": j,
                       "qa_receipt_sha256": SHA(queue_receipt.read_bytes()), "seed_audit_sha256": SEED_SHA,
                       "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()})


def snapshot(m, ep):
    return {"lower": [[p.identifier, p.center[0], p.credit, len(p.episodes), ep in p.episodes, p.active] for p in m.prototypes.values()],
            "higher": [[list(k), n.identifier, n.credit, len(n.episodes), len(n.positive_episodes), len(n.negative_episodes),
                        ep in n.episodes, ep in n.positive_episodes, ep in n.negative_episodes, n.signed_promoted] for k,n in m.coactivations.items()],
            "promoted": list(m.promoted), "bindings": [list(k) for k in m.promoted_coactivations],
            "raw_episodes": len(m.raw_episodes), "raw_count": m.raw_count, "pending": sorted(m.pending)}


def episode_row(m, ep, indices, reward, delay):
    ids = m.observe_episode(ep, tuple((P["CENTERS"][i],) for i in indices), ticks=(0,)*len(indices))
    assert ids is not None and not m.pending
    if reward is not None:
        m.apply_feedback(ep, reward, delay_ticks=delay)
    actual_raw = dataclasses.asdict(m.raw_episodes[ep])
    return {"type": "episode", "ep": ep, "indices": list(indices), "assigned": list(ids), "raw": actual_raw,
            "eligibility": list(m.eligibility[ep][1]), "coeligibility": list(m.coactivation_eligibility[ep]),
            "reward": reward, "actual_feedback": list(m.feedback[ep]) if ep in m.feedback else None, "state": snapshot(m,ep)}


def final_identity(m):
    return {"raw_sha256": SHA(CANON([dataclasses.asdict(v) for v in m.raw_episodes.values()])),
            "lower_episodes": [[k, sorted(n.episodes)] for k,n in m.prototypes.items()],
            "higher_episodes": [[list(k), sorted(n.episodes), sorted(n.positive_episodes), sorted(n.negative_episodes)] for k,n in m.coactivations.items()],
            "observations": len(m.archive), "all_raw_keys": list(m.raw_episodes)}


def run(repo, packet, expected, out):
    frozen = json.loads(packet.read_bytes())
    assert SHA(packet.read_bytes()) == expected and not out.exists()
    assert frozen["protocol_sha256"] == PLAN_SHA and CANON(frozen["protocol"]) == CANON(PLAN)
    assert frozen["source"] == source(repo) and frozen["qa"]["scoped"] == 19
    reserve(out)
    write_new(packet.with_suffix(".consumed.json"), {"freeze_sha256":expected,"output":out.name})
    out.mkdir(); (out/"frozen.json").write_bytes(packet.read_bytes()); (out/"progress").mkdir()
    raw = out/"raw.jsonl.gz"; cells=rows=0; start=time.monotonic()
    try:
        with gzip.open(raw,"wb", compresslevel=3) as f:
            def write(v):
                f.write(CANON(v)+b"\n")
            for seed in P["SEEDS"]:
                data=P["schedule"](seed)
                for delay in P["DELAYS"]:
                    for arm in P["ARMS"]:
                        assert time.monotonic()-start <= PLAN["budget"]["wall_seconds"]
                        reserve(out)
                        m=FuzzyHierarchy(**P["config"](arm)); ep=0
                        write({"type":"header","seed":seed,"delay":delay,"arm":arm,"config":m.effective_config()})
                        for idx in data["singles"]:
                            write(episode_row(m,ep,[idx],None,delay)); ep+=1;rows+=1
                        for number,phase in enumerate(data["phases"],1):
                            for item in phase:
                                reward=item["shuffled_reward"] if arm=="shuffled_hysteresis" else None if arm=="absent_hysteresis" else item["reward"]
                                write(episode_row(m,ep,item["pair"],reward,delay));ep+=1;rows+=1
                            write({"type":"phase","phase":number,"ep":ep,"state":snapshot(m,ep-1)})
                        assert ep==248 and len(m.raw_episodes)==248 and m.raw_count==472 and len(m.archive)==472 and not m.pending
                        write({"type":"final","identity":final_identity(m)})
                        cells+=1; write_new(out/"progress"/f"{cells:03}.json", {"cells":cells,"total":504,"episodes":rows,"elapsed":time.monotonic()-start})
            assert cells==504 and rows==124992
        write_new(out/"receipt.json", {"classification":"LOCAL_CPU_REFERENCE_DATA_NOT_SNN_NOT_EVID","source_commit":HEAD,"freeze_sha256":expected,
                  "raw_sha256":SHA(raw.read_bytes()),"cells":cells,"episodes":rows,"wall_seconds":time.monotonic()-start,"evidence_promoted":False})
    except BaseException as e:
        write_new(out/"invalid.json", {"reason":repr(e),"cells":cells,"episodes":rows,"evidence_promoted":False})
        raise


def main():
    a=argparse.ArgumentParser()
    a.add_argument("mode",choices=("freeze","run"));a.add_argument("repo",type=pathlib.Path);a.add_argument("packet",type=pathlib.Path)
    a.add_argument("arg1");a.add_argument("arg2");a.add_argument("arg3",nargs="?")
    x=a.parse_args()
    if x.mode=="freeze":
        freeze(x.repo,x.packet,pathlib.Path(x.arg1),pathlib.Path(x.arg2),pathlib.Path(x.arg3))
    else:
        run(x.repo,x.packet,x.arg1,pathlib.Path(x.arg2))

if __name__=="__main__":
    main()
