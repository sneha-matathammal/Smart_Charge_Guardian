import csv
from tkinter import ttk

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import customtkinter as ctk
import psutil
import winsound
import time
import os

from winotify import Notification, audio
from battery_logger import log_battery_data
from config import CHARGE_LIMIT, CHECK_INTERVAL


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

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

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ALERT_SOUND = os.path.join(BASE_DIR, "alert.wav")


class SmartChargeGuardian(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Smart Charge Guardian")
        self.geometry("1100x720")
        self.minsize(950, 650)
        self.configure(fg_color=BG)

        # Monitoring variables
        self.monitoring = False
        self.threshold = CHARGE_LIMIT
        self.after_id = None

        # Alert management
        self.alert_triggered = False

        # CSV logging management
        self.last_log_time = 0

        self.create_layout()
        self.update_battery()

        self.protocol("WM_DELETE_WINDOW", self.close_application)

    # ==========================================
    # MAIN LAYOUT
    # ==========================================

    def create_layout(self):

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(
            self,
            width=225,
            corner_radius=0,
            fg_color=SIDEBAR
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.sidebar.grid_propagate(False)

        self.create_sidebar()

        # Main dashboard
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

        self.main.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        self.create_header()
        self.create_battery_card()
        self.create_info_cards()
        self.create_controls()
        self.create_footer()

    # ==========================================
    # SIDEBAR
    # ==========================================

    def create_sidebar(self):

        ctk.CTkLabel(
            self.sidebar,
            text="⚡ SCG",
            font=("Arial", 27, "bold"),
            text_color=ACCENT
        ).pack(pady=(35, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="SMART CHARGE GUARDIAN",
            font=("Arial", 10, "bold"),
            text_color=MUTED
        ).pack(pady=(0, 45))

        ctk.CTkLabel(
            self.sidebar,
            text="WORKSPACE",
            font=("Arial", 11, "bold"),
            text_color=MUTED
        ).pack(anchor="w", padx=22, pady=10)

        self.nav_label("▣   Dashboard", active=True)
        self.nav_label("◷   Battery Monitor")
        self.history_button = ctk.CTkButton(
            self.sidebar,
            text="▤   Charging History",
            height=42,
            anchor="w",
            font=("Arial", 13, "bold"),
            text_color=MUTED,
            fg_color=SIDEBAR,
            hover_color=CARD_LIGHT,
            corner_radius=8,
            command=self.open_history
        )

        self.history_button.pack(
            fill="x",
            padx=14,
            pady=4
        )
        self.nav_label("⚙   Settings")

        # Sidebar system status
        self.sidebar_bottom = ctk.CTkFrame(
            self.sidebar,
            fg_color=CARD,
            corner_radius=12
        )

        self.sidebar_bottom.pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=20
        )

        ctk.CTkLabel(
            self.sidebar_bottom,
            text="SYSTEM STATUS",
            font=("Arial", 10, "bold"),
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=12,
            pady=(12, 5)
        )

        self.sidebar_status = ctk.CTkLabel(
            self.sidebar_bottom,
            text="● Standby",
            font=("Arial", 13, "bold"),
            text_color=MUTED
        )

        self.sidebar_status.pack(
            anchor="w",
            padx=12,
            pady=(0, 12)
        )

    def nav_label(self, text, active=False):

        color = CARD_LIGHT if active else SIDEBAR

        label = ctk.CTkLabel(
            self.sidebar,
            text=text,
            height=42,
            anchor="w",
            font=("Arial", 13, "bold"),
            text_color=ACCENT if active else MUTED,
            fg_color=color,
            corner_radius=8
        )

        label.pack(
            fill="x",
            padx=14,
            pady=4
        )

    # ==========================================
    # HEADER
    # ==========================================

    def create_header(self):

        header = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 25)
        )

        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Battery Dashboard",
            font=("Arial", 28, "bold"),
            text_color=TEXT
        ).grid(
            row=0,
            column=0,
            sticky="w"
        )

        ctk.CTkLabel(
            header,
            text="Monitor and manage your laptop battery",
            font=("Arial", 13),
            text_color=MUTED
        ).grid(
            row=1,
            column=0,
            sticky="w",
            pady=5
        )

        self.header_status = ctk.CTkLabel(
            header,
            text="● NOT MONITORING",
            font=("Arial", 11, "bold"),
            text_color=MUTED,
            fg_color=CARD,
            corner_radius=15
        )

        self.header_status.grid(
            row=0,
            column=1,
            rowspan=2,
            padx=5,
            ipadx=12,
            ipady=9
        )

    # ==========================================
    # BATTERY OVERVIEW
    # ==========================================

    def create_battery_card(self):

        self.battery_card = ctk.CTkFrame(
            self.main,
            fg_color=CARD,
            corner_radius=18,
            height=230
        )

        self.battery_card.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=5
        )

        self.battery_card.grid_propagate(False)

        ctk.CTkLabel(
            self.battery_card,
            text="CURRENT BATTERY LEVEL",
            font=("Arial", 12, "bold"),
            text_color=MUTED
        ).pack(pady=(22, 5))

        self.percentage_label = ctk.CTkLabel(
            self.battery_card,
            text="--%",
            font=("Arial", 54, "bold"),
            text_color=ACCENT
        )

        self.percentage_label.pack(pady=2)

        self.progress = ctk.CTkProgressBar(
            self.battery_card,
            width=450,
            height=12,
            corner_radius=10,
            progress_color=ACCENT,
            fg_color=CARD_LIGHT
        )

        self.progress.pack(pady=12)
        self.progress.set(0)

        self.battery_status = ctk.CTkLabel(
            self.battery_card,
            text="Waiting for battery information...",
            font=("Arial", 13),
            text_color=MUTED
        )

        self.battery_status.pack(pady=5)

    # ==========================================
    # INFORMATION CARDS
    # ==========================================

    def create_info_cards(self):

        self.info_frame = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        self.info_frame.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=20
        )

        self.info_frame.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        self.create_info_card(
            self.info_frame,
            "CHARGING STATUS",
            "Checking...",
            0, 0
        )

        self.create_info_card(
            self.info_frame,
            "CHARGING LIMIT",
            f"{self.threshold}%",
            0, 1
        )

        self.create_info_card(
            self.info_frame,
            "MONITORING INTERVAL",
            f"{CHECK_INTERVAL} seconds",
            1, 0
        )

        self.create_info_card(
            self.info_frame,
            "POWER SOURCE",
            "Checking...",
            1, 1
        )

    def create_info_card(
        self, parent, title, value, row, column
    ):

        card = ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=14,
            height=105
        )

        card.grid(
            row=row,
            column=column,
            sticky="ew",
            padx=7,
            pady=7
        )

        card.grid_propagate(False)

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 10, "bold"),
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=15,
            pady=(16, 5)
        )

        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=("Arial", 19, "bold"),
            text_color=TEXT
        )

        value_label.pack(
            anchor="w",
            padx=15
        )

        if title == "CHARGING STATUS":
            self.charging_card_value = value_label

        elif title == "CHARGING LIMIT":
            self.limit_card_value = value_label

        elif title == "POWER SOURCE":
            self.power_card_value = value_label

    # ==========================================
    # THRESHOLD AND CONTROL PANEL
    # ==========================================

    def create_controls(self):

        self.controls = ctk.CTkFrame(
            self.main,
            fg_color=CARD,
            corner_radius=15
        )

        self.controls.grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=5
        )

        self.controls.grid_columnconfigure(
            0,
            weight=1
        )

        ctk.CTkLabel(
            self.controls,
            text="CHARGING THRESHOLD",
            font=("Arial", 12, "bold"),
            text_color=MUTED
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=18,
            pady=(15, 5)
        )

        self.threshold_value = ctk.CTkLabel(
            self.controls,
            text=f"{self.threshold}%",
            font=("Arial", 17, "bold"),
            text_color=ACCENT
        )

        self.threshold_value.grid(
            row=0,
            column=1,
            padx=20,
            pady=(15, 5)
        )

        self.threshold_slider = ctk.CTkSlider(
            self.controls,
            from_=50,
            to=100,
            number_of_steps=10,
            command=self.change_threshold,
            progress_color=ACCENT,
            button_color=ACCENT,
            button_hover_color="#16A77D"
        )

        self.threshold_slider.set(self.threshold)

        self.threshold_slider.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=18,
            pady=(5, 15)
        )

        self.button_frame = ctk.CTkFrame(
            self.controls,
            fg_color="transparent"
        )

        self.button_frame.grid(
            row=2,
            column=0,
            columnspan=2,
            pady=(0, 18)
        )

        self.start_button = ctk.CTkButton(
            self.button_frame,
            text="▶  Start Monitoring",
            width=190,
            height=42,
            corner_radius=9,
            fg_color=ACCENT,
            hover_color="#16A77D",
            text_color="#0B1720",
            font=("Arial", 13, "bold"),
            command=self.start_monitoring
        )

        self.start_button.grid(
            row=0,
            column=0,
            padx=8
        )

        self.stop_button = ctk.CTkButton(
            self.button_frame,
            text="■  Stop Monitoring",
            width=190,
            height=42,
            corner_radius=9,
            fg_color="#A83D4A",
            hover_color="#862D39",
            font=("Arial", 13, "bold"),
            command=self.stop_monitoring,
            state="disabled"
        )

        self.stop_button.grid(
            row=0,
            column=1,
            padx=8
        )

    def change_threshold(self, value):

        self.threshold = int(round(value / 5) * 5)

        self.threshold_value.configure(
            text=f"{self.threshold}%"
        )

        self.limit_card_value.configure(
            text=f"{self.threshold}%"
        )

        # Allow a fresh alert if the threshold is
        # moved above the current battery level.
        battery = psutil.sensors_battery()

        if battery is not None:
            if battery.percent < self.threshold:
                self.alert_triggered = False

    # ==========================================
    # FOOTER
    # ==========================================

    def create_footer(self):

        self.footer = ctk.CTkLabel(
            self.main,
            text="SMART CHARGE GUARDIAN  |  POWER MANAGEMENT",
            font=("Arial", 10),
            text_color=MUTED
        )

        self.footer.grid(
            row=4,
            column=0,
            columnspan=2,
            pady=(15, 0)
        )

    # ==========================================
    # SOUND AND DESKTOP NOTIFICATION
    # ==========================================


    def send_charging_alert(self, percentage):

        # Play custom charging alert
        if os.path.exists(ALERT_SOUND):
            winsound.PlaySound(
                ALERT_SOUND,
                winsound.SND_FILENAME | winsound.SND_ASYNC
            )

        # Display Windows desktop notification
        try:
            toast = Notification(
                app_id="Smart Charge Guardian",
                title="Charging Limit Reached!",
                msg=f"Your laptop battery has reached {percentage}%.",
                duration="long"
            )

            # Use default notification audio for this test
            toast.show()

            print("Desktop notification requested successfully!")

        except Exception as error:
            print("Notification error:", error)

        print("Charging threshold alert triggered!")

    # ==========================================
    # LIVE BATTERY MONITORING
    # ==========================================

    def update_battery(self):

        battery = psutil.sensors_battery()

        if battery is None:

            self.percentage_label.configure(
                text="N/A"
            )

            self.battery_status.configure(
                text="Battery information unavailable"
            )

            if self.monitoring:
                self.after_id = self.after(
                    2000,
                    self.update_battery
                )

            return

        percentage = battery.percent
        charging = battery.power_plugged

        # Update battery percentage
        self.percentage_label.configure(
            text=f"{percentage:.0f}%"
        )

        self.progress.set(percentage / 100)

        # Update charging status
        if charging:

            self.battery_status.configure(
                text="● Charger Connected",
                text_color=ACCENT
            )

            self.charging_card_value.configure(
                text="Connected",
                text_color=ACCENT
            )

            self.power_card_value.configure(
                text="AC Power"
            )

        else:

            self.battery_status.configure(
                text="● Charger Disconnected",
                text_color=RED
            )

            self.charging_card_value.configure(
                text="Disconnected",
                text_color=RED
            )

            self.power_card_value.configure(
                text="Battery"
            )

        # Perform additional operations only
        # when monitoring has been started.
        if self.monitoring:

            current_time = time.monotonic()

            # Save battery history at the configured interval
            if current_time - self.last_log_time >= CHECK_INTERVAL:

                log_battery_data(
                    percentage,
                    charging
                )

                self.last_log_time = current_time

            # Check charging threshold
            if charging and percentage >= self.threshold:

                if not self.alert_triggered:

                    self.send_charging_alert(
                        percentage
                    )

                    self.alert_triggered = True

                    self.header_status.configure(
                        text="● CHARGING LIMIT REACHED",
                        text_color=ACCENT
                    )

            else:

                # Reset when unplugged or below threshold
                self.alert_triggered = False

                self.header_status.configure(
                    text="● MONITORING ACTIVE",
                    text_color=ACCENT
                )

            # Schedule next update
            self.after_id = self.after(
                2000,
                self.update_battery
            )

    # ==========================================
    # START MONITORING
    # ==========================================

    def start_monitoring(self):

        if self.monitoring:
            return

        self.monitoring = True
        self.alert_triggered = False
        self.last_log_time = 0

        self.start_button.configure(
            state="disabled"
        )

        self.stop_button.configure(
            state="normal"
        )

        self.header_status.configure(
            text="● MONITORING ACTIVE",
            text_color=ACCENT
        )

        self.sidebar_status.configure(
            text="● Monitoring Active",
            text_color=ACCENT
        )

        print("Smart Charge Guardian monitoring started.")

        self.update_battery()

    # ==========================================
    # STOP MONITORING
    # ==========================================

    def stop_monitoring(self):

        self.monitoring = False

        if self.after_id is not None:

            self.after_cancel(self.after_id)
            self.after_id = None

        self.start_button.configure(
            state="normal"
        )

        self.stop_button.configure(
            state="disabled"
        )

        self.header_status.configure(
            text="● NOT MONITORING",
            text_color=MUTED
        )

        self.sidebar_status.configure(
            text="● Standby",
            text_color=MUTED
        )

        print("Smart Charge Guardian monitoring stopped.")

    # ==========================================
    # CHARGING HISTORY WINDOW
    # ==========================================

    def open_history(self):

        # If the history window is already open, bring it forward.
        if hasattr(self, "history_window"):
            if self.history_window.winfo_exists():
                self.history_window.lift()
                self.history_window.focus_force()
                self.load_history_data()
                return

        self.history_window = ctk.CTkToplevel(self)
        self.history_window.title("Charging History - Smart Charge Guardian")
        self.history_window.geometry("950x650")
        self.history_window.minsize(800, 550)
        self.history_window.configure(fg_color=BG)

        # Window heading
        ctk.CTkLabel(
            self.history_window,
            text="Charging History",
            font=("Arial", 27, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=25, pady=(20, 5))

        ctk.CTkLabel(
            self.history_window,
            text="Review your recorded battery activity",
            font=("Arial", 13),
            text_color=MUTED
        ).pack(anchor="w", padx=25, pady=(0, 15))

        # Graph container
        self.history_chart_frame = ctk.CTkFrame(
            self.history_window,
            fg_color=CARD,
            corner_radius=15
        )
        self.history_chart_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        self.history_figure = Figure(
            figsize=(8, 3),
            dpi=100,
            facecolor=CARD
        )

        self.history_axis = self.history_figure.add_subplot(111)
        self.history_canvas = FigureCanvasTkAgg(
            self.history_figure,
            master=self.history_chart_frame
        )

        self.history_canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        # Table heading
        ctk.CTkLabel(
            self.history_window,
            text="Recent Battery Records",
            font=("Arial", 17, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=25, pady=(12, 5))

        # Table container
        table_frame = ctk.CTkFrame(
            self.history_window,
            fg_color=CARD,
            corner_radius=12
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=5
        )

        columns = (
            "date",
            "time",
            "percentage",
            "status"
        )

        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Treeview",
            background=CARD,
            foreground=TEXT,
            fieldbackground=CARD,
            rowheight=28,
            font=("Arial", 10)
        )
        style.configure(
            "Treeview.Heading",
            background=CARD_LIGHT,
            foreground=TEXT,
            font=("Arial", 10, "bold")
        )
        style.map(
            "Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", "#101923")]
        )

        self.history_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=7
        )

        self.history_table.heading("date", text="Date")
        self.history_table.heading("time", text="Time")
        self.history_table.heading("percentage", text="Battery (%)")
        self.history_table.heading("status", text="Charging Status")

        self.history_table.column("date", width=150, anchor="center")
        self.history_table.column("time", width=150, anchor="center")
        self.history_table.column("percentage", width=150, anchor="center")
        self.history_table.column("status", width=200, anchor="center")

        self.history_table.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        # Refresh button
        ctk.CTkButton(
            self.history_window,
            text="↻  Refresh History",
            width=170,
            height=38,
            fg_color=ACCENT,
            hover_color="#16A77D",
            text_color="#0B1720",
            font=("Arial", 12, "bold"),
            command=self.load_history_data
        ).pack(pady=(8, 18))

        self.load_history_data()


    def load_history_data(self):

        log_file = os.path.join(BASE_DIR, "charging_history.csv")

        # Clear previous table records
        for item in self.history_table.get_children():
            self.history_table.delete(item)

        if not os.path.exists(log_file):
            self.history_axis.clear()
            self.history_axis.set_title(
                "No charging history file found",
                color=TEXT
            )
            self.history_canvas.draw()
            return

        records = []

        try:
            with open(log_file, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                records = list(reader)

        except Exception as error:
            print("History loading error:", error)
            return

        if not records:
            self.history_axis.clear()
            self.history_axis.set_title(
                "No battery records available yet",
                color=TEXT
            )
            self.history_canvas.draw()
            return

        # Display the latest 15 records in the table
        for record in reversed(records[-15:]):
            self.history_table.insert(
                "",
                "end",
                values=(
                    record.get("Date", ""),
                    record.get("Time", ""),
                    record.get("Battery Percentage", ""),
                    record.get("Charging Status", "")
                )
            )

        # Plot the latest 50 battery readings
        graph_records = records[-50:]
        percentages = []
        time_labels = []

        for record in graph_records:
            try:
                percentages.append(
                    float(record["Battery Percentage"])
                )
                time_labels.append(
                    record["Time"]
                )
            except (ValueError, KeyError):
                continue

        self.history_axis.clear()
        self.history_axis.set_facecolor(CARD)

        self.history_axis.plot(
            range(len(percentages)),
            percentages,
            color="#20C997",
            marker="o",
            markersize=4,
            linewidth=2
        )

        self.history_axis.set_title(
            "Battery Percentage Over Time",
            color=TEXT,
            fontsize=13,
            pad=12
        )

        self.history_axis.set_ylabel(
            "Battery Percentage (%)",
            color=TEXT
        )

        self.history_axis.set_xlabel(
            "Recorded Readings",
            color=TEXT
        )

        self.history_axis.set_ylim(0, 105)
        self.history_axis.tick_params(colors=TEXT)
        self.history_axis.grid(
            True,
            linestyle="--",
            alpha=0.2
        )

        # Show a selection of time labels to avoid crowding
        if time_labels:
            step = max(1, len(time_labels) // 8)
            positions = list(range(0, len(time_labels), step))

            self.history_axis.set_xticks(positions)
            self.history_axis.set_xticklabels(
                [time_labels[i] for i in positions],
                rotation=30,
                ha="right",
                color=TEXT,
                fontsize=8
            )

        for spine in self.history_axis.spines.values():
            spine.set_color(MUTED)

        self.history_figure.tight_layout()
        self.history_canvas.draw()

    # ==========================================
    # CLOSE APPLICATION
    # ==========================================

    def close_application(self):

        self.monitoring = False

        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None

        winsound.PlaySound(
            None,
            winsound.SND_PURGE
        )

        self.destroy()


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app = SmartChargeGuardian()
    app.mainloop()
