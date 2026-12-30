using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text;

public static class Launch
{
    public static string Arguments(bool window, bool quick, bool quiet, bool zh=true,bool testSize=false) =>
        "-applaunch "+(zh?"2732960":"2229870")+(window?" -win":"")+(window && testSize?" -xres 1024 -yres 768":"")+(quick?" -quickstart":"")+(quiet?" -noshellmap":"");

    public static string Shortcut(string directory,string arguments)
    {
        if (string.IsNullOrEmpty(directory)) throw new IOException("Windows shortcut location unavailable.");
        Storage.Check(directory);
        string target=Path.Combine(directory,(arguments.StartsWith("-applaunch 2732960")?"Zero Hour":"Generals")+(arguments.Contains(" -win")?" - Windowed":"")+" - Repair Desk.lnk");
        string temp=Path.Combine(directory,Guid.NewGuid()+".lnk");
        var type=Type.GetTypeFromProgID("WScript.Shell")??throw new IOException("Windows shortcut service unavailable.");
        dynamic shell=Activator.CreateInstance(type)!;
        try
        {
            dynamic link=shell.CreateShortcut(temp);
            try
            {
                link.TargetPath=Machine.Steam;
                link.WorkingDirectory=Path.GetDirectoryName(Machine.Steam);
                link.Arguments=arguments;
                link.Save();
            }
            finally { Marshal.FinalReleaseComObject(link); }
            File.Move(temp,target);
            return target;
        }
        finally
        {
            Marshal.FinalReleaseComObject(shell);
            if (File.Exists(temp)) File.Delete(temp);
        }
    }
}

public sealed class Desk : Form
{
    static readonly Color Night=Color.FromArgb(17,31,42), Slate=Color.FromArgb(33,55,69),
        Mint=Color.FromArgb(107,229,187), Ink=Color.FromArgb(25,47,58), Paper=Color.FromArgb(242,246,246);
    Storage store;
    bool zh=true;
    readonly Label patch=new(), modeStatus=new();
    readonly ComboBox gameChoice=new();
    string game;
    readonly Panel body=new(){Dock=DockStyle.Fill,AutoScroll=true,BackColor=Paper};
    readonly List<Button> tabs=[];
    readonly List<Panel> pages=[];
    readonly ComboBox resolution=new(), adapter=new(), delay=new(), mouse=new(), attack=new(), scroll=new();
    readonly CheckBox low=new(), decals=new(), window=new(), testSize=new(), quick=new(), quiet=new();
    readonly Label summary=new(), preview=new(), command=new(), badge=new();
    readonly TextBox report=new();
    readonly Button apply=new(), restore=new(), archive=new();
    string? before,after;
    string detail="";
    bool loading;

    public static Label TextAt(Control parent,string text,int x,int y,int width,int height,int size=10,bool bold=false)
    {
        var label=new Label{Text=text,ForeColor=Ink,Font=new Font("Segoe UI",size,bold?FontStyle.Bold:FontStyle.Regular),
            Bounds=new Rectangle(x,y,width,height),AutoEllipsis=true,UseMnemonic=false};
        parent.Controls.Add(label);
        return label;
    }

    public static Button ActionAt(Control p,Button b,string title,int x,int y,int width,Action action)
    {
        b.Text=title; b.UseMnemonic=false;
        b.EnabledChanged+=(_,_)=>b.BackColor=b.Enabled?Slate:Color.FromArgb(213,222,226);
        b.SetBounds(x,y,width,40);
        b.BackColor=Slate; b.ForeColor=Color.White;
        b.FlatStyle=FlatStyle.Flat; b.FlatAppearance.BorderSize=0;
        b.Cursor=Cursors.Hand;
        b.Click+=(_,_)=>Guard(action);
        p.Controls.Add(b);
        return b;
    }

    public static void Guard(Action action)
    {
        try { action(); }
        catch(Exception e) { MessageBox.Show(e.Message,"Repair Desk • Action stopped",MessageBoxButtons.OK,MessageBoxIcon.Warning); }
    }

    public static bool Ask(string text) => MessageBox.Show(text,"Repair Desk • Confirm",
        MessageBoxButtons.YesNo,MessageBoxIcon.Question,MessageBoxDefaultButton.Button2)==DialogResult.Yes;

    public void Pick(Control p,ComboBox box,string caption,int x,int y,int width,params string[] items)
    {
        TextAt(p,caption,x,y,width,23,10,true);
        box.SetBounds(x,y+25,width,32); box.DropDownStyle=ComboBoxStyle.DropDownList;
        box.Items.AddRange(items); box.SelectedIndex=0;
        box.SelectedIndexChanged+=(_,_)=>Preview();
        p.Controls.Add(box);
    }

    public void Toggle(Control p,CheckBox box,string caption,int y,bool launch=false)
    {
        box.SetBounds(30,y,586,30); box.Text=caption;
        box.CheckedChanged+=(_,_)=>{ if(launch) ShowArgs(); else Preview(); };
        p.Controls.Add(box);
    }

    public Panel Page(Control nav,string title,string heading,string subtitle)
    {
        int index=pages.Count;
        var page=new Panel{Size=new Size(654,592),Visible=false};
        body.Controls.Add(page); pages.Add(page);
        var b=ActionAt(nav,new Button(),title,12,135+((index+1)%5)*51,177,()=>SelectPage(index));
        b.TextAlign=ContentAlignment.MiddleLeft; b.Padding=new Padding(10,0,0,0);
        tabs.Add(b);
        TextAt(page,heading,28,22,608,44,20,true);
        TextAt(page,subtitle,30,72,595,47);
        return page;
    }

    public void SelectPage(int index)
    {
        for(int i=0;i<tabs.Count;i++)
        {
            tabs[i].BackColor=i==index?Mint:Night;
            tabs[i].ForeColor=i==index?Night:Color.White;
            pages[i].Visible=i==index;
        }
        body.AutoScrollPosition=Point.Empty;
        if(index==3 || index==4) Scan();
    }

    public Desk(Storage files,string install)
    {
        store=files; game=install;
        SuspendLayout();
        AutoScaleDimensions=new SizeF(96,96); AutoScaleMode=AutoScaleMode.Dpi;
        Font=new Font("Segoe UI",10); ForeColor=Ink; BackColor=Night;
        Text="Zero Hour   /   Repair Desk"; StartPosition=FormStartPosition.CenterScreen;
        ClientSize=new Size(868,608); MinimumSize=new Size(740,490);
        var nav=new Panel{Dock=DockStyle.Left,Width=201,BackColor=Night};
        Controls.Add(body); Controls.Add(nav);
        TextAt(nav,"GENERALS",20,15,175,34,17,true).ForeColor=Color.White;
        TextAt(nav,"REPAIR DESK",22,51,175,26,9,true).ForeColor=Mint;
        gameChoice.DropDownStyle=ComboBoxStyle.DropDownList;
        gameChoice.SetBounds(18,87,165,32);
        gameChoice.Items.AddRange(new[]{"Zero Hour","Generals"});
        gameChoice.SelectedIndex=0;
        nav.Controls.Add(gameChoice);
        gameChoice.SelectedIndexChanged+=(_,_)=>Guard(SwitchGame);
        ActionAt(nav,new Button(),"Rescan",18,411,160,Scan);
        badge.SetBounds(22,476,164,90); badge.ForeColor=Color.White; nav.Controls.Add(badge);

        var p=Page(nav,"02    Game settings","Game settings","Close the game and wait for sync. Review changes before writing to Documents.");
        summary.SetBounds(30,115,602,56); summary.Font=new Font("Segoe UI",10,FontStyle.Bold); p.Controls.Add(summary);
        var screen=Screen.PrimaryScreen!.Bounds;
        var sizes=new[]{"Keep current"}.Concat(Machine.Modes().OrderByDescending(x=>x==screen.Width+" "+screen.Height)).ToArray();
        Pick(p,resolution,"Resolution   /   desktop first",30,176,272,sizes);
        Pick(p,scroll,"Scroll speed",322,176,278,"Keep current","25","50","75","100");
        Toggle(p,low,"Lighter graphics   •   Disable anti-aliasing, heat and volume shadows",245);
        Toggle(p,decals,"Enable shadow decals and full texture detail",280);
        preview.SetBounds(30,327,585,126); preview.BackColor=Color.White;
        preview.Padding=new Padding(10); preview.AutoEllipsis=true; p.Controls.Add(preview);
        ActionAt(p,apply,"Review & save",30,470,170,Save).BackColor=Color.FromArgb(13,108,87);
        ActionAt(p,restore,"Restore original",211,470,169,()=>Finish(false));
        ActionAt(p,archive,"Keep and archive",391,470,180,()=>Finish(true));
        TextAt(p,"One pending backup per game. Archiving ends automatic restore and keeps a copy beside Options.ini.",30,530,585,56);

        p=Page(nav,"03    LAN & controls","LAN & controls","Only local IPv4 addresses are listed. These settings do not open ports or install multiplayer clients.");
        Pick(p,adapter,"LAN address   /   IPAddress",30,130,565,"Keep current");
        Pick(p,delay,"Send delay",30,212,265,"Keep current","yes","no");
        Pick(p,mouse,"Alternate mouse controls",320,212,275,"Keep current","yes","no");
        Pick(p,attack,"Double-click attack move",30,297,265,"Keep current","yes","no");
        TextAt(p,"Review these selections together with your graphics changes. The game may rewrite network settings when you change adapters.",30,390,567,75);
        ActionAt(p,new Button(),"Review all changes",30,475,220,()=>SelectPage(0));

        p=Page(nav,"04    Play & maps","Play & maps","Launch via Steam or create a new shortcut for the selected mode. Steam may connect to the internet.");
        Toggle(p,window,"Windowed mode",105,true);
        Toggle(p,testSize,"Request 1024 × 768 in windowed mode for this launch",135,true);
        Toggle(p,quick,"Skip intro movies (also skips the menu battle)",165,true);
        Toggle(p,quiet,"Disable animated menu battle",195,true);
        command.SetBounds(30,232,580,42); p.Controls.Add(command); ShowArgs();
        ActionAt(p,new Button(),"Launch Steam game",30,276,180,()=>Play(null));
        ActionAt(p,new Button(),"Desktop shortcut",220,276,176,()=>Play(Environment.SpecialFolder.DesktopDirectory));
        ActionAt(p,new Button(),"Start menu shortcut",406,276,190,()=>Play(Environment.SpecialFolder.Programs));
        TextAt(p,"Zero Hour map packs   /   GenTool",30,338,575,34,14,true);
        var packs=new ComboBox{DropDownStyle=ComboBoxStyle.DropDownList};
        packs.Items.AddRange(Packs.Names); packs.SelectedIndex=0;
        packs.SetBounds(30,386,280,36); p.Controls.Add(packs);
        ActionAt(p,new Button(),"Download & install",325,378,248,()=>InstallPack(packs.SelectedIndex));
        TextAt(p,"Verified local packs are used when available. Existing map folders are skipped. Select Zero Hour to install ranked packs.",30,433,566,66);
        ActionAt(p,new Button(),"Import map…",30,510,160,Import);
        ActionAt(p,new Button(),"Open maps",202,510,150,()=>Open(Path.Combine(store.Folder,"Maps")));
        ActionAt(p,new Button(),"Open replays",364,510,150,()=>Open(Path.Combine(store.Folder,"Replays")));

        p=Page(nav,"05    Diagnostics","Diagnostics","Read-only checks. Presence does not prove integrity. Local overrides may belong to mods.");
        report.SetBounds(30,119,589,318); report.Multiline=true; report.ReadOnly=true;
        report.BackColor=Color.White; report.ScrollBars=ScrollBars.Vertical; report.BorderStyle=BorderStyle.FixedSingle;
        p.Controls.Add(report);
        ActionAt(p,new Button(),"Game folder",30,514,165,()=>Open(game));
        ActionAt(p,new Button(),"Settings folder",210,514,165,()=>Open(store.Folder));
        ActionAt(p,new Button(),"Scan again",390,514,160,Scan);
        ActionAt(p,new Button(),"DirectX help",30,455,165,()=>Visit("https://support.microsoft.com/en-us/windows/hardware/display-graphics/which-version-of-directx-is-on-your-pc"));
        ActionAt(p,new Button(),"Legacy libraries",210,455,165,()=>Visit("https://www.microsoft.com/en-us/download/details.aspx?id=8109"));
        ActionAt(p,new Button(),"AMD drivers",390,455,160,()=>Visit("https://www.amd.com/en/resources/support-articles/faqs/gpu-56.html"));
        p=Page(nav,"01    Patches","Patches & enhancements","Select your game on the left. These controls stage changes for review before saving.");
        TextAt(p,"OFFICIAL GAME PATCH",30,117,570,25,10,true);
        patch.SetBounds(30,147,600,30); p.Controls.Add(patch);
        ActionAt(p,new Button(),"Steam repair guide",30,181,192,SteamHelp);
        ActionAt(p,new Button(),"DLL repairs",234,181,166,FileRepairs);
        ActionAt(p,new Button(),"Test 1024 × 768",414,181,190,()=>Profile("test"));
        TextAt(p,"DIRECTX 8.1 STARTUP",30,243,564,25,10,true);
        modeStatus.SetBounds(30,272,595,52); p.Controls.Add(modeStatus);
        ActionAt(p,new Button(),"Fit my display",30,330,182,()=>Profile("fit"));
        ActionAt(p,new Button(),"Repair AA",224,330,183,RepairAA);
        ActionAt(p,new Button(),"Windowed start",419,330,184,()=>Profile("window"));
        TextAt(p,"ENHANCEMENTS",30,396,560,25,10,true);
        ActionAt(p,new Button(),"Texture detail",30,427,182,()=>Profile("detail"));
        ActionAt(p,new Button(),"Fast launch",224,427,183,()=>Profile("fast"));
        ActionAt(p,new Button(),"Mouse controls",419,427,184,()=>Profile("mouse"));
        TextAt(p,"External add-ons   /   Open the provider’s website. No automatic installation.",30,488,595,36);
        ActionAt(p,new Button(),"GenTool / zoom",30,528,182,()=>Visit("https://www.gentool.net/"));
        ActionAt(p,new Button(),"Generals Online",224,528,183,()=>Visit("https://www.generals.online/help/supported-versions"));
        ActionAt(p,new Button(),"C&C guide",419,528,184,()=>Visit("https://cnc.community/generals/how-to-play/"));
        SelectPage(4);
        ResumeLayout(true);
    }

    public void CheckProfiles()
    {
        if (resolution.Items.Count<2) throw new Exception("No Windows display modes detected.");
        if (resolution.Items.Contains("1024 768"))
        {
            Profile("test");
            if (!apply.Enabled || after==null || Settings.ValueOf(after,"Resolution")!="1024 768")
                throw new Exception("Startup repair preview failed: "+preview.Text);
        }
        Profile("window");
        if (!Args().Contains(" -win")) throw new Exception("Windowed mode");
        Profile("fast");
        if (!Args().Contains("-quickstart")) throw new Exception("Quick launch profile");
        ResetChoices(); SelectPage(4);
    }

    public void SwitchGame()
    {
        bool next=gameChoice.SelectedIndex==0;
        string path=Machine.DataFor(next);
        string install=Machine.Install(next);
        store=new Storage(path); game=install; zh=next;
        window.Checked=testSize.Checked=quick.Checked=quiet.Checked=false;
        Text=gameChoice.Text+"  /  Repair Desk";
        ResetChoices(); ShowArgs(); SelectPage(4);
    }

    public static void Visit(string url)
    {
        if (Ask("Open this website in your browser?\r\n"+url))
            Process.Start(new ProcessStartInfo(url){UseShellExecute=true});
    }

    public void SteamHelp()
    {
        if (Ask("Steam → Library → "+gameChoice.Text+" → Properties → Installed Files → Verify integrity of game files.\r\n\r\nBack up mods first. Verification can replace modified files. Open Steam Library?"))
            Process.Start(new ProcessStartInfo("steam://nav/games/details/"+(zh?"2732960":"2229870")){UseShellExecute=true});
    }

    public void Profile(string id)
    {
        if (id is "fast" or "window")
        {
            window.Checked=id=="window";
            testSize.Checked=window.Checked && Machine.Modes().Contains("1024 768");
            quick.Checked=true; quiet.Checked=true;
            SelectPage(2); return;
        }
        ResetChoices();
        if (store.Backup()!=null) { SelectPage(0); return; }
        if (id=="mouse") { mouse.SelectedIndex=1; attack.SelectedIndex=1; }
        if (id=="detail") decals.Checked=true;
        if (id is "fit" or "test")
        {
            var bounds=Screen.PrimaryScreen!.Bounds;
            var choices=resolution.Items.Cast<string>().Skip(1).OrderByDescending(v=>int.Parse(v.Split(' ')[0])).ToArray();
            string? best=id=="test"?choices.FirstOrDefault(v=>v=="1024 768"):choices.FirstOrDefault(v=>{
                var xy=v.Split(' '); int x=int.Parse(xy[0]),y=int.Parse(xy[1]);
                return x<=1920 && x*bounds.Height==y*bounds.Width;
            });
            if (best==null) throw new IOException("No matching mode. Select a supported resolution in Game settings.");
            resolution.SelectedItem=best;
            low.Checked=id=="test";
        }
        SelectPage(0);
    }

    public static void Open(string folder)
    {
        Storage.Check(folder);
        if (!Directory.Exists(folder)) throw new IOException("Folder not found: "+folder);
        Process.Start(new ProcessStartInfo(folder){UseShellExecute=true});
    }

    public void Scan()
    {
        try { patch.Text=Machine.Patch(zh,game); } catch(Exception e) { patch.Text=e.Message; }
        try { report.Text=Machine.Report(store,game,zh); }
        catch(Exception e) { report.Text="Incomplete scan: "+e.Message; }
        try
        {
            var selected=adapter.Text;
            loading=true;
            adapter.Items.Clear(); adapter.Items.Add("Keep current"); adapter.Items.AddRange(Machine.Addresses());
            adapter.SelectedIndex=Math.Max(0,adapter.Items.IndexOf(selected));
        }
        catch(Exception e) { report.AppendText("\r\nNetwork: "+e.Message); }
        finally { loading=false; }
        Preview();
    }

    public void Preview()
    {
        if (loading) return;
        apply.Enabled=restore.Enabled=archive.Enabled=false;
        before=after=null;
        modeStatus.Text="See Game settings for details."; summary.Text="Settings unavailable"; badge.Text="Review required";
        try
        {
            before=store.Current();
            string size=before==null?"Not created":Settings.ValueOf(before,"Resolution");
            bool supported=resolution.Items.IndexOf(size)>0;
            modeStatus.Text="Saved: "+size.Replace(" "," × ")+(supported?"   •   Listed by Windows":"   •   Not listed by Windows")+"\r\nAnti-aliasing: "+Settings.ValueOf(before??"","AntiAliasing")+"    •    Repair AA leaves resolution unchanged.";
            summary.Text="Game   "+size+"       Desktop   "+Screen.PrimaryScreen!.Bounds.Width+" × "+Screen.PrimaryScreen!.Bounds.Height+"\r\n"+
                (File.Exists(Path.Combine(game,"Generals.exe")) && File.Exists(Path.Combine(game,"Game.dat"))?"Game files found":"Missing game files • see Diagnostics");
            if (store.Backup()!=null)
            {
                if(before==null) throw new IOException("Found backup without active settings. Review manually.");
                var prior=store.Prior(before);
                detail=prior==null?"Return to no Options.ini. The generated file will be archived.":
                    "Restore entire original file. Previous resolution: "+Settings.ValueOf(prior,"Resolution");
                preview.Text=detail; badge.Text="Backup available";
                restore.Enabled=archive.Enabled=true;
                return;
            }
            Dictionary<string,string> values=[];
            foreach(var (box,key) in new[]{(resolution,"Resolution"),(scroll,"ScrollFactor"),(adapter,"IPAddress"),
                (delay,"SendDelay"),(mouse,"UseAlternateMouse"),(attack,"UseDoubleClickAttackMove")})
                if (box.SelectedIndex>0) values[key]=box.Text;
            if (low.Checked) { values["AntiAliasing"]="0"; values["HeatEffects"]="no"; values["UseShadowVolumes"]="no"; }
            if (decals.Checked) { values["UseShadowDecals"]="yes"; values["TextureReduction"]="0"; }
            if (before==null && resolution.SelectedIndex==0) throw new IOException("Select a resolution to create Options.ini.");
            string initial=before??Settings.Defaults(resolution.Text);

            after=Settings.Transform(initial,values);
            detail=before==null?"Create Options.ini\r\n"+after:string.Join("\r\n",values
                .Where(kv=>Settings.ValueOf(before,kv.Key)!=kv.Value)
                .Select(kv=>kv.Key+"    "+Settings.ValueOf(before,kv.Key)+"  →  "+kv.Value));
            apply.Enabled=before!=after && detail.Length>0;
            preview.Text=apply.Enabled?detail:"No pending changes. Select a setting above or visit LAN & controls.";
            badge.Text=apply.Enabled?"Preview ready":"Local settings";
        }
        catch(Exception e) { preview.Text=e.Message; }
    }

    public void ResetChoices()
    {
        loading=true;
        foreach(var c in new[]{resolution,adapter,delay,mouse,attack,scroll}) c.SelectedIndex=0;
        low.Checked=decals.Checked=false;
        loading=false; Scan();
    }

    public void Save()
    {
        if (!apply.Enabled || after==null || !Ask(store.Ini+"\r\n\r\n"+detail+"\r\n\r\nSave these changes?")) return;
        Machine.Closed();
        if (resolution.SelectedIndex>0 && !Machine.Modes().Contains(Settings.ValueOf(after,"Resolution"))) throw new IOException("Display mode unavailable. Restart the tool.");
        store.Save(before,after);
        ResetChoices();
    }

    public void Finish(bool keep)
    {
        if (before==null || !Ask(keep?"Archive the backup and keep current settings? Automatic restore will end.":detail)) return;
        Machine.Closed();
        store.Finish(before,keep);
        ResetChoices();
    }

    public string Args() => Launch.Arguments(window.Checked,quick.Checked,quiet.Checked,zh,testSize.Checked);
    public void ShowArgs()
    {
        testSize.Enabled=window.Checked;
        if (!window.Checked) testSize.Checked=false;
        command.Text="Steam.exe "+Args();
    }

    public void Play(Environment.SpecialFolder? folder)
    {
        if (testSize.Checked && !Machine.Modes().Contains("1024 768"))
            throw new IOException("This display does not list 1024 × 768. Clear the launch override.");
        Storage.Check(Machine.Steam);
        if (!File.Exists(Machine.Steam)) throw new IOException("Steam not found at "+Machine.Steam);
        if (folder==null)
        {
            if (Ask("Start "+gameChoice.Text+" using Steam?\r\n"+Args())) Process.Start(new ProcessStartInfo(Machine.Steam,Args()){UseShellExecute=false,WorkingDirectory=Path.GetDirectoryName(Machine.Steam)!});
            return;
        }
        string dir=Environment.GetFolderPath(folder.Value);
        if (Ask("Create a new shortcut in "+dir+"?\r\n"+Args())) MessageBox.Show(Launch.Shortcut(dir,Args()),"Shortcut created");
    }

    public void RepairAA()
    {
        string current=store.Current()??throw new IOException("Create Options.ini in Game settings first.");
        string aa=Settings.ValueOf(current,"AntiAliasing");
        if (aa=="0") { MessageBox.Show("Anti-aliasing is already off."); return; }
        if (!Ask($"{gameChoice.Text}\r\nAntiAliasing: {aa} → 0\r\nResolution stays unchanged. If a backup is pending, it will be archived before saving a new backup.\r\n\r\nApply this Direct3D compatibility repair?")) return;
        Machine.Closed();
        store.RepairAA(current);
        ResetChoices();
        MessageBox.Show("Anti-aliasing disabled. Use Game settings to undo or Play & maps to launch.");
    }

    public void FileRepairs()
    {
        using var dialog=new Form{Text=gameChoice.Text+" • Reversible file repairs",Width=580,Height=405,
            StartPosition=FormStartPosition.CenterParent,AutoScaleMode=AutoScaleMode.Dpi};
        var list=new ListBox{Left=18,Top=90,Width=514,Height=175};
        dialog.Controls.Add(list);
        TextAt(dialog,"Only local game files are checked. Disabling d3d8.dll can disable GenTool. The tool renames the selected file and never replaces Windows DLLs.",18,15,516,68);
        var items=Machine.Conflicts(zh);
        foreach (var item in items)
        {
            string file=Path.Combine(game,item);
            list.Items.Add((File.Exists(file)?"Present":File.Exists(file+".repair-disabled")?"Disabled":"Absent")+"     •     "+item);
        }
        list.SelectedIndex=0;
        ActionAt(dialog,new Button(),"Disable",18,282,160,()=>ChangeFile(dialog,items[list.SelectedIndex],false));
        ActionAt(dialog,new Button(),"Restore",198,282,160,()=>ChangeFile(dialog,items[list.SelectedIndex],true));
        dialog.ShowDialog(this);
    }

    public void ChangeFile(Form dialog,string item,bool undo)
    {
        string path=Path.Combine(game,item);
        if (!File.Exists(undo?path+".repair-disabled":path)) throw new IOException("No matching file to change.");
        if (!Ask((undo?"Restore ":"Rename to .repair-disabled: ")+path+"?")) return;
        Machine.Closed(); Machine.Isolate(game,zh,item,undo);
        dialog.Close(); Scan();
    }

    public async void InstallPack(int id)
    {
        if (!zh) { MessageBox.Show("Select Zero Hour to install these maps."); return; }
        if (!Ask("Install "+Packs.Names[id]+" from GenTool?\r\n"+store.Folder+@"\Maps"+"\r\nOnly new folders will be added. A missing local pack will be downloaded from www.gentool.net.")) return;
        try
        {
            Machine.Closed();
            Enabled=false; UseWaitCursor=true; badge.Text="Loading pack…";
            byte[] data=await Packs.Get(id);
            Machine.Closed(); badge.Text="Installing maps…";
            int added=await Task.Run(()=>Packs.Install(data,id,store.Folder));
            MessageBox.Show($"{added} new maps installed. Existing folders were skipped.\r\nIn Zero Hour select Skirmish → Unofficial Maps.");
        }
        catch(Exception ex) { MessageBox.Show(ex.Message,"Map installation stopped"); }
        finally { Enabled=true; UseWaitCursor=false; Scan(); }
    }

    public void Import()
    {
        using var file=new OpenFileDialog{Filter="Game map (*.map)|*.map",RestoreDirectory=true};
        if (file.ShowDialog()!=DialogResult.OK || !Ask("Import this trusted map?\r\n"+file.FileName+"\r\nInto "+store.Folder+@"\Maps")) return;
        Machine.Closed();
        MessageBox.Show(store.ImportMap(file.FileName),"Map imported");
    }
}

public static class Program
{
    [STAThread]
    public static int Main(string[] args)
    {
        ApplicationConfiguration.Initialize();
        try
        {
            if (args is ["--self-test"]) return Checks.Run();
            Application.Run(new Desk(new Storage(Machine.DataFor(true)),Machine.Install()));
            return 0;
        }
        catch(Exception e)
        {
            if (args is ["--self-test"]) Console.Error.WriteLine(e);
            else MessageBox.Show(e.Message,"Zero Hour • Cannot start");
            return 1;
        }
    }
}