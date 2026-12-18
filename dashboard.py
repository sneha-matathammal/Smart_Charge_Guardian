
import os
import csv
from datetime import datetime

import customtkinter as ctk
import psutil

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from config import get_charge_limit, save_charge_limit


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
from config import HISTORY_FILE

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

BG = "#101923"
SIDEBAR = "#14212D"
CARD = "#1B2B38"
CARD_LIGHT = "#223746"
ACCENT = "#20C997"
TEXT = "#F1F5F9"
MUTED = "#8FA3B5"
RED = "#F87171"
YELLOW = "#FBBF24"


# ==========================================
# MAIN APPLICATION
# ==========================================

class SmartChargeGuardian(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Smart Charge Guardian")
        self.geometry("1180x760")
        self.minsize(1000, 680)
        self.configure(fg_color=BG)

        self.threshold = get_charge_limit()
        self.current_page = "Overview"
        self.dashboard_running = True

        self.after_id = None
        self.clock_id = None

        # Page-specific widget references
        self.battery_value = None
        self.battery_progress = None
        self.battery_status = None
        self.charging_value = None
        self.threshold_value = None
        self.power_value = None
        self.monitor_value = None
        self.refresh_status = None
        self.threshold_display = None
        self.threshold_slider = None
        self.settings_message = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_main_area()

        self.show_page("Overview")
        self.update_battery()

        self.protocol("WM_DELETE_WINDOW", self.close_application)

    # ======================================
    # SIDEBAR
    # ======================================

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=225,
            corner_radius=0,
            fg_color=SIDEBAR
        )

        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="⚡  SCG",
            font=("Segoe UI", 28, "bold"),
            text_color=ACCENT
        ).pack(pady=(35, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="SMART CHARGE GUARDIAN",
            font=("Segoe UI", 9, "bold"),
            text_color=MUTED
        ).pack(pady=(0, 35))

        self.nav_buttons = {}

        for page in ["Overview", "Analytics", "Settings"]:

            button = ctk.CTkButton(
                self.sidebar,
                text=f"   {page}",
                height=46,
                corner_radius=10,
                anchor="w",
                font=("Segoe UI", 14),
                fg_color="transparent",
                hover_color=CARD_LIGHT,
                text_color=TEXT,
                command=lambda p=page: self.show_page(p)
            )

            button.pack(fill="x", padx=18, pady=6)
            self.nav_buttons[page] = button

        ctk.CTkFrame(
            self.sidebar,
            height=2,
            fg_color=CARD_LIGHT
        ).pack(fill="x", padx=20, pady=30)

        ctk.CTkLabel(
            self.sidebar,
            text="MONITORING SERVICE",
            font=("Segoe UI", 10, "bold"),
            text_color=MUTED
        ).pack(anchor="w", padx=22)

        ctk.CTkLabel(
            self.sidebar,
            text="● Background monitor\n   Runs independently",
            font=("Segoe UI", 12),
            text_color=ACCENT,
            justify="left"
        ).pack(anchor="w", padx=22, pady=12)

        ctk.CTkLabel(
            self.sidebar,
            text="Smart Charge Guardian\nVersion 2.0",
            font=("Segoe UI", 11),
            text_color=MUTED,
            justify="left"
        ).pack(side="bottom", anchor="w", padx=22, pady=25)

    # ======================================
    # MAIN AREA
    # ======================================

    def create_main_area(self):

        self.main = ctk.CTkFrame(
            self,
            fg_color=BG,
            corner_radius=0
        )

        self.main.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=30,
            pady=25
        )

        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(1, weight=1)

        self.header = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        self.header.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 20)
        )

        self.page_title = ctk.CTkLabel(
            self.header,
            text="Overview",
            font=("Segoe UI", 27, "bold"),
            text_color=TEXT
        )

        self.page_title.pack(side="left")

        self.clock_label = ctk.CTkLabel(
            self.header,
            text="",
            font=("Segoe UI", 12),
            text_color=MUTED
        )

        self.clock_label.pack(side="right")

        self.content = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        self.content.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self.update_clock()

    # ======================================
    # CLEAR OLD PAGE REFERENCES
    # ======================================

    def clear_page_references(self):

        self.battery_value = None
        self.battery_progress = None
        self.battery_status = None
        self.charging_value = None
        self.threshold_value = None
        self.power_value = None
        self.monitor_value = None
        self.refresh_status = None
        self.threshold_display = None
        self.threshold_slider = None
        self.settings_message = None

    # ======================================
    # NAVIGATION
    # ======================================

    def show_page(self, page):

        self.current_page = page

        self.clear_page_references()

        self.page_title.configure(text=page)

        for name, button in self.nav_buttons.items():

            if name == page:
                button.configure(
                    fg_color=ACCENT,
                    text_color="#071B17"
                )
            else:
                button.configure(
                    fg_color="transparent",
                    text_color=TEXT
                )

        for widget in self.content.winfo_children():
            widget.destroy()

        if page == "Overview":
            self.create_overview()

        elif page == "Analytics":
            self.create_analytics()

        elif page == "Settings":
            self.create_settings()

    # ======================================
    # REUSABLE CARD
    # ======================================

    def create_card(self, parent, title, value, subtitle=""):

        card = ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=16
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Segoe UI", 12),
            text_color=MUTED
        ).pack(anchor="w", padx=20, pady=(18, 8))

        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=("Segoe UI", 25, "bold"),
            text_color=TEXT
        )

        value_label.pack(anchor="w", padx=20)

        ctk.CTkLabel(
            card,
            text=subtitle,
            font=("Segoe UI", 11),
            text_color=MUTED
        ).pack(anchor="w", padx=20, pady=(5, 18))

        return card, value_label

    # ======================================
    # OVERVIEW
    # ======================================

    def create_overview(self):

        page = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            page,
            text="Your battery at a glance",
            font=("Segoe UI", 15),
            text_color=MUTED
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(0, 15)
        )

        battery_card = ctk.CTkFrame(
            page,
            fg_color=CARD,
            corner_radius=18
        )

        battery_card.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 18)
        )

        ctk.CTkLabel(
            battery_card,
            text="CURRENT BATTERY LEVEL",
            font=("Segoe UI", 12, "bold"),
            text_color=MUTED
        ).pack(pady=(25, 5))

        self.battery_value = ctk.CTkLabel(
            battery_card,
            text="--%",
            font=("Segoe UI", 64, "bold"),
            text_color=ACCENT
        )

        self.battery_value.pack(pady=5)

        self.battery_progress = ctk.CTkProgressBar(
            battery_card,
            width=420,
            height=15,
            progress_color=ACCENT,
            fg_color=CARD_LIGHT
        )

        self.battery_progress.pack(pady=12)
        self.battery_progress.set(0)

        self.battery_status = ctk.CTkLabel(
            battery_card,
            text="Checking battery...",
            font=("Segoe UI", 14),
            text_color=MUTED
        )

        self.battery_status.pack(pady=(5, 25))

        self.charging_card, self.charging_value = self.create_card(
            page,
            "CHARGING STATUS",
            "Checking...",
            "Live charger connection"
        )

        self.charging_card.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=(0, 9),
            pady=9
        )

        self.threshold_card, self.threshold_value = self.create_card(
            page,
            "CHARGING ALERT LIMIT",
            f"{self.threshold}%",
            "Saved threshold"
        )

        self.threshold_card.grid(
            row=2,
            column=1,
            sticky="ew",
            padx=(9, 0),
            pady=9
        )

        self.power_card, self.power_value = self.create_card(
            page,
            "POWER SOURCE",
            "Checking...",
            "Current power connection"
        )

        self.power_card.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=(0, 9),
            pady=9
        )

        self.monitor_card, self.monitor_value = self.create_card(
            page,
            "DASHBOARD STATUS",
            "Active",
            "Live display refresh"
        )

        self.monitor_card.grid(
            row=3,
            column=1,
            sticky="ew",
            padx=(9, 0),
            pady=9
        )

        controls = ctk.CTkFrame(
            page,
            fg_color="transparent"
        )

        controls.grid(
            row=4,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=15
        )

        ctk.CTkButton(
            controls,
            text="Refresh Now",
            width=145,
            height=40,
            fg_color=ACCENT,
            text_color="#071B17",
            command=self.update_battery
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            controls,
            text="View Analytics",
            width=145,
            height=40,
            fg_color=CARD_LIGHT,
            command=lambda: self.show_page("Analytics")
        ).pack(side="left")

        self.refresh_status = ctk.CTkLabel(
            controls,
            text="",
            font=("Segoe UI", 11),
            text_color=MUTED
        )

        self.refresh_status.pack(side="right")

    # ======================================
    # BATTERY UPDATE
    # ======================================

    def update_battery(self):

        if not self.dashboard_running:
            return

        try:

            battery = psutil.sensors_battery()
            self.threshold = get_charge_limit()

            if battery is None:

                if self.current_page == "Overview":
                    self.battery_value.configure(text="N/A")
                    self.battery_status.configure(
                        text="Battery information unavailable"
                    )
                    self.charging_value.configure(text="Unavailable")
                    self.power_value.configure(text="Unknown")

            elif self.current_page == "Overview":

                percentage = int(battery.percent)
                charging = battery.power_plugged

                self.battery_value.configure(
                    text=f"{percentage}%"
                )

                self.battery_progress.set(
                    percentage / 100
                )

                self.charging_value.configure(
                    text="Charging" if charging else "Not charging",
                    text_color=ACCENT if charging else YELLOW
                )

                self.power_value.configure(
                    text="AC Power" if charging else "Battery"
                )

                self.battery_status.configure(
                    text=(
                        "Connected to charger"
                        if charging
                        else "Running on battery power"
                    )
                )

                self.battery_value.configure(
                    text_color=(
                        ACCENT if percentage >= self.threshold else TEXT
                    )
                )

                self.threshold_value.configure(
                    text=f"{self.threshold}%"
                )

                self.monitor_value.configure(text="Active")

                self.refresh_status.configure(
                    text="Last updated: " +
                    datetime.now().strftime("%H:%M:%S")
                )

        except Exception as error:

            if self.current_page == "Overview":
                self.battery_status.configure(
                    text=f"Battery update error: {error}"
                )

        if self.dashboard_running:
            self.after_id = self.after(
                2000,
                self.update_battery
            )

    # ======================================
    # ANALYTICS
    # ======================================

    def create_analytics(self):

        page = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            page,
            text="Battery activity insights",
            font=("Segoe UI", 15),
            text_color=MUTED
        ).pack(anchor="w", pady=(0, 15))

        chart_card = ctk.CTkFrame(
            page,
            fg_color=CARD,
            corner_radius=18
        )

        chart_card.pack(
            fill="both",
            expand=True,
            pady=(0, 15)
        )

        records = []

        try:

            if os.path.exists(HISTORY_FILE):

                with open(
                    HISTORY_FILE,
                    "r",
                    newline="",
                    encoding="utf-8"
                ) as file:

                    reader = csv.DictReader(file)

                    for row in reader:

                        try:
                            records.append(
                                (
                                    row["Date"] + " " + row["Time"],
                                    float(row["Battery Percentage"])
                                )
                            )

                        except (KeyError, ValueError):
                            continue

        except Exception as error:

            ctk.CTkLabel(
                chart_card,
                text=f"Could not read charging history: {error}",
                text_color=RED
            ).pack(pady=30)

            return

        if not records:

            ctk.CTkLabel(
                chart_card,
                text="No charging history available yet.",
                font=("Segoe UI", 16),
                text_color=MUTED
            ).pack(pady=50)

        else:

            records = records[-50:]

            figure = Figure(
                figsize=(8, 4.2),
                dpi=100,
                facecolor=CARD
            )

            axis = figure.add_subplot(111)
            axis.set_facecolor(CARD)

            x_values = list(range(len(records)))
            y_values = [item[1] for item in records]

            axis.plot(
                x_values,
                y_values,
                color=ACCENT,
                linewidth=2.5,
                marker="o",
                markersize=4
            )

            axis.set_ylim(0, 105)
            axis.set_ylabel("Battery Percentage", color=TEXT)
            axis.set_xlabel("Recent recorded activity", color=TEXT)
            axis.tick_params(colors=MUTED)

            for spine in axis.spines.values():
                spine.set_color(CARD_LIGHT)

            axis.grid(True, linestyle="--", alpha=0.2)

            figure.tight_layout()

            canvas = FigureCanvasTkAgg(
                figure,
                master=chart_card
            )

            canvas.draw()

            canvas.get_tk_widget().pack(
                fill="both",
                expand=True,
                padx=15,
                pady=15
            )

            ctk.CTkLabel(
                page,
                text=f"Showing the latest {len(records)} recorded entries.",
                font=("Segoe UI", 11),
                text_color=MUTED
            ).pack(anchor="w")

        ctk.CTkButton(
            page,
            text="Refresh Analytics",
            width=160,
            fg_color=ACCENT,
            text_color="#071B17",
            command=lambda: self.show_page("Analytics")
        ).pack(anchor="e", pady=10)

    # ======================================
    # SETTINGS
    # ======================================

    def create_settings(self):

        page = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            page,
            text="Application preferences",
            font=("Segoe UI", 15),
            text_color=MUTED
        ).pack(anchor="w", pady=(0, 18))

        settings_card = ctk.CTkFrame(
            page,
            fg_color=CARD,
            corner_radius=18
        )

        settings_card.pack(fill="x", pady=(0, 18))

        ctk.CTkLabel(
            settings_card,
            text="Charging Alert Threshold",
            font=("Segoe UI", 19, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=25, pady=(25, 8))

        ctk.CTkLabel(
            settings_card,
            text=(
                "Choose the battery percentage at which "
                "Smart Charge Guardian alerts you."
            ),
            font=("Segoe UI", 12),
            text_color=MUTED
        ).pack(anchor="w", padx=25)

        self.threshold_display = ctk.CTkLabel(
            settings_card,
            text=f"{self.threshold}%",
            font=("Segoe UI", 42, "bold"),
            text_color=ACCENT
        )

        self.threshold_display.pack(pady=(25, 10))

        self.threshold_slider = ctk.CTkSlider(
            settings_card,
            from_=50,
            to=100,
            number_of_steps=50,
            width=450,
            progress_color=ACCENT,
            button_color=ACCENT,
            button_hover_color="#17A982",
            command=self.preview_threshold
        )

        self.threshold_slider.set(self.threshold)
        self.threshold_slider.pack(pady=10)

        ctk.CTkLabel(
            settings_card,
            text="50%                                  100%",
            font=("Segoe UI", 11),
            text_color=MUTED
        ).pack(pady=(0, 20))

        ctk.CTkButton(
            settings_card,
            text="Save Threshold",
            width=180,
            height=42,
            fg_color=ACCENT,
            hover_color="#17A982",
            text_color="#071B17",
            font=("Segoe UI", 13, "bold"),
            command=self.save_threshold
        ).pack(pady=(0, 15))

        self.settings_message = ctk.CTkLabel(
            settings_card,
            text="",
            font=("Segoe UI", 12),
            text_color=ACCENT
        )

        self.settings_message.pack(pady=(0, 20))

        info_card = ctk.CTkFrame(
            page,
            fg_color=CARD,
            corner_radius=18
        )

        info_card.pack(fill="x")

        ctk.CTkLabel(
            info_card,
            text="Background Monitoring",
            font=("Segoe UI", 17, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=25, pady=(20, 8))

        ctk.CTkLabel(
            info_card,
            text=(
                "The background monitor runs independently "
                "of this dashboard. It handles charging alerts, "
                "sound notifications and battery history logging."
            ),
            font=("Segoe UI", 12),
            text_color=MUTED,
            wraplength=650,
            justify="left"
        ).pack(anchor="w", padx=25, pady=(0, 20))

    # ======================================
    # THRESHOLD PREVIEW
    # ======================================

    def preview_threshold(self, value):

        if self.threshold_display is None:
            return

        selected = round(float(value))

        self.threshold_display.configure(
            text=f"{selected}%"
        )

        if self.settings_message is not None:
            self.settings_message.configure(text="")

    # ======================================
    # SAVE THRESHOLD
    # ======================================

    def save_threshold(self):

        try:

            selected = round(
                float(self.threshold_slider.get())
            )

            # Save setting to settings.json
            save_charge_limit(selected)

            self.threshold = selected

            # Update only the currently active Settings page.
            if self.current_page == "Settings":
                self.settings_message.configure(
                    text=f"Threshold successfully saved: {selected}%",
                    text_color=ACCENT
                )

            # Do not update destroyed Overview widgets.
            if (
                self.current_page == "Overview"
                and self.threshold_value is not None
            ):
                self.threshold_value.configure(
                    text=f"{selected}%"
                )

        except Exception as error:

            if self.settings_message is not None:
                self.settings_message.configure(
                    text=f"Could not save setting: {error}",
                    text_color=RED
                )

    # ======================================
    # CLOCK
    # ======================================

    def update_clock(self):

        if not self.dashboard_running:
            return

        self.clock_label.configure(
            text=datetime.now().strftime(
                "%d %B %Y  |  %I:%M:%S %p"
            )
        )

        self.clock_id = self.after(
            1000,
            self.update_clock
        )

    # ======================================
    # CLOSE APPLICATION
    # ======================================

    def close_application(self):

        self.dashboard_running = False

        if self.after_id is not None:
            try:
                self.after_cancel(self.after_id)
            except Exception:
                pass

        if self.clock_id is not None:
            try:
                self.after_cancel(self.clock_id)
            except Exception:
                pass

        self.destroy()


# ==========================================
# START APPLICATION
# ==========================================

if __name__ == "__main__":

    app = SmartChargeGuardian()
    app.mainloop()
