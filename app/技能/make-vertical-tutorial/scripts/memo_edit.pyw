"""在本机补记反馈。只添加待处理记录，不代替 Codex 的实物核验。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import video_memory as db
def add(title,issue,category,action,scope,ban):
    return db.record(dict(记录类型="纠错",应用="待明确",标题=title,禁止做=ban,问题=issue,做法=action,范围=scope or '仅此反馈，相关场景待核',分类=category or '其他',状态='待处理',来源='用户在桌面长期记忆手动补记'))
def main():
    import tkinter as tk
    from tkinter import ttk,messagebox
    r=tk.Tk();r.title('视频制作总技能  ·  补记反馈')
    r.configure(bg='#f6f7fb');r.geometry('630x706');r.minsize(560,610);r.option_add('*Font',('Microsoft YaHei UI',10))
    r.columnconfigure(0,weight=1);r.rowconfigure(6,weight=1);r.rowconfigure(10,weight=1)
    def label(t,i,head=False):
        tk.Label(r,text=t,bg='#f6f7fb',fg='#272642' if not head else '#513acd',anchor='w',font=('Microsoft YaHei UI',17 if head else 10,'bold' if head else 'normal')).grid(row=i,column=0,sticky='ew',padx=30,pady=(15,5))
    label('把这次的问题记下来',0,True)
    label('仅补记视频制作中实际发生的问题，不收录工作台维护。',1)
    label('标题',2)
    title=ttk.Entry(r);title.grid(row=3,column=0,padx=30,sticky='ew',ipady=6);title.focus()
    meta=tk.Frame(r,bg='#f6f7fb');meta.grid(row=4,column=0,padx=30,pady=(15,0),sticky='ew')
    tk.Label(meta,text='分类',bg='#f6f7fb').pack(side='left')
    category=ttk.Combobox(meta,values=['动效','三维','剪辑','讲解','字幕','声音','封面','流程','交付','其他'],width=9)
    category.set('其他');category.pack(side='left',padx=(8,22))
    tk.Label(meta,text='只适用于',bg='#f6f7fb').pack(side='left')
    scope=ttk.Entry(meta);scope.pack(side='left',expand=True,fill='x',padx=(8,0))
    label('看到或听到的问题',5)
    issue=tk.Text(r,height=3,wrap='word',bd=0,padx=12,pady=10);issue.grid(row=6,column=0,padx=30,sticky='nsew')
    label('禁止做（必填） · 如果再遇到，什么做法不能重复？',7)
    ban=ttk.Entry(r);ban.grid(row=8,column=0,padx=30,ipady=6,sticky='ew')
    label('想怎样改，或已经试过什么（选填）',9)
    action=tk.Text(r,height=3,wrap='word',bd=0,padx=12,pady=10);action.grid(row=10,column=0,padx=30,sticky='nsew')
    def commit():
        if not title.get().strip() or not issue.get('1.0','end').strip():messagebox.showwarning('还缺内容','请填标题和具体问题。');return
        try:k=add(title.get(),issue.get('1.0','end').strip(),category.get(),action.get('1.0','end').strip(),scope.get(),ban.get().strip())
        except Exception as e:messagebox.showerror('请核对',str(e));return
        messagebox.showinfo('已补记',k+' 已保存在本机。刷新工作台即可查看。');r.destroy()
    tk.Button(r,text='保存到长期记忆',command=commit,bg='#5b48e8',fg='white',relief='flat',pady=10).grid(row=11,column=0,padx=30,pady=14,sticky='ew')
    r.mainloop()
if __name__=='__main__':main()
