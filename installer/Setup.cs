using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;

sealed class Setup : Form {
    readonly TextBox folder = new TextBox();
    readonly Label status = new Label();
    readonly Label location = new Label();
    readonly Button select = new Button();
    readonly Button start = new Button();
    readonly Button close = new Button();
    readonly ProgressBar bar = new ProgressBar();
    readonly string offline;
    CancellationTokenSource active;
    string installed;
    readonly CheckBox fang=new CheckBox();
    bool isPreparing;

    static readonly Color ink=Color.FromArgb(27,27,25);
    static readonly Color paper=Color.FromArgb(248,247,242);
    static readonly Color orange=Color.FromArgb(215,64,12);
    static Font Face(float pt,bool bold) {return new Font("Microsoft YaHei UI",pt,bold?FontStyle.Bold:FontStyle.Regular);}
    void Caption(Label label,string value,int x,int y,int width,int height,Font font,Color color) {
        label.SetBounds(x,y,width,height);
        label.Text=value;label.Font=font;label.ForeColor=color;
        label.AutoEllipsis=true;label.TextAlign=ContentAlignment.MiddleLeft;
        Controls.Add(label);
    }
    void ActionButton(Button btn,string name,int x,int y,int width,bool primary) {
        btn.SetBounds(x,y,width,39);btn.Text=name;
        btn.BackColor=primary?ink:Color.FromArgb(233,232,224);
        btn.ForeColor=primary?Color.White:ink;
        btn.FlatStyle=FlatStyle.Flat;btn.FlatAppearance.BorderSize=0;
        btn.Cursor=Cursors.Hand;
        Controls.Add(btn);
    }
    Setup(string source,string preferred) {
        offline=source;
        Text="Reel  /  四库完整版";
        Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        Font=Face(10,false);
        AutoScaleDimensions=new SizeF(96F,96F);
        AutoScaleMode=AutoScaleMode.Dpi;
        ClientSize=new Size(604,388);StartPosition=FormStartPosition.CenterScreen;
        FormBorderStyle=FormBorderStyle.FixedSingle;MaximizeBox=false;
        BackColor=paper;
        Caption(new Label(),"Reel",28,12,145,69,Face(33,true),ink);
        Caption(new Label(),"四库完整版    /    2.1.4",179,30,380,42,Face(13,true),orange);
        Caption(new Label(),"1,083 项素材     ·     51 项制作要求     ·     56 个技能     ·     2 套工具",32,84,555,31,Face(11,true),ink);
        Caption(new Label(),source==null?"从 GitHub 下载 5.71 GB，建议预留 13 GB。可中断续传。":"已在旁边找到分段，将在本机校验并安装。",32,117,548,25,Face(9.7F,false),ink);
        fang.Text="同时准备方木渲染依赖    +135 MB   ·   GitHub 和 npm";
        fang.SetBounds(32,146,545,26);fang.Font=Face(9.5F,false);
        fang.Checked=source==null;
        Controls.Add(fang);
        Caption(location,"安装位置    /    在所选目录下新建 Reel 文件夹",32,184,552,25,Face(9.6F,false),ink);
        folder.Text=preferred??Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),@"Programs\Reel-2.1.4-Full");
        folder.SetBounds(32,219,439,30);folder.Font=Face(10.5F,false);Controls.Add(folder);
        ActionButton(select,"选择目录",481,213,91,false);
        select.Click+=delegate {
            using(var dialog=new FolderBrowserDialog()) {
                dialog.Description="选择安装位置，程序会自动新建 Reel 文件夹";
                dialog.SelectedPath=folder.Text;
                if(dialog.ShowDialog(this)==DialogResult.OK)folder.Text=dialog.SelectedPath;
            }
        };
        bar.SetBounds(32,269,540,9);bar.Maximum=1000;Controls.Add(bar);
        Caption(status,"安装完成后自动打开工作台。",32,279,540,29,Face(9.5F,false),ink);
        ActionButton(close,"取消",323,325,87,false);
        ActionButton(start,source==null?"下载并打开":"安装并打开",421,325,151,true);
        close.Click+=delegate {Close();};
        start.Click+=delegate {Begin();};
        AcceptButton=start;CancelButton=close;
        FormClosing+=delegate(object s,FormClosingEventArgs e) {
            if(isPreparing) {e.Cancel=true;return;}
            if(active!=null) {e.Cancel=true;close.Enabled=false;status.Text="正在安全停止，保留已验证的分段…";active.Cancel();}
        };
    }
    void Launch() {
        try {
            Process.Start(new ProcessStartInfo(installed){WorkingDirectory=Path.GetDirectoryName(installed),UseShellExecute=true});
            Close();
        }catch(Exception e){
            MessageBox.Show(this,"安装已完成，请打开 "+installed+"\r\n"+e.Message,Text);
        }
    }
    static bool PrepareFangmu(string root) {
        try {
            var app=new ProcessStartInfo(Path.Combine(root,@"程序\python\python.exe"),@"-I -B -X utf8 程序\fangmu.py doctor") {
                WorkingDirectory=root,UseShellExecute=false,CreateNoWindow=true
            };
            using(var p=Process.Start(app)) {
                if(!p.WaitForExit(540000)) {p.Kill();return false;}
                return p.ExitCode==0;
            }
        }catch(Exception){return false;}
    }
    async void Begin() {
        if(active!=null) return;
        if(installed!=null) { Launch();return; }
        string path=folder.Text.Trim();
        active=new CancellationTokenSource();
        var token=active.Token;
        fang.Enabled=select.Enabled=folder.Enabled=start.Enabled=false;
        close.Text="停止";
        try {
            var app=new Installer(token,delegate(int v,string label) {
                BeginInvoke((Action)delegate { if(!token.IsCancellationRequested && !isPreparing && installed==null) {bar.Value=v; status.Text=label;} });
            });
            installed=await Task.Run(()=>app.Install(path,offline));
            bar.Value=1000;status.Text="校验通过，四库已就绪。";
            start.Text="打开工作台";
            location.Text="已装好    /    下次可直接打开 Reel.exe";
            folder.Text=installed;
            if(fang.Checked && !token.IsCancellationRequested) {
                isPreparing=true;close.Enabled=false;
                status.Text="工作台已装好，正在准备并验证方木运行环境…";
                bar.Style=ProgressBarStyle.Marquee;
                bool ready=await Task.Run(()=>PrepareFangmu(Path.GetDirectoryName(installed)));
                isPreparing=false;bar.Style=ProgressBarStyle.Continuous;bar.Value=1000;
                if(!ready)MessageBox.Show(this,"Reel 和方木技能均已安装。方木外部运行库暂未就绪，可稍后双击安装目录内的 Fangmu.cmd 重试。",Text,MessageBoxButtons.OK,MessageBoxIcon.Information);
            }
        } catch(Exception e) {
            if(!token.IsCancellationRequested){
                status.Text="安装未完成，已校验的文件会保留。";
                MessageBox.Show(this,e.GetBaseException().Message,Text,MessageBoxButtons.OK,MessageBoxIcon.Information);
            }
        } finally {
            active.Dispose();active=null;
            start.Enabled=close.Enabled=true;close.Text="关闭";
            fang.Enabled=select.Enabled=folder.Enabled=installed==null;
        }
        if(token.IsCancellationRequested)Close();
        else if(installed!=null)Launch();
    }
    [STAThread] public static int Main(string[] args) {
        // 无界面验收只安装，不激活桌面工作区和 AI 客户端。
        if((args.Length==3&&args[0]=="--offline")||(args.Length==2&&args[0]=="--install-only")){
            try {
                var kit=new Installer(CancellationToken.None,(p,s)=>Console.WriteLine(p+" "+s));
                Console.WriteLine(kit.Install(args[args.Length-1],args.Length==3?args[1]:null));
                return 0;
            }catch(Exception ex) {Console.Error.WriteLine(ex);return 1;}
        }
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        string local=AppDomain.CurrentDomain.BaseDirectory;
        if(!Array.TrueForAll(Release.Load().parts, p=>File.Exists(Path.Combine(local,p.name)))) local=null;
        Application.Run(new Setup(local,null));
        return 0;
    }
}

