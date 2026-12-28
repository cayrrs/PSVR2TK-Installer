using System.IO.Compression;
using System.Net;
using Octokit;

string defaultInstallDirectory =
    """C:\\Program Files (x86)\\Steam\\steamapps\\common\\PlayStation VR2 App\\SteamVR_Plug-In\\bin\\win64""";
bool beta = false;
var github = new GitHubClient(new ProductHeaderValue("PSVR2TK-Installer"));


Console.Title = "PSVR2 Toolkit Installer";

if (!Directory.Exists(defaultInstallDirectory))
{
    Console.WriteLine("The PSVR2 app isn't installed in it's default directory. Please enter the directory.");
    defaultInstallDirectory = Console.ReadLine();
    if (!Directory.Exists(defaultInstallDirectory)) 
    {
        Console.WriteLine("Invalid directory. Quitting.");
        Environment.Exit(1);
    }
}

if (!File.Exists(Path.Combine(defaultInstallDirectory, "driver_playstation_vr2.dll")))
{
    Console.WriteLine("The driver_playstation_vr2.dll is missing.");
    Console.WriteLine("Press any key to exit...");
    Console.ReadKey();
    Environment.Exit(0);
}

Console.Clear();
Console.WriteLine("PSVR2 Toolkit Installer" + "\n\n\n");
Console.WriteLine("This tool assumes that this a fresh install of the PSVR2 app.");
Console.WriteLine("Continue?");
ConsoleKey answer = Console.ReadKey(true).Key;
if (answer == ConsoleKey.N)
{
    Console.WriteLine("ok then");
    Environment.Exit(0);
}
Console.Clear();
Console.WriteLine("Do you want to install an experimental version of the Toolkit? (most likely have issues!, default = yes)");
answer = Console.ReadKey(true).Key;
if (answer == ConsoleKey.Y || answer == ConsoleKey.Enter)
{
    beta = true;
}

await InstallToolkit();
async Task InstallToolkit()
{
    Console.WriteLine("Renaming driver file");
    File.Move(Path.Combine(defaultInstallDirectory, "driver_playstation_vr2.dll"), Path.Combine(defaultInstallDirectory, "driver_playstation_vr2_orig.dll"));
    Release latestrelease =  new Release();
    IReadOnlyList<Release> releases = await github.Repository.Release.GetAll("BnuuySolutions","PSVR2Toolkit");
    if (beta)
    {
        Console.WriteLine("Fetching latest experimental release of Toolkit.."); 
        foreach (Release release in releases)
        {
            if (release.Prerelease == true)
            {
                latestrelease = release;
                break;
            }
        }
    }
    else
    {
        
        Console.WriteLine("Fetching latest stable release of Toolkit.."); 
        foreach (Release release in releases)
        {
            if (release.Prerelease == false)
            {
                latestrelease = release;
                break;
            }
            
        }
    }
    Console.WriteLine($"Release Found: {latestrelease.Name}");
    Console.WriteLine($"Downloading {latestrelease.Name}..");
    ReleaseAsset asset;
    if (beta)
    {
        asset = latestrelease.Assets.First(a => a.Name == "PSVR2TK-win64-Windows.zip"); 
        string path = await DownloadFileAsync(asset.BrowserDownloadUrl, "toolkit.zip");
        Console.WriteLine($"Downloaded to: {path}");
        Console.WriteLine("Extracting...");
        ZipFile.ExtractToDirectory(path, defaultInstallDirectory);
        Console.WriteLine("Extracting complete.");
    }
    else
    {
        asset = latestrelease.Assets.First(a => a.Name == "driver_playstation_vr2.dll");
        string path = await DownloadFileAsync(asset.BrowserDownloadUrl, "driver_playstation_vr2.dll");
        Console.WriteLine($"Downloaded to: {path}");
        Console.WriteLine("Moving file");
        File.Move(path, Path.Combine(defaultInstallDirectory, "driver_playstation_vr2.dll"));
        
    }
    Console.WriteLine("Install complete!");
    Console.WriteLine("Press any key to exit...");
    Console.ReadKey();
    Environment.Exit(0);
}


static async Task<string> DownloadFileAsync(string url, string fileName)
{
    string path = Path.Combine(Path.GetTempPath(), fileName);

    using var client = new HttpClient();
    using var response = await client.GetAsync(url, HttpCompletionOption.ResponseHeadersRead);
    response.EnsureSuccessStatusCode();

    await using var file = File.Create(path);
    await response.Content.CopyToAsync(file);

    return path;
}












