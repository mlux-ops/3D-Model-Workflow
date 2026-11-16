"""Read-only discovery of UE5.9 official PythonScriptPlugin multicast remote nodes."""
import sys, json, time, importlib.util
from pathlib import Path
f=Path(r"D:\Games\UE_5.9\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python\remote_execution.py")
spec=importlib.util.spec_from_file_location("epic_remote_execution",str(f))
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
out=Path(__file__).with_name("R09_EPIC_REMOTE_DISCOVERY.json")
client=module.RemoteExecution()
try:
 client.start()
 time.sleep(4.0)
 nodes=client.remote_nodes
 report={"module":str(f),"client_type":"Epic supported PythonScriptPlugin remote_execution.py","nodes":nodes,"read_only":True,"ui_automation":False}
 out.write_text(json.dumps(report,indent=2,default=str)+"\n",encoding="utf-8")
 print(json.dumps(report,default=str))
except Exception as e:
 print("DISCOVERY_ERROR",repr(e))
finally:
 client.stop()
