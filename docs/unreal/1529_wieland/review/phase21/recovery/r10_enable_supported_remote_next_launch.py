"""Enable Epic's supported PythonScriptPlugin remote execution for the next normal editor launch.

No editor session changes, no automatic restarts. Multicast stays loopback-only.
"""
import hashlib, json, datetime
from pathlib import Path
project=Path(r"D:\Unreal_Engine_Projects\Wieland1527 5.9")
config=project/"Config"/"DefaultEngine.ini"
recovery=Path(r"E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\recovery")
out=recovery/"R10_EPIC_PYTHON_REMOTE_NEXT_LAUNCH_CONFIG_RECEIPT.json"
backup=recovery/"R10_DEFAULT_ENGINE_BEFORE_PY_REMOTE.ini"
if out.exists() or backup.exists():raise RuntimeError("HOLD: backup or receipt exists, refuse repetition")
original=config.read_bytes()
text=original.decode("utf-8-sig")
if "[/Script/PythonScriptPlugin.PythonScriptPluginSettings]" in text:
    raise RuntimeError("HOLD: PythonScriptPlugin settings section already present; manual merge required")
backup.write_bytes(original)
section=("\r\n" if b"\r\n" in original else "\n") + (
"[/Script/PythonScriptPlugin.PythonScriptPluginSettings]\n"
"bRemoteExecution=True\n"
"RemoteExecutionMulticastGroupEndpoint=239.0.0.1:6766\n"
"RemoteExecutionMulticastBindAddress=127.0.0.1\n"
"RemoteExecutionMulticastTtl=0\n"
)
ending="\r\n" if b"\r\n" in original else "\n"
section=section.replace("\n",ending)
with config.open("ab") as handle:handle.write(section.encode("ascii"))
changed=config.read_bytes()
if not changed.startswith(original):
    raise RuntimeError("HOLD: config no longer original prefix")
report={"status":"CONFIGURED_FOR_NEXT_NORMAL_EDITOR_LAUNCH_ONLY",
        "utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "project_config":str(config),"backup":str(backup),
        "before_sha256":hashlib.sha256(original).hexdigest(),
        "after_sha256":hashlib.sha256(changed).hexdigest(),
        "bytes_appended":len(section.encode("ascii")),
        "official_ue_api":"Engine/Plugins/Experimental/PythonScriptPlugin/Content/Python/remote_execution.py",
        "network":"239.0.0.1:6766 multicast, bound 127.0.0.1, TTL0 local host only",
        "running_editor_state_unchanged":True,"editor_restart_performed":False,
        "auto_launch_changed":False,"manual_readonly_session_pending":True}
out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(json.dumps(report,indent=2))
