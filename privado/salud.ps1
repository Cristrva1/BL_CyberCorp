# Solo lectura. Valores de iwscapi.h y wscapi.h del SDK de Windows.
$ErrorActionPreference='Stop'
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class EstadoAV {
    [DllImport("wscapi.dll")]
    static extern int WscGetSecurityProviderHealth(int tipo, out int estado);
    [ComImport, Guid("722A338C-6E8E-4E72-AC27-1417FB0C81C2"), InterfaceType(ComInterfaceType.InterfaceIsDual)]
    interface Lista {
        void Initialize(int tipo);
        int Count();
        [return:MarshalAs(UnmanagedType.Interface)] Producto Item(int i);
    }
    [ComImport, Guid("8C38232E-3A45-4A27-92B0-1A16A975F669"), InterfaceType(ComInterfaceType.InterfaceIsDual)]
    interface Producto {
        string Name();
        int State();
        int Signature();

    }
    public static int Salud() {
        int estado;
        return WscGetSecurityProviderHealth(4, out estado)==0 ? estado : -1;
    }
    public static int[] Consultar() {
        var lista=(Lista)Activator.CreateInstance(Type.GetTypeFromCLSID(new Guid("17072F7B-9ABE-4A74-A261-1EB76B55107A")));
        lista.Initialize(4);
        int n=lista.Count(), activos=0, vigentes=0;
        if(n<1 || n>32) throw new Exception();
        for(int i=0;i<n;i++) {
            Producto p=lista.Item(i);
            if(p.State()==0) {activos++;if(p.Signature()==1) vigentes++;}
        }
        return new int[]{n,activos,vigentes};
    }
}
'@
$mp = Get-MpComputerStatus
$r=[ordered]@{salud=[EstadoAV]::Salud();servicio=$mp.AMServiceEnabled;antivirus=$mp.AntivirusEnabled;tiempo_real=$mp.RealTimeProtectionEnabled;firmas_atrasadas=$mp.DefenderSignaturesOutOfDate}
try { $v=[EstadoAV]::Consultar(); $r.registrados=$v[0]; $r.activos=$v[1]; $r.activos_vigentes=$v[2] } catch { $r.registrados=$null }
$r | ConvertTo-Json -Compress
