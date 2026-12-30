using System.IO.Compression;
using System.Net.Http;
using System.Security.Cryptography;

public static class Packs
{
    public static readonly string[] Names=["All ranked  •  292 maps","1v1  •  38 maps","2v2  •  16 maps","3v3  •  14 maps"];
    static readonly string[] Id=["All_Ranked","1v1","2v2","3v3"];
    static readonly string[] Hashes=[
        "4CB8B349B94A37FD63B8D6BECEF047D7F3F67790D84D6A3093EAEF0909007D20",
        "9B09468AED2BEFEB9CC78842BA89DD6BA61D84D31B6B329FA581815598CC50AF",
        "3D8896302C18C6B098DE7DACEB029F17ABBACDB98311082792F8B0C8CE0B1076",
        "68EC44CBB495E718F5A448633C28C62A8D57F41FF65F4D83B92405F1684FD2DC"];
    public static string Filename(int id) => "Maps_"+Id[id]+"_ZH.zip";

    public static async Task<byte[]> Get(int id)
    {
        string bundled=Path.Combine(AppContext.BaseDirectory,"MapPacks",Filename(id));
        if (File.Exists(bundled))
        {
            Storage.Check(bundled);
            if (new FileInfo(bundled).Length>64000000) throw new IOException("Map archive too large.");
            return await File.ReadAllBytesAsync(bundled);
        }
        using var client=new HttpClient(new HttpClientHandler{AllowAutoRedirect=false})
            {Timeout=TimeSpan.FromMinutes(5),MaxResponseContentBufferSize=64000000};
        return await client.GetByteArrayAsync("https://www.gentool.net/download/"+Filename(id));
    }

    public static int Install(byte[] bytes,int id,string folder)
    {
        if (Convert.ToHexString(SHA256.HashData(bytes))!=Hashes[id])
            throw new InvalidDataException("Archive differs from the reviewed GenTool release. Nothing installed.");
        using var archive=new ZipArchive(new MemoryStream(bytes),ZipArchiveMode.Read);
        if (archive.Entries.Count>2000 || archive.Entries.Sum(e=>e.Length)>100000000)
            throw new InvalidDataException("Archive limits exceeded.");
        var maps=Path.Combine(folder,"Maps");
        Storage.Check(maps);
        Directory.CreateDirectory(maps);
        int count=0;
        foreach (var group in archive.Entries.Where(e=>e.Name!="").GroupBy(e=>e.FullName.Split('/')[0]))
        {
            string name=group.Key;
            if (name.Length==0 || name.IndexOfAny(Path.GetInvalidFileNameChars())>=0 || name.TrimEnd(' ','.')!=name)
                throw new IOException("Unexpected map folder.");
            string dest=Path.Combine(maps,name);
            if (Directory.Exists(dest)) continue;
            var stage=Directory.CreateTempSubdirectory("ZH-map-");
            string pending=Path.Combine(maps,".install-"+Guid.NewGuid().ToString("N"));
            try
            {
                foreach(var entry in group)
                {
                    if (entry.FullName!=name+"/"+entry.Name || entry.Name.IndexOfAny(Path.GetInvalidFileNameChars())>=0 ||
                        entry.Length>4000000 || Path.GetExtension(entry.Name).ToLowerInvariant() is not
                            (".map" or ".str" or ".tga" or ".ini" or ".wak" or ".txt"))
                        throw new IOException("Unexpected map content.");
                    entry.ExtractToFile(Path.Combine(stage.FullName,entry.Name),false);
                }
                using (var file=File.OpenRead(Path.Combine(stage.FullName,name+".map")))
                {
                    var header=new byte[4]; file.ReadExactly(header);
                    if (!header.AsSpan().SequenceEqual("EAR\0"u8)) throw new IOException("Bad map header.");
                }
                Directory.CreateDirectory(pending);
                foreach(var file in stage.GetFiles()) file.CopyTo(Path.Combine(pending,file.Name),false);
                Directory.Move(pending,dest);
                count++;
            }
            catch(Exception ex)
            {
                throw new IOException($"{count} installed. Stopped at {name}: {ex.Message}",ex);
            }
            finally
            {
                stage.Delete(true);
                if (Directory.Exists(pending))
                {
                    Storage.Check(pending);
                    foreach(var entry in group) if (Path.GetFileName(entry.Name)==entry.Name && entry.Name.IndexOfAny(Path.GetInvalidFileNameChars())<0)
                        File.Delete(Path.Combine(pending,entry.Name));
                    Directory.Delete(pending);
                }
            }
        }
        return count;
    }
}
