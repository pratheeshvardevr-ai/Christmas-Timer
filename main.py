import platform
import threading
import time
import streamlit as st
import schedule

IS_WINDOWS = platform.system() == "Windows"
notify = None
if IS_WINDOWS:
    try:
        from win11toast import notify as _notify
        notify = _notify
    except ImportError:
        notify = None

st.set_page_config(page_title="Christmas Timer")
st.title("Christmas Timer 🎄")

if not IS_WINDOWS:
    st.info(
        "Running on Linux/Cloud: native Windows pop-up toasts are disabled here. "
        "To get Windows toast alerts, run this script locally on Windows or inside your desktop wrapper."
    )


@st.cache_resource
def start_scheduler_thread():
    stop_event = threading.Event()

    def runner():
        while not stop_event.is_set():
            schedule.run_pending()
            time.sleep(1)

    thread = threading.Thread(target=runner, daemon=True)
    thread.start()
    return stop_event


start_scheduler_thread()

water_interval_raw = st.text_input(
    "Enter your interval for drinking water (minutes)",
    value="60",
)
enter_remember = st.time_input("Enter the time you want to remind")
text_remaind = st.text_input("Enter your text to remind", value="Take a stretch break!")
set_btn = st.button("Set timer")


def send_toast(title: str, message: str):
    if notify is not None:
        notify(title, message)


if set_btn:
    try:
        interval_min = float(water_interval_raw.strip())
        if interval_min <= 0:
            raise ValueError
    except ValueError:
        st.error("Please enter a positive number for the water interval (in minutes).")
    else:
        schedule.clear()
        schedule.every(interval_min).minutes.do(
            send_toast, title="🎄 Time to drink water!", message="Stay hydrated."
        )

        reminder_str = enter_remember.strftime("%H:%M")
        schedule.every().day.at(reminder_str).do(
            send_toast,
            title="🎅 Christmas Reminder",
            message=text_remaind or "Reminder!",
        )

        st.success(
            f"Scheduled water every {interval_min:g} min and daily reminder at {reminder_str}."
        )
