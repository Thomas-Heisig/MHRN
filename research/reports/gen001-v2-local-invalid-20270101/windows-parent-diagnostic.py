import json,sys,subprocess,pathlib,psutil
p=pathlib.Path(__file__).resolve()
def describe(proc):
 try:return {"pid":proc.pid,"ppid":proc.ppid(),"name":proc.name(),"exe":proc.exe(),"cmdline":proc.cmdline(),"cwd":proc.cwd()}
 except (psutil.Error,OSError) as exc:return {"pid":proc.pid,"error":str(exc)}
if sys.argv[1]=="run":
 print(json.dumps({"supervisor":describe(psutil.Process()),"sys_executable":sys.executable,"base_executable":getattr(sys,"_base_executable",None)},ensure_ascii=True),flush=True)
 x=subprocess.run([sys.executable,"-I","-B",str(p),"_worker",sys.argv[2],"95101"],cwd=str(p.parent),check=False)
 raise SystemExit(x.returncode)
elif sys.argv[1]=="_worker":
 current=psutil.Process()
 chain=[describe(current)]
 for parent in current.parents()[:3]:chain.append(describe(parent))
 print(json.dumps({"child_chain":chain,"sys_executable":sys.executable,"base_executable":getattr(sys,"_base_executable",None)},ensure_ascii=True),flush=True)
else:raise SystemExit(2)

