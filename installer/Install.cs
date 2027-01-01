using System;
using System.Drawing;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Net;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using System.Windows.Forms;

[assembly:AssemblyTitle("Reel 四库完整版安装程序")]
[assembly:AssemblyProduct("Reel")]
[assembly:AssemblyVersion("2.1.7.0")]
[assembly:AssemblyFileVersion("2.1.7.0")]

public sealed class Block {
    public string name {get;set;}
    public long size {get;set;}
    public string sha256 {get;set;}
}
public sealed class Release {
    public string version {get;set;}
    public string baseUrl {get;set;}
    public string sha256 {get;set;}
    public long size {get;set;}
    public long unpacked {get;set;}
    public int files {get;set;}
    public Block[] parts {get;set;}
    public static Release Load() {
        using(var s = Assembly.GetExecutingAssembly().GetManifestResourceStream("reel.index"))
        using(var r = new StreamReader(s, Encoding.UTF8)) {
            return new JavaScriptSerializer().Deserialize<Release>(r.ReadToEnd());
        }
    }
}

// 提供可定位的 ZIP64 字节流。不在硬盘上再生成一次整包。
sealed class VolumeStream : Stream {
    readonly long[] start;
    readonly FileStream[] blocks;
    long pos;
    public VolumeStream(Release release, string folder) {
        start = new long[release.parts.Length+1];
        blocks = new FileStream[release.parts.Length];
        try {
            for(int i=0;i<blocks.Length;i++) {
                blocks[i] = File.Open(Path.Combine(folder,release.parts[i].name),FileMode.Open,FileAccess.Read,FileShare.Read);
                if(blocks[i].Length!=release.parts[i].size) throw new InvalidDataException("分段不完整。");
                start[i+1] = start[i]+blocks[i].Length;
            }
        } catch { Dispose(); throw; }
    }
    public override long Length { get { return start[blocks.Length]; } }
    public override bool CanRead {get {return true;}}
    public override bool CanSeek {get {return true;}}
    public override bool CanWrite {get {return false;}}
    public override void Flush() {}
    public override void SetLength(long v) {throw new NotSupportedException();}
    public override void Write(byte[] b,int o,int c) {throw new NotSupportedException();}
    public override long Position {
        get {return pos;}
        set {if(value<0) throw new IOException("无效的定位。");pos=value;}
    }
    public override long Seek(long n,SeekOrigin origin) {
        Position = n+(origin==SeekOrigin.Begin ? 0 : origin==SeekOrigin.End ? Length : pos);
        return pos;
    }
    public override int Read(byte[] b,int offset,int count) {
        if(pos>=Length || count==0) return 0;
        int i=Array.BinarySearch(start,pos);
        if(i<0) i=~i-1;
        var f=blocks[i];
        if(f.Position!=pos-start[i]) f.Position=pos-start[i];
        int got=f.Read(b,offset,(int)Math.Min((long)count,start[i+1]-pos));
        if(got==0) throw new EndOfStreamException();
        pos+=got;
        return got;
    }
    protected override void Dispose(bool disposing) {
        if(disposing) foreach(var f in blocks) if(f!=null) f.Dispose();
        base.Dispose(disposing);
    }
}

sealed class Installer {
    readonly Release rel=Release.Load();
    readonly CancellationToken stop;
    readonly Action<int,string> progress;
    readonly Stopwatch clock=Stopwatch.StartNew();
    long done, last=-400;
    public Installer(CancellationToken token, Action<int,string> notify) {
        stop=token; progress=notify;
        ServicePointManager.SecurityProtocol = SecurityProtocolType.Tls12;
        ServicePointManager.DefaultConnectionLimit = 8;
    }
    void Report(int percent,string state,bool force=false) {
        lock(clock) {
            if(force || clock.ElapsedMilliseconds-last>=140) {
                last=clock.ElapsedMilliseconds;
                progress(Math.Min(1000,Math.Max(0,percent)),state);
            }
        }
    }
    string Hash(Stream src,bool total) {
        using(var h=SHA256.Create()) {
            int count;
            var data=new byte[262144];
            while((count=src.Read(data,0,data.Length))>0) {
                stop.ThrowIfCancellationRequested();
                h.TransformBlock(data,0,count,null,0);
                if(total) Report(710+(int)(src.Position*90/rel.size),"正在核对完整压缩包的 SHA-256");
            }
            h.TransformFinalBlock(data,0,0);
            return BitConverter.ToString(h.Hash).Replace("-","").ToLowerInvariant();
        }
    }
    bool Verified(string path,Block part) {
        if(!File.Exists(path) || new FileInfo(path).Length!=part.size)return false;
        using(var f=File.OpenRead(path))return Hash(f,false)==part.sha256;
    }
    static void CheckDirectory(string path) {
        for(var p=new DirectoryInfo(path);p!=null;p=p.Parent)
            if(p.Exists && (p.Attributes & FileAttributes.ReparsePoint)!=0)
                throw new IOException("请选择普通本地文件夹，路径中不能有目录链接。");
    }
    void Track(long delta) {
        long current=Interlocked.Add(ref done,delta);
        Report((int)(current*710/rel.size),String.Format("下载并核对四库    {0:F2} / {1:F2} GB", current/1e9,rel.size/1e9));
    }
    void GetBlock(Block part,string folder, bool offline) {
        string final=Path.Combine(folder,part.name);
        if(Verified(final,part)) {Track(part.size);return;}
        if(offline) throw new IOException("离线文件缺少或校验未通过，需重新获取 "+part.name);
        if(File.Exists(final)) throw new IOException("缓存中已有损坏的文件，请移出后重试。\r\n"+final);
        for(int attempt=0;;attempt++) {
            stop.ThrowIfCancellationRequested();
            string temp=final+"."+Guid.NewGuid().ToString("N")+".partial";
            long received=0;
            try {
                var req=(HttpWebRequest)WebRequest.Create(rel.baseUrl+part.name);
                req.UserAgent="Reel-Full/"+rel.version;
                req.Timeout=60000;
                req.ReadWriteTimeout=90000;
                using(stop.Register(req.Abort))
                using(var res=(HttpWebResponse)req.GetResponse()) {
                    if(res.StatusCode!=HttpStatusCode.OK || res.ResponseUri.Scheme!="https") throw new IOException("下载地址返回异常。");
                    using(var src=res.GetResponseStream())
                    using(var dst=new FileStream(temp,FileMode.CreateNew,FileAccess.Write,FileShare.None,131072)) {
                        int count;
                        byte[] buf=new byte[131072];
                        while((count=src.Read(buf,0,buf.Length))!=0) {
                            stop.ThrowIfCancellationRequested();
                            if(received+count>part.size)throw new IOException("分段长度超过预期。");
                            dst.Write(buf,0,count);
                            received+=count;
                            Track(count);
                        }
                    }
                }
                if(!Verified(temp,part))throw new InvalidDataException("分段 SHA-256 或大小不符。");
                File.Move(temp,final);
                return;
            } catch(Exception e) {
                Track(-received);
                stop.ThrowIfCancellationRequested();
                if(attempt>=4)throw new IOException("暂未取得 "+part.name+"。已验证的分段会保留，稍后重试即可。\r\n"+e.Message,e);
                stop.WaitHandle.WaitOne((attempt+1)*1600);
            } finally {if(File.Exists(temp)) File.Delete(temp);}
        }
    }
    void Unpack(string folder,string stage) {
        using(var source=new VolumeStream(rel,folder)) {
            if(source.Length!=rel.size||Hash(source,true)!=rel.sha256)throw new InvalidDataException("完整压缩包校验未通过。");
            source.Position=0;
            Report(800,"正在读取完整清单",true);
            using(var zip=new ZipArchive(source,ZipArchiveMode.Read,true,Encoding.UTF8)) {
                if(zip.Entries.Count!=rel.files)throw new InvalidDataException("文件数量不符。");
                var data=new byte[131072];
                int i=0;
                long total=0;
                string prefix=Path.Combine(stage,"Reel")+Path.DirectorySeparatorChar;
                foreach(var entry in zip.Entries) {
                    stop.ThrowIfCancellationRequested();
                    string n=entry.FullName;
                    string path=Path.GetFullPath(Path.Combine(stage,n));
                    if(!n.StartsWith("Reel/",StringComparison.Ordinal)||n.Contains(":")||n.Contains("\\")||n.Contains("../")||!path.StartsWith(prefix,StringComparison.Ordinal))
                        throw new InvalidDataException("压缩包路径异常。");
                    Directory.CreateDirectory(Path.GetDirectoryName(path));
                    using(var src=entry.Open())
                    using(var target=new FileStream(path,FileMode.CreateNew,FileAccess.Write,FileShare.None,16384)) {
                        int got;
                        while((got=src.Read(data,0,data.Length))>0) {
                            stop.ThrowIfCancellationRequested();
                            total+=got;
                            if(total>rel.unpacked)throw new InvalidDataException("展开长度超出清单。");
                            target.Write(data,0,got);
                        }
                        if(target.Position!=entry.Length)throw new InvalidDataException("文件解压不完整。");
                    }
                    i++;
                    if(i%32==0)Report(800+i*199/rel.files,String.Format("正在解压    {0:N0} / {1:N0} 个文件",i,rel.files));
                }
                if(total!=rel.unpacked)throw new InvalidDataException("展开后总长度不符。");
            }
        }
    }
    static void ExtractHelper(string id,string path) {
        using(var data=Assembly.GetExecutingAssembly().GetManifestResourceStream(id))
        using(var file=new FileStream(path,FileMode.CreateNew,FileAccess.Write,FileShare.None))
            data.CopyTo(file);
    }
    // 更新只写本次解压创建的临时目录，完成后才由 Install 一次性移入目的地。
    void Update(string app) {
        string prefix=Path.GetFullPath(app).TrimEnd('\\')+"\\";
        Report(999,"正在核对新版工作台和转场要求",true);
        using(var raw=Assembly.GetExecutingAssembly().GetManifestResourceStream("reel.update"))
        using(var z=new ZipArchive(raw,ZipArchiveMode.Read,false,Encoding.UTF8)){
            var e=z.GetEntry("程序/发布清单.json");
            if(e==null)throw new InvalidDataException("缺更新清单。");
            System.Collections.Generic.Dictionary<string,object[]> map;
            using(var f=new StreamReader(e.Open(),Encoding.UTF8)){
                map=new JavaScriptSerializer(){MaxJsonLength=20000000}.Deserialize<System.Collections.Generic.Dictionary<string,object[]>>(f.ReadToEnd());
            }
            foreach(var entry in z.Entries){
                stop.ThrowIfCancellationRequested();
                string name=entry.FullName;
                string dst=Path.GetFullPath(Path.Combine(prefix,name));
                if(!dst.StartsWith(prefix,StringComparison.OrdinalIgnoreCase)||name.IndexOf(':')>=0||name.IndexOf('\\')>=0||name.Contains("../")||name.StartsWith("/")||entry.Length>32000000)
                    throw new InvalidDataException("更新文件路径或长度异常。");
                if(entry!=e&&(!map.ContainsKey(name)||Convert.ToInt64(map[name][1])!=entry.Length))
                    throw new InvalidDataException("缺少更新条目。");
                Directory.CreateDirectory(Path.GetDirectoryName(dst));
                using(var src=entry.Open())
                using(var writer=new FileStream(dst,FileMode.Create,FileAccess.Write))src.CopyTo(writer);
                if(entry!=e)using(var f=File.OpenRead(dst))
                    if(Hash(f,false)!=(string)map[name][0])throw new InvalidDataException("更新内容校验未通过。");
            }
        }
    }
    public string Install(string path,string offline) {
        if(String.IsNullOrWhiteSpace(path))throw new IOException("请选择安装目录。");
        string dest=Path.GetFullPath(path);
        string target=Path.Combine(dest,"Reel");
        if(dest.Length>78 || dest.StartsWith(@"\\",StringComparison.Ordinal)) throw new IOException(@"请选择较短的本地目录，例如 D:\Apps。");
        CheckDirectory(dest);
        if(Directory.Exists(target)||File.Exists(target)) throw new IOException("目录中已有 Reel，请直接打开原程序或换一个空目录。\r\n"+target);
        Directory.CreateDirectory(dest);
        string cache=offline??Path.Combine(dest,".reel-"+rel.sha256.Substring(0,12));
        CheckDirectory(cache);
        if(offline==null)Directory.CreateDirectory(cache);
        long need=rel.unpacked+768L*1024*1024;
        if(offline==null)foreach(var b in rel.parts)if(!File.Exists(Path.Combine(cache,b.name)))need+=b.size;
        var drive=new DriveInfo(Path.GetPathRoot(dest));
        if(drive.AvailableFreeSpace<need) throw new IOException("磁盘空间不足，请选择其他磁盘。");
        string exe=Path.Combine(target,"Reel.exe");
        Report(0,"正在准备四库和技能",true);
        using(var guard=new FileStream(Path.Combine(dest,".Reel-Setup.lock"),FileMode.CreateNew,FileAccess.Write,FileShare.None,1,FileOptions.DeleteOnClose)) {
            var opt=new ParallelOptions {MaxDegreeOfParallelism=4,CancellationToken=stop};
            Parallel.ForEach(rel.parts,opt,b=>GetBlock(b,cache,offline!=null));
            stop.ThrowIfCancellationRequested();
            string stage=Path.Combine(dest,".tmp-"+Guid.NewGuid().ToString("N").Substring(0,12));
            if(Directory.Exists(stage))throw new IOException("临时目录冲突。");
            Directory.CreateDirectory(stage);
            try {
                Unpack(cache,stage);
                string app=Path.Combine(stage,"Reel");
                if(!File.Exists(Path.Combine(app,"Reel.exe"))||!File.Exists(Path.Combine(app,@"技能\fangmu-motion\SKILL.md"))||!File.Exists(Path.Combine(app,@"程序\发布清单.json")))
                    throw new InvalidDataException("未找到完整入口。");
                stop.ThrowIfCancellationRequested();
                Update(app);
                ExtractHelper("reel.fang",Path.Combine(app,@"程序\fangmu.py"));
                ExtractHelper("reel.cmd",Path.Combine(app,"Fangmu.cmd"));
                Directory.Move(app,target);
            } finally {
                try { Directory.Delete(stage,true); }catch(IOException){}catch(UnauthorizedAccessException){}
            }
            if(offline==null)try {
                foreach(var b in rel.parts)File.Delete(Path.Combine(cache,b.name));
                Directory.Delete(cache,false);
            }catch(IOException){}catch(UnauthorizedAccessException){}
        }
        Report(1000,"校验通过，四库已就绪",true);
        return exe;
    }
}

