using System;
using System.IO;
using System.Text;
using System.IO.Compression;
using System.Windows.Forms;
using System.Diagnostics;
using System.Threading.Tasks;
using System.Collections.Generic;
using Microsoft.Web.WebView2.Core;
public partial class DesktopApp {
 async void Message(object sender,CoreWebView2WebMessageReceivedEventArgs e){
  if(!MainUrl(e.Source))return;
  int id=0;
  try{
   string raw=e.WebMessageAsJson;if(raw.Length>16000000)return;
   var req=js.Deserialize<Dictionary<string,object>>(raw);
   id=Convert.ToInt32(req["serial"]);string op=req["op"] as string,answer;
   switch(op){
    case "tree":case "assistants":case "materials":case "remove":
     answer=await Send(raw);break;
    case "notes":{
     var note=(Dictionary<string,object>)req["data"];
     string title=(string)note["title"],body=(string)note["text"],dest;
     foreach(char c in Path.GetInvalidFileNameChars())title=title.Replace(c,'-');
     if(title.Length>70)title=title.Substring(0,70);
#if VERIFY
     dest=Path.Combine(storage,"测试笔记.md");
#else
     using(var save=new SaveFileDialog{Filter="Markdown 文档|*.md",FileName=title+"-制作思路.md",DefaultExt="md",Title="导出制作思路",AddExtension=true}){
      if(save.ShowDialog(this)!=DialogResult.OK){answer="null";break;}
      dest=save.FileName;
      if(!String.Equals(Path.GetExtension(dest),".md",StringComparison.OrdinalIgnoreCase))throw new InvalidDataException();
     }
#endif
     string tmp=dest+"."+Guid.NewGuid().ToString("N")+".tmp";
     try{
      File.WriteAllText(tmp,body,new UTF8Encoding(true));
      if(File.Exists(dest))File.Replace(tmp,dest,null);else File.Move(tmp,dest);
     }finally{if(File.Exists(tmp))File.Delete(tmp);}
     answer="true";break;
    }
    case "take":{
     string folder;
#if VERIFY
     folder=Path.Combine(Path.GetDirectoryName(storage),"取用测试");Directory.CreateDirectory(folder);
#else
     using(var dlg=new FolderBrowserDialog{Description="选择放置副本的工作文件夹，原始文件会保留",ShowNewFolderButton=true}){
      if(dlg.ShowDialog(this)!=DialogResult.OK){answer="null";break;}
      folder=dlg.SelectedPath;
     }
#endif
     answer=await Send(js.Serialize(new {op="take",data=req["data"],folder=folder}));break;
    }
    case "import":
     using(var d=new OpenFileDialog{Filter="视频和图片|*.mp4;*.webm;*.m4v;*.png;*.jpg;*.jpeg;*.webp;*.gif;*.bmp;*.avif",Title="选择本机素材，保留原件位置",Multiselect=true}){
      if(d.ShowDialog(this)!=DialogResult.OK)answer="null";
      else answer=await Send(js.Serialize(new {op="import",files=d.FileNames}));
     }break;
    case "files":Folder(local?skill:Path.Combine(Path.GetDirectoryName(bin),"技能","make-vertical-tutorial"));answer="true";break;
    case "reelWorkspace":{
     string folder=Path.Combine(storage,"Reel 工作区");
     if(local||!Directory.Exists(folder)||!File.Exists(Path.Combine(folder,"AGENTS.md"))||(File.GetAttributes(folder)&FileAttributes.ReparsePoint)!=0)throw new InvalidDataException("未找到专用工作区。");
     Folder(folder);answer="true";break;
    }
    case "workspace":Folder(storage);answer="true";break;
    case "settings":Folder(Path.Combine(bin,"声明"));answer="true";break;
    case "samples":if(local)Process.Start(new ProcessStartInfo(Path.Combine(Path.GetDirectoryName(bin),"Reel.exe")){UseShellExecute=false});answer="true";break;
    case "flushed":canClose=true;BeginInvoke(new Action(Close));return;
    default:return;
   }
   if(!IsDisposed&&view.CoreWebView2!=null)view.CoreWebView2.PostWebMessageAsJson("{\"serial\":"+id+",\"result\":"+answer+"}");
  }catch(Exception){
   if(!IsDisposed&&view.CoreWebView2!=null)view.CoreWebView2.PostWebMessageAsJson(js.Serialize(new {serial=id,error="未能完成。请检查原件、文件夹写入权限和可用磁盘空间。"}));
  }
 }
 async void ClosingApp(object sender,FormClosingEventArgs e){
  if(!ready||canClose||e.CloseReason==CloseReason.WindowsShutDown)return;
  e.Cancel=true;if(closing)return;closing=true;
  try{await view.ExecuteScriptAsync("window.FrameDesk&&window.FrameDesk.close()");}catch{}
  await Task.Delay(3450);if(IsDisposed||canClose)return;
#if VERIFY
  canClose=true;Close();
#else
  if(MessageBox.Show(this,"还有操作未确认写入本机文件。关闭后会尝试从本机缓存恢复。仍要关闭吗？",Text,MessageBoxButtons.YesNo,MessageBoxIcon.Warning)==DialogResult.Yes){canClose=true;Close();}
  closing=false;
#endif
 }
}
