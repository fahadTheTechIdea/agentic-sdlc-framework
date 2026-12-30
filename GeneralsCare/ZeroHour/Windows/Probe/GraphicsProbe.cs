using System;
using System.Runtime.InteropServices;
using System.Windows.Forms;

public static class GraphicsProbe
{
    [DllImport("d3d8.dll",ExactSpelling=true)]
    [DefaultDllImportSearchPaths(DllImportSearchPath.System32)]
    static extern IntPtr Direct3DCreate8(uint sdk);
    [UnmanagedFunctionPointer(CallingConvention.StdCall)]
    delegate int Check(IntPtr api,uint adapter,uint type,uint format,int windowed,uint samples);
    [UnmanagedFunctionPointer(CallingConvention.StdCall)]
    delegate int Create(IntPtr api,uint adapter,uint type,IntPtr window,uint flags,[In,Out] int[] parameters,out IntPtr device);

    public static int Main()
    {
        var api=Direct3DCreate8(220);
        if(api==IntPtr.Zero) return 2;
        var table=Marshal.ReadIntPtr(api);
        var check=(Check)Marshal.GetDelegateForFunctionPointer(Marshal.ReadIntPtr(table,11*IntPtr.Size),typeof(Check));
        var create=(Create)Marshal.GetDelegateForFunctionPointer(Marshal.ReadIntPtr(table,15*IntPtr.Size),typeof(Create));
        bool basic=false;
        using(var form=new Form())
        {
            var hwnd=form.Handle;
            foreach(uint samples in new uint[]{0,2,3,4,6,8})
            {
                int hr=check(api,0,1,22,1,samples);
                Console.WriteLine("Windowed X8R8G8B8 MSAA {0}: 0x{1:X8}",samples,hr);
                if (hr!=0) continue;
                int[] pp={1024,768,22,1,(int)samples,1,hwnd.ToInt32(),1,1,80,0,0,0};
                IntPtr device;
                hr=create(api,0,1,hwnd,32,pp,out device);
                Console.WriteLine("D3D8 HAL CreateDevice {0}: 0x{1:X8}",samples,hr);
                if (hr==0 && device!=IntPtr.Zero)
                {
                    if(samples==0) basic=true;
                    Marshal.Release(device);
                }
            }
        }
        Marshal.Release(api);
        return basic?0:1;
    }
}
