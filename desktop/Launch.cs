using System;
using System.Text;
using System.IO;
using System.Reflection;
using System.Threading;
using System.Windows.Forms;
using System.Runtime.InteropServices;
[assembly:AssemblyTitle("Reel")]
[assembly:AssemblyProduct("Reel")]
[assembly:AssemblyDescription("Reel · 四库完整版")]
[assembly:AssemblyVersion("2.1.4.0")]
[assembly:AssemblyFileVersion("2.1.4.0")]
class Launch {
 [DllImport("shell32.dll",CharSet=CharSet.Unicode)] static extern int SetCurrentProcessExplicitAppUserModelID(string name);
 [DllImport("user32.dll")] static extern bool ShowWindow(IntPtr h,int n);
 [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern IntPtr FindWindow(string c,string t);
 [DllImport("user32.dll")] static extern bool PostMessage(IntPtr window,int message,IntPtr wparam,IntPtr lparam);
 [STAThread] static void Main(string[] args) {
  Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
  string title="Reel";
  try {
   string home=Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
   string app=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"FrameDesk");
   string root=AppDomain.CurrentDomain.BaseDirectory;
   bool personal=false;
   string live=Path.Combine(home,".codex","skills","make-vertical-tutorial");
#if OWNER
   personal=true;
   root=File.ReadAllText(Path.Combine(app,"完整程序位置.txt"),Encoding.UTF8).Trim();
#endif
#if VERIFY
   app=Path.Combine(root,"..","验收隔离区");
   app=Path.GetFullPath(app);
   personal=Array.IndexOf(args,"--owner")>=0;
   title+=" 验收";
#endif
   string mode=personal?"Personal":"Complete";
   title+="  ·  "+(personal?"本机工作台":"四库完整版");
   string id="Studio.Reel."+mode;
#if VERIFY
   id+=".Verify";
#endif
   SetCurrentProcessExplicitAppUserModelID(id);
   bool created;
   using(var mutex=new Mutex(true,@"Local\"+id,out created)){
    if(!created){IntPtr old=FindWindow(null,title);if(old!=IntPtr.Zero){ShowWindow(old,9);PostMessage(old,0x8000+211,IntPtr.Zero,IntPtr.Zero);SetForegroundWindow(old);}return;}
    string bin=Path.GetFullPath(Path.Combine(root,"程序"));
    if(!File.Exists(Path.Combine(bin,"Desk.dll"))||!File.Exists(Path.Combine(root,"技能","make-vertical-tutorial","assets","library.js")))
     throw new Exception("请先将完整压缩包解压到本机较短的目录。请把启动程序、程序、技能和资源文件夹保留在一起。");
    AppDomain.CurrentDomain.AssemblyResolve+=(s,a)=>{string n=new AssemblyName(a.Name).Name;
     if(n=="Microsoft.Web.WebView2.WinForms"||n=="Microsoft.Web.WebView2.Core")return Assembly.LoadFrom(Path.Combine(bin,n+".dll"));return null;};
    Environment.CurrentDirectory=bin;
#if VERIFY
    string lib="Verify.dll";
#else
    string lib="Desk.dll";
#endif
    Assembly.LoadFrom(Path.Combine(bin,lib)).GetType("DesktopApp").GetMethod("Run").Invoke(null,new object[]{bin,Path.Combine(app,mode),personal?live:"",title});
   }
  }catch(Exception e){
#if VERIFY
   File.WriteAllText(Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"../验收错误.txt"),e.ToString());
#else
   MessageBox.Show("无法打开工作台。\n"+e.GetBaseException().Message,title,MessageBoxButtons.OK,MessageBoxIcon.Error);
#endif
  }
 }
}
