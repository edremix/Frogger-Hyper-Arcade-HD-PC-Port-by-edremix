Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Windows.Forms;
using System.Reflection;

[assembly: AssemblyTitle("Frogger HD Launcher")]
[assembly: AssemblyProduct("Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix")]
[assembly: AssemblyVersion("1.0.8.0")]
[assembly: AssemblyFileVersion("1.0.8.0")]
[assembly: AssemblyInformationalVersion("1.0.8")]

public class GraphicsPreferences {
    public int Format, Quality=1, Controller;
    public bool Fullscreen=true, Antialiasing=true;
    public bool Enhanced=true;
    public static GraphicsPreferences Load(string path,int defaultFormat) {
        var result=new GraphicsPreferences {Format=defaultFormat};
        if(!File.Exists(path))return result;
        foreach(string line in File.ReadAllLines(path)) {
            int split=line.IndexOf('=');if(split<0)continue;
            string key=line.Substring(0,split).Trim(),value=line.Substring(split+1).Trim();
            int number;bool flag;
            if(key=="format"&&int.TryParse(value,out number)&&number>=0&&number<=2)result.Format=number;
            if(key=="quality"&&int.TryParse(value,out number)&&number>=0&&number<=2)result.Quality=number;
            if(key=="controller"&&int.TryParse(value,out number)&&number>=0&&number<=2)result.Controller=number;
            if(key=="fullscreen"&&bool.TryParse(value,out flag))result.Fullscreen=flag;
            if(key=="fxaa"&&bool.TryParse(value,out flag))result.Antialiasing=flag;
            if(key=="enhanced"&&bool.TryParse(value,out flag))result.Enhanced=flag;
        }
        return result;
    }
    public void Save(string path) {
        Directory.CreateDirectory(Path.GetDirectoryName(path));
        string temporary=path+".tmp";
        File.WriteAllLines(temporary,new string[]{"# Frogger graphics preferences v1","format="+Format,"quality="+Quality,
            "fullscreen="+Fullscreen,"fxaa="+Antialiasing,"enhanced="+Enhanced,"controller="+Controller});
        if(File.Exists(path))File.Replace(temporary,path,null);else File.Move(temporary,path);
    }
}

class GraphicsLauncher : Form {
    readonly ComboBox format = new ComboBox(), quality = new ComboBox(), controller = new ComboBox();
    readonly CheckBox fullscreen = new CheckBox(), aa = new CheckBox();
    readonly CheckBox enhanced = new CheckBox();
    readonly Label detail = new Label();
    readonly int[] widths = {1280,1376,1920}, heights = {720,576,540};
    GraphicsLauncher() {
        Icon=System.Drawing.Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        Text = "Frogger Hyper Arcade HD Edition"; ClientSize = new Size(760,560);
        FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox=false; BackColor=Color.FromArgb(8,12,10); ForeColor=Color.White;
        StartPosition=FormStartPosition.CenterScreen; Font=new Font("Segoe UI",10);
        var banner=new Panel {BackColor=Color.Black};banner.SetBounds(0,0,760,105);Controls.Add(banner);
        var artStream=Assembly.GetExecutingAssembly().GetManifestResourceStream("FroggerBanner.jpg");
        if(artStream!=null) { using(artStream) { var art=Image.FromStream(artStream); var picture=new PictureBox {Image=(Image)art.Clone(),SizeMode=PictureBoxSizeMode.Zoom,BackColor=Color.Black};picture.SetBounds(0,-115,760,428);banner.Controls.Add(picture); } }
        var shade=new Panel {BackColor=Color.FromArgb(125,0,0,0)};shade.SetBounds(0,79,760,26);banner.Controls.Add(shade);
        var subtitle=new Label {Text="HD EDITION     •     XBOX 360 PC-PORT BY EDREMIX",Font=new Font("Segoe UI",8,FontStyle.Bold),ForeColor=Color.FromArgb(142,255,54),BackColor=Color.Transparent};subtitle.SetBounds(22,82,700,21);shade.Controls.Add(subtitle);
        AddLabel("DISPLAY",24,126); AddLabel("Aspect ratio",24,158); AddLabel("Render quality",24,205);
        format.SetBounds(225,155,500,34); quality.SetBounds(225,202,500,34);
        format.DropDownStyle=quality.DropDownStyle=ComboBoxStyle.DropDownList;
        format.AccessibleName="Aspect ratio";quality.AccessibleName="Render quality";
        format.Items.AddRange(new object[]{"16:9 · Standard","21:9 · 3440 × 1440","32:9 · 5120 × 1440"});
        quality.Items.AddRange(new object[]{"Fast · 2×","High · 3× (recommended)","Ultra · 4×"});
        Controls.Add(format); Controls.Add(quality);
        fullscreen.Text="Fullscreen"; fullscreen.Checked=true; fullscreen.SetBounds(24,251,190,30);
        aa.Text="Anti-aliasing (FXAA)"; aa.Checked=true; aa.SetBounds(250,251,350,30);
        Controls.Add(fullscreen); Controls.Add(aa);
        enhanced.Text="HD graphics pack     Textures, characters and extended scenery";enhanced.SetBounds(24,291,700,30);
        Controls.Add(enhanced);
        AddLabel("CONTROLS",24,346); AddLabel("Controller",24,379);controller.SetBounds(225,376,500,34);
        controller.DropDownStyle=ComboBoxStyle.DropDownList;controller.AccessibleName="Controller";
        controller.Items.AddRange(new object[]{"Automatic","Xbox controller (USB / Bluetooth)","PlayStation / other controller"});Controls.Add(controller);
        detail.SetBounds(24,426,700,75); detail.ForeColor=Color.FromArgb(186,205,216); Controls.Add(detail);
        var start=new Button {Text="PLAY  ▶",FlatStyle=FlatStyle.Flat,BackColor=Color.FromArgb(123,255,38),ForeColor=Color.FromArgb(7,20,5),Font=new Font("Segoe UI",11,FontStyle.Bold),Cursor=Cursors.Hand}; start.FlatAppearance.BorderSize=0; start.SetBounds(535,510,190,38);
        start.Click+=StartGame; Controls.Add(start); AcceptButton=start;
        format.SelectedIndexChanged+=delegate {UpdateInfo();};
        quality.SelectedIndexChanged+=delegate {UpdateInfo();};
        enhanced.CheckedChanged+=delegate {UpdateInfo();};
        var bounds=Screen.PrimaryScreen.Bounds;
        int defaultFormat=(double)bounds.Width/bounds.Height>3?2:((double)bounds.Width/bounds.Height>2?1:0);
        GraphicsPreferences saved;
        try {saved=GraphicsPreferences.Load(SettingsPath(),defaultFormat);}
        catch(IOException) {saved=new GraphicsPreferences {Format=defaultFormat};}
        catch(UnauthorizedAccessException) {saved=new GraphicsPreferences {Format=defaultFormat};}
        quality.SelectedIndex=saved.Quality; format.SelectedIndex=saved.Format;
        controller.SelectedIndex=saved.Controller;
        fullscreen.Checked=saved.Fullscreen;aa.Checked=saved.Antialiasing;
        enhanced.Enabled=File.Exists(Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"assets-enhanced","graphics-pack.json"));
        enhanced.Checked=enhanced.Enabled&&saved.Enhanced;
        StyleInputs();
        UpdateInfo();
    }
    void AddLabel(string text,int x,int y) {var l=new Label {Text=text,ForeColor=text=="DISPLAY"||text=="CONTROLS"?Color.FromArgb(126,255,46):Color.FromArgb(224,235,225),Font=new Font("Segoe UI",text=="DISPLAY"||text=="CONTROLS"?9:10,FontStyle.Bold)};l.SetBounds(x,y,190,30);Controls.Add(l);}
    void StyleInputs() {
        foreach(var box in new ComboBox[]{format,quality,controller}) { box.BackColor=Color.FromArgb(20,29,21);box.ForeColor=Color.White;box.FlatStyle=FlatStyle.Flat;box.Font=new Font("Segoe UI",10); }
        foreach(var check in new CheckBox[]{fullscreen,aa,enhanced}) {check.ForeColor=Color.FromArgb(224,235,240);check.BackColor=Color.Transparent;check.FlatStyle=FlatStyle.Flat;}
    }
    static string SettingsPath() {return Path.Combine(RecompSupport.DataRoot,"userdata","graphics.ini");}
    void UpdateInfo() {
        if(format.SelectedIndex<0||quality.SelectedIndex<0)return;
        int i=format.SelectedIndex,s=quality.SelectedIndex+2;
        detail.Text="Internal resolution: "+widths[i]*s+" × "+heights[i]*s+" pixels\n"+
            "Aspect ratio preserved. 16× texture filtering.\n"+
            (enhanced.Checked?"HD characters, vehicles and surfaces: select NextGen in-game.":"Original textures at a higher render resolution.")+
            (quality.SelectedIndex==2?"\nUltra requires substantially more GPU power.":"");
    }
    void StartGame(object sender,EventArgs args) {
        string root=AppDomain.CurrentDomain.BaseDirectory;
        int i=format.SelectedIndex;
        var saved=new GraphicsPreferences {Format=i,Quality=quality.SelectedIndex,Controller=controller.SelectedIndex,
            Fullscreen=fullscreen.Checked,Antialiasing=aa.Checked,Enhanced=enhanced.Checked};
        var p=GameStartInfo(saved,root,root);
        try {
            Process.Start(p);
            try {new GraphicsPreferences {Format=i,Quality=quality.SelectedIndex,Controller=controller.SelectedIndex,Fullscreen=fullscreen.Checked,Antialiasing=aa.Checked,Enhanced=enhanced.Checked}.Save(SettingsPath());}
            catch(IOException e) {MessageBox.Show(this,"The game is running, but graphics preferences could not be saved: "+e.Message,"Graphics preferences");}
            catch(UnauthorizedAccessException e) {MessageBox.Show(this,"The game is running, but graphics preferences could not be saved: "+e.Message,"Graphics preferences");}
            Close();
        } catch(Exception e) {MessageBox.Show(this,e.Message,"Launch failed",MessageBoxButtons.OK,MessageBoxIcon.Error);}
    }
    public static ProcessStartInfo GameStartInfo(GraphicsPreferences saved,string game,string data) {
        string root=AppDomain.CurrentDomain.BaseDirectory;
        int i=saved.Format,s=saved.Quality+2;
        int[] widths={1280,1376,1920},heights={720,576,540};
        var p=new ProcessStartInfo(Path.Combine(root,"bin","FroggerRecomp.exe"));
        p.UseShellExecute=false;p.WorkingDirectory=data;
        p.EnvironmentVariables["FROGGER_RENDER_WIDTH"]=widths[i].ToString();
        p.EnvironmentVariables["FROGGER_RENDER_HEIGHT"]=heights[i].ToString();
        p.EnvironmentVariables.Remove("FROGGER_TEST_INPUT");
        p.EnvironmentVariables["FROGGER_INPUT_BACKEND"]=new string[]{"auto","xinput","sdl"}[saved.Controller];
        bool managed=!String.IsNullOrEmpty(Environment.GetEnvironmentVariable("RECOMPLAUNCHER_DATA"));
        if(managed)p.EnvironmentVariables["FROGGER_GAME_DATA_ROOT"]=Path.Combine(game,saved.Enhanced?"assets-enhanced":"assets");
        p.Arguments="--game_data_root=\""+Path.Combine(game,saved.Enhanced?"assets-enhanced":"assets")+"\" --user_data_root=\""+Path.Combine(data,"userdata")+
          "\" --cache_root=\""+Path.Combine(data,"cache")+"\""+(managed?"":" --log_file=\""+Path.Combine(root,"runtime-graphics.log")+"\"")+
          " --license_mask=1 --mnk_mode=true --keybind_a=Space --keybind_b=Escape --keybind_start=Return"+
          " --keybind_dpad_up=Up --keybind_dpad_down=Down --keybind_dpad_left=Left --keybind_dpad_right=Right"+
          " --keybind_left_shoulder=1 --keybind_right_shoulder=3 --fullscreen="+saved.Fullscreen.ToString().ToLowerInvariant()+
          " --window_width="+widths[i]+" --window_height="+heights[i]+" --video_mode_width="+widths[i]+" --video_mode_height="+heights[i]+
          " --resolution_scale="+s+" --render_target_path_d3d12=rov --anisotropic_override=5 --present_letterbox=true --swap_post_effect="+(saved.Antialiasing?"fxaa":"none");
        Directory.CreateDirectory(data);Directory.CreateDirectory(Path.Combine(data,"logs"));
        return p;
    }
    [STAThread] static int Main(string[] args) {
        if(args.Length>0||Environment.GetEnvironmentVariable("RECOMPLAUNCHER")=="1") {
            try {return RecompSupport.Run(args);}
            catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
        }
        Application.EnableVisualStyles();Application.Run(new GraphicsLauncher());return 0;
    }
}

