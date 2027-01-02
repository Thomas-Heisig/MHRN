from pathlib import Path
import sys
root=Path(sys.argv[1])
p=root/'src/research/d01_readout_recruitment_plan.py'
s=p.read_text(encoding='utf-8')
old='"preflight": "Separate unscored engineering seeds, known injected-current positive sentinel and no-input negative sentinel; original circuit safety and evidence gate checks; never tune on held-out scores.",'
new='"preflight": {"seeds":[61401,61402], "ticks":12, "injection_tick":0, "positive_current":400.0, "conditions":["no-input","rail-0","rail-1"], "requirement":"No output in no-input, strictly positive spike count only in injected output rail; weights unchanged. Separate unscored engineering checks, never tune on held-out scores."},'
assert s.count(old)==1
p.write_text(s.replace(old,new),encoding='utf-8')
src=(root/'src/research/d01_topology_transfer_runner.py').read_text(encoding='utf-8')
def replace(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b)
# Preserve original V3 file unchanged; reuse its generic native row emitters.
s=src[:src.index('def require(')]
s=replace(s,'"""One-use native D01-V3 topology and stimulus-transfer runner; actual spikes and sparse weights.\n\nNew seeds, four fixed variants and five matched learning conditions. No label\nor scalar reaches forward commitment; no EVID promotion or autonomous topology.\n"""','"""One-use V4a native readout recruitment runner. Actual native spikes and sparse weights.\n\nTwo fixed budgets, independent dose controls, paired new seeds, no EVID.\n"""')
s=replace(s,'    NativeStimulus,\n','    TICKS,\n    DRIVE,\n')
s=replace(s,'    feedback,\n','')
s=replace(s,'from src.playground.native_hidden_topology import Wiring, wiring_digest','from src.playground.native_hidden_topology import original_wiring, wiring_digest')
s=replace(s,'from src.research import d01_topology_transfer_plan as f','from src.research import d01_readout_recruitment_plan as f\nfrom src.research.d01_topology_transfer_runner import applied_reward, holdout_row, require, training_row')
s=replace(s,'PROPOSAL_SHA = "3b38537e1add28016ba8365d2fe1768017fbe70516ee1c85e46aef51647a4f8d"','PROPOSAL_SHA = "PENDING"')
start=s.index('TEST_NAMES =');end=s.index('SOURCE_PATHS =')
s=s[:start]+'''TEST_NAMES = ("test_v4a_budget_and_matched_prefix", "test_v4a_no_cherry_picking_and_silence_distinct", "test_v4a_native_sentinel_and_recount")\n'''+s[end:]
s=replace(s,'SOURCE_PATHS = (\n','SOURCE_PATHS = (\n    "src/research/d01_readout_recruitment_plan.py",\n    "src/research/d01_readout_recruitment_runner.py",\n    "tests/test_d01_readout_recruitment_plan.py",\n    "tests/test_d01_readout_recruitment_runner.py",\n')
s+='''def sentinel() -> dict[str, Any]:
    """Separate engineering-only current injection with fixed positive/negative controls."""
    observations = []
    for seed in (61401, 61402):
        for rail in (None, 0, 1):
            state = initialize(seed)
            circuit = build_circuit(state, hidden_wiring=original_wiring())
            counts = [0,0]
            raw = []
            for t in range(TICKS):
                injected = {n:DRIVE for n in circuit.outputs[rail]} if t==0 and rail is not None else {}
                circuit.network.inject_current_batch(injected)
                step = circuit.network.step()
                spikes = tuple(step.spike_ids)
                raw.append([str(x) for x in spikes])
                for i, group in enumerate(circuit.outputs):
                    counts[i] += len(set(group).intersection(step.output_spike_ids))
            require(circuit.weights()==state.weights, "sentinel modified weights")
            require(counts == [0,0] if rail is None else counts[rail]>0 and counts[1-rail]==0, "sentinel spike chain failed")
            observations.append({"seed":seed,"injected_rail":rail,"output_counts":counts,"spikes":raw})
    return {"classification":"ENGINEERING_SENTINEL_NOT_SCIENTIFIC_DATA","observations":observations,"passed":True}


def header(task: base.Task, seed: int, cond: base.Condition, budget: f.Budget, state: HiddenPolicyState) -> dict[str, Any]:
    f.validate(seed,budget)
    wiring=original_wiring()
    return {"schema":f.SCHEMA, "budget":budget, "topology":"original", "hidden_wiring":[list(row) for row in wiring],"hidden_wiring_sha256":wiring_digest(wiring),"scope":"output_only","tie_scalar":f.TIE,"task":task,"seed":seed,"condition":cond,"initial_state":json.loads(state.snapshot())}


'''
mid=src[src.index('def recount_arm('):src.index('def source_identity()')]
mid=replace(mid,'    topology: f.Topology,\n    scope: f.Scope,\n    tie: float,','    budget: f.Budget,')
mid=replace(mid,') -> tuple[tuple[f.Score, ...], tuple[float, ...]]:',') -> tuple[tuple[f.Score, ...], tuple[float, ...], dict[str, dict[str, int]]]:')
mid=replace(mid,'    wiring = f.wiring(topology, seed)','    wiring = original_wiring()\n    scope = "output_only"\n    tie = f.TIE')
mid=replace(mid,'    labels = base.random_labels(seed)','    labels = f.random_labels(seed,budget)')
mid=replace(mid,'    yoke = base.yoked_rewards(seed, reference_rewards) if condition == "yoked" else ()','    yoke = f.yoked_rewards(seed,budget,reference_rewards) if condition == "yoked" else ()')
mid=replace(mid,'    scores: list[f.Score] = []','    scores: list[f.Score] = []\n    row_silence: dict[str,dict[str,int]] = {}')
mid=replace(mid,'== header(task, seed, condition, topology, scope, tie, state),','== header(task, seed, condition, budget, state),')
mid=replace(mid,'enumerate(base.training_cases(seed))','enumerate(f.training_cases(seed,budget))')
mid=replace(mid,'base.TRAIN_EPISODES - 1','len(f.training_cases(seed,budget)) - 1')
# Avoid recalculating the complete train schedule per row.
mid=replace(mid,'        for i, case in enumerate(f.training_cases(seed,budget)):','        cases = f.training_cases(seed,budget)\n        for i, case in enumerate(cases):')
mid=replace(mid,'len(f.training_cases(seed,budget)) - 1','len(cases) - 1')
mid=replace(mid,'reward = f.scalar(target, action, tie)','reward = tie if action is None else base.reward(target,action)')
mid=replace(mid,'            correct = covered = 0','            correct = covered = silent = 0\n            row_silence[split]={f"{a}{b}":0 for a,b in base.PAIRS}')
mid=replace(mid,'                covered += int(action is not None)','                covered += int(action is not None)\n                zero = row["commitment"]["output_counts"] == [0,0]\n                silent += int(zero)\n                row_silence[split][f"{stim.a}{stim.b}"] += int(zero)')
mid=replace(mid,'                    f.name(topology, scope),','                    budget,')
mid=replace(mid,'                    covered,\n','                    covered,\n                    silent,\n')
mid=replace(mid,'    return tuple(scores), tuple(rewards)','    return tuple(scores), tuple(rewards), row_silence')
s+=mid
tail=src[src.index('def source_identity()'):]
tail=replace(tail,'ident["topology_transfer_files_sha256"]','ident["readout_recruitment_files_sha256"]')
tail=replace(tail,'require(set(TEST_NAMES) <= passed, "factorial tests missing")','require(set(TEST_NAMES) <= passed, "V4a specific tests missing")')
tail=replace(tail,'"Owner requests autonomous overnight experiments and D01 unchanged acceptance thresholds; new fixed topology/transfer candidate on unobserved seeds 41301-41312; one-use local DATA candidate, no human prereg review, no prior run authorization reused"','"Owner requested autonomous overnight experiments under unchanged D01 acceptance thresholds; newly specified V4a recruitment candidate on 41401-41412, one-use data candidate, no human prereg review or reused authorization"')
tail=replace(tail,'            "verification": v,\n','            "verification": v,\n            "sentinel": sentinel(),\n')
tail=replace(tail,'    output = output.resolve()','    require(packet["sentinel"]==sentinel(),"engineering sentinel changed")\n    output = output.resolve()')
tail=replace(tail,'EXP-LOCAL-D01V3-','EXP-LOCAL-D01V4A-')
tail=replace(tail,'        for topology, scope in f.VARIANTS:\n            tie = -1.0\n            variant = f.name(topology, scope)','        for budget in f.BUDGETS:\n            tie = f.TIE\n            scope = "output_only"\n            variant = f"epochs-{budget}"')
tail=replace(tail,'wiring = f.wiring(topology, seed)','wiring = original_wiring()')
tail=replace(tail,'labels = base.random_labels(seed)','labels = f.random_labels(seed,budget)')
tail=replace(tail,'base.yoked_rewards(seed, reference)','f.yoked_rewards(seed,budget,reference)')
tail=replace(tail,'task, seed, condition, topology, scope, tie, state','task, seed, condition, budget, state')
tail=replace(tail,'enumerate(base.training_cases(seed))','enumerate(f.training_cases(seed,budget))')
tail=replace(tail,'arm_scores, rewards = recount_arm(\n                            raw, task, seed, condition, topology, scope, tie, reference\n                        )','arm_scores, rewards, silence_by_row = recount_arm(\n                            raw, task, seed, condition, budget, reference\n                        )')
tail=replace(tail,'"scores": [asdict(score) for score in arm_scores],','"scores": [asdict(score) for score in arm_scores],\n                                "silence_by_truth_row_and_split": silence_by_row,')
tail=replace(tail,'"incomplete factorial"','"incomplete V4a factorial"')
s+=tail
target=root/'src/research/d01_readout_recruitment_runner.py'
assert not target.exists()
target.write_text(s,encoding='utf-8')
