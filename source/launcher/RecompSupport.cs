Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
using System;
using System.IO;
using System.Text;
using System.Linq;
using System.Diagnostics;
using System.Globalization;
using System.Web.Script.Serialization;

partial class RomIntegrator {
    static void CheckTree(string root) {
        if((File.GetAttributes(root)&FileAttributes.ReparsePoint)!=0)
            throw new IOException("A setup directory is a link. Choose a regular data folder.");
        foreach(string entry in Directory.GetFileSystemEntries(root)) {
            if((File.GetAttributes(entry)&FileAttributes.ReparsePoint)!=0)
                throw new IOException("A setup directory contains a link.");
            if(Directory.Exists(entry))CheckTree(entry);
        }
    }
    static void RemoveStage(string path) {
        if(!Directory.Exists(path))return;
        CheckTree(path);DeleteOwnedStage(path);
    }
    static bool Prepared(string root,GameManifest manifest,string fingerprint) {
        string stamp=Path.Combine(root,"prepared.txt");
        if(!File.Exists(stamp)||File.ReadAllText(stamp)!=fingerprint)return false;
        foreach(var pair in new[]{Tuple.Create("assets",manifest.original),Tuple.Create("assets-enhanced",manifest.enhanced)})
            foreach(var file in pair.Item2) {
                string path=SafePath(root,pair.Item1+"/"+file.path);
                if(!File.Exists(path)||new FileInfo(path).Length!=file.size)return false;
            }
        return File.Exists(Path.Combine(root,"assets-enhanced","graphics-pack.json"));
    }
    public static int PrepareForLauncher(string source,string data) {
        // GUI-subsystem executable: inherited pipes work without a console/code-page change.
        Console.SetOut(new StreamWriter(Console.OpenStandardOutput(),new UTF8Encoding(false)){AutoFlush=true});
        Console.SetError(new StreamWriter(Console.OpenStandardError(),new UTF8Encoding(false)){AutoFlush=true});
        try {
            Support=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"support");
            Directory.CreateDirectory(data);CheckTree(data);
            string game=Path.Combine(data,"game"),next=Path.Combine(data,".prepare-next"),backup=Path.Combine(data,".prepare-backup");
            // Cancel kills the whole tree; repair a previous interrupted swap before proceeding.
            if(Directory.Exists(backup)&&!Directory.Exists(game))Directory.Move(backup,game);
            RemoveStage(backup);RemoveStage(next);
            foreach(string stage in Directory.GetDirectories(data,".frogger-import-*"))RemoveStage(stage);
            var serializer=new JavaScriptSerializer {MaxJsonLength=int.MaxValue};
            var manifest=serializer.Deserialize<GameManifest>(File.ReadAllText(Path.Combine(Support,"rom-manifest.json")));
            if(manifest==null||manifest.title!=Brand||manifest.original==null||manifest.enhanced==null)
                throw new InvalidDataException("The release's game manifest is invalid.");
            // Content version, independent of docs-only release numbers.
            string fingerprint=Hash(Encoding.UTF8.GetBytes("frogger-content-1\n"+HashFile(Path.Combine(Support,"rom-manifest.json"))+"\n"+HashFile(Path.Combine(Support,"graphics-pack.json"))));
            if(!String.IsNullOrEmpty(source)) {
                Console.WriteLine("progress 0 Checking your game copy");
                try {using(var input=new Source(source))foreach(var spec in manifest.original)input.Read(spec);}
                catch(Exception e) {
                    if(!(e is IOException||e is InvalidDataException||e is UnauthorizedAccessException||e is ArgumentException))throw;
                    Console.Error.WriteLine("wrong-input game "+e.Message.Replace('\r',' ').Replace('\n',' '));return 2;
                }
            }
            if(Prepared(game,manifest,fingerprint)){Console.WriteLine("progress 1 Already built");return 0;}
            if(String.IsNullOrEmpty(source))source=Path.Combine(game,"assets");
            if(!Directory.Exists(source)&&!File.Exists(source)) {
                Console.Error.WriteLine("wrong-input game Pick your original World XBLA package or extracted game folder.");return 2;
            }
            Progress=(value,text)=>Console.WriteLine("progress "+value.ToString("0.000",CultureInfo.InvariantCulture)+" "+text);
            Prepare(source,next,manifest);
            File.WriteAllText(Path.Combine(next,"prepared.txt"),fingerprint,new UTF8Encoding(false));
            if(Directory.Exists(game))Directory.Move(game,backup);
            Directory.Move(next,game);
            RemoveStage(backup);
            Console.WriteLine("progress 1 Game ready");return 0;
        } catch(Exception e) {Console.Error.WriteLine("Setup failed: "+e.Message);return 1;}
        finally {Progress=null;}
    }
}

static class RecompSupport {
    public static string DataRoot {
        get {string data=Environment.GetEnvironmentVariable("RECOMPLAUNCHER_DATA");
            return String.IsNullOrWhiteSpace(data)?AppDomain.CurrentDomain.BaseDirectory:Path.GetFullPath(data);}
    }
    public static int Run(string[] args) {
        string source=null;
        foreach(string arg in args) {
            if(arg.StartsWith("--game="))source=arg.Substring(7);
            else if(arg!="--prepare"&&arg!="--play") {Console.Error.WriteLine("Unknown option: "+arg);return 1;}
        }
        if(args.Contains("--prepare"))return RomIntegrator.PrepareForLauncher(source,DataRoot);
        string game=Path.Combine(DataRoot,"game");
        if(!File.Exists(Path.Combine(game,"prepared.txt"))) {
            Console.Error.WriteLine("Game data is missing. Run Easy Setup with your World XBLA copy first.");return 2;
        }
        var preferences=GraphicsPreferences.Load(Path.Combine(DataRoot,"userdata","graphics.ini"),0);
        if(Environment.GetEnvironmentVariable("RECOMPLAUNCHER_MODE")=="bigpicture")preferences.Fullscreen=true;
        var start=GraphicsLauncher.GameStartInfo(preferences,game,DataRoot);
        // Remain alive: RecompLauncher tracks play time, then backs up saves when this exits.
        using(var process=Process.Start(start)){process.WaitForExit();return process.ExitCode;}
    }
}

