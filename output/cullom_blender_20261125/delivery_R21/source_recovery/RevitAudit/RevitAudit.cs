using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using Autodesk.Revit.DB;
using Autodesk.Revit.UI;

namespace CullomRevitAudit {
    public class AuditApplication : IExternalApplication {
        private bool _started;
        private string _modelPath = @"E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\source_recovery\Revit_Recovery_20261122.rvt";
        private string _outputPath = @"E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\source_recovery\Revit_Recovery_20261122_AUDIT.json";

        public Result OnStartup(UIControlledApplication app) {
            app.Idling += OnIdling;
            return Result.Succeeded;
        }
        public Result OnShutdown(UIControlledApplication app) {
            app.Idling -= OnIdling;
            return Result.Succeeded;
        }
        private void OnIdling(object sender, Autodesk.Revit.UI.Events.IdlingEventArgs e) {
            if (_started) return;
            var uiapp = sender as UIApplication;
            if (uiapp == null) return;
            _started = true;
            try {
                var mp = ModelPathUtils.ConvertUserVisiblePathToModelPath(_modelPath);
                var options = new OpenOptions();
                options.DetachFromCentralOption = DetachFromCentralOption.DetachAndPreserveWorksets;
                options.Audit = false;
                Document doc = uiapp.Application.OpenDocumentFile(mp, options);
                Export(doc);
                doc.Close(false);
                File.WriteAllText(_outputPath + ".done", DateTime.UtcNow.ToString("O"));
            } catch (Exception ex) {
                File.WriteAllText(_outputPath + ".error", ex.ToString());
            }
        }
        private static object P3(XYZ p) => p == null ? null : new double[]{p.X,p.Y,p.Z};
        private static object BBox(Element e, View view) {
            try {
                var b=e.get_BoundingBox(view);
                if(b==null)return null;
                var pts=new[]{b.Transform.OfPoint(b.Min),b.Transform.OfPoint(b.Max)};
                return new Dictionary<string,object>{{"min_ft",P3(pts[0])},{"max_ft",P3(pts[1])}};
            } catch { return null; }
        }
        private static string ParamValue(Parameter p) {
            try {
                if(p==null)return null;
                if(p.StorageType==StorageType.String)return p.AsString();
                return p.AsValueString() ?? (p.StorageType==StorageType.Integer?p.AsInteger().ToString():p.StorageType==StorageType.ElementId?p.AsElementId().IntegerValue.ToString():null);
            } catch { return null; }
        }
        private static Dictionary<string,string> KeyParams(Element e) {
            var wanted=new HashSet<string>(StringComparer.OrdinalIgnoreCase){"Mark","Type Mark","Level","Base Level","Base Constraint","Top Constraint","Unconnected Height","Width","Height","Length","Area","Volume","Structural Usage","Function","Comments","Phase Created","Phase Demolished","Room Bounding","Fire Rating","Offset","Base Offset","Top Offset","Rough Width","Rough Height","Sill Height","Head Height","Assembly Code","OmniClass Number","Workset","Design Option"};
            var d=new Dictionary<string,string>();
            foreach(Parameter p in e.Parameters){
                try { string n=p.Definition?.Name; if(!String.IsNullOrWhiteSpace(n)&&wanted.Contains(n)){var v=ParamValue(p);if(v!=null)d[n]=v;} } catch{}
            }
            return d;
        }
        private static object Loc(Element e) {
            try {
                if(e.Location is LocationPoint lp)return new Dictionary<string,object>{{"kind","point"},{"point_ft",P3(lp.Point)},{"rotation_rad",lp.Rotation}};
                if(e.Location is LocationCurve lc)return new Dictionary<string,object>{{"kind","curve"},{"start_ft",P3(lc.Curve.GetEndPoint(0))},{"end_ft",P3(lc.Curve.GetEndPoint(1))},{"length_ft",lc.Curve.Length}};
            } catch{}
            return null;
        }
        private static object TypeInfo(Document doc,Element e) {
            try {
                var t=doc.GetElement(e.GetTypeId());
                if(t==null)return null;
                string fam=(t is FamilySymbol fs)?fs.FamilyName:null;
                return new Dictionary<string,object>{{"id",t.Id.IntegerValue},{"name",t.Name},{"family",fam},{"category",t.Category?.Name}};
            } catch{return null;}
        }
        private static string WorksetName(Document doc,Element e) {
            try { return doc.GetWorksetTable().GetWorkset(e.WorksetId)?.Name; } catch{return null;}
        }
        private static object ElementRow(Document doc,Element e) {
            var row=new Dictionary<string,object>();
            row["id"]=e.Id.IntegerValue; row["unique_id"]=e.UniqueId; row["name"]=e.Name;
            row["category"]=e.Category?.Name; row["category_id"]=e.Category?.Id.IntegerValue;
            row["type"]=TypeInfo(doc,e); row["level_id"]=e.LevelId?.IntegerValue;
            row["created_phase_id"]=e.CreatedPhaseId?.IntegerValue; row["demolished_phase_id"]=e.DemolishedPhaseId?.IntegerValue;
            row["workset"]=WorksetName(doc,e); row["bbox_model_ft"]=BBox(e,null); row["location"]=Loc(e); row["parameters"]=KeyParams(e);
            if(e is FamilyInstance fi){
                row["host_id"]=fi.Host?.Id.IntegerValue; row["facing_orientation"]=P3(fi.FacingOrientation); row["hand_orientation"]=P3(fi.HandOrientation);
            }
            return row;
        }
        private void Export(Document doc) {
            var all=new FilteredElementCollector(doc).WhereElementIsNotElementType().ToElements();
            var categoryCounts=all.GroupBy(x=>x.Category?.Name??"<no category>").OrderByDescending(g=>g.Count()).ToDictionary(g=>g.Key,g=>g.Count());
            var levels=new FilteredElementCollector(doc).OfClass(typeof(Level)).Cast<Level>().OrderBy(x=>x.Elevation).Select(x=>new Dictionary<string,object>{{"id",x.Id.IntegerValue},{"name",x.Name},{"elevation_ft",x.Elevation}}).ToList();
            var grids=new FilteredElementCollector(doc).OfClass(typeof(Grid)).Cast<Grid>().Select(x=>new Dictionary<string,object>{{"id",x.Id.IntegerValue},{"name",x.Name},{"curve_start_ft",P3(x.Curve.GetEndPoint(0))},{"curve_end_ft",P3(x.Curve.GetEndPoint(1))}}).ToList();
            var views=new FilteredElementCollector(doc).OfClass(typeof(View)).Cast<View>().Where(v=>!v.IsTemplate).Select(v=>new Dictionary<string,object>{{"id",v.Id.IntegerValue},{"name",v.Name},{"view_type",v.ViewType.ToString()},{"scale",v.Scale},{"level_id",v.GenLevel?.Id.IntegerValue}}).ToList();
            var worksets=new List<object>();
            try{foreach(Workset w in new FilteredWorksetCollector(doc).OfKind(WorksetKind.UserWorkset))worksets.Add(new Dictionary<string,object>{{"id",w.Id.IntegerValue},{"name",w.Name},{"kind",w.Kind.ToString()}});}catch{}
            var model=new Dictionary<string,object>{
                ["source_path"]=doc.PathName,["title"]=doc.Title,["project_name"]=doc.ProjectInformation?.Name,["project_number"]=doc.ProjectInformation?.Number,
                ["project_address"]=doc.ProjectInformation?.Address,["is_workshared"]=doc.IsWorkshared,["central_path"]=doc.IsWorkshared?doc.GetWorksharingCentralModelPath()?.CentralServerPath:null,
                ["element_count"]=all.Count,["category_counts"]=categoryCounts,["levels"]=levels,["grids"]=grids,["views"]=views,["worksets"]=worksets,
                ["elements"]=all.Select(x=>ElementRow(doc,x)).ToList()
            };
            var opts=new JsonSerializerOptions{WriteIndented=false};
            File.WriteAllText(_outputPath,JsonSerializer.Serialize(model,opts));
        }
    }
}
