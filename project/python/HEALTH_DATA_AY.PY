"""
health_analytica_final.py
A self-contained dark interactive health dashboard with splash screen.
Dependencies: pandas, matplotlib, numpy (and standard tkinter)
Run: python health_analytica_final.py
"""

import os
import random
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import numpy as np
import matplotlib
# Use TkAgg backend explicitly
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.patches import Rectangle, Wedge
from matplotlib.collections import PathCollection
from matplotlib.lines import Line2D

# ---------------- Style / constants ----------------
BG = "#0b1220"
PANEL = "#0f1724"
TEXT = "#e6eef7"
ACCENT = "#38bdf8"
ACCENT2 = "#fb923c"
ACCENT3 = "#22c55e"
SAMPLE_CSV = "health_data.csv"

# ---------------- Create sample CSV if missing ----------------
def create_sample_csv(path=SAMPLE_CSV, n=60):
    if os.path.exists(path):
        return path
    np.random.seed(42)
    data = {
        "Age": np.random.randint(18, 70, n),
        "BMI": np.random.uniform(18, 35, n).round(1),
        "BP": np.random.randint(90, 160, n),
        "HeartRate": np.random.randint(55, 110, n),
        "SugarLevel": np.random.randint(70, 180, n),
    }
    df = pd.DataFrame(data)
    df.to_csv(path, index=False)
    return path

# ---------------- Main App ----------------
class HealthAnalyticaFinal:
    def __init__(self, root):
        self.root = root
        self.root.title("🌌 Health Analytica — Final")
        self.root.geometry("1280x800")
        self.root.configure(bg=BG)

        # Create sample data if missing
        create_sample_csv()

        # Splash screen then load UI
        self.show_splash_then_main()

    # ---------------- Splash ----------------
    def show_splash_then_main(self):
        splash = tk.Toplevel(self.root)
        splash.overrideredirect(True)
        splash.geometry("600x250+300+200")
        splash.config(bg=BG)
        tk.Label(splash, text="HEALTH ANALYTICA", fg=ACCENT, bg=BG,
                 font=("Segoe UI", 28, "bold")).pack(pady=(40, 8))
        tk.Label(splash, text="Initializing interactive dashboard...", fg="#9aa7b8", bg=BG,
                 font=("Segoe UI", 12)).pack()
        # show for 2000 ms then destroy and build main
        self.root.after(2000, lambda: (splash.destroy(), self.build_main_ui()))

    # ---------------- Build main UI ----------------
    def build_main_ui(self):
        # top header
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", pady=(8, 0))
        tk.Label(header, text="HEALTH ANALYTICA",
                 font=("Segoe UI", 24, "bold"), fg=ACCENT, bg=BG).pack(side="left", padx=16)
        tk.Label(header, text="— interactive health dashboard", fg="#9aa7b8", bg=BG,
                 font=("Segoe UI", 10)).pack(side="left")

        # controls row
        ctr = tk.Frame(self.root, bg=BG)
        ctr.pack(fill="x", pady=(6, 4))
        ttk.Button(ctr, text="Load CSV", command=self.load_csv).pack(side="left", padx=8)
        ttk.Button(ctr, text="Regenerate Sample", command=self.regenerate_sample).pack(side="left", padx=8)
        ttk.Button(ctr, text="Show Table", command=self.show_table).pack(side="left", padx=8)
        ttk.Button(ctr, text="Show Charts", command=self.show_charts).pack(side="left", padx=8)

        # main layout: sidebar + content
        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True, padx=12, pady=10)

        # sidebar
        side = tk.Frame(main, bg=PANEL, width=220)
        side.pack(side="left", fill="y", padx=(0, 12))
        side.pack_propagate(False)
        tk.Label(side, text="MENU", fg=TEXT, bg=PANEL, font=("Segoe UI", 12, "bold")).pack(anchor="nw", padx=12, pady=(12,6))
        items = [
            ("Data Table", self.show_table),
            ("Interactive Charts", self.show_charts),
            ("Insights", self.show_insights),
            ("Predict Risk", self.predict_popup),
        ]
        for name, cmd in items:
            b = tk.Button(side, text=name, command=cmd, bg="#111827", fg=TEXT,
                          bd=0, padx=10, pady=8, anchor="w", font=("Segoe UI", 10, "bold"))
            b.pack(fill="x", padx=12, pady=6)
            b.bind("<Enter>", lambda e, btn=b: btn.config(bg="#1f2937"))
            b.bind("<Leave>", lambda e, btn=b: btn.config(bg="#111827"))

        tk.Label(side, text="v1.0 • Offline Demo", fg="#94a3b8", bg=PANEL, font=("Segoe UI", 8)).pack(side="bottom", pady=10)

        # content area
        self.content = tk.Frame(main, bg=BG)
        self.content.pack(side="right", fill="both", expand=True)

        # initial data load and charts
        self.df = pd.read_csv(SAMPLE_CSV)
        self.canvas = None
        self.fig = None
        self.axes = None
        self.ann = None
        self.show_charts()

    # ---------------- CSV load / regenerate ----------------
    def load_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files","*.csv"), ("All files","*.*")])
        if not path:
            return
        try:
            self.df = pd.read_csv(path)
            messagebox.showinfo("Loaded", f"Loaded {os.path.basename(path)} ({len(self.df)} rows)")
            self.show_table()
        except Exception as e:
            messagebox.showerror("Error", f"Could not load CSV: {e}")

    def regenerate_sample(self):
        if os.path.exists(SAMPLE_CSV):
            try:
                os.remove(SAMPLE_CSV)
            except:
                pass
        create_sample_csv()
        self.df = pd.read_csv(SAMPLE_CSV)
        messagebox.showinfo("Regenerated", f"Sample CSV regenerated: {SAMPLE_CSV}")
        self.show_charts()

    # ---------------- Clear content ----------------
    def clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    # ---------------- Data table ----------------
    def show_table(self):
        self.clear_content()
        if self.df is None:
            tk.Label(self.content, text="No data loaded", fg=TEXT, bg=BG).pack()
            return
        tk.Label(self.content, text="Data Table", fg=ACCENT, bg=BG, font=("Segoe UI", 16, "bold")).pack(anchor="nw", padx=12, pady=(8,4))
        frame = tk.Frame(self.content, bg=BG)
        frame.pack(fill="both", expand=True, padx=8, pady=8)
        cols = list(self.df.columns)
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=20)
        vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscroll=vsb.set, xscroll=hsb.set)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        tree.pack(fill="both", expand=True)
        style = ttk.Style()
        style.configure("Treeview", background=BG, fieldbackground=BG, foreground=TEXT, rowheight=22, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#111827", foreground=TEXT, font=("Segoe UI", 10, "bold"))
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=120, anchor="center")
        for _, r in self.df.iterrows():
            tree.insert("", "end", values=list(r))

    # ---------------- Charts ----------------
    def show_charts(self):
        self.clear_content()
        if self.df is None:
            tk.Label(self.content, text="No data", fg=TEXT, bg=BG).pack()
            return

        tk.Label(self.content, text="Interactive Charts", fg=ACCENT, bg=BG, font=("Segoe UI", 16, "bold")).pack(anchor="nw", padx=12, pady=(8,4))

        # create figure with 2x2 axes
        if self.canvas:
            try:
                self.canvas.get_tk_widget().destroy()
            except:
                pass
        self.fig, self.axes = plt.subplots(2, 2, figsize=(10, 7))
        plt.style.use("dark_background")
        self.fig.patch.set_facecolor(BG)

        # Bar chart: averages
        ax0 = self.axes[0,0]
        avg = self.df[["Age","BMI","BP","HeartRate","SugarLevel"]].mean()
        self.bar_rects = ax0.bar(range(len(avg)), avg.values, color=ACCENT, edgecolor="white", linewidth=1.2, picker=True)
        ax0.set_xticks(range(len(avg)))
        ax0.set_xticklabels(avg.index, rotation=20, color="#cbd5e1")
        ax0.set_title("Average Health Parameters", color=TEXT)
        ax0.tick_params(colors="#94a3b8")

        # Scatter: BMI vs Age
        ax1 = self.axes[0,1]
        self.scatter = ax1.scatter(self.df["Age"], self.df["BMI"], c=ACCENT3, s=70, edgecolors="white", linewidths=0.6, picker=True)
        ax1.set_title("BMI vs Age", color=TEXT); ax1.set_xlabel("Age", color="#cbd5e1"); ax1.set_ylabel("BMI", color="#cbd5e1")
        ax1.tick_params(colors="#94a3b8")

        # Pie: risk distribution
        ax2 = self.axes[1,0]
        risk = self._get_risk_counts()
        labels = list(risk.keys()); sizes = list(risk.values())
        wedges, texts, autotexts = ax2.pie(sizes, labels=labels, autopct='%1.1f%%',
                                           colors=[ACCENT3, ACCENT2, "#ef4444"], textprops={"color":"white"})
        for w in wedges:
            w.set_picker(True)
        ax2.set_title("Health Risk Distribution", color=TEXT)

        # Line: heart rate trend
        ax3 = self.axes[1,1]
        sorted_df = self.df.sort_values("Age").reset_index(drop=True)
        hr_smooth = sorted_df["HeartRate"].rolling(window=5, min_periods=1).mean()
        self.line, = ax3.plot(sorted_df["Age"], hr_smooth, color=ACCENT2, linewidth=2.2, picker=5)
        ax3.set_title("Heart Rate Trend", color=TEXT)
        ax3.set_xlabel("Age", color="#cbd5e1"); ax3.set_ylabel("HeartRate", color="#cbd5e1")
        ax3.tick_params(colors="#94a3b8")

        plt.tight_layout()
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.content)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)

        # connect pick events
        self.canvas.mpl_connect("pick_event", self.on_pick)
        # keep references for handlers
        self.wedges = wedges
        self.bar_rects_list = list(self.bar_rects)
        self.scatter_offsets = np.array(self.df["Age"]), np.array(self.df["BMI"])

        # small control buttons below figure
        ctrl = tk.Frame(self.content, bg=BG)
        ctrl.pack(fill="x", padx=10, pady=(4,10))
        tk.Button(ctrl, text="Randomize (charts)", command=self._randomize_charts, bg="#111827", fg=TEXT, bd=0, padx=12, pady=6).pack(side="left", padx=6)
        tk.Button(ctrl, text="Reset Colors", command=self.show_charts, bg="#111827", fg=TEXT, bd=0, padx=12, pady=6).pack(side="left", padx=6)

    def _get_risk_counts(self):
        rc = {"Fit":0, "Moderate":0, "Risky":0}
        for _, r in self.df.iterrows():
            if (r["BMI"] > 30) or (r["BP"] > 140):
                rc["Risky"] += 1
            elif (r["BMI"] > 25) or (r["BP"] > 130):
                rc["Moderate"] += 1
            else:
                rc["Fit"] += 1
        return rc

    # ---------------- pick handler ----------------
    def on_pick(self, event):
        artist = event.artist
        try:
            if isinstance(artist, Rectangle):
                # a bar: toggle color and small pulse
                self._handle_bar_click(artist)
            elif isinstance(artist, PathCollection):
                # scatter points clicked - event.ind contains indices
                self._handle_scatter_click(event)
            elif isinstance(artist, Wedge):
                self._handle_pie_click(artist)
            elif isinstance(artist, Line2D):
                self._handle_line_click(artist)
            else:
                # fallback
                self.canvas.draw_idle()
        except Exception as e:
            # keep UI alive if something unexpected happens
            print("Pick handler error:", e)

    # ---------------- bar click ----------------
    def _handle_bar_click(self, rect):
        original_h = rect.get_height()
        idx = self.bar_rects_list.index(rect)
        # decide color toggle
        current = matplotlib.colors.to_hex(rect.get_facecolor())
        new_color = ACCENT2 if current != ACCENT2 else ACCENT
        # animate height pulse using after
        steps = 8
        pulse = original_h * 0.18
        heights = [original_h + (pulse * (1 - abs((i - steps/2)/(steps/2)))) for i in range(steps)]
        def anim(i=0):
            if i < steps:
                rect.set_height(heights[i])
                if i >= steps//2:
                    rect.set_color(new_color)
                self.canvas.draw_idle()
                self.root.after(35, lambda: anim(i+1))
            else:
                rect.set_height(original_h)
                rect.set_color(new_color)
                self.canvas.draw_idle()
        anim()

    # ---------------- scatter click ----------------
    def _handle_scatter_click(self, event):
        ind = event.ind
        if len(ind) == 0:
            return
        i = ind[0]
        ax = event.artist.axes
        x = float(self.df["Age"].iloc[i])
        y = float(self.df["BMI"].iloc[i])
        # temporarily enlarge the point by re-setting sizes
        sizes = np.full(len(self.df), 70)
        sizes[i] = 250
        colors = [ACCENT3]*len(self.df)
        colors[i] = ACCENT2
        event.artist.set_sizes(sizes)
        event.artist.set_facecolors(colors)
        # annotate
        if self.ann:
            try: self.ann.remove()
            except: pass
            self.ann = None
        self.ann = ax.annotate(f"Age: {int(x)}\nBMI: {y:.1f}", xy=(x,y), xytext=(x+2, y+2),
                               color="white", bbox=dict(boxstyle="round", fc=BG, ec=ACCENT, lw=1))
        self.canvas.draw_idle()
        # restore after delay
        self.root.after(800, lambda: (event.artist.set_sizes(np.full(len(self.df),70)),
                                      event.artist.set_facecolors([ACCENT3]*len(self.df)),
                                      (self.ann.remove() if self.ann else None),
                                      self.canvas.draw_idle()))

    # ---------------- pie click ----------------
    def _handle_pie_click(self, wedge):
        # 'explode' effect by increasing wedge radius briefly
        orig_center = wedge.center
        orig_r = wedge.r
        direction_angle = (wedge.theta2 + wedge.theta1) / 2.0
        # animate outward then back
        steps = 10
        def out(i=0):
            if i <= steps:
                off = (i/steps) * 0.12
                dx = off * np.cos(np.deg2rad(direction_angle))
                dy = off * np.sin(np.deg2rad(direction_angle))
                wedge.set_center((dx, dy))
                wedge.set_alpha(0.6 + 0.4*(i/steps))
                self.canvas.draw_idle()
                self.root.after(30, lambda: out(i+1))
            else:
                back(0)
        def back(i=0):
            if i <= steps:
                off = (1 - i/steps) * 0.12
                dx = off * np.cos(np.deg2rad(direction_angle))
                dy = off * np.sin(np.deg2rad(direction_angle))
                wedge.set_center((dx, dy))
                self.canvas.draw_idle()
                self.root.after(25, lambda: back(i+1))
            else:
                wedge.set_center((0,0))
                wedge.set_alpha(1.0)
                self.canvas.draw_idle()
        out()

    # ---------------- line click ----------------
    def _handle_line_click(self, line):
        xdata = line.get_xdata(); ydata = line.get_ydata()
        if len(xdata) == 0: return
        idx = random.randint(0, len(xdata)-1)
        ax = line.axes
        marker, = ax.plot([xdata[idx]], [ydata[idx]], marker="o", markersize=6, color=ACCENT, alpha=1, zorder=10)
        self.canvas.draw_idle()
        steps = 10
        def anim(i=0):
            if i <= steps:
                marker.set_markersize(6 + i*2)
                marker.set_alpha(max(0, 1 - i/steps))
                self.canvas.draw_idle()
                self.root.after(40, lambda: anim(i+1))
            else:
                marker.remove()
                self.canvas.draw_idle()
        anim()

    # ---------------- randomize charts ----------------
    def _randomize_charts(self):
        # small random changes for demo
        self.df["BMI"] = np.random.uniform(18, 35, len(self.df)).round(1)
        self.df["BP"] = np.random.randint(90, 160, len(self.df))
        self.df["HeartRate"] = np.random.randint(55, 110, len(self.df))
        self.show_charts()

    # ---------------- insights ----------------
    def show_insights(self):
        self.clear_content()
        if self.df is None:
            tk.Label(self.content, text="No data", fg=TEXT, bg=BG).pack()
            return
        tk.Label(self.content, text="AI Insights", fg=ACCENT, bg=BG, font=("Segoe UI", 16, "bold")).pack(anchor="nw", padx=12, pady=(8,4))
        avg_age = self.df["Age"].mean(); avg_bmi = self.df["BMI"].mean(); avg_bp = self.df["BP"].mean()
        s = f"Average Age: {avg_age:.1f}\nAverage BMI: {avg_bmi:.1f}\nAverage BP: {avg_bp:.1f} mmHg\n\n"
        if avg_bmi > 30: s += "⚠️ Obesity trend detected. Recommend lifestyle changes.\n"
        elif avg_bp > 140: s += "⚠️ Hypertension trend detected. Recommend screening.\n"
        else: s += "✅ Most measurements within healthy ranges.\n"
        box = tk.Text(self.content, bg=BG, fg=TEXT, font=("Consolas", 12))
        box.insert("1.0", s)
        box.pack(fill="both", expand=True, padx=12, pady=12)

    # ---------------- predictor popup ----------------
    def predict_popup(self):
        popup = tk.Toplevel(self.root)
        popup.title("Predict Health Risk")
        popup.geometry("420x350")
        popup.config(bg=BG)
        tk.Label(popup, text="Predict Health Risk", fg=ACCENT, bg=BG, font=("Segoe UI", 14, "bold")).pack(pady=8)
        entries = {}
        for field in ["Age","BMI","BP"]:
            fr = tk.Frame(popup, bg=BG)
            fr.pack(pady=6)
            tk.Label(fr, text=f"{field}:", fg=TEXT, bg=BG, width=10, anchor="w").pack(side="left")
            e = tk.Entry(fr)
            e.pack(side="left")
            entries[field] = e
        def do_predict():
            try:
                bmi = float(entries["BMI"].get()); bp = float(entries["BP"].get())
                if bmi > 30 or bp > 140:
                    res = "Risky ❤️"
                elif bmi > 25 or bp > 130:
                    res = "Moderate 💛"
                else:
                    res = "Fit 💚"
                tk.Label(popup, text=f"Prediction: {res}", fg=ACCENT3, bg=BG, font=("Segoe UI", 12, "bold")).pack(pady=12)
            except:
                messagebox.showerror("Error", "Enter numeric values for BMI and BP.")
        ttk.Button(popup, text="Predict", command=do_predict).pack(pady=10)

# ---------------- run ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = HealthAnalyticaFinal(root)
    root.mainloop()
