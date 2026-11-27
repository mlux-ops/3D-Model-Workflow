import bpy,json
from pathlib import Path
p=Path(bpy.data.filepath)
def tree(c,depth=0):
 out={'name':c.name,'objects':len(c.objects),'children':[tree(x,depth+1) for x in c.children]}
 return out
s=bpy.data.scenes['R22 | Final property - Garage Option A axis corrected']
print(json.dumps({'root':tree(s.collection),'collections':[(c.name,len(c.objects),len(c.children)) for c in bpy.data.collections if any(k in c.name.lower() for k in ['veget','tree','garage','yard','site','building'])]},indent=2))
