using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Formats.Tar;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using Microsoft.Win32;

namespace RoxxSlave;

public partial class MainWindow : Window
{
    private readonly string _dataDir;
    private readonly StringBuilder _log = new();
    private OperatorProfile _profile;
    private List<ProviderConfig> _providers = new();
    private ArsenalManifest _manifest = new();
    private List<SkillEntry> _allSkills = new();
    private List<SkillEntry> _filtered = new();
    private readonly JsonSerializerOptions _json = new() { WriteIndented = true, PropertyNameCaseInsensitive = true };

    private bool _uiReady = false;
    private bool _busy = false, _statusBusy = false, _editing = false, _suppressList = false;
    private string _distro = null;
    private bool _wslPresent = false, _stackReady = false, _arsenalReady = false;
    private string _selectedProvider = "ROXX Free (managed)";
    private string _filter = "all";

    public MainWindow()
    {
        InitializeComponent();
        _dataDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "RoxxSlave");
        Directory.CreateDirectory(_dataDir);
        LoadManifest();
        LoadProviders();
        LoadProfile();
        BuildProviderChips();
        _uiReady = true;
        Loaded += Window_Loaded;
    }

    // ============================================================ startup / shell

    private async void Window_Loaded(object sender, RoutedEventArgs e)
    {
        ApplyProfileUi();
        ApplyStatusUi();
        UpdateDeployEngineText();
        if (_profile == null) { NavAccount.IsChecked = true; ShowPage("account"); }
        else { NavDashboard.IsChecked = true; ShowPage("dashboard"); }

        Log("ROXX'S SLAVE Operator Console v1.0 — session started");
        Log("Authorized security testing only. Scope first, proof always.");
        if (_profile != null) Log($"Operator online: {_profile.Name} · {_profile.OperatorId}");
        else Log("No operator account yet — create one to arm the console.");
        await RefreshStatusAsync();
        UpdateDeployEngineText();
    }

    private void Nav_Checked(object sender, RoutedEventArgs e)
    {
        if (!_uiReady) return;
        var rb = sender as RadioButton;
        if (rb == null || rb.IsChecked != true) return;
        ShowPage(rb == NavDashboard ? "dashboard" : rb == NavEngine ? "engine" : rb == NavDeploy ? "deploy" : rb == NavArsenal ? "arsenal" : rb == NavHunt ? "hunt" : rb == NavAccount ? "account" : "logs");
    }

    private void ShowPage(string key)
    {
        if (PageDashboard == null) return;
        PageDashboard.Visibility = key == "dashboard" ? Visibility.Visible : Visibility.Collapsed;
        PageEngine.Visibility = key == "engine" ? Visibility.Visible : Visibility.Collapsed;
        PageDeploy.Visibility = key == "deploy" ? Visibility.Visible : Visibility.Collapsed;
        PageArsenal.Visibility = key == "arsenal" ? Visibility.Visible : Visibility.Collapsed;
        PageHunt.Visibility = key == "hunt" ? Visibility.Visible : Visibility.Collapsed;
        PageAccount.Visibility = key == "account" ? Visibility.Visible : Visibility.Collapsed;
        PageLogs.Visibility = key == "logs" ? Visibility.Visible : Visibility.Collapsed;
        switch (key)
        {
            case "dashboard": TxtPageTitle.Text = "Dashboard"; TxtPageSub.Text = "SELF-EVOLVING SECURITY INFRASTRUCTURE"; break;
            case "engine": TxtPageTitle.Text = "AI Engine"; TxtPageSub.Text = "PROVIDER · MODEL · KEYS"; break;
            case "deploy": TxtPageTitle.Text = "Deploy"; TxtPageSub.Text = "WSL2 · UBUNTU · ROXX STACK"; break;
            case "arsenal": TxtPageTitle.Text = "Arsenal"; TxtPageSub.Text = "100,000 REAL SKILL.md SKILLS · ANY MODEL · OFFLINE"; break;
            case "hunt": TxtPageTitle.Text = "Hunt"; TxtPageSub.Text = "25-PHASE AUTONOMOUS ENGINE"; break;
            case "account": TxtPageTitle.Text = "Account"; TxtPageSub.Text = "LOCAL OPERATOR PROFILE"; break;
            case "logs": TxtPageTitle.Text = "Logs"; TxtPageSub.Text = "FULL CONSOLE OUTPUT"; break;
        }
    }

    private void Topbar_MouseDown(object sender, MouseButtonEventArgs e)
    {
        if (FindAncestor<Button>(e.OriginalSource as DependencyObject) != null) return;
        if (e.ClickCount == 2) { ToggleMax(); return; }
        if (e.ButtonState == MouseButtonState.Pressed) { try { DragMove(); } catch { } }
    }

    private static T FindAncestor<T>(DependencyObject d) where T : DependencyObject
    {
        while (d != null)
        {
            if (d is T t) return t;
            d = d is Visual || d is System.Windows.Media.Media3D.Visual3D ? VisualTreeHelper.GetParent(d) : LogicalTreeHelper.GetParent(d);
        }
        return null;
    }

    private void Min_Click(object sender, RoutedEventArgs e) => WindowState = WindowState.Minimized;
    private void ToggleMax() => WindowState = WindowState == WindowState.Maximized ? WindowState.Normal : WindowState.Maximized;
    private void Max_Click(object sender, RoutedEventArgs e) => ToggleMax();
    private void Close_Click(object sender, RoutedEventArgs e) => Close();

    private void GoDeploy_Click(object sender, RoutedEventArgs e) => NavDeploy.IsChecked = true;
    private void GoHunt_Click(object sender, RoutedEventArgs e) => NavHunt.IsChecked = true;
    private void GoEngine_Click(object sender, RoutedEventArgs e) => NavEngine.IsChecked = true;
    private void SideProfile_Click(object sender, MouseButtonEventArgs e) => NavAccount.IsChecked = true;

    // ============================================================ logging

    private void Log(string message)
    {
        if (!Dispatcher.CheckAccess()) { Dispatcher.Invoke(new Action(() => Log(message))); return; }
        var clean = (message ?? "").Replace("\r", "");
        foreach (var raw in clean.Split('\n'))
        {
            var line = raw.TrimEnd();
            if (line.Length == 0) continue;
            _log.Append('[').Append(DateTime.Now.ToString("HH:mm:ss")).Append("] ").AppendLine(line);
        }
        if (_log.Length > 160000) _log.Remove(0, 40000);
        TxtLog.Text = _log.ToString();
        TxtLogsBig.Text = TxtLog.Text;
        TxtLog.ScrollToEnd();
        TxtLogsBig.ScrollToEnd();
        UpdateConsoleHeight();
    }

    private void UpdateConsoleHeight() { }

    private void SetConsoleStatus(string s) => TxtConsoleStatus.Text = "// " + s;

    private void SetDeployProgress(int pct, string status)
    {
        if (!Dispatcher.CheckAccess()) { Dispatcher.Invoke(new Action(() => SetDeployProgress(pct, status))); return; }
        BarDeploy.Value = Math.Max(0, Math.Min(100, pct));
        TxtDeployStatus.Text = status;
    }

    private void CopyLog_Click(object sender, RoutedEventArgs e)
    {
        try { Clipboard.SetText(_log.ToString()); SetConsoleStatus("log copied to clipboard"); } catch { }
    }

    private void ClearLog_Click(object sender, RoutedEventArgs e)
    {
        _log.Clear(); TxtLog.Clear(); TxtLogsBig.Clear();
    }

    private void SaveLog_Click(object sender, RoutedEventArgs e)
    {
        var dlg = new SaveFileDialog { FileName = "roxx-console-log.txt", Filter = "Text file (*.txt)|*.txt" };
        if (dlg.ShowDialog() == true)
        {
            try { File.WriteAllText(dlg.FileName, _log.ToString()); Log("Log saved: " + dlg.FileName); }
            catch (Exception ex) { Log("Save failed: " + ex.Message); }
        }
    }

    // ============================================================ embedded resources / payload

    private static byte[] LoadResource(string name)
    {
        var asm = Assembly.GetExecutingAssembly();
        Stream s = asm.GetManifestResourceStream(name);
        if (s == null)
        {
            foreach (var n in asm.GetManifestResourceNames())
                if (n.EndsWith(name, StringComparison.OrdinalIgnoreCase)) { s = asm.GetManifestResourceStream(n); break; }
        }
        if (s == null) throw new Exception("Embedded resource not found: " + name);
        using (s) { using var ms = new MemoryStream(); s.CopyTo(ms); return ms.ToArray(); }
    }

    private static string ReadResourceText(string name) => Encoding.UTF8.GetString(LoadResource(name));

    private static string ReadSkillFromPayload(string suffix)
    {
        try
        {
            using var ms = new MemoryStream(LoadResource("roxx-payload.tar.gz"));
            using var gz = new GZipStream(ms, CompressionMode.Decompress);
            using var tar = new TarReader(gz);
            TarEntry e;
            while ((e = tar.GetNextEntry()) != null)
            {
                if (e.Name != null && e.Name.Replace("\\", "/").EndsWith(suffix, StringComparison.OrdinalIgnoreCase))
                {
                    if (e.DataStream != null) { using var sr = new StreamReader(e.DataStream, Encoding.UTF8); return sr.ReadToEnd(); }
                }
            }
        }
        catch { }
        return null;
    }

    // ============================================================ profile

    private void LoadProfile()
    {
        try
        {
            var path = Path.Combine(_dataDir, "profile.json");
            if (File.Exists(path)) _profile = JsonSerializer.Deserialize<OperatorProfile>(File.ReadAllText(path), _json);
        }
        catch { _profile = null; }
    }

    private void SaveProfile()
    {
        try { File.WriteAllText(Path.Combine(_dataDir, "profile.json"), JsonSerializer.Serialize(_profile, _json)); }
        catch (Exception ex) { Log("Could not save profile: " + ex.Message); }
    }

    private void ApplyProfileUi()
    {
        bool has = _profile != null;
        bool showProfile = has && !_editing;
        PanelOnboarding.Visibility = showProfile ? Visibility.Collapsed : Visibility.Visible;
        PanelProfile.Visibility = showProfile ? Visibility.Visible : Visibility.Collapsed;
        BtnCreateAccount.Content = has ? "💾  Save Changes" : "⚡  Create Account & Arm Console";

        if (has)
        {
            string ini = Initials(_profile.Name);
            TxtProfName.Text = _profile.Name;
            TxtProfHandle.Text = "@" + _profile.Handle;
            TxtProfEmail.Text = _profile.Email;
            TxtProfId.Text = _profile.OperatorId;
            TxtProfCreated.Text = _profile.CreatedAt;
            TxtProfInitials.Text = ini;
            SideAvatar.Text = ini;
            TxtSideName.Text = _profile.Name;
            TxtSideHandle.Text = "@" + _profile.Handle;
            TxtSideStatus.Text = "OPERATOR ONLINE";
            SideDot.Fill = (Brush)FindResource("Green");
        }
        else
        {
            SideAvatar.Text = "?";
            TxtSideName.Text = "Create account";
            TxtSideHandle.Text = "operator profile";
            TxtSideStatus.Text = "AWAITING OPERATOR";
            SideDot.Fill = (Brush)FindResource("Amber");
        }
    }

    private static string Initials(string name)
    {
        var parts = (name ?? "").Trim().Split(' ', StringSplitOptions.RemoveEmptyEntries);
        if (parts.Length == 0) return "?";
        if (parts.Length == 1) return char.ToUpper(parts[0][0]).ToString();
        return (char.ToUpper(parts[0][0]).ToString() + char.ToUpper(parts[parts.Length - 1][0]).ToString());
    }

    private void CreateAccount_Click(object sender, RoutedEventArgs e)
    {
        string name = TxtAccName.Text.Trim();
        string email = TxtAccEmail.Text.Trim();
        string handle = TxtAccHandle.Text.Trim().TrimStart('@');
        string key = PwdAccKey.Password.Trim();
        if (name.Length < 2) { TxtAccError.Text = "Enter your operator name."; return; }
        if (!email.Contains('@') || !email.Contains('.') || email.StartsWith("@") || email.EndsWith(".")) { TxtAccError.Text = "Enter a valid email address."; return; }
        if (ChkAuthorized.IsChecked != true) { TxtAccError.Text = "Please confirm you only test systems you are authorized to test."; return; }

        bool editing = _profile != null;
        var p = _profile ?? new OperatorProfile
        {
            OperatorId = "ROXX-" + Random.Shared.Next(1000, 10000),
            CreatedAt = DateTime.Now.ToString("yyyy-MM-dd HH:mm")
        };
        p.Name = name;
        p.Email = email;
        p.Handle = handle.Length > 0 ? handle : email.Split('@')[0];
        p.ProviderKey = key;
        _profile = p;
        SaveProfile();
        _editing = false;
        TxtAccError.Text = "";
        ApplyProfileUi();
        ApplyStatusUi();
        UpdateDeployEngineText();
        Log((editing ? "Operator profile updated: " : "Operator account created: ") + p.Name + " · " + p.OperatorId);
        if (!editing)
        {
            Log("Account armed. Next: choose your AI engine, then hit Auto-Install.");
            NavDashboard.IsChecked = true;
        }
    }

    private void EditProfile_Click(object sender, RoutedEventArgs e)
    {
        if (_profile == null) return;
        _editing = true;
        TxtAccName.Text = _profile.Name;
        TxtAccEmail.Text = _profile.Email;
        TxtAccHandle.Text = _profile.Handle;
        PwdAccKey.Password = _profile.ProviderKey ?? "";
        ChkAuthorized.IsChecked = true;
        TxtAccError.Text = "";
        ApplyProfileUi();
    }

    private void ResetProfile_Click(object sender, RoutedEventArgs e)
    {
        if (_profile == null) return;
        var r = MessageBox.Show("Sign out and delete the local operator profile?\nProvider configs stay intact.", "ROXX'S SLAVE", MessageBoxButton.YesNo, MessageBoxImage.Question);
        if (r != MessageBoxResult.Yes) return;
        try { File.Delete(Path.Combine(_dataDir, "profile.json")); } catch { }
        _profile = null; _editing = false;
        TxtAccName.Text = ""; TxtAccEmail.Text = ""; TxtAccHandle.Text = ""; PwdAccKey.Password = ""; ChkAuthorized.IsChecked = false; TxtAccError.Text = "";
        ApplyProfileUi(); ApplyStatusUi(); UpdateDeployEngineText();
        Log("Operator signed out. Local profile deleted.");
        NavAccount.IsChecked = true;
    }

    // ============================================================ providers / AI engine

    private void LoadProviders()
    {
        try
        {
            var path = Path.Combine(_dataDir, "providers.json");
            if (File.Exists(path)) _providers = JsonSerializer.Deserialize<List<ProviderConfig>>(File.ReadAllText(path), _json) ?? new();
        }
        catch { _providers = new(); }
        // Default engine: ROXX Free (OpenCode free models, auth handled by the engine — zero keys)
        if (_providers.Count == 0 || !_providers.Any(p => p.Active))
        {
            const string freeName = "ROXX Free (managed)";
            var existing = _providers.FirstOrDefault(p => p.Provider == freeName);
            if (existing == null)
            {
                existing = new ProviderConfig { Provider = freeName, Model = "opencode/deepseek-v4.1-flash-free", Active = true };
                _providers.Insert(0, existing);
            }
            foreach (var p in _providers) p.Active = ReferenceEquals(p, existing);
            SaveProviders();
        }
    }

    private void SaveProviders()
    {
        try { File.WriteAllText(Path.Combine(_dataDir, "providers.json"), JsonSerializer.Serialize(_providers, _json)); }
        catch (Exception ex) { Log("Could not save providers: " + ex.Message); }
    }

    private void BuildProviderChips()
    {
        ProviderPanel.Children.Clear();
        foreach (var preset in Providers.Presets)
        {
            var rb = new RadioButton { Content = preset.Name, GroupName = "prov", Style = (Style)FindResource("ChipRadio"), Tag = preset.Name };
            rb.Checked += ProviderChip_Checked;
            ProviderPanel.Children.Add(rb);
        }
        var active = _providers.FirstOrDefault(p => p.Active);
        _selectedProvider = active?.Provider ?? Providers.Presets[0].Name;
        SetProviderChip(_selectedProvider);
        FillProviderFields(_selectedProvider);
        RefreshProviderList();
    }

    private void SetProviderChip(string name)
    {
        foreach (var child in ProviderPanel.Children)
            if (child is RadioButton rb && (string)rb.Tag == name) { if (rb.IsChecked != true) rb.IsChecked = true; break; }
    }

    private void ProviderChip_Checked(object sender, RoutedEventArgs e)
    {
        if (!_uiReady) return;
        var rb = sender as RadioButton;
        if (rb == null || rb.IsChecked != true) return;
        _selectedProvider = (string)rb.Tag;
        FillProviderFields(_selectedProvider);
    }

    private void FillProviderFields(string name)
    {
        var preset = Providers.Get(name);
        var cfg = _providers.FirstOrDefault(p => p.Provider == name);
        bool managed = string.IsNullOrEmpty(preset.EnvVar);
        TxtModel.Text = cfg != null && !string.IsNullOrEmpty(cfg.Model) ? cfg.Model : preset.DefaultModel;
        TxtBaseUrl.Text = managed ? "" : (cfg != null ? (cfg.BaseUrl ?? "") : (preset.DefaultBase ?? ""));
        PwdApiKey.Password = managed ? "" : (cfg?.ApiKey ?? "");
        if (TxtBaseUrl != null) TxtBaseUrl.IsEnabled = !managed;
        if (PwdApiKey != null) PwdApiKey.IsEnabled = !managed;
        if (managed)
        {
            if (TxtModelHint != null) TxtModelHint.Text = "Free models: opencode/deepseek-v4.1-flash-free · opencode/big-pickle · opencode/hy4-flash-free · opencode/nemotron-3.5-lightning-free";
            TxtKeyHint.Text = "No API key needed — OpenCode handles free-model authentication. Just pick a free model and save.";
            TxtProviderMsg.Text = cfg == null ? "ROXX Free is the default engine — press Save to arm it." : "ROXX Free — zero setup, engine-managed, no key required.";
        }
        else
        {
            if (TxtModelHint != null) TxtModelHint.Text = "Model ID as the provider expects it (e.g. anthropic/claude-sonnet-4.5, gpt-5, gemini-2.5-pro, deepseek-chat)";
            string hint = $"WSL env: {preset.EnvVar} · ";
            if (!string.IsNullOrEmpty(preset.Note)) hint += preset.Note + " ";
            TxtKeyHint.Text = hint + "Stored locally in %AppData%\\RoxxSlave. Leave blank to keep an existing key.";
            TxtProviderMsg.Text = cfg != null ? "Editing saved provider." : "New provider — set model & key, then save.";
        }
    }

    private void RefreshProviderList()
    {
        _suppressList = true;
        var rows = _providers.Select(p => new ProviderRow
        {
            Display = p.Provider + (p.Active ? "   ● ACTIVE" : ""),
            Sub = p.Model + "  ·  " + (string.IsNullOrEmpty(Providers.Get(p.Provider).EnvVar) ? "free · engine-managed · no key" : (string.IsNullOrEmpty(p.ApiKey) ? "no key" : "key stored")),
            Config = p
        }).ToList();
        LstProviders.ItemsSource = rows;
        _suppressList = false;
    }

    private void LstProviders_SelectionChanged(object sender, SelectionChangedEventArgs e)
    {
        if (_suppressList) return;
        if (LstProviders.SelectedItem is ProviderRow row)
        {
            _selectedProvider = row.Config.Provider;
            SetProviderChip(_selectedProvider);
            FillProviderFields(_selectedProvider);
        }
    }

    private void SaveProvider_Click(object sender, RoutedEventArgs e)
    {
        var preset = Providers.Get(_selectedProvider);
        bool managed = string.IsNullOrEmpty(preset.EnvVar);
        string model = TxtModel.Text.Trim();
        if (model.Length == 0 && managed) model = preset.DefaultModel;
        if (model.Length == 0) { TxtProviderMsg.Text = "Enter a model id first."; return; }
        if (managed && !model.Contains("/")) model = "opencode/" + model;
        var cfg = _providers.FirstOrDefault(p => p.Provider == preset.Name);
        if (cfg == null) { cfg = new ProviderConfig { Provider = preset.Name }; _providers.Add(cfg); }
        cfg.Model = model;
        if (managed) { cfg.ApiKey = ""; cfg.BaseUrl = ""; }
        else
        {
            cfg.BaseUrl = TxtBaseUrl.Text.Trim();
            string key = PwdApiKey.Password.Trim();
            if (key.Length > 0) cfg.ApiKey = key;
        }
        foreach (var p in _providers) p.Active = ReferenceEquals(p, cfg);
        SaveProviders();
        RefreshProviderList();
        ApplyStatusUi();
        UpdateDeployEngineText();
        TxtProviderMsg.Text = managed
            ? $"Saved. ROXX Free · {cfg.Model} is now the active engine — no API key needed (auth handled by the engine)."
            : $"Saved. {preset.Name} · {cfg.Model} is now the active engine.";
        Log(managed
            ? $"AI engine set: ROXX Free / {cfg.Model} · engine-managed auth (no key)"
            : $"AI engine set: {preset.Name} / {cfg.Model} · key {(string.IsNullOrEmpty(cfg.ApiKey) ? "missing" : "stored")}");
    }

    private void ClearKey_Click(object sender, RoutedEventArgs e)
    {
        var cfg = _providers.FirstOrDefault(p => p.Provider == _selectedProvider);
        if (cfg != null) { cfg.ApiKey = ""; SaveProviders(); RefreshProviderList(); }
        PwdApiKey.Password = "";
        TxtProviderMsg.Text = "API key cleared for this provider.";
        ApplyStatusUi(); UpdateDeployEngineText();
    }

    private void UpdateDeployEngineText()
    {
        var active = _providers.FirstOrDefault(p => p.Active);
        TxtDepEngine.Text = active == null ? "no provider" : $"{active.Provider} · {active.Model}";
        TxtDepEngine.Foreground = active == null ? (Brush)FindResource("Muted") : (Brush)FindResource("Green");
        TxtDashEngine.Text = active == null ? "not configured" : active.Provider + " / " + active.Model;
        DashDotEngine.Fill = active == null ? (Brush)FindResource("Amber") : (Brush)FindResource("Green");
        TxtStatEngine.Text = active == null ? "—" : active.Model;
        TxtStatEngineSub.Text = active == null ? "no provider selected" : active.Provider + " · active";
        TxtActiveProvider.Text = active == null ? "No provider selected" : active.Provider;
        TxtActiveModel.Text = active == null ? "Set a provider to arm the AI engine." : active.Model;
        bool activeManaged = active != null && string.IsNullOrEmpty(Providers.Get(active.Provider).EnvVar);
        TxtActiveBase.Text = active == null ? "" : activeManaged
            ? "Free hosted model · auth handled by the engine · no API key needed"
            : (string.IsNullOrEmpty(active.BaseUrl) ? "Default endpoint" : active.BaseUrl) + (string.IsNullOrEmpty(active.ApiKey) ? "  ·  key missing" : "  ·  key stored");
    }

    // ============================================================ status / WSL detection

    private void ApplyStatusUi()
    {
        var green = (Brush)FindResource("Green"); var amber = (Brush)FindResource("Amber"); var red = (Brush)FindResource("RedHot"); var muted = (Brush)FindResource("Muted");
        var active = _providers.FirstOrDefault(p => p.Active);

        DotWsl.Fill = _wslPresent ? green : red;
        TxtWslPill.Text = "WSL: " + (_wslPresent ? "READY" : "MISSING");
        DotStack.Fill = _stackReady ? green : amber;
        TxtStackPill.Text = "STACK: " + (_stackReady ? "ARMED" : "PENDING");
        DotEngine.Fill = active != null ? green : amber;
        TxtEnginePill.Text = "AI: " + (active == null ? "not set" : active.Provider);

        DashDotWsl.Fill = DotWsl.Fill;
        DashDotDistro.Fill = _distro != null ? green : amber;
        DashDotArsenal.Fill = _arsenalReady ? green : amber;
        DashDotStack.Fill = _stackReady ? green : amber;

        TxtDashWsl.Text = _wslPresent ? "ONLINE" : "NOT INSTALLED";
        TxtDashDistro.Text = _distro ?? "none";
        TxtDashStack.Text = _stackReady ? "ARMED" : "not deployed";
        TxtDashArsenal.Text = _arsenalReady ? "100,000+ skills installed" : "pending deploy";
        TxtDashArsenal.Foreground = _arsenalReady ? green : muted;
        TxtDashWsl.Foreground = _wslPresent ? green : red;
        TxtDashStack.Foreground = _stackReady ? green : muted;
        TxtDashDistro.Foreground = _distro != null ? green : muted;

        TxtDepWsl.Text = _wslPresent ? "READY" : "MISSING";
        TxtDepWsl.Foreground = _wslPresent ? green : red;
        TxtDepDistro.Text = _distro ?? "none";
        TxtDepDistro.Foreground = _distro != null ? green : muted;
        TxtDepStack.Text = _stackReady ? "ARMED" : "not deployed";
        TxtDepStack.Foreground = _stackReady ? green : muted;
        TxtDepArsenal.Text = _arsenalReady ? "100,000+ INSTALLED" : "pending";
        TxtDepArsenal.Foreground = _arsenalReady ? green : muted;
    }

    private async Task RefreshStatusAsync()
    {
        if (_statusBusy) return;
        _statusBusy = true;
        try
        {
            SetConsoleStatus("checking environment…");
            var list = await RunCapture("wsl.exe", "-l", "-q");
            var distros = new List<string>();
            bool wslOk = list.code == 0;
            if (wslOk)
            {
                foreach (var raw in (list.stdout ?? "").Replace("\0", "").Split('\n'))
                {
                    var d = raw.Trim();
                    if (d.Length == 0 || d.StartsWith("Windows Subsystem", StringComparison.OrdinalIgnoreCase)) continue;
                    distros.Add(d);
                }
            }
            _wslPresent = wslOk || distros.Count > 0;
            _distro = distros.FirstOrDefault(d => d.StartsWith("Ubuntu", StringComparison.OrdinalIgnoreCase)) ?? distros.FirstOrDefault();

            if (!_wslPresent) Log("WSL not detected. Click 'Install WSL + Ubuntu' to enable it.");
            else if (_distro == null) Log("WSL is present but no Linux distribution is installed yet.");
            else Log($"WSL distro detected: {_distro}");

            _stackReady = false; _arsenalReady = false;
            if (_wslPresent && _distro != null)
            {
                var r = await RunWslBashCapture(
                    "source ~/.bashrc >/dev/null 2>&1 || true; " +
                    "test -f ~/.roxx-slave/brain/AGENTS.md && echo ROXX_BRAIN_OK; " +
                    "test -f ~/.config/opencode/opencode.jsonc && echo ROXX_CONFIG_OK; " +
                    "test -d ~/.roxx-slave/arsenal && echo ROXX_ARSENAL_OK; " +
                    "command -v opencode >/dev/null 2>&1 && echo ROXX_ENGINE_OK || true");
                var o = r.stdout ?? "";
                _stackReady = o.Contains("ROXX_BRAIN_OK") || o.Contains("ROXX_CONFIG_OK");
                _arsenalReady = o.Contains("ROXX_ARSENAL_OK");
                Log(_stackReady ? "ROXX stack detected in WSL." : "ROXX stack not deployed yet.");
                if (_stackReady && !_arsenalReady) Log("Arsenal not installed — deploy the stack to install 100,000+ skills.");
            }
            ApplyStatusUi();
            UpdateDeployEngineText();
            SetConsoleStatus("idle");
        }
        catch (Exception ex) { Log("Status check error: " + ex.Message); SetConsoleStatus("idle"); }
        finally { _statusBusy = false; }
    }

    private async void Recheck_Click(object sender, RoutedEventArgs e)
    {
        await RefreshStatusAsync();
        Log("Environment rechecked.");
    }

    // ============================================================ process helpers

    private static string DecodeSmart(byte[] b)
    {
        if (b == null || b.Length == 0) return "";
        int zeros = 0;
        for (int i = 1; i < Math.Min(b.Length, 200); i += 2) if (b[i] == 0) zeros++;
        if (zeros > 20) return Encoding.Unicode.GetString(b).Replace("\0", "").Trim();
        return Encoding.UTF8.GetString(b).Replace("\0", "").Trim();
    }

    private static async Task<(int code, string stdout, string stderr)> RunCapture(string exe, params string[] args)
    {
        try
        {
            var psi = new ProcessStartInfo(exe)
            {
                UseShellExecute = false, RedirectStandardOutput = true, RedirectStandardError = true, CreateNoWindow = true
            };
            foreach (var a in args) psi.ArgumentList.Add(a);
            using var p = Process.Start(psi);
            if (p == null) return (-1, "", "process failed to start");
            using var outMs = new MemoryStream();
            using var errMs = new MemoryStream();
            var t1 = p.StandardOutput.BaseStream.CopyToAsync(outMs);
            var t2 = p.StandardError.BaseStream.CopyToAsync(errMs);
            await Task.WhenAll(t1, t2);
            await p.WaitForExitAsync();
            return (p.ExitCode, DecodeSmart(outMs.ToArray()), DecodeSmart(errMs.ToArray()));
        }
        catch (Exception ex) { return (-1, "", ex.Message); }
    }

    private string[] BashArgs(string cmd, bool asRoot)
    {
        return asRoot
            ? new[] { "-d", _distro, "-u", "root", "--", "bash", "-lc", cmd }
            : new[] { "-d", _distro, "--", "bash", "-lc", cmd };
    }

    private async Task<(int code, string stdout, string stderr)> RunWslBashCapture(string cmd, bool asRoot = false)
    {
        var args = BashArgs(cmd, asRoot);
        return await RunCapture("wsl.exe", args);
    }

    private static string EscapeSingle(string s) => (s ?? "").Replace("'", "'\\''");

    private async Task<(int code, string stdout, string stderr)> RunWslBashStreaming(string cmd, Action<string> onLine, bool asRoot = false)
    {
        var psi = new ProcessStartInfo("wsl.exe")
        {
            UseShellExecute = false, RedirectStandardOutput = true, RedirectStandardError = true, RedirectStandardInput = true,
            CreateNoWindow = true, StandardOutputEncoding = Encoding.UTF8, StandardErrorEncoding = Encoding.UTF8
        };
        foreach (var a in BashArgs(cmd, asRoot)) psi.ArgumentList.Add(a);
        using var p = Process.Start(psi);
        var so = new StringBuilder(); var se = new StringBuilder();
        p.OutputDataReceived += (_, e) => { if (e.Data != null) { lock (so) so.AppendLine(e.Data); onLine?.Invoke(e.Data); } };
        p.ErrorDataReceived += (_, e) => { if (e.Data != null) { lock (se) se.AppendLine(e.Data); onLine?.Invoke(e.Data); } };
        p.BeginOutputReadLine();
        p.BeginErrorReadLine();
        await p.WaitForExitAsync();
        p.WaitForExit();
        return (p.ExitCode, so.ToString(), se.ToString());
    }

    private async Task<(int code, string stdout, string stderr)> RunWslBashBinary(string cmd, byte[] stdin, Action<string> onLine = null, bool asRoot = false)
    {
        var psi = new ProcessStartInfo("wsl.exe")
        {
            UseShellExecute = false, RedirectStandardOutput = true, RedirectStandardError = true, RedirectStandardInput = true,
            CreateNoWindow = true, StandardOutputEncoding = Encoding.UTF8, StandardErrorEncoding = Encoding.UTF8
        };
        foreach (var a in BashArgs(cmd, asRoot)) psi.ArgumentList.Add(a);
        using var p = Process.Start(psi);
        var so = new StringBuilder(); var se = new StringBuilder();
        var tOut = Task.Run(async () =>
        {
            string line;
            while ((line = await p.StandardOutput.ReadLineAsync()) != null) { lock (so) so.AppendLine(line); onLine?.Invoke(line); }
        });
        var tErr = Task.Run(async () =>
        {
            string line;
            while ((line = await p.StandardError.ReadLineAsync()) != null) { lock (se) se.AppendLine(line); onLine?.Invoke(line); }
        });
        await p.StandardInput.BaseStream.WriteAsync(stdin, 0, stdin.Length);
        await p.StandardInput.BaseStream.FlushAsync();
        p.StandardInput.Close();
        await Task.WhenAll(tOut, tErr);
        await p.WaitForExitAsync();
        return (p.ExitCode, so.ToString(), se.ToString());
    }

    private static string LastLine(string s)
    {
        if (string.IsNullOrWhiteSpace(s)) return "";
        var lines = s.Replace("\r", "").Split('\n', StringSplitOptions.RemoveEmptyEntries);
        return lines.Length == 0 ? "" : lines[^1].Trim();
    }

    // ============================================================ WSL install / deploy

    private async Task<bool> InstallWslAsync()
    {
        Log("Requesting UAC elevation: wsl.exe --install -d Ubuntu --no-launch");
        try
        {
            var psi = new ProcessStartInfo("wsl.exe") { UseShellExecute = true, Verb = "runas", Arguments = "--install -d Ubuntu --no-launch" };
            var p = Process.Start(psi);
            if (p == null) { Log("Could not start WSL installer."); return false; }
            await Task.Run(() => p.WaitForExit());
            Log("WSL installer exit code: " + p.ExitCode);
            return p.ExitCode == 0;
        }
        catch (Exception ex) { Log("WSL install not started: " + ex.Message); return false; }
    }

    private async void InstallWsl_Click(object sender, RoutedEventArgs e)
    {
        if (_busy) return;
        _busy = true;
        try
        {
            await InstallWslAsync();
            await RefreshStatusAsync();
            if (_distro == null) Log("Ubuntu not available yet. If Windows requested a reboot, restart and click Auto-Install again.");
        }
        finally { _busy = false; }
    }

    private async void AutoDeploy_Click(object sender, RoutedEventArgs e) => await AutoDeployAsync();

    private async Task AutoDeployAsync()
    {
        if (_busy) return;
        if (_profile == null)
        {
            Log("Create your operator account first (Account tab).");
            NavAccount.IsChecked = true;
            return;
        }
        await RefreshStatusAsync();
        if (!_wslPresent || _distro == null)
        {
            SetDeployProgress(5, "Installing WSL2 + Ubuntu (approve the UAC prompt)…");
            SetConsoleStatus("installing WSL…");
            await InstallWslAsync();
            await RefreshStatusAsync();
            if (_distro == null)
            {
                SetDeployProgress(8, "WSL / Ubuntu setup pending — reboot or finish Ubuntu setup, then click AUTO-INSTALL again.");
                Log("If Windows asked for a reboot, restart and click AUTO-INSTALL again.");
                return;
            }
        }
        await DeployAsync();
    }

    private async void DeployStack_Click(object sender, RoutedEventArgs e) => await DeployAsync();

    private async Task DeployAsync()
    {
        if (_busy) return;
        if (_distro == null) { Log("No WSL distribution available. Click 'Install WSL + Ubuntu' first."); return; }
        _busy = true;
        SetConsoleStatus("deploying ROXX stack…");
        try
        {
            SetDeployProgress(10, "Preparing WSL user and sudo…");
            var u = await RunWslBashCapture("id -un");
            string user = LastLine(u.stdout);
            if (user.Length == 0) user = "root";
            Log($"Deploying into WSL distro '{_distro}' as user '{user}'.");

            if (user != "root")
            {
                string ue = EscapeSingle(user);
                var sudoCmd = $"printf '%s ALL=(ALL) NOPASSWD:ALL\\n' '{user}' > /etc/sudoers.d/roxx-{ue} && chmod 440 /etc/sudoers.d/roxx-{ue} && echo SUDO_OK";
                var sr = await RunWslBashCapture(sudoCmd, asRoot: true);
                Log((sr.stdout ?? "").Contains("SUDO_OK") ? "Passwordless sudo enabled for installer." : "Sudo bootstrap skipped (installer may still work).");
            }

            SetDeployProgress(18, "Uploading embedded payload (repo + 100,000 real SKILL.md skills)…");
            byte[] payload = LoadResource("roxx-payload.tar.gz");
            var ex = await RunWslBashBinary("mkdir -p ~/roxx-installer && tar -xzf - -C ~/roxx-installer && echo ROXX_PAYLOAD_OK", payload, line => Log("  " + line));
            if (!(ex.stdout ?? "").Contains("ROXX_PAYLOAD_OK"))
            {
                Log("Payload extraction failed: " + (ex.stderr ?? "").Trim());
                SetDeployProgress(0, "Payload extraction failed — see console.");
                return;
            }
            Log("Embedded payload extracted to ~/roxx-installer.");

            SetDeployProgress(30, "Installing prerequisites (prereq.sh) — packages + Node 20 + Go; this can take a few minutes…");
            // plain OpenCode setup: prerequisites via separate command, then self-healing install (no key / gateway needed)
            Log("Running prerequisite installer (prereq.sh --yes)…");
            var pre = await RunWslBashStreaming("cd ~/roxx-installer && bash prereq.sh --yes", line => Log("  " + line));
            Log("Prereq exit code: " + pre.code);
            SetDeployProgress(55, "Running self-healing installer (plain OpenCode, auto error solving)…");
            var inst = await RunWslBashStreaming("cd ~/roxx-installer && bash install.sh --non-interactive", line => Log("  " + line));
            Log("Installer exit code: " + inst.code);

            SetDeployProgress(82, "Verifying 100,000 real SKILL.md skills + Titanium Protocol…");
            var post = "set -e; mkdir -p ~/.roxx-slave ~/.local/bin; if [ ! -d ~/.roxx-slave/arsenal/skills/titanium-hunt-protocol ]; then mkdir -p ~/.roxx-slave/arsenal/skills; cp -a ~/roxx-installer/arsenal/. ~/.roxx-slave/arsenal/; fi; for s in titanium-hunt-protocol roxx-arsenal-navigator; do mkdir -p ~/.config/opencode/skills/$s; cp -f ~/.roxx-slave/arsenal/skills/$s/SKILL.md ~/.config/opencode/skills/$s/SKILL.md 2>/dev/null || true; done; for c in roxx-arsenal roxx-evolve roxx-cve; do cp -f ~/roxx-installer/scripts/$c ~/.local/bin/$c 2>/dev/null || true; chmod +x ~/.local/bin/$c 2>/dev/null || true; done; test -d ~/.roxx-slave/arsenal/skills/titanium-hunt-protocol && test -x ~/.local/bin/roxx-arsenal && test -x ~/.local/bin/roxx-evolve && echo ROXX_ARSENAL_INSTALLED";
            var ar = await RunWslBashStreaming(post, line => Log("  " + line));
            Log((ar.stdout ?? "").Contains("ROXX_ARSENAL_INSTALLED") ? "Arsenal (100,000 SKILL.md skills) + roxx-arsenal/roxx-evolve/roxx-cve installed." : "Arsenal copy reported an issue.");

            SetDeployProgress(92, "Writing AI engine keys and active model…");
            await WriteEngineEnvAsync();

            SetDeployProgress(100, "ROXX stack armed. You are dangerous now. ☠");
            Log("Deployment finished. Launch a hunt or open the terminal.");
        }
        catch (Exception ex) { Log("Deploy error: " + ex.Message); SetDeployProgress(0, "Deploy failed — see console."); }
        finally
        {
            _busy = false;
            await RefreshStatusAsync();
            UpdateDeployEngineText();
            SetConsoleStatus("idle");
        }
    }

    private async Task WriteEngineEnvAsync()
    {
        var sb = new StringBuilder();
        sb.AppendLine("# ROXX operator engine — generated by ROXX'S SLAVE Operator Console");
        foreach (var p in _providers)
        {
            var preset = Providers.Get(p.Provider);
            if (!string.IsNullOrEmpty(p.ApiKey) && !string.IsNullOrEmpty(preset.EnvVar))
                sb.AppendLine($"export {preset.EnvVar}='{EscapeSingle(p.ApiKey)}'");
            if (!string.IsNullOrEmpty(p.BaseUrl) && p.Provider == "Custom OpenAI-compatible")
                sb.AppendLine($"export OPENAI_BASE_URL='{EscapeSingle(p.BaseUrl)}'");
            if (p.Provider == "Custom OpenAI-compatible" && !string.IsNullOrEmpty(p.ApiKey))
                sb.AppendLine($"export OPENAI_API_KEY='{EscapeSingle(p.ApiKey)}'");
        }
        var active = _providers.FirstOrDefault(p => p.Active);
        bool managedActive = active != null && string.IsNullOrEmpty(Providers.Get(active.Provider).EnvVar);
        if (active != null)
        {
            sb.AppendLine($"export ROXX_ACTIVE_PROVIDER='{EscapeSingle(active.Provider)}'");
            sb.AppendLine($"export ROXX_ACTIVE_MODEL='{EscapeSingle(active.Model)}'");
            if (managedActive) sb.AppendLine($"export ROXX_ACTIVE_BACKEND_MODEL='{EscapeSingle(active.Model)}'");
            if (!string.IsNullOrEmpty(active.BaseUrl)) sb.AppendLine($"export ROXX_ACTIVE_BASE_URL='{EscapeSingle(active.BaseUrl)}'");
        }
        var env = sb.ToString();
        await RunWslBashBinary("mkdir -p ~/.roxx-slave && cat > ~/.roxx-slave/providers.env && chmod 600 ~/.roxx-slave/providers.env", Encoding.UTF8.GetBytes(env));

        string hook = "[ -f \"$HOME/.roxx-slave/providers.env\" ] && . \"$HOME/.roxx-slave/providers.env\"";
        var cmd = "grep -q 'roxx-slave/providers.env' ~/.bashrc 2>/dev/null || printf '\\n%s\\n' '" + hook + "' >> ~/.bashrc; echo ROXX_ENV_OK";
        var r = await RunWslBashCapture(cmd);
        if ((r.stdout ?? "").Contains("ROXX_ENV_OK")) Log("AI engine env written to ~/.roxx-slave/providers.env.");
        else Log("Engine env write returned: " + (r.stderr ?? "").Trim());

        if (active != null)
        {
            object aeObj = managedActive
                ? (object)new { provider = active.Provider, model = active.Model, baseUrl = active.BaseUrl, backendModel = active.Model, managedBy = "roxx-free-engine", updatedAt = DateTime.Now.ToString("o") }
                : new { provider = active.Provider, model = active.Model, baseUrl = active.BaseUrl };
            var ae = JsonSerializer.Serialize(aeObj, _json);
            await RunWslBashBinary("cat > ~/.roxx-slave/active-engine.json", Encoding.UTF8.GetBytes(ae));
            if (managedActive)
            {
                // Make the engine default to the selected free model too (auth stays engine-managed).
                string modelEsc = active.Model.Replace("\\", "\\\\").Replace("&", "\\&").Replace("|", "\\|");
                var sync = "f=\"$HOME/.config/opencode/opencode.jsonc\"; if [ -f \"$f\" ]; then sed -i -E 's|(\"model\"[[:space:]]*:[[:space:]]*\")[^\"]+|\\1" + modelEsc + "|' \"$f\" && echo ROXX_MODEL_SYNCED; fi";
                var sr = await RunWslBashCapture(sync);
                Log((sr.stdout ?? "").Contains("ROXX_MODEL_SYNCED") ? $"Free engine default synced: {active.Model} (auth engine-managed, no key)." : "Free engine active (config sync skipped).");
            }
            Log($"Active engine: {active.Provider} · {active.Model}");
        }
    }

    // ============================================================ hunt / terminal / maintenance

    private void OpenTerminal_Click(object sender, RoutedEventArgs e) => OpenTerminal();

    private void OpenTerminal()
    {
        if (_distro == null) { Log("No WSL distro yet — deploy first."); return; }
        string bashCmd = "cd ~ && roxx-start";
        try
        {
            var psi = new ProcessStartInfo("wt.exe")
            {
                UseShellExecute = true,
                Arguments = $"-w 0 new-tab --title \"ROXX\" wsl.exe -d \"{_distro}\" -- bash -lc \"{bashCmd}\""
            };
            Process.Start(psi);
            Log("Opened ROXX terminal (Windows Terminal).");
        }
        catch
        {
            try
            {
                Process.Start(new ProcessStartInfo("cmd.exe")
                {
                    UseShellExecute = true,
                    Arguments = $"/c start \"ROXX\" wsl.exe -d \"{_distro}\" -- bash -lc \"{bashCmd}\""
                });
                Log("Opened ROXX terminal (console window).");
            }
            catch (Exception ex) { Log("Terminal error: " + ex.Message); }
        }
    }

    private void LaunchHunt_Click(object sender, RoutedEventArgs e)
    {
        if (_distro == null) { Log("No WSL distro yet — deploy first."); return; }
        string t = (TxtTarget.Text ?? "").Trim();
        if (t.Length == 0) { Log("Enter a target domain first."); return; }
        if (t.StartsWith("http", StringComparison.OrdinalIgnoreCase) && Uri.TryCreate(t, UriKind.Absolute, out var uri)) t = uri.Host;
        if (!Regex.IsMatch(t, @"^[A-Za-z0-9][A-Za-z0-9\-\.]{1,252}$")) { Log("Invalid target. Use a hostname like example.com."); return; }
        Log($"Launching 25-phase hunt against {t} (authorized scope only)…");
        string bashCmd = $"bash ~/.roxx-slave/scripts/hunt.sh {t}";
        try
        {
            Process.Start(new ProcessStartInfo("wt.exe")
            {
                UseShellExecute = true,
                Arguments = $"-w 0 new-tab --title \"ROXX HUNT — {t}\" wsl.exe -d \"{_distro}\" -- bash -lc \"{bashCmd}\""
            });
        }
        catch
        {
            try
            {
                Process.Start(new ProcessStartInfo("cmd.exe")
                {
                    UseShellExecute = true,
                    Arguments = $"/c start \"ROXX HUNT\" wsl.exe -d \"{_distro}\" -- bash -lc \"{bashCmd}\""
                });
            }
            catch (Exception ex) { Log("Hunt launch error: " + ex.Message); }
        }
    }

    private void OpenDashboard_Click(object sender, RoutedEventArgs e)
    {
        try
        {
            Process.Start(new ProcessStartInfo("http://localhost:8911/live.html") { UseShellExecute = true });
            Log("Opening dashboard at http://localhost:8911/live.html (start it from the terminal if needed: bash ~/findings/dashboard/start_dashboard.sh ~/findings/<target>).");
        }
        catch (Exception ex) { Log("Could not open browser: " + ex.Message); }
    }

    private async void SelfHeal_Click(object sender, RoutedEventArgs e)
    {
        if (_distro == null) { Log("No WSL distro yet — deploy first."); return; }
        if (_busy) return;
        _busy = true;
        Log("Running self-heal (roxx-healer)…");
        SetConsoleStatus("self-healing…");
        try
        {
            await RunWslBashStreaming("bash ~/.roxx-slave/scripts/roxx-healer.sh 2>&1", line => Log("  " + line));
            Log("Self-heal finished.");
        }
        catch (Exception ex) { Log("Self-heal error: " + ex.Message); }
        finally { _busy = false; await RefreshStatusAsync(); SetConsoleStatus("idle"); }
    }

    private async void UpdateStack_Click(object sender, RoutedEventArgs e)
    {
        if (_distro == null) { Log("No WSL distro yet — deploy first."); return; }
        if (_busy) return;
        _busy = true;
        Log("Updating ROXX stack from GitHub…");
        SetConsoleStatus("updating…");
        try
        {
            var cmd = "(test -f ~/.roxx-slave/repo/install.sh && bash ~/.roxx-slave/repo/install.sh --autoupdate) || (cd ~/roxx-installer && bash install.sh --autoupdate)";
            await RunWslBashStreaming(cmd + " 2>&1", line => Log("  " + line));
            Log("Update finished.");
        }
        catch (Exception ex) { Log("Update error: " + ex.Message); }
        finally { _busy = false; await RefreshStatusAsync(); SetConsoleStatus("idle"); }
    }

    // ============================================================ arsenal

    private void LoadManifest()
    {
        try
        {
            _manifest = JsonSerializer.Deserialize<ArsenalManifest>(ReadResourceText("manifest.json"), _json) ?? new ArsenalManifest();
            _allSkills = _manifest.entries ?? new List<SkillEntry>();
            _filtered = _allSkills;
            LstArsenal.ItemsSource = _allSkills;
            TxtArsenalCount.Text = _allSkills.Count.ToString("N0") + " skills";
        }
        catch (Exception ex)
        {
            Log("Manifest load failed: " + ex.Message);
        }
    }

    private void Filter_Changed(object sender, RoutedEventArgs e)
    {
        if (!_uiReady) return;
        var rb = sender as RadioButton;
        if (rb == null || rb.IsChecked != true) return;
        _filter = rb == FltCwe ? "cwe" : rb == FltWstg ? "wstg" : rb == FltStack ? "stack" : rb == FltFlow ? "workflow" : rb == FltPayload ? "payload" : rb == FltOwasp ? "owasp" : "all";
        ApplyArsenalFilter();
    }

    private void ArsenalSearch_Click(object sender, RoutedEventArgs e) => ApplyArsenalFilter();

    private void ArsenalSearch_KeyDown(object sender, KeyEventArgs e)
    {
        if (e.Key == Key.Enter) { ApplyArsenalFilter(); e.Handled = true; }
    }

    private void ApplyArsenalFilter()
    {
        IEnumerable<SkillEntry> q = _allSkills;
        switch (_filter)
        {
            case "cwe": q = q.Where(s => s.Category == "cwe"); break;
            case "wstg": q = q.Where(s => s.Category == "wstg"); break;
            case "stack": q = q.Where(s => s.Category == "stack"); break;
            case "workflow": q = q.Where(s => s.Category == "workflow"); break;
            case "payload": q = q.Where(s => s.Category == "payload"); break;
            case "owasp": q = q.Where(s => s.Category.StartsWith("owasp")); break;
        }
        string term = (TxtArsenalSearch.Text ?? "").Trim().ToLowerInvariant();
        if (term.Length > 0)
        {
            var terms = term.Split(' ', StringSplitOptions.RemoveEmptyEntries);
            q = q.Where(s =>
            {
                var hay = ((s.Id ?? "") + " " + (s.Title ?? "") + " " + (s.Summary ?? "") + " " + string.Join(" ", s.Tags ?? new List<string>())).ToLowerInvariant();
                return terms.All(t => hay.Contains(t));
            });
        }
        _filtered = q.ToList();
        LstArsenal.ItemsSource = null;
        LstArsenal.ItemsSource = _filtered;
        TxtArsenalCount.Text = $"{_filtered.Count:N0} skill{(_filtered.Count == 1 ? "" : "s")}";
    }

    private void LstArsenal_SelectionChanged(object sender, SelectionChangedEventArgs e)
    {
        if (LstArsenal.SelectedItem is not SkillEntry s) return;
        TxtPreviewTitle.Text = s.Title;
        TxtPreviewMeta.Text = $"{s.Id}  ·  {s.Category}  ·  {string.Join(" / ", s.Tags ?? new List<string>())}";
        string body = ReadSkillFromPayload("roxx-arsenal/" + s.File);
        TxtPreview.Text = body ?? ((s.Summary ?? "") + "\n\n(Full file is installed inside WSL at ~/.roxx-slave/arsenal/" + s.File + " — run: roxx-arsenal show " + s.Id + ")");
        TxtPreview.ScrollToHome();
    }
}
