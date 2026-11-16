"""Phase21 non-focus-stealing UE5.9 background controller.

Uses Epic PythonScriptPlugin remote_execution.py. This connects to a running
Unreal Editor, never activates windows or sends keystrokes. The server must
have bRemoteExecution=True; only loopback multicast is configured. Commands
are allowed ONLY after a read-only target PID/world handshake.
"""
from __future__ import annotations
import argparse,importlib.util,json,pathlib,time,sys
ENGINE_MODULE=pathlib.Path(r"D:\Games\UE_5.9\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python\remote_execution.py")
EXPECTED_PROJECT=r"D:\Unreal_Engine_Projects\Wieland1527 5.9"
def load_module():
    spec=importlib.util.spec_from_file_location("epic_ue_python_remote",str(ENGINE_MODULE))
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
def response_as_text(data):
    if not isinstance(data,dict):
        return str(data)
    # Epic's UE5.9 command_result protocol keeps print/log output in a list of
    # {type,output} entries; `result` is the expression return value only.
    logs="\n".join(str(entry.get("output", "")) for entry in data.get("output", []) if isinstance(entry,dict))
    return logs + "\n" + str(data.get("result", ""))
def main():
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["discover","probe","runfile"])
    p.add_argument("--pid",type=int,default=0,help="required for runfile, must be the verified authoritative UnrealEditor PID")
    p.add_argument("--file",type=pathlib.Path,help="Python file to run inside target editor after PID/world checks")
    p.add_argument("--world-prefix",default="/Game/Wieland1529")
    p.add_argument("--discovery-seconds",type=float,default=3.0)
    args=p.parse_args()
    if args.action=="runfile" and (args.pid<=0 or args.file is None or not args.file.is_file()):
        p.error("runfile requires --pid VERIFIED_PID and --file readable.py")
    ue=load_module();cfg=ue.RemoteExecutionConfig()
    cfg.multicast_bind_address="127.0.0.1"
    cfg.multicast_ttl=0
    r=ue.RemoteExecution(cfg)
    data={"action":args.action,"method":"Epic Unreal PythonScriptPlugin remote_execution.py",
          "window_focus_changes":0,"console_input":0,"editor_restart":False,"node_matches":[]}
    try:
        r.start();time.sleep(max(1.5,min(args.discovery_seconds,8.0)))
        nodes=[n for n in r.remote_nodes if pathlib.Path(str(n.get("project_root","")).rstrip("\\/")).as_posix().casefold()==pathlib.Path(EXPECTED_PROJECT).as_posix().casefold()]
        data["discovered_total"]=len(r.remote_nodes)
        data["discovered_exact_project"]=len(nodes)
        if args.action=="discover":
            data["nodes"]=nodes
            data["status"]="NODES_DISCOVERED" if nodes else "NO_REMOTE_NODE_ADVERTISING"
            print(json.dumps(data,indent=2));return 0 if nodes else 2
        if not nodes:
            data["status"]="BLOCKED_NO_REMOTE_NODE"
            print(json.dumps(data,indent=2));return 2
        selected=None
        # NodeInfo intentionally contains no PID; check it with one bounded read-only command.
        for n in nodes:
            r.open_command_connection(n["node_id"])
            try:
                cmd="import os,json,unreal;w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world();print('P21_REMOTE_NODE_IDENTITY '+json.dumps({'pid':os.getpid(),'world':w.get_path_name() if w else None}))"
                out=r.run_command(cmd,unattended=True,exec_mode=ue.MODE_EXEC_FILE,raise_on_failure=True)
                text=response_as_text(out)
                marker="P21_REMOTE_NODE_IDENTITY "
                idx=text.find(marker)
                if idx<0:raise RuntimeError("Identity marker missing from read-only remote reply")
                last=text[idx+len(marker):].splitlines()[0]
                identity=json.loads(last)
                identity["node_id"]=n["node_id"]
                data["node_matches"].append(identity)
                if args.pid and identity["pid"]==args.pid:selected=identity
            finally:
                r.close_command_connection()
        if args.action=="probe":
            data["status"]="READ_ONLY_HANDSHAKE_PASS"
            print(json.dumps(data,indent=2));return 0
        if selected is None:
            data["status"]="HOLD_EXACT_EDITOR_PID_NOT_FOUND"
            print(json.dumps(data,indent=2));return 3
        if not str(selected["world"]).startswith(args.world_prefix):
            data["status"]="HOLD_WRONG_WORLD_FOR_PHASE21"
            print(json.dumps(data,indent=2));return 4
        r.open_command_connection(selected["node_id"])
        try:
            payload="import runpy;runpy.run_path("+repr(str(args.file.resolve()))+",run_name='__main__')"
            result=r.run_command(payload,unattended=True,exec_mode=ue.MODE_EXEC_FILE,raise_on_failure=True)
            data["execution_reply"]=response_as_text(result)[-9000:]
            data["status"]="EXECUTED_TARGET_SCRIPT"
            print(json.dumps(data,indent=2));return 0
        finally:r.close_command_connection()
    except Exception as e:
        data["status"]="HOLD_REMOTE_SESSION_ERROR"
        data["error"]=repr(e)
        print(json.dumps(data,indent=2));return 5
    finally:r.stop()
if __name__=="__main__":sys.exit(main())
