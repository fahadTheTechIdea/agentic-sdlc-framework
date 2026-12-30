using System.Text;
using System.Text.RegularExpressions;
using System.Security.Cryptography;
using System.Diagnostics;
using Microsoft.Win32;
using System.Net.NetworkInformation;
using System.Net.Sockets;

public static class Settings
{
    public static string Transform(string input, Dictionary<string,string> selected)
    {
        if (input.Contains('\0') || input.StartsWith("ï»¿", StringComparison.Ordinal) ||
            Regex.IsMatch(input, @"\r(?!\n)") ||
            !Regex.IsMatch(input, @"(?im)^[ \t]*(StaticGameLOD|AntiAliasing|HeatEffects)[ \t]*="))
            throw new InvalidDataException("Unrecognized Options.ini. No changes made.");
        if (Regex.Matches(input, @"(?im)^[ \t]*Resolution\b").Count>1)
            throw new InvalidDataException("Duplicate resolution entries. Review Options.ini manually.");
        var nl = input.Contains("\r\n") ? "\r\n" : "\n";
        foreach (var (key, value) in selected)
        {
            var entries = Regex.Matches(input, @"(?im)^[ \t]*"+Regex.Escape(key)+@"\b[^\r\n]*");
            if (entries.Count > 1) throw new InvalidDataException("Duplicate key: "+key);
            if (entries.Count == 0)
            {
                if (!input.EndsWith('\n')) input += nl;
                input += key+" = "+value+nl;
                continue;
            }
            Match line = entries[0];
            Match parts = Regex.Match(line.Value, @"^([^=]+=[ \t]*)([^;#=]*?)([ \t]*)$");
            if (!parts.Success || !parts.Groups[1].Value.Split('=')[0].Trim().Equals(key,StringComparison.OrdinalIgnoreCase))
                throw new InvalidDataException("Ambiguous setting: "+key);
            input = input[..line.Index]+parts.Groups[1].Value+value+parts.Groups[3].Value+input[(line.Index+line.Length)..];
        }
        return input;
    }

    public static string ValueOf(string input, string key)
    {
        var m = Regex.Match(input, @"(?im)^[ \t]*"+Regex.Escape(key)+@"[ \t]*=([^\r\n]*)");
        return m.Success ? m.Groups[1].Value.Trim() : "(missing)";
    }

    public static string Defaults(string resolution) =>
        "Resolution = "+resolution+"\r\nAntiAliasing = 0\r\nStaticGameLOD = High\r\nDynamicLOD = no\r\nHeatEffects = no\r\nUseShadowVolumes = no\r\nUseShadowDecals = yes\r\n";
}

public sealed class Storage(string directory)
{
    [System.Runtime.InteropServices.DllImport("kernel32.dll",SetLastError=true)]
    private static extern bool GetFileInformationByHandle(Microsoft.Win32.SafeHandles.SafeFileHandle handle,
        [System.Runtime.InteropServices.Out] uint[] info);
    public string Folder => directory;
    public string Ini => Path.Combine(Folder,"Options.ini");
    public static string Hash(string text) => Convert.ToHexString(SHA256.HashData(Encoding.Latin1.GetBytes(text))).ToLowerInvariant();

    public static void Check(string path)
    {
        if (new Uri(Path.GetFullPath(path)).IsUnc) throw new IOException("Use a local disk.");
        for (string? p=path; p!=null; p=Path.GetDirectoryName(p))
            if (new FileInfo(p).LinkTarget != null || new DirectoryInfo(p).LinkTarget != null)
                throw new IOException("Linked paths are blocked: "+p);
    }

    public static string Read(string path)
    {
        Check(path);
        using var stream = File.Open(path,FileMode.Open,FileAccess.Read,FileShare.Read);
        var info=new uint[13]; // BY_HANDLE_FILE_INFORMATION, nNumberOfLinks at byte 40.
        if (!GetFileInformationByHandle(stream.SafeFileHandle,info) || info[10]!=1)
            throw new IOException("Unverified file or multiple hard links.");
        if (stream.Length is 0 or > 65536) throw new InvalidDataException("Unexpected settings size.");
        byte[] bytes=new byte[stream.Length];
        stream.ReadExactly(bytes);
        return Encoding.Latin1.GetString(bytes);
    }

    public string? Current() => File.Exists(Ini) ? Read(Ini) : null;
    public string? Backup() => Directory.Exists(Folder)
        ? Directory.EnumerateFiles(Folder,"Options.ini.care-*.bak").SingleOrDefault() : null;

    public string Name(string? original,string result) =>
        Ini+".care-"+(original==null ? "new" : Hash(original))+"-"+Hash(result)+".bak";

    public static void WriteNew(string path,string body)
    {
        Check(path);
        using var stream=new FileStream(path,FileMode.CreateNew,FileAccess.Write,FileShare.None);
        stream.Write(Encoding.Latin1.GetBytes(body));
        stream.Flush(true);
    }

    public void Save(string? original,string result)
    {
        Check(Folder);
        if (Current()!=original || original==result || Backup()!=null || result.Length is 0 or >65536)
            throw new IOException("Settings changed, unchanged, oversized or already backed up. Scan again.");
        Directory.CreateDirectory(Folder);
        string stage=Path.Combine(Folder,Guid.NewGuid()+".tmp");
        string copy=Name(original,result);
        try
        {
            WriteNew(stage,result);
            if (Read(stage)!=result || Current()!=original) throw new IOException("Preview is stale.");
            if (original==null)
            {
                WriteNew(copy,"created");
                File.Move(stage,Ini);
            }
            else
            {
                WriteNew(copy,original);
                if (Read(copy)!=original || Current()!=original) throw new IOException("Preview changed. Check backup.");
                File.Replace(stage,Ini,null);
            }
            if (Current()!=result || Read(copy)!=(original??"created")) throw new IOException("Check settings and backup before continuing.");
        }
        finally { if (File.Exists(stage)) File.Delete(stage); }
    }

    public string? Prior(string current)
    {
        string copy=Backup()??throw new IOException("No pending backup.");
        string saved=Read(copy);
        if (saved=="created" && copy==Name(null,current)) return null;
        if (copy!=Name(saved,current)) throw new IOException("Settings or backup changed. Compare the backup and Options.ini via Diagnostics → Settings folder before moving the backup to private storage.");
        return saved;
    }

    public void Finish(string current, bool archive)
    {
        string? saved=Prior(current);
        string copy=Name(saved,current);
        if (Current()!=current) throw new IOException("Stale preview.");
        if (archive) File.Move(copy,copy.Replace("Options.ini.care-","Options.ini.saved-"));
        else if (saved==null)
        {
            File.Move(Ini,Ini+".created-"+Hash(current)+".saved");
            File.Delete(copy);
        }
        else File.Replace(copy,Ini,null);
    }

    public void RepairAA(string before)
    {
        string after=Settings.Transform(before,new(){["AntiAliasing"]="0"});
        if (after==before || Current()!=before) throw new IOException("Settings changed or already repaired.");
        string? prior=Backup();
        if (prior!=null) Finish(before,true);
        try { Save(before,after); }
        catch
        {
            if (prior!=null && Current()==before && Backup()==null)
                File.Move(prior.Replace("Options.ini.care-","Options.ini.saved-"),prior);
            throw;
        }
    }

    public string ImportMap(string source)
    {
        Check(source);
        Check(Folder);
        string name=Path.GetFileNameWithoutExtension(source);
        if (!Regex.IsMatch(name,@"\A[A-Za-z0-9 _()-]{1,80}\z") || name.Trim()!=name ||
            !Path.GetExtension(source).Equals(".map",StringComparison.OrdinalIgnoreCase))
            throw new InvalidDataException("Choose one .map with a simple filename.");
        string maps=Path.Combine(Folder,"Maps");
        Check(maps);
        using var input=File.OpenRead(source);
        if (input.Length is < 8 or > 67108864) throw new InvalidDataException("Unexpected map size.");
        byte[] head=new byte[4];
        input.ReadExactly(head);
        if (Encoding.ASCII.GetString(head) is not ("CkMp" or "EAR\0"))
            throw new InvalidDataException("Unknown map header.");
        Directory.CreateDirectory(maps);
        string target=Path.Combine(maps,name);
        string stage=Path.Combine(maps,Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(stage);
        string file=Path.Combine(stage,name+".map");
        try
        {
            input.Position=0;
            using (var output=File.Open(file,FileMode.CreateNew,FileAccess.Write)) input.CopyTo(output);
            Directory.Move(stage,target);
            return target;
        }
        finally
        {
            if (Directory.Exists(stage)) { File.Delete(file); Directory.Delete(stage); }
        }
    }
}

public static class Machine
{
    public const string Title="Command and Conquer Generals Zero Hour";
    public static string DataFor(bool zh) => Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments) is { Length: > 0 } docs ? docs : throw new IOException("Documents not found."), (zh ? Title : "Command and Conquer Generals")+" Data");
    public static string Steam => Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86),"Steam","steam.exe");

    public static string Install(bool zh=true)
    {
        using var machine=RegistryKey.OpenBaseKey(RegistryHive.LocalMachine,RegistryView.Registry32);
        using var key=machine.OpenSubKey(@"SOFTWARE\Electronic Arts\EA Games\"+(zh?Title:"Generals"));
        string? registered=key?.GetValue("InstallPath") as string;
        if (!string.IsNullOrEmpty(registered) && Path.IsPathFullyQualified(registered) && !new Uri(registered).IsUnc)
            return registered;
        return Path.Combine(Path.GetDirectoryName(Steam)!,@"steamapps\common",zh?"Command & Conquer Generals - Zero Hour":"Command and Conquer Generals");
    }

    public static string Patch(bool zh,string folder)
    {
        using var machine=RegistryKey.OpenBaseKey(RegistryHive.LocalMachine,RegistryView.Registry32);
        using var key=machine.OpenSubKey(@"SOFTWARE\Electronic Arts\EA Games\"+(zh?Title:"Generals"));
        int version=key?.GetValue("Version") is int n?n:0;
        var expected=zh?65540:65544;
        string info=version==0?"Not reported":$"{version>>16}.{version&65535:D2}";
        bool files=File.Exists(Path.Combine(folder,"PatchINI.big")) && (!zh || File.Exists(Path.Combine(folder,"PatchZH.big")));
        return $"Registry   {info}     /     Target   {(zh?"1.04":"1.08")}     /     "+(files && version==expected?"Patch indicators found":"Check in Steam");
    }

    [System.Runtime.InteropServices.DllImport("user32.dll",CharSet=System.Runtime.InteropServices.CharSet.Unicode)]
    static extern bool EnumDisplaySettingsW(string? device,int mode,[System.Runtime.InteropServices.In, System.Runtime.InteropServices.Out] byte[] settings);

    public static string[] Modes()
    {
        // DEVMODEW: dmSize at 68, bits per pixel, width and height at 168, 172 and 176.
        var modes=new HashSet<string>();
        for(int i=0;;i++)
        {
            byte[] dm=new byte[220];
            dm[68]=220;
            if (!EnumDisplaySettingsW(null,i,dm)) break;
            int x=BitConverter.ToInt32(dm,172), y=BitConverter.ToInt32(dm,176);
            if (BitConverter.ToInt32(dm,168)==32 && x>=800 && y>=600) modes.Add($"{x} {y}");
        }
        return modes.OrderByDescending(v=>int.Parse(v.Split(' ')[0])).ToArray();
    }

    public static void Closed()
    {
        foreach (var p in Process.GetProcessesByName("generals").Concat(Process.GetProcessesByName("game.dat")).Concat(Process.GetProcessesByName("game")))
            using (p) throw new IOException("Close the game before editing settings or maps.");
    }

    public static string[] Addresses() => NetworkInterface.GetAllNetworkInterfaces()
        .Where(n=>n.OperationalStatus==OperationalStatus.Up && n.NetworkInterfaceType!=NetworkInterfaceType.Loopback)
        .SelectMany(n=>n.GetIPProperties().UnicastAddresses)
        .Where(a=>a.Address.AddressFamily==AddressFamily.InterNetwork)
        .Select(a=>a.Address.ToString()).Distinct().ToArray();

    public static string[] Conflicts(bool zh) =>
        ["dbghelp.dll","d3d8.dll","d3d8x.dll","ddraw.dll","dxgi.dll",zh?@"Data\INI\INIZH.big":"BrowserEngine.dll"];

    public static void Isolate(string folder,bool zh,string item,bool restore)
    {
        if (!Conflicts(zh).Contains(item) || !File.Exists(Path.Combine(folder,"Generals.exe")) ||
            !File.Exists(Path.Combine(folder,"Game.dat")) || !File.Exists(Path.Combine(folder,zh?"INIZH.big":"INI.big")))
            throw new IOException("Not a verified game folder or supported override.");
        string live=Path.Combine(folder,item);
        string off=live+".repair-disabled";
        Storage.Check(live); Storage.Check(off);
        File.Move(restore?off:live,restore?live:off);
    }

    public static string Report(Storage store,string game,bool zh)
    {
        var s=new StringBuilder();
        s.AppendLine("GAME    "+game).AppendLine("DATA    "+store.Folder);
        foreach (string file in new[]{"Generals.exe","Game.dat",zh?"INIZH.big":"INI.big",zh?"MapsZH.big":"Maps.big","Steam_api.dll"})
            s.AppendLine((File.Exists(Path.Combine(game,file))?"Found     ":"Missing   ")+file);
        foreach (string file in Conflicts(zh))
            if (File.Exists(Path.Combine(game,file))) s.AppendLine("Review    "+file+"  •  possible mod or conflicting override");
        s.AppendLine(File.Exists(store.Ini)?"Settings  "+File.GetAttributes(store.Ini):"Options.ini missing • choose a resolution to create it.");
        if (store.Folder.Contains("OneDrive",StringComparison.OrdinalIgnoreCase)) s.AppendLine("OneDrive • wait for sync before editing.");
        string alternate=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile),"Documents",Path.GetFileName(store.Folder),"Options.ini");
        if (!alternate.Equals(store.Ini,StringComparison.OrdinalIgnoreCase) && File.Exists(alternate)) s.AppendLine("Second settings file: "+alternate);
        s.AppendLine("\r\nRUNTIME INDICATORS    •    presence only");
        foreach (string file in new[]{"d3d8.dll","d3d9.dll","d3dx9_43.dll","xinput1_3.dll","wmvcore.dll","msvcr100.dll"})
            s.AppendLine((File.Exists(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.SystemX86),file))?"Found     ":"Not seen  ")+file);
        using var machine=RegistryKey.OpenBaseKey(RegistryHive.LocalMachine,RegistryView.Registry32);
        using var uninstall=machine.OpenSubKey(@"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall");
        var names=new List<string>();
        if (uninstall!=null) foreach(string id in uninstall.GetSubKeyNames())
        {
            using var app=uninstall.OpenSubKey(id);
            if (app?.GetValue("DisplayName") is string name && name.Contains("Visual C++")) names.Add(name);
        }
        foreach(string year in new[]{"2005","2008","2010"})
            s.AppendLine((names.Any(n=>n.Contains(year))?"Found     ":"Not listed  ")+"Visual C++ "+year+" • 32-bit uninstall list");
        return s.AppendLine("\r\nMissing content? Steam → Properties → Installed Files → Verify integrity.\r\nDo not remove original BIG archives. No dependencies or mods are installed automatically.").ToString();
    }
}
