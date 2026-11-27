using System;
using Autodesk.Revit.DB;
class CheckRvtVersion {
    static void Main(string[] args) {
        foreach (var path in args) {
            try {
                using (BasicFileInfo info = BasicFileInfo.Extract(path)) {
                    Console.WriteLine(path + "\t" + info.Format + "\t" + info.IsWorkshared + "\t" + info.IsCentral + "\t" + info.CentralPath + "\t" + info.Username + "\t" + info.SavedInVersion);
                }
            } catch (Exception ex) { Console.WriteLine(path + "\tERROR\t" + ex.GetType().Name + "\t" + ex.Message); }
        }
    }
}
