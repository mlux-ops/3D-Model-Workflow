import importlib.util,json,time,socket
from pathlib import Path
p=Path(r"D:\Games\UE_5.9\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python\remote_execution.py")
spec=importlib.util.spec_from_file_location("ue_re",str(p)); mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
out=[]
for bind in ["127.0.0.1","0.0.0.0"]:
 c=mod.RemoteExecutionConfig();c.multicast_bind_address=bind
 s=mod.RemoteExecution(c)
 try:
  s.start()
  time.sleep(2.5)
  nodes=s.remote_nodes
  out.append({"bind":bind,"discovered_nodes":nodes,"status":"NODES_FOUND" if nodes else "REMOTE_PLUGIN_NOT_ADVERTISING"})
 except Exception as e:out.append({"bind":bind,"error":repr(e)})
 finally:s.stop()
f=Path(__file__).with_name("R09_EPIC_REMOTE_DISCOVERY_ALL_BINDINGS.json")
f.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
print(json.dumps(out))
