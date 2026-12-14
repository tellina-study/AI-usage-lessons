import sys, os, json
BASE="/home/harness/harness-projects/256/.worktrees/folder-288/session-6dc0b354-83e685dd/library/seminars/sem-14/stend"
sys.path.insert(0, os.path.join(BASE,"shluz"))
import harness_call as hc
src=open(os.path.join(BASE,"zamery-1/run_gateway.py")).read().split("def main()")[0]
ns={"__file__": os.path.join(BASE,"zamery-1/run_gateway.py"), "__name__":"probe"}
exec(compile(src, "run_gateway_part", "exec"), ns)
cj, opener = ns["login_cookie"]()
URL="https://openrouter.ai/api/v1/audio/speech"
TXT="Отчёт за 2024 год: выручка выросла на 12,5%."
for model in ["fish-audio/s3-pro:free","fish-audio/s2.1-pro-free:free"]:
    r=hc.call_raw(URL, {"model":model,"input":TXT,"voice":"alloy","response_format":"mp3"}, timeout=120)
    b,err=ns["download_binary"](opener, r["exec_id"])
    name=model.replace("/","_").replace(":","_")
    if b:
        p=f"/tmp/freeprobe/{name}.bin"; open(p,"wb").write(b)
        print(model,"OK bytes:",len(b),"->",p, "| wall:", r["wall_s"])
    else:
        print(model,"НЕТ бинарника:",err)
