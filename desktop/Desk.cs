using System;
using System.Text;
using System.IO;
using System.IO.Compression;
using System.Threading.Tasks;
using System.Drawing;
using System.Diagnostics;
using System.Windows.Forms;
using System.Web.Script.Serialization;
using System.Collections.Generic;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;
public partial class DesktopApp:Form {
 string bin,storage,skill,location;
 bool local,ready,closing,canClose;
 Process backend;
 WebView2 view=new WebView2();
 JavaScriptSerializer js=new JavaScriptSerializer(){MaxJsonLength=32000000};
 System.Threading.SemaphoreSlim gate=new System.Threading.SemaphoreSlim(1);
 public static void Run(string folder,string state,string personal,string title){
  using(var app=new DesktopApp(folder,state,personal,title))Application.Run(app);
 }
 public DesktopApp(string folder,string state,string personal,string title){
  bin=folder;storage=state;skill=personal;local=personal.Length>0;
  Text=title;Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);BackColor=Color.FromArgb(248,247,242);
  AutoScaleMode=AutoScaleMode.None;
  StartPosition=FormStartPosition.Manual;
  WindowState=FormWindowState.Normal;
  Bounds=OpeningBounds(Screen.FromPoint(startPoint).WorkingArea,96);
  view.Dock=DockStyle.Fill;view.DefaultBackgroundColor=BackColor;Controls.Add(view);
  Directory.CreateDirectory(storage);
  Shown+=Start;FormClosing+=ClosingApp;FormClosed+=delegate{StopWorker();};
#if VERIFY
  ShowInTaskbar=false;Opacity=0;
#endif
 }
 [System.Runtime.InteropServices.DllImport("user32.dll")]
 static extern uint GetDpiForWindow(IntPtr hwnd);
 readonly Point startPoint=Cursor.Position;
 bool arranged;
 static int Px(int value,int dpi){return (int)Math.Round(value*dpi/96.0);}
 static Size FloorSize(Rectangle area,int dpi){
  return new Size(Math.Min(area.Width,Px(688,dpi)),Math.Min(area.Height,Px(480,dpi)));
 }
 static Rectangle OpeningBounds(Rectangle area,int dpi){
  Size min=FloorSize(area,dpi);
  int width=Math.Max(min.Width,Math.Min(Px(1490,dpi),(int)Math.Round(area.Width*.91)));
  int height=Math.Max(min.Height,Math.Min(Px(972,dpi),(int)Math.Round(area.Height*.92)));
  return new Rectangle(area.X+(area.Width-width)/2,area.Y+(area.Height-height)/2,width,height);
 }
 int ScreenDpi(){
  try{uint dpi=GetDpiForWindow(Handle);if(dpi>0)return (int)dpi;}
  catch(EntryPointNotFoundException){}
  using(Graphics g=CreateGraphics())return Math.Max(96,(int)Math.Round(g.DpiX));
 }
 protected override void OnLoad(EventArgs e){
  base.OnLoad(e);
  var area=Screen.FromPoint(startPoint).WorkingArea;
  int dpi=ScreenDpi();
  MinimumSize=FloorSize(area,dpi);
  Bounds=OpeningBounds(area,dpi);
  arranged=true;
 }
 [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)]
 struct SuggestedBounds { public int Left,Top,Right,Bottom; }
 // 再次点击启动器时唤回已有窗口，保持用户手动调整的尺寸。
 const int CenterExisting=0x8000+211;
 void RestoreCentered(){
  if(!arranged||!Enabled||IsDisposed||closing)return;
  var area=Screen.FromPoint(Cursor.Position).WorkingArea;
  if(WindowState!=FormWindowState.Normal)WindowState=FormWindowState.Normal;
  if(Screen.FromHandle(Handle).WorkingArea!=area){
   var first=OpeningBounds(area,ScreenDpi());
   Location=first.Location;
  }
  MinimumSize=FloorSize(area,ScreenDpi());
  int w=Math.Min(area.Width,Width),h=Math.Min(area.Height,Height);
  SetBounds(area.Left+(area.Width-w)/2,area.Top+(area.Height-h)/2,w,h);
 }
 protected override void WndProc(ref Message msg){
  if(msg.Msg==CenterExisting){RestoreCentered();msg.Result=IntPtr.Zero;return;}
  const int DpiChanged=0x02E0;
  if(msg.Msg==DpiChanged && arranged && msg.LParam!=IntPtr.Zero){
   var r=(SuggestedBounds)System.Runtime.InteropServices.Marshal.PtrToStructure(msg.LParam,typeof(SuggestedBounds));
   var next=Rectangle.FromLTRB(r.Left,r.Top,r.Right,r.Bottom);
   var area=Screen.FromRectangle(next).WorkingArea;
   int dpi=(int)(msg.WParam.ToInt64()&65535);
   MinimumSize=FloorSize(area,dpi);
   base.WndProc(ref msg);
   if(WindowState==FormWindowState.Normal){
    int w=Math.Max(MinimumSize.Width,Math.Min(area.Width,next.Width));
    int h=Math.Max(MinimumSize.Height,Math.Min(area.Height,next.Height));
    SetBounds(Math.Max(area.Left,Math.Min(next.Left,area.Right-w)),Math.Max(area.Top,Math.Min(next.Top,area.Bottom-h)),w,h);
   }
   return;
  }
  base.WndProc(ref msg);
 }

 void StopWorker(){
  if(backend!=null)try{backend.StandardInput.Close();backend.WaitForExit(1250);backend.Dispose();}catch{}backend=null;
 }
 void Worker(){
  var pi=new ProcessStartInfo(Path.Combine(bin,"python","python.exe"),"-B -X utf8 -I worker.py");
  pi.WorkingDirectory=bin;pi.UseShellExecute=false;pi.CreateNoWindow=true;
  pi.RedirectStandardInput=true;pi.RedirectStandardOutput=true;pi.RedirectStandardError=true;
  pi.StandardOutputEncoding=Encoding.UTF8;pi.StandardErrorEncoding=Encoding.UTF8;
  pi.EnvironmentVariables["FD_DATA"]=storage;pi.EnvironmentVariables["FD_LIVE"]=skill;
#if VERIFY
  if(!local){ pi.EnvironmentVariables["LOCALAPPDATA"]=Path.GetDirectoryName(storage);pi.EnvironmentVariables["USERPROFILE"]=Path.GetDirectoryName(storage); }
#endif
  backend=Process.Start(pi);backend.BeginErrorReadLine();
 }
 async Task<string> Send(string raw){
  await gate.WaitAsync();
  try{
   if(backend==null||backend.HasExited){StopWorker();Worker();}
   var bytes=Encoding.UTF8.GetBytes(raw+"\n");
   var s=backend.StandardInput.BaseStream;
   await s.WriteAsync(bytes,0,bytes.Length);await s.FlushAsync();
   Task<string> line=backend.StandardOutput.ReadLineAsync();
   if(await Task.WhenAny(line,Task.Delay(94000))!=line){StopWorker();throw new Exception("本地服务没有响应。");}
   var result=await line;if(String.IsNullOrEmpty(result))throw new Exception("工作台未能读取本机数据。请关闭后重试。");
   return result;
  } finally{gate.Release();}
 }
 bool MainUrl(string url){
  Uri u;return Uri.TryCreate(url,UriKind.Absolute,out u)&&u.IsFile&&String.IsNullOrEmpty(u.Host)&&String.Equals(u.LocalPath,location,StringComparison.OrdinalIgnoreCase);
 }
 async void Start(object sender,EventArgs e){
  try{
   location=Path.Combine(storage,"Reel.html");
   CoreWebView2Environment.SetLoaderDllFolderPath(bin);
   var init=Send("{\"op\":\"init\"}");
   var env=await CoreWebView2Environment.CreateAsync(null,Path.Combine(storage,"Browser"),null);
   await view.EnsureCoreWebView2Async(env);
   var core=view.CoreWebView2;
   core.Settings.AreDevToolsEnabled=false;core.Settings.AreDefaultContextMenusEnabled=false;
   core.Settings.IsStatusBarEnabled=false;core.Settings.AreHostObjectsAllowed=false;
   core.Settings.IsGeneralAutofillEnabled=false;core.Settings.IsPasswordAutosaveEnabled=false;
   core.PermissionRequested+=(o,a)=>{a.State=CoreWebView2PermissionState.Deny;};
   var reply=await init;
   if(reply.Contains("\"error\":"))throw new Exception("本机工作区未能初始化，原数据已保留。");
   string start=File.ReadAllText(Path.Combine(bin,"desktop.js"),Encoding.UTF8);
   await core.AddScriptToExecuteOnDocumentCreatedAsync("if(window.top===window&&location.protocol==='file:'){window.__fdInit="+reply+";\n"+start+"\n}");
   core.NavigationStarting+=(o,a)=>{if(!MainUrl(a.Uri))a.Cancel=true;};
   core.NewWindowRequested+=(o,a)=>{
    a.Handled=true;if(!a.IsUserInitiated||!MainUrl(core.Source))return;
    Uri u;if(!Uri.TryCreate(a.Uri,UriKind.Absolute,out u))return;
    try{
     if(u.Scheme=="https")Process.Start(new ProcessStartInfo(u.AbsoluteUri){UseShellExecute=true});
     else if(u.IsFile&&String.IsNullOrEmpty(u.Host)&&!u.IsUnc){
      string path=u.LocalPath;
      if(File.Exists(path)&&path.IndexOf('"')<0)Process.Start(new ProcessStartInfo("explorer.exe","/select,\""+path+"\""){UseShellExecute=false});
      else if(Directory.Exists(path))Folder(path);
     }
    }catch{}
   };
   core.WebMessageReceived+=Message;
   core.NavigationCompleted+=async (o,a)=>{
    if(!a.IsSuccess){Fail("页面加载失败，已保留本机工作区。");return;}
    ready=true;
#if VERIFY
    await Probe();
#else
    await Task.Yield();
#endif
   };
#if VERIFY
   string stage=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"..","guest");
   if(!File.Exists(Path.Combine(stage,"use-installed"))){
    string page=File.ReadAllText(location,Encoding.UTF8);
    foreach(string n in new string[]{"film.js","tree.js","branches.js","pins.js","hub.js","studio.css"}){
     string prod=Path.GetFullPath(Path.Combine(bin,"..","技能","make-vertical-tutorial","assets",n));
     string tmp=Path.GetFullPath(Path.Combine(stage,n));
     page=page.Replace(new Uri(prod).AbsoluteUri,new Uri(tmp).AbsoluteUri);
    }
    File.WriteAllText(location,page,Encoding.UTF8);
   }
#endif
   core.Navigate(new Uri(location).AbsoluteUri);

  }catch(Exception ex){Fail(ex is WebView2RuntimeNotFoundException?"请先安装 Microsoft Edge WebView2 运行时，再打开软件。\nhttps://developer.microsoft.com/microsoft-edge/webview2/":ex.ToString());}
 }
 void Fail(string text){
#if VERIFY
  File.WriteAllText(Path.Combine(storage,"error.txt"),text);
#else
  MessageBox.Show(this,text,Text,MessageBoxButtons.OK,MessageBoxIcon.Warning);
#endif
  canClose=true;Close();
 }
 void Folder(string dir){
  if(Directory.Exists(dir)&&dir.IndexOf('"')<0)Process.Start(new ProcessStartInfo("explorer.exe","\""+dir+"\""){UseShellExecute=false});
 }
}
