public static class Checks
{
    public static int Run()
    {
        var temp=Directory.CreateTempSubdirectory("ZeroHourTests-");
        try
        {
            var files=new Storage(temp.FullName);
            string raw="StaticGameLOD = High\r\nResolution = broken\r\nOther = ÿ\r\n";
            string edited=Settings.Transform(raw,new(){["Resolution"]="1280 800",["SendDelay"]="yes"});
            if (edited!="StaticGameLOD = High\r\nResolution = 1280 800\r\nOther = ÿ\r\nSendDelay = yes\r\n") throw new Exception("Encoding");
            try { Settings.Transform(raw+raw,new(){["Resolution"]="800 600"}); throw new Exception("Duplicate accepted"); }
            catch(InvalidDataException) {}
            files.Save(null,Settings.Defaults("800 600"));
            files.Finish(files.Current()!,false);
            if (files.Current()!=null) throw new Exception("Undo new file");
            Storage.WriteNew(files.Ini,raw);
            files.Save(raw,edited);
            if (files.Prior(edited)!=raw) throw new Exception("Backup");
            try { files.Finish(raw,false); throw new Exception("Stale restore"); }
            catch(IOException) {}
            files.Finish(edited,false);
            if (files.Current()!=raw) throw new Exception("Undo");
            files.Save(raw,edited);
            files.Finish(edited,true);
            if (files.Backup()!=null || files.Current()!=edited) throw new Exception("Archive");
            string aa=Settings.Transform(edited,new(){["AntiAliasing"]="6"});
            files.Save(edited,aa);
            files.RepairAA(aa);
            if (files.Current()!=aa.Replace("AntiAliasing = 6","AntiAliasing = 0")) throw new Exception("AA edit");
            files.Finish(files.Current()!,false);
            if (files.Current()!=aa) throw new Exception("AA restore");
            File.WriteAllText(files.Ini,edited,System.Text.Encoding.Latin1);
            foreach(string f in new[]{"Generals.exe","Game.dat","INIZH.big","dbghelp.dll"})
                File.WriteAllText(Path.Combine(files.Folder,f),"test");
            Machine.Isolate(files.Folder,true,"dbghelp.dll",false);
            if (File.Exists(Path.Combine(files.Folder,"dbghelp.dll"))) throw new Exception("DLL still active");
            Machine.Isolate(files.Folder,true,"dbghelp.dll",true);
            if (!File.Exists(Path.Combine(files.Folder,"dbghelp.dll"))) throw new Exception("DLL restore");
            if (Environment.GetEnvironmentVariable("ZH_CHECK_PACKS")=="1")
            {
                int[] expected={292,38,16,14};
                for (int i=0;i<4;i++)
                {
                    byte[] bytes=Packs.Get(i).GetAwaiter().GetResult();
                    string dir=Path.Combine(files.Folder,"pack"+i);
                    if (Packs.Install(bytes,i,dir)!=expected[i] || Packs.Install(bytes,i,dir)!=0) throw new Exception("Pack extraction");
                    bytes[0]^=1;
                    try { Packs.Install(bytes,i,dir); throw new Exception("Modified ZIP accepted"); }
                    catch(InvalidDataException) {}
                }
            }
            string map=Path.Combine(temp.FullName,"Test.map");
            Storage.WriteNew(map,"EAR\0test");
            if (!File.Exists(Path.Combine(files.ImportMap(map),"Test.map"))) throw new Exception("Import");
            try { files.ImportMap(map); throw new Exception("Overwrite"); }
            catch(IOException) {}
            foreach (string original in new[]{"2560 1440","1920 1440"})
            {
                string input=Settings.Defaults(original);
                string output=Settings.Transform(input,new(){["SendDelay"]="yes"});
                if (Settings.ValueOf(output,"Resolution")!=original) throw new Exception("Unrequested size change");
                string repair=Settings.Transform(input,new(){["Resolution"]="1920 1200"});
                if (repair!=input.Replace(original,"1920 1200")) throw new Exception("Display repair changed other data");
            }
            if (!Launch.Arguments(true,false,false,true,true).EndsWith("-win -xres 1024 -yres 768")) throw new Exception("Window override");
            var command=Launch.Arguments(true,true,true);
            if (command!="-applaunch 2732960 -win -quickstart -noshellmap") throw new Exception("Steam arguments");
            if (!File.Exists(Launch.Shortcut(temp.FullName,command))) throw new Exception("Shortcut");
            using var desk=new Desk(files,Machine.Install());
            desk.Opacity=0;
            desk.ShowInTaskbar=false;
            desk.Show();
            for(int i=0;i<4;i++) desk.SelectPage(i);
            desk.CheckProfiles();
            if (Launch.Arguments(false,false,false,false)!="-applaunch 2229870") throw new Exception("Generals app ID");
            if (Environment.GetEnvironmentVariable("ZERO_HOUR_TEST_LIVE_READ")=="1")
            {
                foreach(bool zh in new[]{true,false})
                {
                    var live=new Storage(Machine.DataFor(zh));
                    string source=live.Current()??throw new Exception("Settings not found: "+live.Ini);
                    var modes=Machine.Modes();
                    string target=modes.Contains("1920 1200")?"1920 1200":modes.First();
                    string output=Settings.Transform(source,new(){["Resolution"]=target});
                    if (Settings.ValueOf(output,"Resolution")!=target || live.Current()!=source) throw new Exception("Read-only preview");
                    Console.Error.WriteLine(Machine.Patch(zh,Machine.Install(zh))+" • "+Settings.ValueOf(source,"Resolution")+" -> "+target);
                }
            }
            if (Environment.GetEnvironmentVariable("ZERO_HOUR_TEST_RENDER")=="1")
            {
                using var bitmap=new Bitmap(desk.Width,desk.Height);
                desk.DrawToBitmap(bitmap,new Rectangle(Point.Empty,desk.Size));
                using var buffer=new MemoryStream();
                bitmap.Save(buffer,System.Drawing.Imaging.ImageFormat.Png);
                buffer.Position=0;
                buffer.CopyTo(Console.OpenStandardOutput());
            }
            desk.Close();
            if (files.Current()!=edited) throw new Exception("UI changed settings");
            return 0;
        }
        finally { temp.Delete(true); }
    }
}
