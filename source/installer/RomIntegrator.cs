Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
using System;
using System.IO;
using System.Text;
using System.Collections.Generic;
using System.Security.Cryptography;
using System.IO.Compression;
using System.Web.Script.Serialization;
#if !RECOMP_LAUNCHER
[assembly: System.Reflection.AssemblyVersion("1.0.8.0")]
[assembly: System.Reflection.AssemblyFileVersion("1.0.8.0")]
[assembly: System.Reflection.AssemblyInformationalVersion("1.0.8")]
#endif

public class GameFile { public string path; public long size; public string sha256; public string patch; }
public class GameManifest { public string title; public GameFile[] original; public GameFile[] enhanced; }
partial class RomIntegrator {
    const string Brand="Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix";
    static string Support=AppDomain.CurrentDomain.BaseDirectory;
    static Action<double,string> Progress;
    static string Hash(byte[] data) { using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(data)).Replace("-","").ToLowerInvariant(); }
    static string HashFile(string path) { using(var f=File.OpenRead(path))using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(f)).Replace("-","").ToLowerInvariant(); }
    static long BE(byte[] d,int p,int count) { long v=0;for(int i=0;i<count;i++)v=(v<<8)|d[p+i];return v; }
    static int LE3(byte[] d,int p) {return d[p]|d[p+1]<<8|d[p+2]<<16;}
    static string SafePath(string root,string relative) {
        if(String.IsNullOrEmpty(relative)||Path.IsPathRooted(relative))throw new InvalidDataException("Invalid data path.");
        string normalized=relative.Replace('/',Path.DirectorySeparatorChar);
        string full=Path.GetFullPath(Path.Combine(root,normalized));
        string prefix=Path.GetFullPath(root).TrimEnd(Path.DirectorySeparatorChar)+Path.DirectorySeparatorChar;
        if(!full.StartsWith(prefix,StringComparison.OrdinalIgnoreCase))throw new InvalidDataException("Data path escapes its destination.");
        return LongPath(full);
    }
    static string LongPath(string path) {
        if(path.StartsWith(@"\\?\"))return path;
        path=Path.GetFullPath(path);
        if(path.StartsWith(@"\\"))return @"\\?\UNC\"+path.Substring(2);
        return @"\\?\"+path;
    }
    class Source : IDisposable {
        FileStream package;string folder;long dataBase;
        class Entry {public int block;public int size;}
        Dictionary<string,Entry> files=new Dictionary<string,Entry>(StringComparer.OrdinalIgnoreCase);
        byte[] At(long offset,int size) {
            if(offset<0||size<0||offset>package.Length-size)throw new InvalidDataException("ROM contains an out-of-range block.");
            package.Position=offset;byte[] d=new byte[size];int n=0;
            while(n<size){int got=package.Read(d,n,size-n);if(got==0)throw new EndOfStreamException();n+=got;}return d;
        }
        long Offset(int block) {
            if(block<0||block>=0xffffff)throw new InvalidDataException("Invalid ROM block number.");
            long physical=block,level=170;
            for(int i=0;i<3;i++){physical+=(block+level)/level;if(block<level)break;level*=170;}
            return dataBase+physical*4096;
        }
        int Next(int block) {
            long table=block<170?0:(block/170)*171L+block/28900+1;
            if(block>=28900)table++;
            return (int)BE(At(dataBase+table*4096+(block%170)*24+21,3),0,3);
        }
        byte[] Chain(int block,int size) {
            if(size<0||size>512*1024*1024)throw new InvalidDataException("Unsupported ROM file size.");
            byte[] result=new byte[size];int n=0;var seen=new HashSet<int>();
            while(n<size){if(block==0xffffff||!seen.Add(block))throw new InvalidDataException("Truncated or cyclic ROM block chain.");int len=Math.Min(4096,size-n);byte[] chunk=At(Offset(block),len);Buffer.BlockCopy(chunk,0,result,n,len);n+=len;if(n<size)block=Next(block);}
            return result;
        }
        public Source(string source) {
            if(Directory.Exists(source)){folder=Path.GetFullPath(source);if(!File.Exists(SafePath(folder,"default.xex")))throw new InvalidDataException("Choose the extracted folder containing default.xex and Media.");return;}
            if(!File.Exists(source))throw new FileNotFoundException("The selected ROM package does not exist.");
            package=new FileStream(source,FileMode.Open,FileAccess.Read,FileShare.Read);
            try {
                byte[] header=At(0,0x39d);string magic=Encoding.ASCII.GetString(header,0,4);
                if(magic!="LIVE"&&magic!="PIRS"&&magic!="CON ")throw new InvalidDataException("Select an Xbox Live Arcade LIVE/PIRS/CON package, not an ISO, ZIP or emulator save.");
                dataBase=(BE(header,0x340,4)+4095)&~4095L;
                if(header[0x379]!=0x24||(header[0x37b]&1)==0)throw new InvalidDataException("Unsupported STFS hash-table mode. Use the original XBLA LIVE package or an extracted game folder.");
                int count=header[0x37c]|header[0x37d]<<8;if(count<1||count>4096)throw new InvalidDataException("Invalid ROM file table.");
                byte[] table=Chain(LE3(header,0x37e),count*4096);
                string[] paths=new string[table.Length/64];bool[] directories=new bool[paths.Length];
                for(int slot=0;slot<paths.Length;slot++) {
                    int p=slot*64;if(table[p]==0)continue;int length=table[p+40]&63;
                    if(length<1||length>40)throw new InvalidDataException("Invalid ROM file name.");
                    string name=new UTF8Encoding(false,true).GetString(table,p,length);
                    if(name=="."||name==".."||name.IndexOfAny(Path.GetInvalidFileNameChars())>=0||name.IndexOfAny(new char[]{'/','\\',':'})>=0)throw new InvalidDataException("Unsafe ROM file name.");
                    int parent=(int)BE(table,p+50,2);string relative=name;
                    if(parent!=65535){if(parent>=slot||paths[parent]==null||!directories[parent])throw new InvalidDataException("Invalid ROM parent directory.");relative=paths[parent]+"/"+name;}
                    paths[slot]=relative;directories[slot]=(table[p+40]&128)!=0;
                    if(!directories[slot]){if(files.ContainsKey(relative))throw new InvalidDataException("Duplicate ROM path.");files.Add(relative,new Entry{block=LE3(table,p+47),size=checked((int)BE(table,p+52,4))});}
                }
            } catch {package.Dispose();package=null;throw;}
        }
        public byte[] Read(GameFile spec) {
            byte[] content;
            if(folder!=null){string path=SafePath(folder,spec.path);if(!File.Exists(path))throw new FileNotFoundException("Required game file is missing: "+spec.path);if(new FileInfo(path).Length!=spec.size)throw new InvalidDataException("Game file size does not match: "+spec.path);content=File.ReadAllBytes(path);}
            else {Entry e;if(!files.TryGetValue(spec.path,out e))throw new InvalidDataException("Required file is missing from the ROM: "+spec.path);if(e.size!=spec.size)throw new InvalidDataException("The ROM is not the supported World/XBLA build: "+spec.path);content=Chain(e.block,e.size);}
            if(content.LongLength!=spec.size||Hash(content)!=spec.sha256)throw new InvalidDataException("ROM verification failed for "+spec.path+". Use the unmodified World/XBLA game data; do not select the HD assets folder.");
            return content;
        }
        public void Dispose(){if(package!=null)package.Dispose();}
    }
    static void CopyExact(Stream input,Stream output,long length) {
        if(length<0)throw new InvalidDataException("Negative patch length.");byte[] buffer=new byte[65536];
        while(length>0){int n=input.Read(buffer,0,(int)Math.Min(length,buffer.Length));if(n==0)throw new EndOfStreamException("Truncated graphics patch.");output.Write(buffer,0,n);length-=n;}
    }
    static void Patch(string original,string destination,GameFile target) {
        string patch=SafePath(Support,target.patch);
        using(var input=File.OpenRead(original))using(var compressed=File.OpenRead(patch))using(var gzip=new GZipStream(compressed,CompressionMode.Decompress))using(var reader=new BinaryReader(gzip))using(var output=File.Create(destination)) {
            if(Encoding.ASCII.GetString(reader.ReadBytes(8))!="FGHD0001")throw new InvalidDataException("Invalid HD patch header.");
            long written=0;
            while(true){byte op=reader.ReadByte();if(op==255)break;
                if(op==1){long offset=reader.ReadInt64();int length=reader.ReadInt32();if(offset<0||length<0||offset>input.Length-length||length>target.size-written)throw new InvalidDataException("Invalid HD copy range.");input.Position=offset;CopyExact(input,output,length);written+=length;}
                else if(op==0){int length=reader.ReadInt32();if(length<0||length>target.size-written)throw new InvalidDataException("Invalid HD literal range.");CopyExact(gzip,output,length);written+=length;}
                else throw new InvalidDataException("Unknown HD patch operation.");
            }
            if(written!=target.size||gzip.ReadByte()!=-1)throw new InvalidDataException("HD patch output length mismatch.");
        }
        if(HashFile(destination)!=target.sha256)throw new InvalidDataException("HD output verification failed: "+target.path);
    }
    static void DeleteOwnedStage(string stage) {
        foreach(string entry in Directory.GetFileSystemEntries(LongPath(stage))) {
            FileAttributes attributes=File.GetAttributes(entry);
            if((attributes&FileAttributes.ReparsePoint)!=0)throw new IOException("Unexpected link in installer staging directory.");
            if((attributes&FileAttributes.Directory)!=0)DeleteOwnedStage(entry);else File.Delete(entry);
        }
        Directory.Delete(LongPath(stage));
    }
    static void Prepare(string source,string output,GameManifest manifest) {
        output=Path.GetFullPath(output);if(Directory.Exists(output)||File.Exists(output))throw new IOException("The prepared-data destination already exists.");
        string parent=Path.GetDirectoryName(output);Directory.CreateDirectory(LongPath(parent));
        string stage=Path.Combine(parent,".frogger-import-"+Guid.NewGuid().ToString("N"));Directory.CreateDirectory(LongPath(stage));
        try {
            int count=0,total=manifest.original.Length+manifest.enhanced.Length;
            using(var input=new Source(source))foreach(GameFile spec in manifest.original){byte[] data=input.Read(spec);string path=SafePath(stage,"assets/"+spec.path);Directory.CreateDirectory(Path.GetDirectoryName(path));File.WriteAllBytes(path,data);if(Progress!=null)Progress(.1+.8*++count/total,"Importing "+spec.path);}
            foreach(GameFile target in manifest.enhanced){string original=SafePath(stage,"assets/"+target.path);string destination=SafePath(stage,"assets-enhanced/"+target.path);Directory.CreateDirectory(Path.GetDirectoryName(destination));if(String.IsNullOrEmpty(target.patch))File.Copy(original,destination);else Patch(original,destination,target);if(new FileInfo(destination).Length!=target.size||HashFile(destination)!=target.sha256)throw new InvalidDataException("Integrated game data failed verification: "+target.path);if(Progress!=null)Progress(.1+.8*++count/total,"Preparing HD "+target.path);}
            string pack=File.ReadAllText(Path.Combine(Support,"graphics-pack.json"));File.WriteAllText(SafePath(stage,"assets-enhanced/graphics-pack.json"),pack,new UTF8Encoding(false));
            Directory.Move(LongPath(stage),LongPath(output));
        } finally {if(Directory.Exists(stage))try{DeleteOwnedStage(stage);}catch{}}
    }
#if !RECOMP_LAUNCHER
    static int Main(string[] args) {
        string report=null;
        try {
            if(args.Length<2)throw new ArgumentException("Usage: RomIntegrator validate <ROM-or-folder> [report] | prepare <ROM-or-folder> <new-output-folder> [report]");
            report=args.Length>=(args[0]=="prepare"?4:3)?args[args.Length-1]:null;
            var serializer=new JavaScriptSerializer();serializer.MaxJsonLength=int.MaxValue;
            GameManifest manifest=serializer.Deserialize<GameManifest>(File.ReadAllText(Path.Combine(Support,"rom-manifest.json")));
            if(manifest==null||manifest.title!=Brand||manifest.original==null||manifest.enhanced==null)throw new InvalidDataException("Installer game manifest is invalid.");
            if(args[0]=="validate"){using(var input=new Source(args[1]))foreach(var spec in manifest.original)input.Read(spec);}
            else if(args[0]=="prepare"&&args.Length>=3)Prepare(args[1],args[2],manifest);
            else throw new ArgumentException("Unknown ROM integration command.");
            if(report!=null)File.WriteAllText(report,"Game data verified successfully.",new UTF8Encoding(false));return 0;
        } catch(Exception error) {string message=error.Message;
            if(error is PathTooLongException)message="A ROM or temporary-data path is too long. Use a shorter folder path.";
            else if(error is UnauthorizedAccessException)message="Access to the ROM or temporary-data folder was denied. Choose a readable ROM and writable installation location.";
            else if(error is DirectoryNotFoundException)message="A required ROM or temporary-data directory could not be accessed.";
            Console.Error.WriteLine(error.ToString());if(report!=null)try{File.WriteAllText(report,message,new UTF8Encoding(false));}catch{}return 1;}
    }
#endif
}

