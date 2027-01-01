from pathlib import Path
import json, hashlib, collections, math
root=Path(r"C:\Users\T_hei\MHRN-Alpha7-Git-QA-20270101\gen001-v2-frozen-578d")
run=root/"artifacts/gen001-v2/runs/EXP-LOCAL-GEN001-V2-WINFIX-20270101"
plan=json.loads((root/"research/proposals/PROPOSED-GEN001-V2-review.json").read_bytes())
final=json.loads((run/"campaign-final.json").read_bytes())
aggregate=json.loads((run/"aggregate.json").read_bytes())
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert final["status"]=="completed_observations" and final["verified_episode_count"]==3900 and not final["invalid_seeds"] and not final["not_run_seeds"]
assert sha(run/"aggregate.json")==final["aggregate_sha256"] 
seeds=list(range(95101,95121))
assert final["completed_seeds"]==seeds
schedules={r["seed"]:r for r in plan["schedules"]}
counts=collections.Counter(); families=collections.Counter(); denominators=collections.Counter(); all_eval=collections.Counter(); weight_change=collections.Counter(); train_rewards=collections.Counter(); peaks=[]; per_seed={}; max_rss=0; rawbytes=0; hashes=0; nrows=0; nticks=0; weight_summary=collections.defaultdict(list); eval_teacher=eval_reward=eval_weight=0; observed_train_correct=collections.Counter()
for seed in seeds:
 d=run/f"seed-{seed}"; rec=final["verified_seed_file_hashes"][str(seed)]
 for name,digest in rec.items():
  assert sha(d/name)==digest,(seed,name); hashes+=1
 obs=[json.loads(line) for line in (d/"observations.jsonl").read_text(encoding="utf-8").splitlines()]
 assert len(obs)==195
 rawbytes+=(d/"observations.jsonl").stat().st_size
 r=collections.Counter(); fs=collections.Counter(); wc={}
 for ev in obs:
  role,arm,o=ev["role"],ev["arm"],ev["observation"]; trace=o["trace"]; nrows+=1; nticks+=len(trace)
  assert len(trace)==16 and [t["tick"] for t in trace]==list(range(16))
  ids=o["output_node_ids"]; seen=set()
  for t in trace:
   roles=tuple(i for i,node in enumerate(ids) if node in t["observed_spikes"])
   assert set(roles)==set(t["observed_outputs"])
   seen.update(roles)
  result="no_output" if not seen else "multiple_outputs" if len(seen)!=1 else "correct" if seen=={o["expected_output"]} else "wrong_output"
  if role=="training":
   assert o["outcome"]=="training_teacher"
   wc[arm]=wc.get(arm,False) or o["weights_before"]!=o["weights_after"]
   train_rewards[(arm,"submitted")]+=int(o["reward_submitted"]); train_rewards[(arm,"received")]+=int(o["rewards_received"]);train_rewards[(arm,"weight_updates")]+=int(o["reward_weight_updates"])
   observed_train_correct[arm]+=int(result=="correct")
   # last-training weight extrema, frozen at retrieval, overwritten only in per-seed local summary
   per_seed.setdefault(str(seed),{}).setdefault("last_train_weights",{})[arm]=o["weights_after"]
  else:
   assert result==o["outcome"]
   eval_teacher+=sum(t["delivered_teacher"] is not None for t in trace)
   eval_reward+=int(o["reward_submitted"])+int(o["rewards_received"])
   eval_weight+=int(o["weights_before"]!=o["weights_after"])
   label="baseline" if role=="baseline" else arm
   all_eval[(role,label,result)]+=1
   if role in ("baseline","evaluated") and o["partition"]=="holdout":
    key=(label,str(o["scale"]),result); counts[key]+=1; r[key]+=1
    family=schedules[seed]["class_to_output"].index(o["expected_output"])
    families[(label,str(o["scale"]),family,result)]+=1; fs[(label,str(o["scale"]),family,result)]+=1
    denominators[(label,str(o["scale"]))]+=1
    if label=="learning_on":
     peaks.append(max(v for t in trace for v in t["target_voltages"]))
 report=json.loads((d/"seed-report.json").read_bytes())
 assert report["native_weight_change"]==wc.get("learning_on",False)
 for arm,val in wc.items():weight_change[arm]+=int(val)
 for arm,weights in per_seed[str(seed)]["last_train_weights"].items():
  weight_summary[arm].extend(weights)
 for rr in report["holdout_counts"]:
  sc=str(rr["scale"])
  for arm,ar in rr["arms"].items():
   assert ar["baseline_correct"]==r[("baseline",sc,"correct")] and ar["correct"]==r[(arm,sc,"correct")]
   assert ar["family_correct"]==[fs[(arm,sc,f,"correct")] for f in (0,1)]
 p=json.loads((d/"supervisor.json").read_bytes()); assert p["status"]=="completed" and p["returncode"]==0 and p["cpu_only"];max_rss=max(max_rss,p["peak_sampled_rss"])
 per_seed[str(seed)]["correct"]={f"{arm}/{sc}":r[(arm,sc,"correct")] for arm in ("baseline","learning_on","learning_off","sham_replay") for sc in ("1.0","0.85","1.15")}
assert nrows==3900 and nticks==62400 and hashes==100 and rawbytes==final["verified_raw_bytes"] and eval_teacher==eval_reward==eval_weight==0
for arm in ("baseline","learning_on","learning_off","sham_replay"):
 for sc in ("1.0","0.85","1.15"): assert denominators[(arm,sc)]==160
for row in aggregate["descriptive"]:
 sc=str(row["scale"]); assert row["baseline_accuracy"]==counts[("baseline",sc,"correct")]/160
 for arm,acc in row["accuracy"].items():assert acc==counts[(arm,sc,"correct")]/160
 assert row["treatment_family_accuracy"]==[families[("learning_on",sc,f,"correct")]/80 for f in (0,1)]
benchmark=weight_change["learning_on"]>0
for sc in ("1.0","0.85","1.15"):
 treatment=counts[("learning_on",sc,"correct")]
 benchmark=benchmark and treatment>=120 and all(families[("learning_on",sc,f,"correct")]>=60 for f in (0,1)) and all(treatment-counts[(a,sc,"correct")]>=20 for a in ("baseline","learning_off","sham_replay"))
assert aggregate["descriptive_benchmark_met"]==benchmark
flat=lambda c:{"|".join(map(str,k)) if isinstance(k,tuple) else str(k):v for k,v in c.items()}
out={"status":"INDEPENDENT_DATA_ONLY_RECOUNT_MATCHES","experiment_id":final["experiment_id"],"seed_count":len(seeds),"verified_files":hashes,"verified_episode_count":nrows,"observed_native_ticks":nticks,"raw_bytes":rawbytes,"holdout_outcomes":flat(counts),"holdout_denominators":flat(denominators),"holdout_family_outcomes":flat(families),"other_evaluation_outcomes":flat(all_eval),"changed_weight_seed_count":flat(weight_change),"training_reward_events":flat(train_rewards),"training_observed_exclusive_correct":flat(observed_train_correct),"last_training_weights_summary":{k:{"min":min(v),"max":max(v),"mean":sum(v)/len(v)} for k,v in weight_summary.items()},"learning_on_observed_output_voltage_max_range":{"min":min(peaks),"max":max(peaks),"mean":sum(peaks)/len(peaks)},"evaluation_teacher_events":eval_teacher,"evaluation_reward_events":eval_reward,"evaluation_weight_changes":eval_weight,"descriptive_benchmark_met":benchmark,"max_worker_sampled_rss_bytes":max_rss,"campaign_elapsed_seconds":final["scientific_execution_elapsed_seconds"],"aggregate_sha256":sha(run/"aggregate.json"),"campaign_final_sha256":sha(run/"campaign-final.json"),"scientific_evidence_promotion":False}
dst=run.parent.parent.parent.parent.parent/"not-used"
print(json.dumps(out,indent=2,ensure_ascii=True))

